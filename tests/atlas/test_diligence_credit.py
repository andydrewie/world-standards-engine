"""Exercise the fictional note screen with the production Lean evidence and rule paths."""

from copy import deepcopy
import unittest

from wse.diligence import EXAMPLES, compare, model_for, review, scope
from wse.records import load

OPEN, INDICATIVE, SIGNED, WITHDRAWN = ("2026-12-14", "2026-12-15", "2026-12-17", "2026-12-18")


class BondReview(unittest.TestCase):
    def setUp(self):
        self.bond = load(EXAMPLES / "bond.json")

    def revised(self, **changes):
        """Synthetic counterfactual in which reviewers reassess the changed terms."""
        packet = deepcopy(self.bond)
        packet["context"].update(changes)
        for record in packet["records"]:
            record["scope"] = scope(packet, record["key"])
        return packet

    def test_only_confirmed_sources_count_at_each_cutoff(self):
        for cutoff, status, fit, facility, gap, headroom in [
            (OPEN, "investigate", "missing", 0, 55, 0),
            (INDICATIVE, "hold", "matched", 0, 55, 0),
            (SIGNED, "human-review", "matched", 65, 0, 10),
            (WITHDRAWN, "investigate", "withdrawn", 0, 55, 0),
        ]:
            with self.subTest(cutoff=cutoff):
                r = review(self.bond, cutoff)
                self.assertFalse(r["executionAuthorized"])
                self.assertEqual(r["status"], status)
                self.assertEqual(r["evidence"]["facilityDraw"]["fit"], fit)
                self.assertEqual(r["metrics"], dict(
                    accessibleCash=30, drawableRevolver=55, drawableFacility=facility,
                    firmSources=85 + facility, totalUses=140, gap=gap, headroom=headroom))

        change = compare(self.bond, WITHDRAWN, SIGNED)["comparison"]
        self.assertEqual(change["changedFindings"], ["funding"])
        self.assertEqual(change["unchangedFindings"], ["indenture"])
        self.assertEqual(change["changedEvidence"], ["facilityDraw"])

    def test_threshold_counts_interest_once_and_excludes_yield_and_restricted_cash(self):
        # The last USD 1m is decisive even at a quoted yield of 35%.
        short = self.revised(proposedFacility=54, quotedYieldBps=3500)
        self.assertEqual(review(short, OPEN)["status"], "hold")  # Even a signed line cannot cure it.
        result = review(short, SIGNED)
        self.assertEqual(result["blocking"], ["funding"])
        self.assertEqual(result["metrics"]["gap"], 1)
        covered = review(self.revised(proposedFacility=55), SIGNED)
        self.assertEqual(covered["status"], "human-review")
        self.assertEqual(covered["metrics"]["headroom"], 0)
        self.assertEqual(covered["metrics"]["gap"], 0)

    def test_revolver_and_new_line_may_each_be_unnecessary_or_insufficient(self):
        # Accessible cash plus the revolver already cover USD 140m.
        p = self.revised(cash=99)
        for day in (OPEN, INDICATIVE, WITHDRAWN):
            self.assertEqual(review(p, day)["status"], "human-review")
        # A newly committed line can instead replace reliance on the revolver.
        p = self.revised(proposedFacility=110)
        p["records"] = [r for r in p["records"] if r["key"] != "revolverDraw"]
        self.assertEqual(review(p, SIGNED)["status"], "human-review")
        self.assertEqual(review(p, SIGNED)["metrics"]["drawableRevolver"], 0)
        self.assertEqual(review(p, INDICATIVE)["status"], "hold")

    def test_expiry_or_conflict_cannot_support_a_draw(self):
        signed = next(r for r in self.bond["records"] if r["recorded"] == SIGNED)
        signed["validThrough"] = "2026-12-20"
        expiry = review(self.bond, SIGNED)
        self.assertEqual(expiry["open"], ["funding"])
        self.assertEqual(expiry["metrics"]["drawableFacility"], 0)
        signed["validThrough"] = "2026-12-21"
        self.bond["records"].append(dict(signed, ref="Contrary lender confirmation", state="no"))
        conflict = review(self.bond, SIGNED)
        self.assertEqual(conflict["status"], "investigate")
        self.assertEqual(conflict["metrics"]["gap"], 55)
        funding = next(f for f in conflict["findings"] if f["ruleId"] == "funding")
        self.assertEqual(funding["evidence"], "conflicting")

    def test_covenants_can_stop_referral_even_with_funding(self):
        counsel = next(r for r in self.bond["records"] if r["key"] == "indentureReview")
        counsel["state"] = "no"
        r = review(self.bond, SIGNED)
        self.assertEqual(r["metrics"]["headroom"], 10)
        self.assertEqual(r["blocking"], ["indenture"])
        self.assertEqual(r["status"], "hold")

    def test_unverified_schedule_or_replacement_note_has_no_supported_headroom(self):
        self.bond["records"] = [r for r in self.bond["records"] if r["key"] != "debtSchedule"]
        r = review(self.bond, SIGNED)
        self.assertEqual(r["open"], ["funding"])
        for key in ("totalUses", "gap", "headroom"):
            self.assertIsNone(r["metrics"][key])
        self.bond["context"]["noteRef"] = "Other notes"
        r = review(self.bond, SIGNED)
        self.assertEqual(r["status"], "investigate")
        self.assertEqual(r["metrics"]["firmSources"], 0)
        self.assertEqual(r["evidence"]["indentureReview"]["fit"], "wrong-scope")

    def test_horizon_is_inclusive_and_uses_calendar_months(self):
        p = self.revised(preparedOn="2028-02-29", actionDate="2028-03-05",
                         maturity="2029-02-28", period="2028-02-29/2029-02-28")
        model_for(p)
        p["context"]["maturity"] = "2029-03-01"
        with self.assertRaises(ValueError):
            model_for(p)
        with self.assertRaises(ValueError):
            model_for(self.revised(preparedOn="9999-01-01", actionDate="9999-01-05"))

    def test_reject_mixed_units_overlapping_sources_or_wrong_period(self):
        for edit in (
            {"facilityRef": "af-rcf-2029"}, {"noteRef": "unknown"}, {"restrictedCash": 45},
            {"unit": "TWD millions"}, {"revolver": -1}, {"cash": True}, {"principal": 0},
            {"cashInterest": 12.5}, {"quotedYieldBps": "1140"}, {"maturity": "2026-12-21"},
            {"maturity": "2027-12-14"}, {"period": "2026-12-14/2027-12-14"}, {"extra": 1},
        ):
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                review(self.revised(**edit), SIGNED)
