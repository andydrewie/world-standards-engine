"""Execute the synthetic BOM-association incident against the production decision service."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from operations.journal import Journal, digest
from wse.records import ROOT, digest as byte_digest, load, validate
from wse.service import run_scenario


FIXTURE_PATH = "tests/operations/evidence-withdrawal-v1.json"
REVIEW_PATH = "tests/operations/evidence-withdrawal-v1-review.json"
LOCK_PATH = "tests/operations/withdrawal-lock-v1.sha256"
CONTRACT = "contract.customer.release-evidence"
CRA = "eu.cra.article13.4.risk-assessment"


def _finding(assessment, rule_id):
    alternative = next(
        candidate for candidate in assessment["alternatives"]
        if candidate["id"] == assessment["proposedAlternativeId"]
    )
    return next(finding for finding in alternative["findings"] if finding["ruleId"] == rule_id)


def _matches(observed, expected, label):
    if observed != expected:
        raise RuntimeError(f"{label} differs from the frozen drill expectation: {observed!r}")


def run_drill(*, journal_path=None):
    locked = {
        path: expected_hash for expected_hash, path in
        (line.split() for line in (ROOT / LOCK_PATH).read_text().splitlines())
    }
    for path in (FIXTURE_PATH, REVIEW_PATH):
        _matches(byte_digest((ROOT / path).read_bytes()), locked[path], f"Frozen artifact {path}")
    fixture = load(ROOT / FIXTURE_PATH)
    review = load(ROOT / REVIEW_PATH)
    _matches(review["fixture"], FIXTURE_PATH, "Independent review fixture")
    _matches(review["status"], "passed", "Independent review result")
    incident = fixture["id"]
    scenario = fixture["scenario"]
    action_date = fixture["effectiveFrom"]
    known_on = fixture["knownOn"]
    old_inputs = {"scenario": scenario, "overrides": {"includeCoverageGaps": False}}
    revised_inputs = {
        "scenario": scenario,
        "overrides": {**old_inputs["overrides"], "includeBom": False, "knowledgeDate": known_on},
    }

    def evaluate(inputs):
        assessment = run_scenario(inputs["scenario"], inputs["overrides"])
        if inputs["overrides"].get("includeBom") is False:
            assessment["dependencies"].append(fixture["replacementDependency"])
        validate("decision", assessment)
        return assessment

    original = evaluate(old_inputs)
    obsolete = next(
        ref for ref in original["dependencies"]
        if {key: ref[key] for key in ("kind", "id")} == fixture["obsoleteDependency"]
    )
    _matches(original["actionDate"], action_date, "Original action date")
    expected = fixture["expected"]
    _matches(original["status"], expected["initialStatus"], "Original status")
    _matches(_finding(original, CONTRACT)["evaluation"], expected["initialContractFinding"], "Original contract")
    _matches(_finding(original, CRA)["evaluation"], expected["craFindingBothRuns"], "Original CRA")

    # These timestamps describe the fictional incident. The run manifest records actual execution.
    journal = Journal()
    unrelated = journal.record_assessment(
        run_scenario("formosa-remote-support"), recorded_at="2026-12-11T12:00:00Z"
    )
    historical = journal.record_assessment(
        run_scenario(scenario, {"actionDate": "2027-12-10", "knowledgeDate": "2027-12-10"}),
        recorded_at="2027-12-10T12:00:00Z",
    )
    original_hash = journal.record_assessment(
        original, recorded_at="2027-12-11T12:00:00Z", inputs=old_inputs
    )
    detection = journal.detect(incident, {
        "assessmentHash": original_hash,
        "buildIdentity": original["evaluator"]["binarySha256"],
        "inputs": old_inputs,
        "trigger": fixture["description"],
    }, {
        "obsolete": obsolete,
        "replacement": fixture["replacementDependency"],
        "effectiveFrom": action_date,
        "knownOn": known_on,
    }, recorded_at=f"{known_on}T09:00:00Z")

    _matches(detection["affected"], [original_hash], "Impact")
    _matches(set(detection["unaffected"]), {historical, unrelated}, "Unaffected decisions")
    _matches(len(detection["affected"]), expected["affected"], "Affected tally")
    _matches(len(detection["unaffected"]), expected["unaffected"], "Unaffected tally")
    journal.contain(
        incident, reason="Suppress reliance on the proposed option's obsolete evidence association.",
        recorded_at=f"{known_on}T09:01:00Z",
    )
    _matches(journal.current_state(original_hash), "suspended", "Containment state")
    journal.correct(incident, correction={
        "reason": "Record withdrawal and rerun with the affected evidence association omitted.",
        "repairArtifact": FIXTURE_PATH,
    }, recorded_at=f"{known_on}T09:02:00Z")
    revised_hash = journal.replay(
        incident, original_hash, evaluate, revised_inputs, recorded_at=f"{known_on}T09:03:00Z"
    )
    revised = journal.assessment(revised_hash)
    _matches(revised["status"], expected["replayedStatus"], "Replayed status")
    _matches(_finding(revised, CONTRACT)["evaluation"], expected["replayedContractFinding"], "Replayed contract")
    _matches(_finding(revised, CRA)["evaluation"], expected["craFindingBothRuns"], "Replayed CRA")
    _matches(digest(evaluate(revised_inputs)), revised_hash, "Frozen replay repeat")
    _matches(journal.assessment(original_hash), original, "Preserved original")
    _matches(journal.current_state(original_hash, as_of="2027-12-11T23:59:59Z"), "active", "Historical reliance view")
    _matches(journal.current_state(revised_hash), "held-for-release-checks", "Replay release gate")
    journal.restore(incident, release_checks={
        "reproducer-regression": {"status": "passed", "artifact": FIXTURE_PATH},
        "independent-review": {"status": "passed", "artifact": REVIEW_PATH},
        "replay-execution": {"status": "passed", "artifact": revised_hash},
    }, recorded_at=f"{known_on}T09:04:00Z")
    _matches(journal.current_state(original_hash), "superseded", "Original after restoration")
    _matches(journal.current_state(revised_hash), "active", "Replayed assessment after restoration")

    if journal_path is not None:
        with journal_path.open("x", encoding="utf-8") as output:
            output.write(journal.export())
    return {
        "schemaVersion": "1.0.0",
        "classification": fixture["classification"],
        "fixture": FIXTURE_PATH,
        "machineReview": REVIEW_PATH,
        "fixtureSha256": digest(fixture),
        "buildSha256": revised["evaluator"]["binarySha256"],
        "historicalAssessmentSha256": historical,
        "unrelatedAssessmentSha256": unrelated,
        "affectedAssessmentSha256": original_hash,
        "replayedAssessmentSha256": revised_hash,
        "initialStatus": original["status"],
        "replayedStatus": revised["status"],
        "replayedReliance": journal.current_state(revised_hash),
        "journalHead": journal.head,
        "affected": len(detection["affected"]),
        "unaffected": len(detection["unaffected"]),
        "events": [
            {"type": event["type"], "recordedAt": event["recordedAt"], "hash": event["hash"]}
            for event in journal.events
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--journal", type=Path, help="Write the complete drill journal to a new file.")
    args = parser.parse_args()
    print(json.dumps(run_drill(journal_path=args.journal), ensure_ascii=False, indent=2, sort_keys=True))
