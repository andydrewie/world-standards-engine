"""Independent expectations for the native and reporting evidence bridge."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from adapters.xbrl import read_report, write_result
from wse.records import canonical, load
from wse.service import CASE_PATH
from wse.service import run_scenario

RELEASE = "formosa-inspection-release"
CONTRACT = "contract.customer.release-evidence"
CRA = "eu.cra.article13.4.risk-assessment"
FCC = "us.fcc.15.101.class-a-authorization"
GDPR = "eu.gdpr.article28.3.processor-instrument"


def proposed(assessment):
    return next(
        alt for alt in assessment["alternatives"]
        if alt["id"] == assessment["proposedAlternativeId"]
    )


def finding(assessment, rule_id):
    return next(item for item in proposed(assessment)["findings"] if item["ruleId"] == rule_id)


class AssessmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = run_scenario(RELEASE, {"includeCoverageGaps": False})

    def test_report_and_native_artifact_are_both_required(self):
        supported = self.baseline
        self.assertEqual(finding(supported, CONTRACT)["evaluation"], "satisfied")
        self.assertEqual(finding(supported, CRA)["evaluation"], "condition-unmet")
        self.assertEqual(supported["status"], "conditional")
        for override in ("includeBom", "includeReport"):
            with self.subTest(override=override):
                withheld = run_scenario(RELEASE, {"includeCoverageGaps": False, override: False})
                self.assertEqual(finding(withheld, CONTRACT)["evaluation"], "unresolved")
                self.assertEqual(withheld["status"], "review-required")

    def test_new_configuration_does_not_inherit_previous_evidence(self):
        swapped = run_scenario(RELEASE, {"configuration": "revision-a", "includeCoverageGaps": False})
        self.assertEqual(finding(swapped, CONTRACT)["evaluation"], "unresolved")
        mapped = swapped["evidence"]["substitute"]["mappedFacts"]
        self.assertEqual(mapped["native.bom.matchesArtifactDigest"], "unknown")
        self.assertEqual(mapped["xbrl.supplier.approved"], "unknown")

    def test_export_market_changes_applicable_requirements(self):
        us = run_scenario(RELEASE, {"profile": "US", "includeCoverageGaps": False})
        self.assertEqual(finding(us, CRA)["reason"], "outside-profile")
        self.assertEqual(finding(us, FCC)["evaluation"], "blocked")
        self.assertEqual(us["status"], "blocked-under-assessed-rules")
        self.assertNotIn("substitute", us["recommendation"]["eligibleIds"])

    def test_action_date_changes_scope_at_boundary(self):
        earlier = run_scenario(RELEASE, {"actionDate": "2027-12-10"})
        self.assertEqual(finding(earlier, CRA)["reason"], "outside-action-window")
        self.assertEqual(finding(self.baseline, CRA)["evaluation"], "condition-unmet")
        self.assertEqual(earlier["evidence"]["substitute"]["mappedFacts"]["xbrl.supplier.approved"], "unknown")

    def test_cost_mapping_is_exact_and_gates_precede_ranking(self):
        substitute_costs = {item["id"]: item for item in proposed(self.baseline)["costs"]}
        self.assertEqual(substitute_costs["xbrl-remediation"]["minorUnits"], 12500037)
        self.assertEqual(self.baseline["recommendation"]["alternativeId"], "retain")
        self.assertNotIn("substitute", self.baseline["recommendation"]["eligibleIds"])

    def test_material_coverage_gaps_prevent_overall_readiness(self):
        result = run_scenario(RELEASE)
        self.assertEqual(result["status"], "review-required")
        self.assertIn("Export classification and destination controls", result["questionCoverage"]["materialOmissions"])
        self.assertEqual(result["recommendation"]["eligibleIds"], [])

    def test_fourth_family_changes_remote_support_decision(self):
        result = run_scenario("formosa-remote-support", {"includeCoverageGaps": False})
        self.assertEqual(finding(result, GDPR)["evaluation"], "condition-unmet")
        self.assertEqual(result["recommendation"]["alternativeId"], "execute")

    def test_frozen_semantic_assessment_replays(self):
        repeat = run_scenario(RELEASE, {"includeCoverageGaps": False})
        self.assertEqual(canonical(repeat), canonical(self.baseline))

    def test_valid_but_unlinked_report_cannot_supply_approval(self):
        def without_matching_report_hash(path):
            data = load(path)
            if Path(path).name == "formosa-approval-evidence-v1.json":
                data["records"][0]["reportSha256"] = "0" * 64
            return data

        with patch("wse.service.load", side_effect=without_matching_report_hash):
            result = run_scenario(RELEASE, {"includeCoverageGaps": False})
        self.assertEqual(result["evidence"]["substitute"]["xbrl"]["state"], "accepted")
        self.assertIsNone(result["evidence"]["substitute"]["xbrl"]["approvalEvidence"])
        self.assertEqual(finding(result, CONTRACT)["evaluation"], "unresolved")

    def test_unreadable_file_contains_effect_to_affected_assertion(self):
        def unavailable_report(path):
            data = load(path)
            if path == CASE_PATH:
                data["scenarios"][0]["alternatives"][0]["reportPath"] = "cases/no-such-report.json"
            return data

        with patch("wse.service.load", side_effect=unavailable_report):
            result = run_scenario(RELEASE, {"includeCoverageGaps": False})
        self.assertEqual(result["evidence"]["substitute"]["xbrl"]["state"], "unavailable")
        self.assertEqual(finding(result, CONTRACT)["evaluation"], "unresolved")
        self.assertEqual(finding(result, CRA)["evaluation"], "condition-unmet")

    def test_taiwan_privacy_scope_and_alternative(self):
        result = run_scenario("formosa-taiwan-collection", {"includeCoverageGaps": False})
        self.assertEqual(finding(result, "tw.pdpa.article8.collection-notice")["evaluation"], "condition-unmet")
        self.assertEqual(result["recommendation"]["alternativeId"], "add-notice")
        with self.assertRaisesRegex(ValueError, "unavailable for this scenario"):
            run_scenario("formosa-taiwan-collection", {"profile": "US"})

    def test_earlier_pinned_editions_remain_unassessed_in_scoped_queries(self):
        checks = (
            ("formosa-taiwan-collection", "TW", "2016-03-14", "Taiwan PDPA Article 8"),
            (RELEASE, "US", "2025-09-30", "U.S. FCC editions"),
        )
        for scenario, profile, action_date, edition in checks:
            with self.subTest(profile=profile):
                result = run_scenario(scenario, {
                    "profile": profile, "actionDate": action_date, "includeCoverageGaps": False,
                })
                self.assertEqual(result["status"], "review-required")
                self.assertTrue(any(
                    edition in gap for gap in result["questionCoverage"]["materialOmissions"]
                ))
                self.assertFalse(result["recommendation"]["eligibleIds"])

    def test_export_is_a_validator_accepted_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "assessment.json"
            write_result(self.baseline, destination)
            assertions = read_report(destination)["assertions"]
        by_concept = {fact["concept"]["localName"]: fact for fact in assertions}
        self.assertEqual(by_concept["DecisionAssessmentStatus"]["value"], "conditional")
        self.assertEqual(by_concept["DecisionAssessmentStatus"]["dimensions"][0]["value"], RELEASE)
