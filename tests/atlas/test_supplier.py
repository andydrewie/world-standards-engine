"""Exercise supplier evidence through the Atlas CLI and both Lean programs."""

import unittest

from wse.atlas import assess, catalog, dispatch
from wse.records import ROOT, load


PACKET = ROOT / "research/atlas/supplier.json"
SITE = "iaf-certsearch-scope.site"
BUILDER = "digital-slsa-provenance.builder"


class SupplierReview(unittest.TestCase):
    def test_supplement_and_withdrawal_affect_only_site(self):
        previous = None
        for day, evaluation, fit in (
            ("2026-12-14", "unresolved", "wrong-site"),
            ("2026-12-15", "satisfied", "matched"),
            ("2026-12-16", "unresolved", "withdrawn"),
        ):
            args = ["assess", str(PACKET), "--cutoff", day]
            if previous:
                args.extend(["--compare-from", previous["cutoff"]])
            result = dispatch(args)
            findings = {f["ruleId"]: f for f in result["findings"]}
            self.assertFalse(result["executionAuthorized"])
            self.assertEqual(findings[SITE]["evaluation"], evaluation)
            self.assertEqual(findings[SITE]["evidenceReview"]["fit"], fit)
            self.assertEqual(findings["iaf-certsearch-status.status"]["evaluation"], "satisfied")
            self.assertEqual(findings["iaf-certsearch-status.continuity"]["evaluation"], "not-applicable")
            for key in (BUILDER, "iaf-certsearch-scope.service"):
                self.assertEqual(findings[key]["evaluation"], "unresolved")
                self.assertEqual(findings[key]["evidenceReview"]["fit"], "missing")
                self.assertTrue(findings[key]["nextStep"])
            if previous:
                delta = result["comparison"]
                self.assertEqual(delta["previousSha256"], previous["visiblePacketSha256"])
                self.assertEqual(delta["unchanged"], 7)
                change, = delta["changed"]
                self.assertEqual(change["key"], SITE)
                self.assertEqual(change["changed"], ["evidenceReview"])
            previous = result

    def test_site_record_cannot_be_reused_as_build_evidence(self):
        packet = load(PACKET)
        supplement, = (r for r in packet["records"] if r["recorded"] == "2026-12-15")
        packet["records"].append(dict(supplement, key=BUILDER))
        report = assess(packet, catalog(), "2026-12-15")
        findings = {f["ruleId"]: f for f in report["findings"]}
        self.assertEqual(findings[SITE]["evaluation"], "satisfied")
        self.assertEqual(findings[BUILDER]["evaluation"], "unresolved")
        self.assertEqual(findings[BUILDER]["evidenceReview"]["fit"], "wrong-scope")
