"""Load a declared scenario, validate its evidence, and execute the Lean binary."""

import json
import os
import subprocess
from copy import deepcopy
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

from .records import ROOT, canonical, digest, index_unique, load, validate

CASE_PATH = ROOT / "cases/scenarios.json"
NAMESPACE = "https://github.com/andydrewie/world-standards-engine/taxonomy/1.0.0"
VERSION = "1.0.0"
MAPPING = "scoped-report-and-bom"


class EngineUnavailable(RuntimeError):
    """The authoritative evaluator could not return a structured result."""


def list_domains():
    return load(ROOT / "catalog/domains.json")["domains"]


def list_scenarios():
    return load(CASE_PATH)["scenarios"]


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


def _mapping_for_report(alternative, fact, knowledge_date):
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
    assertions = _report_facts(report, fact["entity"], fact["revision"], fact["actionDate"])
    if alternative.get("reportConfiguration") != alternative["configuration"]:
        assertions = [a for a in assertions if a["concept"]["localName"] != "RemediationCostEstimate"]
    approvals = [
        {"true": "yes", "1": "yes", "false": "no", "0": "no"}.get(str(a["value"]).lower(), "unknown")
        for a in assertions
        if a["concept"]["localName"] == "SupplierApprovalPresent"
    ]
    result["facts"]["xbrl.supplier.approved"] = _status_for(approvals)
    return {
        **result,
        "state": "accepted",
        "path": path,
        "recordedAt": recorded_at,
        "digest": report["reportDigest"],
        "assertions": report["assertions"],
        "mappedFactIds": [a["factId"] for a in assertions],
        "limitations": "A validated report assertion and its context do not authenticate supplier approval.",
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


def _native_costs(costs, report, action_date):
    estimates = [
        fact
        for fact in report["assertions"]
        if fact["factId"] in report.get("mappedFactIds", [])
        and fact["concept"]["localName"] == "RemediationCostEstimate"
        and fact.get("unit") == {"namespace": "http://www.xbrl.org/2003/iso4217", "localName": "EUR"}
        and str(fact.get("decimals")) == "2"
    ]
    if len(estimates) != 1:
        return costs
    estimate = estimates[0]
    exact = Decimal(estimate["value"]) * 100
    if exact < 0 or exact != exact.to_integral_value():
        raise ValueError("Reported EUR estimate cannot be represented in nonnegative minor units")
    return [cost for cost in costs if cost["category"] != "remediation-cost"] + [{
        "id": "xbrl-remediation", "category": "remediation-cost", "currency": "EUR",
        "minorUnits": int(exact), "basis": f"Reported estimate in XBRL fact {estimate['factId']}.",
        "priceDate": action_date, "uncertainty": "Estimation uncertainty is unquantified.",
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
        if overrides["profile"] not in profiles:
            raise ValueError("Unknown jurisdiction profile")
        scenario["profile"] = overrides["profile"]
    if "configuration" in overrides:
        if overrides["configuration"] not in scenario["configurations"]:
            raise ValueError("Unknown product configuration")
        scenario["configuration"] = overrides["configuration"]
    if not overrides.get("includeCoverageGaps", True):
        scenario["question"] = scenario["limitedQuestion"]
        scenario["coverageGaps"] = []


def run_scenario(scenario_id, overrides=None):
    overrides = overrides or {}
    pack = load(ROOT / "catalog/rule-packs.json")
    profiles = index_unique(pack["profiles"], "profile")
    sources = _registry("sources", "source")
    interpretations = _registry("interpretations", "interpretation")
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
        dependencies.add(("rule", rule["id"], rule.get("version", pack["version"])))
        dependencies.add(("interpretation", interpretation["id"], interpretation["version"]))
        for ref in interpretation.get("sourceRefs", []):
            source_id = ref if isinstance(ref, str) else ref.get("sourceId", ref.get("id"))
            source = sources[source_id]
            dependencies.add(("source", source["id"], source["version"]))
    for original in scenario["alternatives"]:
        alternative = deepcopy(original)
        if original["id"] == scenario["proposedAlternativeId"] and scenario["configuration"] != original["configuration"]:
            config = scenario["configurations"][scenario["configuration"]]
            alternative["configuration"] = scenario["configuration"]
            alternative["label"] = config["label"]
        configuration = scenario["configurations"][alternative["configuration"]]
        fact_scope = {**configuration, "entity": scenario["reportingEntity"], "actionDate": scenario["actionDate"]}
        subject = alternative.get("subject", configuration["product"])
        facts, history = _observations(alternative, scenario["knowledgeDate"], subject)
        if not overrides.get("includeBom", True) and alternative["id"] == scenario["proposedAlternativeId"]:
            alternative.pop("bomPath", None)
        if not overrides.get("includeReport", True) and alternative["id"] == scenario["proposedAlternativeId"]:
            alternative.pop("reportPath", None)
        report = _mapping_for_report(alternative, fact_scope, scenario["knowledgeDate"])
        bom = _mapping_for_bom(alternative, fact_scope, scenario["knowledgeDate"])
        facts.update(report["facts"])
        facts.update(bom["facts"])
        costs = _native_costs(alternative["costs"], report, scenario["actionDate"])
        evidence[alternative["id"]] = {
            "configuration": configuration,
            "scenarioAssertions": [entry for entry in history if entry["recordedAt"] <= scenario["knowledgeDate"]],
            "xbrl": report,
            "native": bom,
            "mappedFacts": facts,
        }
        for item, value in (("xbrl-report", report.get("digest")), ("native-bom", bom.get("sourceSha256"))):
            if value:
                dependencies.add((item, alternative["id"], value))
        alternatives.append({"id": alternative["id"], "label": alternative["label"], "facts": facts, "costs": costs})
    evaluator_input = {
        "schemaVersion": VERSION, "decisionId": scenario_id, "actionDate": scenario["actionDate"],
        "knowledgeDate": scenario["knowledgeDate"], "profile": scenario["profile"],
        "proposedAlternativeId": scenario["proposedAlternativeId"],
        "coverageGaps": scenario["coverageGaps"], "alternatives": alternatives,
        "rules": pack["rules"], "policy": scenario["policy"],
    }
    result, evaluator = evaluate(evaluator_input)
    result.update({
        "question": scenario["question"], "actionDate": scenario["actionDate"], "knowledgeDate": scenario["knowledgeDate"],
        "profile": scenario["profile"], "profileLabel": profiles[scenario["profile"]]["label"],
        "reportingEntity": scenario["reportingEntity"], "evaluator": evaluator,
        "questionCoverage": {"consideredDomains": scenario["coveredDomains"], "materialOmissions": scenario["coverageGaps"]},
        "scenarioParameters": {key: scenario[key] for key in ("profile", "actionDate", "knowledgeDate", "configuration")},
        "evidence": evidence, "authorizationHistory": [],
        "provenance": {"sources": sources, "interpretations": interpretations, "rules": {rule["id"]: rule for rule in pack["rules"]}},
        "dependencies": [{"kind": kind, "id": ident, "version": version} for kind, ident, version in sorted(dependencies)],
        "verification": {
            "sourceAuthority": {"state": "see-source-records"},
            "interpretationFidelity": {"state": "see-interpretation-records", "practitionerReview": "pending"},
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
