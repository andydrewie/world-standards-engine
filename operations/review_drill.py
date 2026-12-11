"""Replay a frozen synthetic catalog review change through the decision service."""

import json
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from operations.journal import Journal, digest
from wse.records import ROOT, digest as byte_digest, load
from wse.review import REVIEW_DEPENDENCY
from wse.service import run_scenario

FIXTURE_PATH = "research/benchmark/reporting-review-flow-v1.json"
LOCK_PATH = "research/benchmark/reporting-review-flow-v1.sha256"


def frozen_fixture():
    expected, path = (ROOT / LOCK_PATH).read_text().split()
    if path != FIXTURE_PATH or byte_digest((ROOT / path).read_bytes()) != expected:
        raise RuntimeError("Interpretation review expectations no longer match their lock")
    return load(ROOT / path)


@contextmanager
def review_catalog(fixture):
    """Apply only the frozen review revision, without changing live catalog files."""
    def load_catalog(path):
        document = load(path)
        if Path(path).resolve() == ROOT / "catalog/interpretations.json":
            interpretation = next(
                entry for entry in document["records"] if entry["id"] == fixture["interpretationId"]
            )
            interpretation.setdefault("reviewRevisions", []).append(fixture["reviewRevision"])
        return document

    with patch("wse.service.load", side_effect=load_catalog):
        yield


def proposed_finding(assessment, rule_id):
    alternative = next(
        candidate for candidate in assessment["alternatives"] if candidate["id"] == assessment["proposedAlternativeId"]
    )
    return next(finding for finding in alternative["findings"] if finding["ruleId"] == rule_id)


def _check(actual, expected, label):
    if actual != expected:
        raise RuntimeError(f"{label} differs from the frozen expectation: {actual!r}")


def _check_finding(finding, expected, label):
    _check({key: finding[key] for key in expected}, expected, label)


def _conclusions(assessment):
    return {
        "status": assessment["status"],
        "recommendation": assessment["recommendation"],
        "findings": [
            [{key: value for key, value in finding.items() if key != "interpretationReview"}
             for finding in alternative["findings"]]
            for alternative in assessment["alternatives"]
        ],
    }


def run_review_drill():
    fixture = frozen_fixture()
    scenario = fixture["scenarioId"]
    rule_id = fixture["ruleId"]
    interpretation_id = fixture["interpretationId"]
    expected = fixture["expected"]
    revision = fixture["reviewRevision"]
    original = run_scenario(scenario, fixture["baseline"])
    same_date_unamended = run_scenario(scenario, fixture["revised"])
    earlier = run_scenario(scenario, fixture["historical"])
    unrelated_inputs = {**fixture["baseline"], "actionDate": original["actionDate"],
                        "knowledgeDate": original["knowledgeDate"]}
    unrelated = run_scenario(fixture["unrelatedScenarioId"], unrelated_inputs)
    unrelated_revised_inputs = {**unrelated_inputs, "knowledgeDate": revision["recordedAt"]}
    unrelated_new_date = run_scenario(fixture["unrelatedScenarioId"], unrelated_revised_inputs)
    obsolete = next(ref for ref in original["dependencies"]
                    if ref["kind"] == REVIEW_DEPENDENCY and ref["id"] == interpretation_id)
    replacement = {**obsolete, "version": revision["version"]}
    _check(original["status"], expected["baselineStatus"], "Original decision")
    _check(same_date_unamended["status"], expected["baselineStatus"], "Unamended catalog at the later cutoff")
    original_finding = proposed_finding(original, rule_id)
    _check_finding(original_finding, expected["baselineFinding"], "Original requirement")
    unchanged_rule = proposed_finding(original, fixture["unrelatedRuleId"])
    _check_finding(unchanged_rule, expected["unchangedRuleFinding"], "Independent CRA finding")
    _check(proposed_finding(unrelated, rule_id)["applicability"], "not-applicable",
           "Same-profile independent assessment")
    _check(obsolete in unrelated["dependencies"], False, "Independent review version dependency")

    # Journal timestamps are part of the fictional, pinned scenario.
    journal = Journal()
    earlier_hash = journal.record_assessment(earlier, recorded_at=f"{earlier['knowledgeDate']}T10:00:00Z")
    unrelated_hash = journal.record_assessment(unrelated, recorded_at=f"{unrelated['knowledgeDate']}T10:00:00Z")
    original_hash = journal.record_assessment(
        original, inputs=fixture["baseline"], recorded_at=f"{original['knowledgeDate']}T11:00:00Z",
    )
    incident = fixture["fixtureId"]
    recorded_date = revision["recordedAt"]
    detection = journal.detect(incident, {
        "assessmentHash": original_hash,
        "inputs": fixture["baseline"],
        "buildIdentity": original["evaluator"]["binarySha256"],
        "trigger": revision["reason"],
    }, {
        "effectiveFrom": revision["effectiveFrom"],
        "knownOn": recorded_date,
        "obsolete": obsolete,
        "replacement": replacement,
    }, recorded_at=f"{recorded_date}T09:00:00Z")
    _check(detection["affected"], [original_hash], "Affected review reliance")
    _check(set(detection["unaffected"]), {earlier_hash, unrelated_hash}, "Unaffected assessments")
    _check(len(detection["affected"]), expected["affected"], "Affected count")
    _check(len(detection["unaffected"]), expected["unaffected"], "Unaffected count")
    journal.contain(incident, reason="Suspend use of the superseded interpretation review.",
                    recorded_at=f"{recorded_date}T09:01:00Z")
    _check(journal.current_state(original_hash), "suspended", "Containment")
    journal.correct(incident, correction={
        "reason": "Pin the unresolved review at its recorded date and replay the affected action.",
        "repairArtifact": FIXTURE_PATH,
    }, recorded_at=f"{recorded_date}T09:02:00Z")

    def evaluate_current(overrides):
        return run_scenario(scenario, overrides)

    with review_catalog(fixture):
        _check(evaluate_current(fixture["baseline"]), original, "Knowledge-date replay of earlier result")
        _check(evaluate_current(fixture["historical"]), earlier, "Historical edition query")
        unrelated_current = run_scenario(fixture["unrelatedScenarioId"], unrelated_revised_inputs)
        _check(_conclusions(unrelated_current), _conclusions(unrelated_new_date), "Unrelated conclusions")
        replayed_hash = journal.replay(
            incident, original_hash, evaluate_current, fixture["revised"],
            recorded_at=f"{recorded_date}T09:03:00Z",
        )
        _check(digest(evaluate_current(fixture["revised"])), replayed_hash, "Identical revised input replay")
    replayed = journal.assessment(replayed_hash)
    replayed_finding = proposed_finding(replayed, rule_id)
    _check(replayed["status"], expected["revisedStatus"], "Replayed decision")
    _check_finding(replayed_finding, expected["revisedFinding"], "Replayed requirement")
    _check(proposed_finding(replayed, fixture["unrelatedRuleId"]), unchanged_rule, "Unchanged CRA finding")
    pinned_rule = replayed["provenance"]["rules"][rule_id]
    _check(pinned_rule["interpretationReviewVersion"], replacement["version"], "Version in evaluator input")
    _check(pinned_rule["interpretationReview"], "unresolved", "State in evaluator input")
    _check(journal.assessment(original_hash), original, "Stored original assessment")
    _check(journal.current_state(replayed_hash), "held-for-release-checks", "Replayed assessment state")
    _check(journal.current_state(unrelated_hash), "active", "Unrelated assessment state")
    return {
        "schemaVersion": "1.0.0",
        "classification": "synthetic catalog review change against the production decision service",
        "fixture": FIXTURE_PATH,
        "fixtureSha256": byte_digest((ROOT / FIXTURE_PATH).read_bytes()),
        "buildSha256": replayed["evaluator"]["binarySha256"],
        "originalInputSha256": original["evaluator"]["inputSha256"],
        "sameDateUnamendedInputSha256": same_date_unamended["evaluator"]["inputSha256"],
        "replayedInputSha256": replayed["evaluator"]["inputSha256"],
        "originalAssessmentSha256": original_hash,
        "replayedAssessmentSha256": replayed_hash,
        "originalStatus": original["status"],
        "replayedStatus": replayed["status"],
        "originalFinding": original_finding,
        "replayedFinding": replayed_finding,
        "unchangedFinding": unchanged_rule,
        "originalReviewDependency": obsolete,
        "replayedReviewDependency": replacement,
        "affected": detection["affected"],
        "unaffected": detection["unaffected"],
        "earlierSnapshotReproduced": True,
        "sameProfileUnrelatedConclusionsPreserved": True,
        "originalReliance": journal.current_state(original_hash),
        "replayedReliance": journal.current_state(replayed_hash),
        "journalHead": journal.head,
        "events": [{"type": event["type"], "hash": event["hash"]} for event in journal.events],
    }


if __name__ == "__main__":
    print(json.dumps(run_review_drill(), ensure_ascii=False, indent=2, sort_keys=True))
