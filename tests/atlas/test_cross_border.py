"""A fictional invoice. Dated evidence, provider permission and funds release are separate."""

import unittest

from wse import atlas
from wse.atlas_browser import TASKS
from wse.records import ROOT, load


class CrossBorder(unittest.TestCase):
    def test_payment_change_keeps_the_other_findings(self):
        d = atlas.catalog()
        packet = load(ROOT / "research/atlas/invoice-42.json")
        initial = atlas.review({**packet, "records": packet["records"][:-1]}, d, atlas.SNAPSHOT)
        result = atlas.assess(packet, d, "2026-12-15", atlas.SNAPSHOT)
        self.assertEqual(initial["counts"], {"satisfied": 6})
        self.assertEqual(result["comparison"]["previousSha256"], initial["visiblePacketSha256"])
        self.assertEqual(result["counts"], {"satisfied": 5, "unresolved": 1})
        self.assertEqual(result["comparison"]["unchanged"], 5)
        change, = result["comparison"]["changed"]
        self.assertEqual(change["key"], "fbi-bec.payment-change")
        self.assertEqual(change["changed"], ["evidenceReview"])
        self.assertEqual(change["current"]["evidenceReview"]["fit"], "withdrawn")
        self.assertTrue(change["current"]["nextStep"])
        self.assertFalse(initial["executionAuthorized"])
        self.assertFalse(result["executionAuthorized"])

        disputed = atlas.record(packet, d, key=change["key"], lane="evidence", state="no",
                                  recorded="2026-12-16", reviewer="Treasury desk",
                                  ref="Simulated seller denies the payment change")
        denied = atlas.review(disputed, d, "2026-12-16")
        self.assertEqual(denied["counts"], {"satisfied": 5, "condition-unmet": 1})
        self.assertFalse(denied["executionAuthorized"])

    def test_picking_multiple_tasks_never_assumes_jurisdiction(self):
        tasks = ["counterparty", "trade", "payments"]
        flags = [arg for task in tasks for arg in ("--task", task)]
        packet = atlas.dispatch(["start", "--entity", "Synthetic purchaser", "--site", "Office 2",
                                 "--proposal", "Order 90", "--period", "FY2027",
                                 "--action-date", "2027-01-31", *flags])
        expected = {sid for task in tasks for sid in TASKS[task]["ids"]}
        self.assertEqual([s["id"] for s in packet["sources"]], sorted(expected))
        self.assertTrue({"ofac-50-percent", "gleif-level-1", "fatf-legal-persons",
                         "uk-fca-register", "eu-eba-payment-register", "fincen-msb-registration",
                         "eu-customs", "fbi-bec"} <= expected)
        report = atlas.review(packet, atlas.catalog(), atlas.SNAPSHOT)
        self.assertIn("unsc-consolidated", report["coverageGaps"])
        self.assertTrue(report["findings"])
        self.assertEqual(set(report["counts"]), {"unresolved"})
        self.assertFalse(report["executionAuthorized"])
