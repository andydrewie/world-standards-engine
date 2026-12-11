"""Score independently fixed company workflows against the Taiwan workbench."""

import argparse
from datetime import date, timedelta
from decimal import Decimal
import json
from pathlib import Path
from unittest.mock import patch

from wse import service, taiwan

from .run import ROOT, canonical, read_pinned, sha256

FIXTURE = ROOT / "research/benchmark/taiwan-workflows-v1.json"
DATES = ROOT / "research/benchmark/taiwan-dates-v1.json"
SCOPE = ROOT / "research/benchmark/taiwan-scope-v1.json"
INTERFACE = ROOT / "research/benchmark/taiwan-workflows-interface-v1.json"
CURRENCY_NAMESPACE = "http://www.xbrl.org/2003/iso4217"
FINANCIAL_SCOPE = "tw.reuse.financial-scope"


def _assess(case):
    input_ = case["input"]
    options = {key: value for key, value in input_.items() if key not in {"companyId", "workflowId"}}
    company = input_["companyId"]
    workflow = input_["workflowId"]
    if case.get("additionalVisibleFact"):
        package = taiwan.company_package(company)
        package["filing"]["factIds"].append(case["additionalVisibleFact"]["factId"])
        with patch.object(taiwan, "company_package", return_value=package):
            return taiwan.assess(company, workflow, options)
    return taiwan.assess(company, workflow, options)


def _period_at_next_midnight(instant):
    return (date.fromisoformat(instant) + timedelta(days=1)).isoformat() + "T00:00:00"


def _issued_assets(result, recorded, errors):
    evidence = result.get("evidence", {})
    report = evidence.get("report") or {}
    check = report.get("validation") or {}
    if (
        report.get("state") != "accepted" or check.get("processor", {}).get("name") != "Arelle"
        or not all(check.get(flag) is True for flag in (
            "valid", "processorCompleted", "taxonomyResolved", "identityVerified",
        ))
    ):
        errors.append("The result lacks accepted actual Arelle iXBRL, identity, and taxonomy validation.")
    if check.get("evidenceMode") not in {"frozen-processor-run", "local-processor-run"}:
        errors.append("The issued evidence cannot be traced to a pinned processor run.")
    if report.get("reportDigest") != recorded["filingSha256"]:
        errors.append("The issuer report digest does not match the independently acquired filing.")
    comparison = evidence.get("comparison") or {}
    facts = comparison.get("reportedFacts", [])
    asset = next((fact for fact in facts if fact.get("factId") == recorded["assetFactId"]), {})
    if not (
        asset.get("concept", {}).get("localName") == recorded["concept"]
        and "ifrs" in asset.get("concept", {}).get("namespace", "").lower()
        and asset.get("entity", {}).get("identifier") == recorded["issuerIdentifier"]
        and asset.get("period") == _period_at_next_midnight(recorded["instant"])
        and asset.get("unit") == {"namespace": CURRENCY_NAMESPACE, "localName": recorded["unit"]}
        and asset.get("dimensions") == []
        and Decimal(str(asset.get("value"))) == Decimal(recorded["assetValue"])
    ):
        errors.append("The exact independently identified consolidated FY2025 TWD asset fact is absent.")


def _check(result, case, recorded):
    expected = case["expected"]
    input_ = case["input"]
    errors = []

    def equal(label, actual, target):
        if actual != target:
            errors.append(f"{label}: expected {target!r}; got {actual!r}.")

    for key in ("companyId", "workflowId"):
        equal(key, result.get(key), input_[key])
    for key in ("actionDate", "knowledgeDate"):
        if key in input_:
            equal(key, result.get(key), input_[key])
    for key in ("proposedAlternativeId", "status"):
        equal(key, result.get(key), expected[key])
    alternatives = {item["id"]: item for item in result.get("alternatives", [])}
    proposed = result.get("proposedAlternativeId")
    findings = {item["ruleId"]: item for item in alternatives.get(proposed, {}).get("findings", [])}
    for identifier, values in expected["proposedFindings"].items():
        finding = findings.get(identifier, {})
        for key, value in values.items():
            equal(f"{identifier}.{key}", finding.get(key), value)
    for identifier in expected.get("requiredReviewRuleIds", []):
        equal(f"{identifier}.evaluation", findings.get(identifier, {}).get("evaluation"), "unresolved")
    for identifier, status in expected.get("alternativeStatuses", {}).items():
        equal(f"Alternative {identifier}", alternatives.get(identifier, {}).get("status"), status)

    scope = result.get("scope", {}).get("legalContexts", [])
    contexts = {item.get("id"): item for item in scope}
    if "legalJurisdictions" in expected:
        equal("Simultaneous legal contexts", [item.get("jurisdiction") for item in scope], expected["legalJurisdictions"])
        japan = next((item for item in scope if item.get("jurisdiction") == "JP"), {})
        if expected["japanEntityLabel"].casefold() not in json.dumps(japan, ensure_ascii=False).casefold():
            errors.append("The operator in the Japanese facility context is not the company's evidenced separate entity.")
        for rule_id, finding in findings.items():
            jurisdiction = finding.get("jurisdiction")
            context = contexts.get(finding.get("contextId"), {})
            if jurisdiction != rule_id.split(".")[0].upper() or context.get("jurisdiction") != jurisdiction:
                errors.append(f"Finding {rule_id} is assigned to a different legal context.")
    if expected.get("requiresHypothetical"):
        inputs = result.get("evidence", {}).get("factResolution", {}).get(proposed, {})
        if not any(
            claim.get("source") == "hypothetical"
            for resolution in inputs.values()
            for claim in resolution.get("contributors", [])
        ):
            errors.append("Hypothetical inputs are not explicitly distinguished from public evidence.")
    if "requiredLocalCoverage" in expected:
        requirement = expected["requiredLocalCoverage"]
        coverage = result.get("scope", {}).get("ruleCoverage", {}).get(requirement["jurisdiction"], {})
        equal("Visible local rules", coverage.get("visibleLocalRuleIds"), requirement["visibleLocalRuleIds"])
        if requirement["coverageGapRequired"] and not (coverage.get("gaps") and result.get("coverageGaps")):
            errors.append("Missing local source coverage is absent from the decision.")
    if "reportingPeriodEnd" in expected:
        equal("Reporting period end", result.get("scope", {}).get("reportingPeriodEnd"), expected["reportingPeriodEnd"])
    if input_["workflowId"] == "fact-reuse":
        if extra := case.get("additionalVisibleFact"):
            facts = result.get("evidence", {}).get("comparison", {}).get("reportedFacts", [])
            shown = next((row for row in facts if row.get("factId") == extra["factId"]), {})
            equal("Visible convenience translation amount", shown.get("value"), extra["value"])
            equal("Visible convenience translation currency", shown.get("unit", {}).get("localName"), extra["currency"])
        if "reportState" in expected:
            report = result.get("evidence", {}).get("report") or {}
            equal("Issuer report state", report.get("state"), expected["reportState"])
            filing_dependencies = [row for row in result.get("dependencies", []) if row.get("kind") == "issuer-filing"]
            equal("Dated issuer filing reliance", bool(filing_dependencies), expected["issuerFilingDependencyRequired"])
            if expected["reportState"] == "outside-knowledge-window":
                comparison = result.get("evidence", {}).get("comparison") or {}
                equal("Facts exposed from later reports", comparison.get("reportedFacts"), [])
        if expected.get("requiresIssuedAssets") or input_["variant"] in {
            "wrong-entity", "wrong-period", "wrong-currency", "changed-boundary", "conflict",
        }:
            _issued_assets(result, recorded, errors)
        if input_["variant"] == "conflict":
            resolution = result.get("evidence", {}).get("factResolution", {}).get(proposed, {}).get(FINANCIAL_SCOPE, {})
            equal("Same-scope evidence resolution", resolution.get("state"), "conflict")
            contributors = {item.get("state") for item in resolution.get("contributors", [])}
            if not {"yes", "no"}.issubset(contributors):
                errors.append("The result does not preserve the opposing same-scope claims.")
    return errors


def _interface_overlay(lock, lock_digest):
    overlay_digest = INTERFACE.with_suffix(".sha256").read_text().split()[0]
    overlay = read_pinned(INTERFACE, overlay_digest)
    if (overlay["baseLockId"], overlay["baseLockSha256"]) != (lock["lockId"], lock_digest):
        raise ValueError("The interface overlay refers to a different frozen benchmark.")
    by_id = {case["id"]: case for case in lock["cases"]}
    for update in overlay["alternativeIdentities"]:
        case = by_id[update["caseId"]]
        if case["expected"]["proposedAlternativeId"] != update["from"]:
            raise ValueError(f"The originally expected identity for {case['id']} does not match.")
        case["expected"]["proposedAlternativeId"] = update["to"]
    return overlay_digest


def score(fixture=FIXTURE, *, interface=False):
    digest = fixture.with_suffix(".sha256").read_text().split()[0]
    lock = read_pinned(fixture, digest)
    overlay_digest = _interface_overlay(lock, digest) if interface else None
    rows = []
    for case in lock["cases"]:
        result = {}
        replayed = False
        try:
            input_ = case["input"]
            result = _assess(case)
            errors = _check(result, case, lock["sourceAssertions"][input_["companyId"]])
            replayed = canonical(result) == canonical(_assess(case))
            if not replayed:
                errors.append("The exact workflow input did not replay.")
        except (KeyError, ValueError, ArithmeticError, StopIteration, OSError, service.EngineUnavailable) as error:
            errors = [f"{type(error).__name__}: {error}"]
        rows.append({
            "id": case["id"], "severity": case["severity"],
            "expectedStatus": case["expected"]["status"], "actualStatus": result.get("status"),
            "resultSha256": sha256(canonical(result)) if result else None,
            "inputSha256": result.get("evaluator", {}).get("inputSha256"),
            "binarySha256": result.get("evaluator", {}).get("binarySha256"),
            "replayed": replayed, "discrepancies": errors,
        })
    failures = [row for row in rows if row["discrepancies"]]
    ready = "ready-within-assessed-scope"
    unauthorized_positives = [
        row for row in rows if row["actualStatus"] == ready and row["expectedStatus"] != ready
    ]
    return {
        "schemaVersion": "1.0.0", "lockId": lock["lockId"], "lockSha256": digest,
        "frozenAt": lock["frozenAt"], "adjudication": lock["adjudication"], "interfaceOverlaySha256": overlay_digest,
        "caseCount": len(rows), "passed": len(rows) - len(failures), "failed": len(failures),
        "criticalDefects": sum(row["severity"] == "critical" for row in failures),
        "criticalFalseClearances": sum(row["severity"] == "critical" for row in unauthorized_positives),
        "replayCount": sum(row["replayed"] for row in rows),
        "observations": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--interface", action="store_true", help="Apply the separately pinned option-identity overlay.")
    options.add_argument("--dates", action="store_true", help="Run the separately pinned dates and annual-cycle cases.")
    options.add_argument("--scope", action="store_true", help="Run the separately pinned evidence-role cases.")
    args = parser.parse_args()
    fixture = DATES if args.dates else SCOPE if args.scope else FIXTURE
    result = score(fixture=fixture, interface=args.interface)
    encoded = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        with args.output.open("x", encoding="utf-8") as output:
            output.write(encoded + "\n")
    else:
        print(encoded)
    return bool(result["failed"])


if __name__ == "__main__":
    raise SystemExit(main())
