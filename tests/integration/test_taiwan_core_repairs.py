"""Test selective replay, claim scope, and edition evidence around core repairs."""

import unittest
from unittest.mock import patch

from operations.journal import Journal
from tests.benchmark.taiwan_core import FIXTURE, _probe
from wse.evidence import resolve_fact_claims
from wse.records import load
from wse.service import list_scenarios, question_rule_coverage, run_scenario


class TaiwanCoreRepairTests(unittest.TestCase):
    def test_resolution_does_not_depend_on_source_order(self):
        positive = {"example.claim": [{"state": "yes", "source": "reviewed-filing"}]}
        negative = {"example.claim": [{"state": "no", "source": "reviewed-register"}]}
        unavailable = {"example.claim": [{"state": "unknown", "source": "withdrawn-audit"}]}
        actual = resolve_fact_claims(positive, negative, unavailable)
        self.assertEqual(actual, resolve_fact_claims(unavailable, negative, positive))
        self.assertEqual(actual[0], {"example.claim": "conflict"})
        self.assertEqual(
            resolve_fact_claims(positive, unavailable)[0], {"example.claim": "yes"}
        )

    def test_other_entity_effective_date_and_configuration_cannot_supply_a_vote(self):
        scenarios = list_scenarios()
        case = next(row for row in scenarios if row["id"] == "formosa-inspection-release")
        alternative = next(row for row in case["alternatives"] if row["id"] == case["proposedAlternativeId"])
        assertion = {
            **alternative["assertions"][0], "key": "native.bom.matchesArtifactDigest",
            "state": "no", "origin": "independent-scope-test",
        }
        alternative["assertions"].extend([
            {**assertion, "entity": {"scheme": "urn:example:organization", "identifier": "other"}},
            {**assertion, "effectiveThrough": "2027-12-10"},
            {**assertion, "configuration": "separate-test-configuration"},
        ])
        with patch("wse.service.list_scenarios", return_value=scenarios):
            result = run_scenario(case["id"], {"includeCoverageGaps": False})
        resolution = result["evidence"][alternative["id"]]["factResolution"]["native.bom.matchesArtifactDigest"]
        self.assertEqual(resolution["state"], "yes")
        self.assertEqual([c["source"] for c in resolution["contributors"]], ["native-bom"])

    def test_visible_foreign_rule_cannot_supply_local_coverage(self):
        rules = [
            {"id": "foreign", "profiles": ["US"], "knownFrom": "2025-01-01"},
            {"id": "local", "profiles": ["TW"], "knownFrom": "2026-03-01"},
        ]
        before = question_rule_coverage("TW", "2026-02-28", rules, ["local"])
        self.assertEqual(before["visibleLocalRuleIds"], [])
        self.assertEqual(before["unavailableLocalRuleIds"], ["local"])
        self.assertTrue(before["gaps"])
        after = question_rule_coverage("TW", "2026-03-01", rules, ["local"])
        self.assertEqual(after["visibleLocalRuleIds"], ["local"])
        self.assertFalse(after["gaps"])

    def test_replay_targets_the_earlier_exemption_and_skips_outside_scope(self):
        frozen = load(FIXTURE)
        cases = {case["id"]: case for case in frozen["cases"]}
        earlier_case = cases["TC-05-earlier-settled-exemption"]
        later_case = cases["TC-04-disputed-exemption"]
        outside_case = cases["TC-06-genuine-outside-scope"]
        earlier = _probe(earlier_case, frozen["reviewFixture"])
        outside_earlier = {
            **outside_case, "overrides": earlier_case["overrides"],
        }
        outside = _probe(outside_earlier, frozen["reviewFixture"])
        self.assertEqual(earlier["status"], "ready-within-assessed-scope")
        self.assertEqual(outside["status"], "ready-within-assessed-scope")

        journal = Journal()
        original = journal.record_assessment(earlier, recorded_at="2026-12-11T12:00:00Z",
                                            inputs=earlier_case["overrides"])
        unrelated = journal.record_assessment(outside, recorded_at="2026-12-11T12:01:00Z")
        incident = "taiwan-exemption-review-revision"
        detection = journal.detect(incident, {
            "assessmentHash": original,
            "inputs": earlier_case["overrides"],
            "trigger": frozen["reviewFixture"]["reason"],
            "buildIdentity": earlier["evaluator"]["binarySha256"],
        }, {
            "knownOn": "2026-12-12",
            "effectiveFrom": "2026-12-11",
            "obsolete": earlier_case["expected"]["requiredReviewDependency"],
            "replacement": later_case["expected"]["requiredReviewDependency"],
        }, recorded_at="2026-12-12T10:00:00Z")
        self.assertEqual(detection["affected"], [original])
        self.assertEqual(detection["unaffected"], [unrelated])
        journal.contain(incident, reason="Reassess the established waiver.", recorded_at="2026-12-12T10:01:00Z")
        journal.correct(incident, correction={
            "reason": "The later review challenges the waiver.",
            "repairArtifact": str(FIXTURE),
        }, recorded_at="2026-12-12T10:02:00Z")
        replayed_hash = journal.replay(
            incident, original,
            lambda overrides: _probe({**later_case, "overrides": overrides}, frozen["reviewFixture"]),
            later_case["overrides"], recorded_at="2026-12-12T10:03:00Z",
        )
        self.assertNotEqual(original, replayed_hash)
        self.assertEqual(journal.current_state(unrelated), "active")
        self.assertEqual(journal.events[-1]["payload"]["assessment"]["status"], "review-required")
        self.assertEqual(_probe(earlier_case, frozen["reviewFixture"]), earlier)
