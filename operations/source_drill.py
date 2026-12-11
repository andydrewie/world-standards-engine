"""Contain and replay the frozen FCC benchmark's deliberately omitted exception."""

import json
from copy import deepcopy

from operations.journal import Journal, digest
from tests.benchmark.exception_drill import RULE_ID, frozen_inputs
from tests.benchmark.run import compare, make_input
from wse.records import ROOT, load
from wse.service import evaluate


INCIDENT = "synthetic-fcc-omitted-exception"
REVIEW_ARTIFACT = "research/benchmark/scoped-investigations-v1.json"
FREEZE = "research/benchmark/critical-lock-v1.json"
EARLIER = "historic-fcc-inventory"
UNRELATED = "unrelated-eu-processor"


def require(condition, failure):
    if not condition:
        raise RuntimeError(failure)


def _artifact(inputs, dependencies):
    findings, executable = evaluate(inputs)
    return {
        **findings,
        "actionDate": inputs["actionDate"],
        "knowledgeDate": inputs["knowledgeDate"],
        "dependencies": dependencies,
        "evaluator": executable,
    }


def _discrepancies(case, result, payload):
    return compare(
        case["expected"], {"result": result, "returncode": 0, "stderr": "", "stdout": ""},
        payload["proposedAlternativeId"],
    )


def run_source_drill():
    lock, suite, rules, case, baseline, mutation = frozen_inputs()
    rule = rules[RULE_ID]
    interpretation = next(
        item for item in load(ROOT / "catalog/interpretations.json")["records"]
        if item["id"] == rule["interpretationId"]
    )
    source_ref = interpretation["sourceRefs"][0]
    source = next(
        item for item in load(ROOT / "catalog/sources.json")["records"]
        if item["id"] == source_ref["sourceId"] and item["version"] == source_ref["sourceVersion"]
    )
    old = {"kind": "interpretation", "id": interpretation["id"], "version": "synthetic-omission-v1"}
    corrected = {**old, "version": interpretation["version"]}
    source_dependency = {"kind": "source", "id": source["id"], "version": source["version"]}

    original = _artifact(mutation, [old, source_dependency])
    discrepancy = _discrepancies(case, original, mutation)
    require(discrepancy and original["status"] == "blocked-under-assessed-rules",
            "The frozen benchmark did not catch the expected false block.")
    journal = Journal()
    historical_input = {
        **deepcopy(mutation),
        "decisionId": EARLIER,
        "actionDate": "2025-09-30",
        "knowledgeDate": "2025-09-30",
        "coverageGaps": ["Historical FCC scope is outside the modeled edition."],
    }
    historical = journal.record_assessment(
        _artifact(historical_input, [old, source_dependency]), recorded_at="2025-09-30T10:00:00Z"
    )
    unrelated_case = next(item for item in suite["cases"] if item["id"] == "P-14-gdpr-electronic-instrument")
    unrelated_input = {
        **make_input(suite["defaults"], unrelated_case["input"], rules), "decisionId": UNRELATED,
    }
    unrelated = journal.record_assessment(
        _artifact(unrelated_input, []), recorded_at="2026-12-11T10:00:00Z"
    )
    original_hash = journal.record_assessment(original, inputs=mutation, recorded_at="2026-12-11T10:30:00Z")
    detection = journal.detect(INCIDENT, {
        "assessmentHash": original_hash,
        "inputs": mutation,
        "buildIdentity": original["evaluator"]["binarySha256"],
        "trigger": discrepancy,
    }, {
        "obsolete": old,
        "replacement": corrected,
        "effectiveFrom": rule["from"],
        "knownOn": "2026-12-11",
    }, recorded_at="2026-12-11T11:00:00Z")
    require(detection["affected"] == [original_hash], "Wrong affected assessment for the exception incident.")
    require(set(detection["unaffected"]) == {historical, unrelated}, "An unrelated assessment was affected.")
    journal.contain(
        INCIDENT, reason="Suspend the interpretation version that omits the independently established exception.",
        recorded_at="2026-12-11T11:01:00Z",
    )
    require(journal.current_state(original_hash) == "suspended", "Original faulty result was not suspended.")
    journal.correct(INCIDENT, correction={
        "reason": "Restore the pinned rule expression that examines the scoped FCC authorization exemption.",
        "repairArtifact": FREEZE,
    }, recorded_at="2026-12-11T11:02:00Z")

    def evaluator(inputs):
        return _artifact(inputs, [corrected, source_dependency])

    revised_hash = journal.replay(INCIDENT, original_hash, evaluator, baseline,
                                  recorded_at="2026-12-11T11:03:00Z")
    revised = journal.assessment(revised_hash)
    require(not _discrepancies(case, revised, baseline), "Revised result disagrees with the frozen benchmark outcome.")
    require(digest(evaluator(baseline)) == revised_hash, "The revised assessment did not replay.")
    require(journal.assessment(original_hash) == original, "Original result changed during correction.")
    require(journal.current_state(original_hash, as_of="2026-12-11T10:59:00Z") == "active",
            "Recorded-time lookup changed a previous incident state.")
    journal.restore(INCIDENT, release_checks={
        "reproducer-regression": {"status": "passed", "artifact": FREEZE},
        "independent-review": {"status": "passed", "artifact": f"{REVIEW_ARTIFACT}#{case['id']}"},
        "replay-execution": {"status": "passed", "artifact": revised_hash},
    }, recorded_at="2026-12-11T11:04:00Z")
    require(journal.current_state(original_hash) == "superseded", "Original result stayed available after repair.")
    require(journal.current_state(revised_hash) == "active", "Revised result remains held after passed checks.")
    return {
        "schemaVersion": "1.0.0",
        "classification": "synthetic omitted-exception mutation against a real source-grounded investigation",
        "benchmark": lock["lockId"],
        "caseId": case["id"],
        "adjudication": lock["adjudication"],
        "basis": case["rationale"],
        "source": {**source_dependency, "url": source["url"]},
        "originalInterpretation": old,
        "correctedInterpretation": corrected,
        "detection": discrepancy,
        "affected": detection["affected"],
        "unaffected": detection["unaffected"],
        "oldOutcomePreserved": original["status"],
        "revisedOutcome": revised["status"],
        "revisedAssessmentSha256": revised_hash,
        "binarySha256": revised["evaluator"]["binarySha256"],
        "journalHead": journal.head,
        "eventSummaries": [{"type": entry["type"], "hash": entry["hash"]}
                           for entry in journal.events],
    }


if __name__ == "__main__":
    print(json.dumps(run_source_drill(), ensure_ascii=False, indent=2, sort_keys=True))
