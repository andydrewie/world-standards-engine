"""The normal bridge must qualify issued identity, context and plant measurements."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from wse.records import ROOT
from wse.service import list_scenarios, run_scenario

CASE = "formosa-us-annual-reporting"
SEC = "us.sec.regsx.3-01.audited-balance-sheets"
EPA = "us.epa.ghgrp.ry2025.stationary-combustion-report"
COMPLETE = ROOT / "tests/issued_reporting/fixtures/valid-two-year.json"


def finding(result, rule_id):
    option = next(a for a in result["alternatives"] if a["id"] == result["proposedAlternativeId"])
    return next(row for row in option["findings"] if row["ruleId"] == rule_id)


class ReportingEvidenceTests(unittest.TestCase):
    def change_proposal(self, update):
        scenarios = deepcopy(list_scenarios())
        scenario = next(scenario for scenario in scenarios if scenario["id"] == CASE)
        scenario["proposedAlternativeId"] = "complete"
        alternative = next(a for a in scenario["alternatives"] if a["id"] == "complete")
        update(alternative)
        with patch("wse.service.list_scenarios", return_value=scenarios):
            return run_scenario(CASE, {"includeCoverageGaps": False})

    def use_report(self, path):
        def update(alternative):
            alternative["reportPath"] = str(path)
            alternative["annualReporting"]["financial"]["reportSha256"] = sha256(path.read_bytes()).hexdigest()
        return self.change_proposal(update)

    def test_parent_only_comparative_does_not_establish_consolidated_year(self):
        path = ROOT / "tests/issued_reporting/fixtures/valid-parent-only-prior.json"
        result = self.use_report(path)
        evidence = result["evidence"]["complete"]
        self.assertTrue(evidence["xbrl"]["validation"]["valid"])
        self.assertEqual(evidence["mappedFacts"]["sec.balanceSheet.mostRecentYearEndIncluded"], "yes")
        self.assertEqual(evidence["mappedFacts"]["sec.balanceSheet.previousYearEndIncluded"], "unknown")
        self.assertEqual(evidence["mappedFacts"]["sec.balanceSheet.auditCoversBothConsolidatedStatements"], "yes")
        self.assertEqual(finding(result, SEC)["reason"], "requirement-evidence-missing")
        self.assertEqual(finding(result, EPA)["evaluation"], "satisfied")
        self.assertEqual(result["status"], "review-required")

    def test_short_duration_does_not_establish_fiscal_document_identity(self):
        report = COMPLETE.read_text().replace(
            "2025-01-01T00:00:00/2026-01-01T00:00:00", "2025-02-01T00:00:00/2026-01-01T00:00:00"
        )
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "short-period.json"
            path.write_text(report)
            result = self.use_report(path)
        evidence = result["evidence"]["complete"]
        self.assertTrue(evidence["xbrl"]["validation"]["valid"])
        self.assertEqual(evidence["mappedFacts"]["sec.balanceSheet.mostRecentYearEndIncluded"], "unknown")
        self.assertEqual(finding(result, SEC)["reason"], "requirement-evidence-missing")
        self.assertEqual(finding(result, EPA)["evaluation"], "satisfied")
        self.assertEqual(result["status"], "review-required")

    def test_unqualified_emissions_method_leaves_only_epa_scope_unresolved(self):
        def update(alternative):
            measure = alternative["annualReporting"]["facility"]["annualStationaryCombustion"]
            measure.update(method="Unreviewed market-based Scope 2 inventory", scopeReviewState="unknown")

        result = self.change_proposal(update)
        self.assertEqual(finding(result, SEC)["evaluation"], "satisfied")
        self.assertEqual(finding(result, EPA)["reason"], "applicability-evidence-missing")
        self.assertEqual(result["status"], "review-required")

    def test_contradictory_fixture_totals_have_no_common_accuracy_interval(self):
        report = json.loads(COMPLETE.read_text())
        adjusted = 0
        for fact in report["facts"].values():
            if (fact["dimensions"]["concept"] == "us-gaap:LiabilitiesAndStockholdersEquity"
                    and fact["dimensions"]["period"] == "2026-01-01T00:00:00"):
                fact["value"] = str(int(fact["value"]) + 1000)
                adjusted += 1
        self.assertEqual(adjusted, 1)
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "inconsistent-anchors.json"
            path.write_text(json.dumps(report))
            result = self.use_report(path)
        self.assertTrue(result["evidence"]["complete"]["xbrl"]["validation"]["valid"])
        mapped = result["evidence"]["complete"]["mappedFacts"]
        self.assertEqual(mapped["sec.balanceSheet.mostRecentYearEndIncluded"], "conflict")
        self.assertEqual(mapped["sec.balanceSheet.previousYearEndIncluded"], "yes")
        self.assertEqual(finding(result, SEC)["evidence"], "conflicting")
        self.assertEqual(finding(result, EPA)["evaluation"], "satisfied")
        self.assertEqual(result["status"], "review-required")
