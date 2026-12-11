"""Load a declared scenario, validate its evidence, and execute the Lean binary."""

import json
import os
import subprocess
from copy import deepcopy
from decimal import Decimal
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

from .records import ROOT, canonical, digest, index_unique, load, validate
from .review import REVIEW_DEPENDENCY, bind_rule_reviews, relevant_reviews

CASE_PATH = ROOT / "cases/scenarios.json"
NAMESPACE = "https://github.com/andydrewie/world-standards-engine/taxonomy/1.0.0"
VERSION = "1.0.0"
MAPPING = "scoped-report-and-bom"


class EngineUnavailable(RuntimeError):
    """The authoritative evaluator could not return a structured result."""


def list_domains():
    return load(ROOT / "catalog/domains.json")["domains"]


def list_scenarios():
    scenarios = load(CASE_PATH)["scenarios"]
    for path in sorted((CASE_PATH.parent / "scenarios.d").glob("*.json")):
        scenarios.append(load(path))
    for scenario in scenarios:
        validate("scenario", scenario)
    return scenarios


def _registry(name, definition):
    records = load(ROOT / f"catalog/{name}.json")["records"]
    for record in records:
        validate(definition, record)
    return index_unique(records, definition)


def _report_facts(report, entity, revision, date):
    """Apply the supported identity, axis and period mapping to validated facts."""
    accepted = [
        fact
        for fact in report["assertions"]
        if fact["entity"] == entity
        and fact["concept"]["namespace"] == NAMESPACE
        and fact.get("value") is not None
    ]
    return [
        fact
        for fact in accepted
        if fact["concept"]["localName"] in {"SupplierApprovalPresent", "RemediationCostEstimate"}
        and (
            _revision_dimension(fact.get("dimensions", [])) == revision
            or (
                fact["concept"]["localName"] == "RemediationCostEstimate"
                and not fact.get("dimensions")
            )
        )
        and fact.get("period", "").partition("/")[0] == f"{date}T00:00:00"
    ]


def _revision_dimension(dimensions):
    for dimension in dimensions:
        if dimension["name"] == {"namespace": NAMESPACE, "localName": "RevisionAxis"}:
            return dimension["value"]
    return None


def _status_for(values):
    unique = set(values) - {"unknown"}
    if not unique:
        return "unknown"
    if len(unique) > 1:
        return "conflict"
    return unique.pop()


def _mapping_for_report(alternative, fact, knowledge_date, related_approval):
    path = alternative.get("reportPath")
    recorded_at = alternative.get("reportRecordedAt")
    result = {"facts": {"xbrl.supplier.approved": "unknown"}, "assertions": [], "state": "missing"}
    if not path or not recorded_at:
        return result
    if recorded_at > knowledge_date:
        return {**result, "state": "outside-knowledge-window"}

    from adapters.xbrl import XbrlValidationError, read_report

    try:
        report = read_report(ROOT / path)
    except XbrlValidationError as exc:
        return {**result, "state": "rejected", "detail": str(exc), "validation": exc.validation}
    except OSError:
        return {**result, "state": "unavailable", "detail": "The report artifact could not be read."}
    assertions = _report_facts(report, fact["entity"], fact["revision"], fact["actionDate"])
    if alternative.get("reportConfiguration") != alternative["configuration"]:
        assertions = [a for a in assertions if a["concept"]["localName"] != "RemediationCostEstimate"]
    approvals = [
        a for a in assertions if a["concept"]["localName"] == "SupplierApprovalPresent"
    ]
    relevant_approval = (
        related_approval is not None
        and related_approval["reviewStatus"] == "reviewed-fixture"
        and related_approval["supplierId"] == fact.get("supplierId")
        and related_approval["reportingEntity"] == fact["entity"]
        and related_approval["product"] == fact["product"]
        and related_approval["configuration"] == alternative["configuration"]
        and related_approval["effectiveDate"] == fact["actionDate"]
        and related_approval["recordedAt"] <= knowledge_date
        and related_approval["reportSha256"] == report["reportDigest"]
        and any(a["factId"] == related_approval["factId"] for a in approvals)
    )
    approval_reason = "scoped-reviewed-supplier-record-unavailable"
    if relevant_approval:
        reported = _status_for(
            {"true": "yes", "1": "yes", "false": "no", "0": "no"}.get(str(a["value"]).lower(), "unknown")
            for a in approvals
        )
        if reported != "unknown" and reported != related_approval["state"]:
            reported = "conflict"
        result["facts"]["xbrl.supplier.approved"] = reported
        approval_reason = "scoped-reviewed-supplier-record-linked"
    return {
        **result,
        "state": "accepted",
        "path": path,
        "recordedAt": recorded_at,
        "digest": report["reportDigest"],
        "assertions": report["assertions"],
        "mappedFactIds": [a["factId"] for a in assertions],
        "validation": report["validation"],
        "approvalEvidence": related_approval if relevant_approval else None,
        "approvalReason": approval_reason,
        "limitations": "The taxonomy and fictional supporting record do not authenticate real supplier approval.",
    }


def _mapping_for_bom(alternative, fact, knowledge_date):
    path = alternative.get("bomPath")
    result = {
        "state": "missing",
        "facts": {"native.bom.matchesConfiguration": "unknown", "native.bom.matchesArtifactDigest": "unknown"},
    }
    if not path:
        return result

    from adapters.native import NativeEvidenceError, read_bom

    try:
        bom = read_bom(
            ROOT / path,
            product_ref=fact["product"],
            revision=fact["bomRevision"],
            firmware_version=fact["firmwareVersion"],
            firmware_sha256=fact["firmwareSha256"],
            action_date=fact["actionDate"],
            knowledge_date=knowledge_date,
            recorded_at=alternative["bomRecordedAt"],
        )
    except NativeEvidenceError as exc:
        return {**result, "state": "rejected", "code": exc.code, "detail": str(exc)}
    except OSError:
        return {**result, "state": "unavailable", "detail": "The BOM artifact could not be read."}
    return {**bom, "state": "accepted", "path": path}


def _observations(alternative, knowledge_date, subject):
    history = alternative.get("assertions", [])
    for entry in history:
        validate("assertion", entry)
    observed = {}
    for entry in history:
        if (
            entry["subject"] == subject
            and entry.get("configuration", alternative["configuration"]) == alternative["configuration"]
            and entry["recordedAt"] <= knowledge_date
        ):
            observed.setdefault(entry["key"], []).append(entry["state"])
    return {key: _status_for(states) for key, states in observed.items()}, history


def _report_costs(costs, report, action_date):
    targets = [cost for cost in costs if cost["category"] == "remediation-cost" and cost["currency"] == "EUR"]
    if len(targets) != 1:
        return costs
    target = targets[0]
    estimates = [
        fact
        for fact in report["assertions"]
        if fact["factId"] in report.get("mappedFactIds", [])
        and fact["concept"]["localName"] == "RemediationCostEstimate"
        and fact.get("unit") == {"namespace": "http://www.xbrl.org/2003/iso4217", "localName": "EUR"}
        and str(fact.get("decimals")) == "2"
        and fact["period"].partition("/")[2].split("T")[0] == target.get("horizon")
    ]
    if len(estimates) != 1:
        return costs
    estimate = estimates[0]
    exact = Fraction(Decimal(estimate["value"])) * 100
    if exact < 0 or exact.denominator != 1:
        return costs
    return [cost for cost in costs if cost["id"] != target["id"]] + [{
        "id": "xbrl-remediation", "category": "remediation-cost", "currency": "EUR",
        "minorUnits": int(exact), "basis": f"Reported estimate in XBRL fact {estimate['factId']}.",
        "priceDate": action_date, "horizon": estimate["period"].partition("/")[2].split("T")[0],
        "uncertainty": "Estimation uncertainty is unquantified. The scenario treats the reporting period start as the price date.",
        "modelVersion": VERSION, "calibrationStatus": "unavailable",
    }]


def _lean_path():
    return Path(os.getenv("WSE_LEAN_BIN", ROOT / ".lake/build/bin/wse-eval")).resolve()


@lru_cache(maxsize=4)
def _binary_digest(path, file_signature):
    with path.open("rb") as binary:
        from hashlib import file_digest

        return file_digest(binary, "sha256").hexdigest()


def evaluate(evaluator_input):
    validate("evaluatorInput", evaluator_input)
    rules = index_unique(evaluator_input["rules"], "rule")
    alternatives = index_unique(evaluator_input["alternatives"], "alternative")
    if evaluator_input.get("proposedAlternativeId", next(iter(alternatives))) not in alternatives:
        raise ValueError("Proposed alternative is absent")
    for rule in rules.values():
        if rule.get("from") and rule.get("until") and rule["from"] >= rule["until"]:
            raise ValueError(f"Invalid applicability interval for {rule['id']}")
    for alternative in alternatives.values():
        index_unique(alternative["costs"], "cost")
    binary = _lean_path()
    if not binary.is_file():
        raise EngineUnavailable("Build the pinned Lean evaluator with lake build.")
    payload = canonical(evaluator_input)
    metadata = binary.stat()
    binary_hash = _binary_digest(binary, (metadata.st_ino, metadata.st_size, metadata.st_mtime_ns, metadata.st_ctime_ns))
    try:
        run = subprocess.run([str(binary)], input=payload, capture_output=True, check=True, timeout=15)
        result = json.loads(run.stdout)
    except subprocess.CalledProcessError as exc:
        raise EngineUnavailable(exc.stderr.decode("utf-8", errors="replace").strip()) from exc
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        raise EngineUnavailable("Lean evaluator failed or returned invalid output.") from exc
    return result, {"inputSha256": digest(payload), "binarySha256": binary_hash, "ruleSemantics": VERSION}


def _override(scenario, overrides, profiles):
    allowed = {"actionDate", "knowledgeDate", "profile", "configuration", "includeBom", "includeReport", "includeCoverageGaps"}
    if set(overrides) - allowed:
        raise ValueError("Unsupported scenario field")
    for key in ("includeBom", "includeReport", "includeCoverageGaps"):
        if key in overrides and type(overrides[key]) is not bool:
            raise ValueError(f"{key} must be boolean")
    for key in ("actionDate", "knowledgeDate"):
        if key in overrides:
            validate("date", overrides[key])
            scenario[key] = overrides[key]
    if "profile" in overrides:
        if overrides["profile"] not in profiles or overrides["profile"] not in scenario["supportedProfiles"]:
            raise ValueError("Jurisdiction profile is unavailable for this scenario")
        scenario["profile"] = overrides["profile"]
    if "configuration" in overrides:
        if overrides["configuration"] not in scenario["configurations"] or (
            not scenario["configurationEditable"] and overrides["configuration"] != scenario["configuration"]
        ):
            raise ValueError("Product configuration is unavailable for this scenario")
        scenario["configuration"] = overrides["configuration"]
    if not overrides.get("includeCoverageGaps", True):
        scenario["question"] = scenario.get("profileQuestions", {}).get(scenario["profile"], scenario["limitedQuestion"])
        scenario["coverageGaps"] = []
    elif scenario["profile"] == "TW" and scenario["id"] == "formosa-inspection-release":
        scenario["coverageGaps"].append("Taiwan statutory product and shipment requirements are unassessed.")
    for window in scenario.get("editionCoverage", []):
        if window["profile"] != scenario["profile"]:
            continue
        if (scenario["actionDate"] < window["actionFrom"]
                or scenario["actionDate"] > window.get("actionThrough", "9999-12-31")):
            scenario["coverageGaps"].append(window["gap"])
        if "editionNote" in window:
            scenario.setdefault("editionNotes", []).append(window["editionNote"])


def run_scenario(scenario_id, overrides=None):
    overrides = overrides or {}
    pack = load(ROOT / "catalog/rule-packs.json")
    profiles = index_unique(pack["profiles"], "profile")
    sources = _registry("sources", "source")
    interpretations = _registry("interpretations", "interpretation")
    approvals = index_unique(load(ROOT / "cases/formosa-approval-evidence-v1.json")["records"], "approval evidence")
    for approval in approvals.values():
        validate("approvalEvidence", approval)
    scenario = deepcopy(index_unique(list_scenarios(), "scenario")[scenario_id])
    _override(scenario, overrides, profiles)
    alternatives = []
    evidence = {}
    dependencies = {
        ("rule-package", "decision-rules", pack["version"]),
        ("mapping", MAPPING, VERSION),
        ("scenario", scenario_id, scenario["version"]),
    }
    for rule in pack["rules"]:
        if rule["profiles"] and scenario["profile"] not in rule["profiles"]:
            continue
        if rule.get("knownFrom", "0001-01-01") > scenario["knowledgeDate"]:
            continue
        interpretation = interpretations[rule["interpretationId"]]
        dependencies.add(("rule", rule["id"], rule.get("version", digest(canonical(rule)))))
        dependencies.add(("interpretation", interpretation["id"], interpretation["version"]))
        for ref in interpretation.get("sourceRefs", []):
            source_id = ref if isinstance(ref, str) else ref.get("sourceId", ref.get("id"))
            source = sources[source_id]
            if isinstance(ref, dict) and ref.get("sourceVersion", source["version"]) != source["version"]:
                raise ValueError(f"Source version mismatch for {source_id}")
            dependencies.add(("source", source["id"], source["version"]))
    for original in scenario["alternatives"]:
        alternative = deepcopy(original)
        if original["id"] == scenario["proposedAlternativeId"] and scenario["configuration"] != original["configuration"]:
            config = scenario["configurations"][scenario["configuration"]]
            alternative["configuration"] = scenario["configuration"]
            alternative["label"] = config["label"]
        configuration = scenario["configurations"][alternative["configuration"]]
        fact_scope = {
            **configuration, "entity": scenario["reportingEntity"],
            "actionDate": scenario["actionDate"], "supplierId": scenario.get("supplierId"),
        }
        subject = alternative.get("subject", configuration["product"])
        facts, history = _observations(alternative, scenario["knowledgeDate"], subject)
        if not overrides.get("includeBom", True) and alternative["id"] == scenario["proposedAlternativeId"]:
            alternative.pop("bomPath", None)
        if not overrides.get("includeReport", True) and alternative["id"] == scenario["proposedAlternativeId"]:
            alternative.pop("reportPath", None)
        related_approval = approvals.get(alternative.get("approvalEvidenceId"))
        bom = _mapping_for_bom(alternative, fact_scope, scenario["knowledgeDate"])
        if reporting_scope := scenario.get("reportingScope"):
            from .reporting import MAPPING as REPORTING_MAPPING, map_annual_reporting

            report, facility = map_annual_reporting(
                alternative, {**fact_scope, **reporting_scope}, scenario["knowledgeDate"], bom
            )
            facts.update(facility["facts"])
            dependencies.add(("mapping", REPORTING_MAPPING, VERSION))
            for kind, key, record in (
                ("facility-reporting", "recordId", facility.get("record")),
                ("financial-statement-review", "reviewId", report.get("financialStatementReview")),
            ):
                if record:
                    dependencies.add((kind, record[key], digest(canonical(record))))
        else:
            report = _mapping_for_report(alternative, fact_scope, scenario["knowledgeDate"], related_approval)
            facility = None
        facts.update(report["facts"])
        facts.update(bom["facts"])
        costs = _report_costs(alternative["costs"], report, scenario["actionDate"])
        evidence[alternative["id"]] = {
            "configuration": configuration,
            "scenarioAssertions": [entry for entry in history if entry["recordedAt"] <= scenario["knowledgeDate"]],
            "xbrl": report,
            "native": bom,
            "mappedFacts": facts,
        }
        if facility is not None:
            evidence[alternative["id"]]["facilityReporting"] = facility
        if support := report.get("approvalEvidence"):
            dependencies.add(("supplier-approval", support["id"], support["version"]))
        taxonomy = report.get("validation", {}).get("taxonomy", {})
        for digest_value in taxonomy.get("sha256", {}).values():
            dependencies.add(("taxonomy", taxonomy.get("namespace", report.get("profile", NAMESPACE)), digest_value))
        for item, value in (("xbrl-report", report.get("digest")), ("native-bom", bom.get("sourceSha256"))):
            if value:
                dependencies.add((item, alternative["id"], value))
        alternatives.append({"id": alternative["id"], "label": alternative["label"], "facts": facts, "costs": costs})
    evaluator_rules, reviews = bind_rule_reviews(
        pack["rules"], interpretations, action_date=scenario["actionDate"],
        knowledge_date=scenario["knowledgeDate"],
    )
    evaluator_input = {
        "schemaVersion": VERSION, "decisionId": scenario_id, "actionDate": scenario["actionDate"],
        "knowledgeDate": scenario["knowledgeDate"], "profile": scenario["profile"],
        "proposedAlternativeId": scenario["proposedAlternativeId"],
        "coverageGaps": scenario["coverageGaps"], "alternatives": alternatives,
        "rules": evaluator_rules, "policy": scenario["policy"],
    }
    result, evaluator = evaluate(evaluator_input)
    relied_on_reviews = relevant_reviews(result, reviews)
    dependencies.update(
        (REVIEW_DEPENDENCY, identifier, review["version"])
        for identifier, review in relied_on_reviews.items()
    )
    open_reviews = [
        identifier for identifier, review in relied_on_reviews.items()
        if review["evaluatorState"] == "unresolved"
    ]
    result.update({
        "question": scenario["question"], "actionDate": scenario["actionDate"], "knowledgeDate": scenario["knowledgeDate"],
        "profile": scenario["profile"], "profileLabel": profiles[scenario["profile"]]["label"],
        "reportingEntity": scenario["reportingEntity"], "evaluator": evaluator,
        "questionCoverage": {
            "consideredDomains": scenario["coveredDomains"], "materialOmissions": scenario["coverageGaps"],
            "editionNotes": scenario.get("editionNotes", []),
        },
        "scenarioParameters": {key: scenario[key] for key in ("profile", "actionDate", "knowledgeDate", "configuration")},
        "evidence": evidence, "authorizationHistory": [],
        "provenance": {
            "sources": sources,
            "interpretations": {
                identifier: {key: value for key, value in record.items() if key != "reviewRevisions"}
                for identifier, record in interpretations.items()
            },
            "interpretationReviews": reviews,
            "rules": {rule["id"]: rule for rule in evaluator_rules},
        },
        "dependencies": [{"kind": kind, "id": ident, "version": version} for kind, ident, version in sorted(dependencies)],
        "verification": {
            "sourceAuthority": {"state": "see-source-records"},
            "interpretationFidelity": {
                "state": "see-interpretation-records",
                "practitionerReview": (
                    "recorded" if relied_on_reviews and all(
                        review["evaluatorState"] == "practitioner-reviewed"
                        for review in relied_on_reviews.values()
                    ) else "pending"
                ),
                "unresolvedInterpretations": open_reviews,
            },
            "evidenceQuality": {"state": "schema-and-scope-checked", "authenticity": "synthetic-fixtures"},
            "intendedStatement": {"state": "see-proof-targets", "artifact": "engine"},
            "proofValidity": {"state": "see-proof-checks", "artifact": "engine"},
            "runtimeCorrespondence": {"state": "single-evaluator", **evaluator},
            "presentationFidelity": {"state": "structured-assessment"},
            "recommendationSupport": {"state": "scenario-comparison", "policy": scenario["policy"], "calibration": "unavailable"},
        },
    })
    validate("decision", result)
    return result
