"""Negative controls for scope, availability and amounts. Run inside this directory."""

import copy
import json
import unittest

from verify import check_anchors, check_retrievals, compare_local, load, reconstruct, unique, validate, visible


class Challenge(unittest.TestCase):
    def setUp(self):
        self.register = load("sources.json")
        self.ledger = load("timeline.json")
        self.rows = {row["id"]: row for row in self.ledger["events"]}

    def reject(self, pattern):
        with self.assertRaisesRegex(ValueError, pattern):
            _, events = validate(self.register, self.ledger)
            reconstruct(events)

    def test_duplicate_field(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            json.loads('{"funded_usd":"10","funded_usd":"100"}', object_pairs_hook=unique)

    def test_same_funding_twice(self):
        row = copy.deepcopy(self.rows["draw3"])
        row["id"] = "fourth"
        self.ledger["events"].insert(self.ledger["events"].index(self.rows["draw3"]), row)
        self.reject("unexpected or missing transfer")

    def test_corrected_month_is_not_cash(self):
        self.rows["draw1month"]["values"] = {"funded_usd": "1000000000"}
        self.reject("unexpected or missing transfer")

    def test_wrong_currency(self):
        self.rows["draw2"]["values"] = {"funded_jpy_m": "500"}
        self.reject("unexpected or missing transfer")

    def test_creditor_not_borrower(self):
        self.rows["rsub"]["sources"] = ["W-CLEAR"]
        self.reject("subject")

    def test_future_source(self):
        self.rows["q325"]["sources"].append("W-FY25")
        self.reject("availability")

    def test_leak_new_precision(self):
        self.rows["fy25comparative"]["availableBy"] = self.rows["fy25"]["availableBy"]
        self.reject("availability")

    def test_retroactive_interest(self):
        self.rows["q225"]["values"]["principal_usd_m"] = "2062"
        self.reject("funding bridge")

    def test_duplicate_derivative(self):
        self.rows["q226"]["values"]["net_usd_m"] = "331.3"
        self.reject("carrying amount")

    def test_swap_estimate_for_actual(self):
        self.rows["exit"]["values"]["newPrincipal_usd"] = "204000000"
        self.reject("indicative versus issued")

    def test_change_one_cent(self):
        self.rows["petitionClaim"]["values"]["loansIncludingInterest_usd"] = "2127009166.68"
        self.reject("claim")

    def test_cash_is_not_fair_value(self):
        self.rows["draw3"]["values"]["funded_usd"] = "1100000000"
        self.reject("actual draws")

    def test_missing_reference(self):
        self.rows["q127"]["sources"] = ["W-UNKNOWN"]
        self.reject("source")

    def test_annual_loss_double_count(self):
        self.rows["r25"]["values"]["annualLoss_jpy_m"] = "473200"
        self.reject("annual loss")

    def test_preserve_failed_recheck(self):
        sources, _ = validate(self.register, self.ledger)
        log = load("receipts.json")
        check_retrievals(sources, log)
        failed = next(row for row in log["rechecks"] if row["id"] == "AU-9")
        failed["receiptExit"] = 0
        with self.assertRaisesRegex(ValueError, "receipt status"):
            check_retrievals(sources, log)

    def test_unreviewed_claim_change(self):
        sources, events = validate(self.register, self.ledger)
        events["draw1"]["review"] = "Removed the review question"
        with self.assertRaisesRegex(ValueError, "record changed"):
            check_anchors(sources, events, load("anchors.json"))

    def test_span_outside_document(self):
        sources, events = validate(self.register, self.ledger)
        anchors = load("anchors.json")
        anchors["documents"]["W-PLAN"]["spans"][0]["start"] = 0
        with self.assertRaisesRegex(ValueError, "span bounds"):
            check_anchors(sources, events, anchors)

    def test_unknown_body_rejected_before_parser(self):
        sources, _ = validate(self.register, self.ledger)
        with self.assertRaisesRegex(ValueError, "receipt mismatch"):
            compare_local("R-25J", sources["R-25J"], __file__, {"mode": "pdf-page"})

    def test_report_boundaries(self):
        _, events = validate(self.register, self.ledger)
        reconstruct(events)
        for when, expected in (("2023-07-04", set()), ("2023-07-05", {"sign"}),
                               ("2023-08-23", {"sign", "draw1"})):
            self.assertEqual({e["id"] for e in visible(events, when)}, expected)
        self.assertNotIn(events["petition"], visible(events, "2025-06-30"))
        self.assertIn(events["petition"], visible(events, "2025-07-01"))


if __name__ == "__main__":
    unittest.main()
