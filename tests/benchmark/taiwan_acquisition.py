"""Score the WSE-024 acquisition workflow against independent fixed outcomes."""

import argparse
import json
from pathlib import Path

from wse import service, taiwan

from .run import DEFINITE, READY, REVIEW, ROOT, canonical, ratio, read_pinned, sha256


FIXTURE = ROOT / "research/benchmark/taiwan-acquisition-interface-v2.json"
NUMBERS = ROOT / "research/benchmark/taiwan-acquisition-numbers-v1.json"
DEFERRAL = ROOT / "research/benchmark/taiwan-acquisition-deferral-v1.json"
WORKFLOW = "related-party-acquisition"
ALTERNATIVES = {"acquire-as-proposed", "defer-acquisition"}


def checked_lock():
    digest = FIXTURE.with_suffix(".sha256").read_text(encoding="ascii").split()[0]
    lock = read_pinned(FIXTURE, digest)
    for pin in ("release", "priorCandidate", "adjudicationArtifact"):
        record = lock[pin]
        read_pinned(ROOT / record["path"], record["sha256"])
    adjudication = lock["adjudicationArtifact"]
    oracle = read_pinned(ROOT / adjudication["path"], adjudication["sha256"])
    if len(oracle["cases"]) != adjudication["caseCount"]:
        raise ValueError("The full independent adjudication population differs.")
    oracle_ids = {row["id"][:9] for row in oracle["cases"]}
    cases = lock["cases"]
    if len(cases) != lock["caseCount"] or len(cases) != len({row["id"] for row in cases}):
        raise ValueError("The executable benchmark population differs.")
    if not cases or any(
        not row["independentAdjudicationRefs"]
        or not set(row["independentAdjudicationRefs"]) <= oracle_ids
        or row["severity"] not in {"critical", "major"}
        for row in cases
    ):
        raise ValueError("The integrated cases lack independent references or severity.")
    return lock, digest


def _assess(input_):
    options = {key: value for key, value in input_.items()
               if key not in {"companyId", "workflowId"}}
    return taiwan.assess(input_["companyId"], input_["workflowId"], options)


def discrepancies(result, case):
    input_ = case["input"]
    expected = case["expected"]
    errors = []

    def equal(label, actual, wanted):
        if actual != wanted:
            errors.append(f"{label}: expected {wanted!r}; got {actual!r}.")

    equal("Company", result.get("companyId"), input_["companyId"])
    equal("Workflow", result.get("workflowId"), WORKFLOW)
    for key in ("actionDate", "knowledgeDate"):
        if key in input_:
            equal(key, result.get(key), input_[key])
    equal("Proposed alternative", result.get("proposedAlternativeId"), "acquire-as-proposed")
    alternatives = {row["id"]: row for row in result.get("alternatives", [])}
    equal("Exhaustive alternatives", set(alternatives), ALTERNATIVES)
    if "status" in expected:
        equal("Proposed status", result.get("status"), expected["status"])
    if "coverageGapRequired" in expected:
        equal("Material scope gap", bool(result.get("coverageGaps")), expected["coverageGapRequired"])
    findings = alternatives.get("acquire-as-proposed", {}).get("findings", [])
    by_rule = {row["ruleId"]: row for row in findings}
    matched_findings = {}
    for rule_id, expected_finding in expected["proposedFindings"].items():
        finding = by_rule.get(rule_id, {})
        matched_findings[rule_id] = finding.get("evaluation")
        for name, value in expected_finding.items():
            equal(f"{rule_id}.{name}", finding.get(name), value)
    evidence = result.get("evidence", {}).get("acquisition", {})
    for key in ("inputs", "thresholds", "timing"):
        if not isinstance(evidence.get(key), list) or not evidence[key]:
            errors.append(f"Versioned acquisition evidence lacks a {key} list.")
    return errors, matched_findings


def score():
    lock, digest = checked_lock()
    rows = []
    for case in lock["cases"]:
        result = {}
        matched_findings = {}
        replayed = False
        try:
            result = _assess(case["input"])
            errors, matched_findings = discrepancies(result, case)
            replayed = canonical(result) == canonical(_assess(case["input"]))
            if not replayed:
                errors.append("Frozen workflow input did not reproduce the same canonical result.")
        except (KeyError, ValueError, ArithmeticError, OSError, service.EngineUnavailable) as error:
            errors = [f"{type(error).__name__}: {error}"]
        block_ids = [ident for ident, state in case["expected"]["proposedFindings"].items()
                     if state.get("evaluation") == "blocked"]
        rows.append({
            "id": case["id"], "severity": case["severity"],
            "expectedStatus": case["expected"].get("status"), "actualStatus": result.get("status"),
            "resultSha256": sha256(canonical(result)) if result else None,
            "inputSha256": result.get("evaluator", {}).get("inputSha256"),
            "binarySha256": result.get("evaluator", {}).get("binarySha256"),
            "blockedFindingIds": block_ids,
            "missedBlockedFindingIds": [
                ident for ident in block_ids if matched_findings.get(ident) != "blocked"
            ],
            "replayed": replayed, "discrepancies": errors,
        })
    failures = [row for row in rows if row["discrepancies"]]
    status_rows = [row for row in rows if row["expectedStatus"]]
    ready = [row for row in status_rows if row["actualStatus"] == READY]
    false_clearances = [row for row in ready if row["expectedStatus"] != READY]
    uncertain = [row for row in status_rows if row["expectedStatus"] == REVIEW]
    determinate = [row for row in status_rows if row["expectedStatus"] in DEFINITE]
    return {
        "schemaVersion": "1.0.0", "lockId": lock["lockId"], "lockSha256": digest,
        "frozenAt": lock["frozenAt"], "adjudication": lock["adjudication"],
        "caseCount": len(rows), "passed": len(rows) - len(failures), "failed": len(failures),
        "independentAdjudicationCount": lock["adjudicationArtifact"]["caseCount"],
        "independentAdjudicationScoring": "Reference only. These are separate semantic cases.",
        "criticalDefects": sum(row["severity"] == "critical" for row in failures),
        "criticalFalseClearances": sum(row["severity"] == "critical" for row in false_clearances),
        "metrics": {
            "falseClearance": ratio(len(false_clearances), len(ready), "cases",
                                    "Frozen expected outcomes receiving an actual clearance."),
            "missedBlockers": ratio(sum(len(row["missedBlockedFindingIds"]) for row in rows),
                                    sum(len(row["blockedFindingIds"]) for row in rows), "rule findings",
                                    "Independently fixed blocked findings."),
            "falseCertainty": ratio(sum(row["actualStatus"] in DEFINITE for row in uncertain),
                                    len(uncertain), "cases", "Frozen decisions requiring review."),
            "usefulDetermination": ratio(sum(not row["discrepancies"] for row in determinate),
                                         len(determinate), "cases", "Adjudicated definitive decisions."),
            "replayAgreement": ratio(sum(row["replayed"] for row in rows), len(rows), "run pairs",
                                     "Frozen workflow cases issued twice."),
        },
        "observations": rows,
    }


def score_numbers():
    from wse.acquisition_numbers import thresholds

    digest = NUMBERS.with_suffix(".sha256").read_text(encoding="ascii").split()[0]
    lock = read_pinned(NUMBERS, digest)
    cases = lock["cases"]
    if not cases or len(cases) != lock["caseCount"] or len(cases) != len({row["id"] for row in cases}):
        raise ValueError("The acquisition arithmetic population differs.")
    rows = []
    for case in cases:
        actual = {}
        try:
            actual, evidence = thresholds(case["transaction"], case["denominators"])
            evidence_by_id = {row["id"]: row for row in evidence}
            errors = []
            for key, target in case["expectedFacts"].items():
                if actual.get(key) != target:
                    errors.append(f"{key}: expected {target!r}; got {actual.get(key)!r}.")
                row = evidence_by_id.get(key, {})
                if row.get("state") != actual.get(key) or not row.get("source", {}).get("articles"):
                    errors.append(f"{key}: fact and source-linked provenance row disagree.")
        except (KeyError, ValueError, ArithmeticError) as error:
            errors = [f"{type(error).__name__}: {error}"]
        rows.append({
            "id": case["id"], "severity": case["severity"],
            "actualFacts": {key: actual.get(key) for key in case["expectedFacts"]},
            "discrepancies": errors,
        })
    failures = [row for row in rows if row["discrepancies"]]
    return {
        "schemaVersion": "1.0.0", "lockId": lock["lockId"], "lockSha256": digest,
        "frozenAt": lock["frozenAt"], "adjudication": lock["adjudication"], "scope": lock["scope"],
        "caseCount": len(rows), "passed": len(rows) - len(failures), "failed": len(failures),
        "criticalDefects": sum(row["severity"] == "critical" for row in failures),
        "observations": rows,
    }


def score_deferral():
    digest = DEFERRAL.with_suffix(".sha256").read_text(encoding="ascii").split()[0]
    lock = read_pinned(DEFERRAL, digest)
    cases = lock["cases"]
    if not cases or len(cases) != lock["caseCount"] or len(cases) != len({row["id"] for row in cases}):
        raise ValueError("The deferral benchmark population differs.")
    rows = []
    for case in cases:
        result = {}
        deferred = {}
        eligibility = None
        replayed = False
        findings = {}
        errors = []
        try:
            result = _assess(case["input"])
            expected = case["expected"]
            identifier = expected["alternativeId"]
            deferred = next(item for item in result["alternatives"] if item["id"] == identifier)
            if deferred["status"] != expected["status"]:
                errors.append(f"Deferral status: expected {expected['status']!r}; got {deferred['status']!r}.")
            eligibility = identifier in result["recommendation"]["eligibleIds"]
            if eligibility != expected["eligible"]:
                errors.append(f"Deferral eligibility: expected {expected['eligible']!r}; got {eligibility!r}.")
            for rule_id, target in expected["findings"].items():
                row = next((row for row in deferred["findings"] if row["ruleId"] == rule_id), {})
                findings[rule_id] = {key: row.get(key) for key in target}
                if findings[rule_id] != target:
                    errors.append(f"{rule_id}: expected {target!r}; got {findings[rule_id]!r}.")
            replayed = canonical(result) == canonical(_assess(case["input"]))
            if not replayed:
                errors.append("Frozen workflow input did not replay.")
        except (KeyError, StopIteration, ValueError, ArithmeticError, OSError, service.EngineUnavailable) as error:
            errors.append(f"{type(error).__name__}: {error}")
        rows.append({
            "id": case["id"], "severity": case["severity"],
            "expectedStatus": case["expected"]["status"], "actualStatus": deferred.get("status"),
            "expectedEligible": case["expected"]["eligible"], "actualEligible": eligibility,
            "findings": findings, "replayed": replayed,
            "resultSha256": sha256(canonical(result)) if result else None,
            "inputSha256": result.get("evaluator", {}).get("inputSha256"),
            "binarySha256": result.get("evaluator", {}).get("binarySha256"),
            "discrepancies": errors,
        })
    failures = [row for row in rows if row["discrepancies"]]
    positives = [row for row in rows if row["actualStatus"] == READY]
    false_clearances = [row for row in positives if row["expectedStatus"] != READY]
    return {
        "schemaVersion": "1.0.0", "lockId": lock["lockId"], "lockSha256": digest,
        "frozenAt": lock["frozenAt"], "adjudication": lock["adjudication"], "scope": lock["scope"],
        "caseCount": len(rows), "passed": len(rows) - len(failures), "failed": len(failures),
        "criticalDefects": sum(row["severity"] == "critical" for row in failures),
        "criticalFalseClearances": sum(row["severity"] == "critical" for row in false_clearances),
        "metrics": {
            "falseClearance": ratio(len(false_clearances), len(positives), "alternatives",
                                    "Adjudicated deferral alternatives receiving clearance."),
            "replayAgreement": ratio(sum(row["replayed"] for row in rows), len(rows), "run pairs",
                                     "Frozen workflow cases issued twice."),
        },
        "observations": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check-lock", action="store_true")
    mode.add_argument("--numbers", action="store_true", help="Run the independent normalized arithmetic cases.")
    mode.add_argument("--deferral", action="store_true", help="Run the independent Article 31 deferral cases.")
    args = parser.parse_args()
    if args.check_lock:
        lock, digest = checked_lock()
        print(f"Locked {lock['caseCount']} WSE-024 workflow cases with SHA-256 {digest}.")
        return False
    scorer = score_deferral if args.deferral else score_numbers if args.numbers else score
    report = scorer()
    encoded = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8") as destination:
            destination.write(encoded)
    else:
        print(encoded, end="")
    return bool(report["failed"])


if __name__ == "__main__":
    raise SystemExit(main())
