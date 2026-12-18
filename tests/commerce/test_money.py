"""Reproducible money and chronology regressions. Inputs and prices are fictional."""
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from unittest import TestCase

from wse.commerce import compare, economics, evaluate, facility, facility_examples, schema
from wse.commerce.examples import document
from wse.commerce.library import case
from wse.commerce.profile import PAY
from wse.commerce.wire import MAX_INTEGER, canonical, decode


def flow(key, on, value, kind="outflow", basis="committed", known="2026-12-15"):
    return dict(id=key, on=on, recordedOn=known, kind=kind, basis=basis, amountMinor=value, source="register")


def review(p):
    # Give the numerical tests matching synthetic declarations before evaluating.
    return schema.report(evaluate(document(p, issue=p["asOf"])))


def nearest(value):
    return int(value.to_integral_value(rounding=ROUND_HALF_UP))


class Ceilings(TestCase):
    def test_known_face_never_implies_known_balance(self):
        for action in PAY:
            with self.subTest(action=action):
                p = case(action)
                p["terms"].update(faceMinor=2_000_000, paidMinor=None)
                r = review(p)
                c = r["calculations"]
                self.assertIn("invoice-balance", r["blocking"])
                self.assertFalse(any(r["permissions"].values()))
                self.assertEqual(c["ceilingComponents"]["face"], 2_000_000)
                self.assertIsNone(c["ceilingComponents"]["unpaid"])
                self.assertIsNone(c["maximumMinor"])
                self.assertLessEqual(c["upperBoundMinor"], 2_000_000)
                if action == "advance":
                    self.assertEqual(c["upperBoundMinor"], 2_000_000)
                    self.assertEqual(c["bindingLimits"], ["face"])

    def test_equality_stays_open_and_payment_reduces_exact_room(self):
        p = case("advance")
        p["terms"].update(faceMinor=3_500_000, paidMinor=None)
        r = review(p)
        self.assertIn("invoice-balance", r["open"])
        self.assertEqual(r["calculations"]["upperBoundMinor"], 3_500_000)
        self.assertIsNone(r["calculations"]["maximumMinor"])
        p["terms"]["paidMinor"] = 1
        prior = evaluate(p)
        self.assertIn("invoice", prior["open"])
        r = review(p)
        self.assertIn("invoice-balance", r["blocking"])
        self.assertEqual(r["calculations"]["maximumMinor"], 3_499_999)
        self.assertEqual(r["calculations"]["bindingLimits"], ["unpaid"])

    def test_best_available_bounds_explain_incomplete_amounts(self):
        p = case("advance")
        p["finance"].update(outstandingMinor=None, committedMinor=None)
        c = review(p)["calculations"]
        self.assertIsNone(c["maximumMinor"])
        self.assertEqual(c["ceilingComponents"]["grossUpperBound"], c["grossCapMinor"])
        p = case("shortfall")
        c = review(p)["calculations"]
        self.assertEqual(c["upperBoundMinor"], 3_499_999)
        self.assertIn("securityUpperBound", c["bindingLimits"])
        self.assertIsNone(c["maximumMinor"])

    def test_unidentified_reviewer_cannot_outrank_the_roster(self):
        p = case("advance")
        p["proposal"]["amountMinor"] = 5_000_001
        p["finance"].update(cashMinor=20_000_000, outstandingMinor=1_000_000)
        p["terms"].update(limitMinor=8_000_000, faceMinor=8_000_000, checker=None)
        r = review(p)
        self.assertIn("commitment-limit", r["blocking"])
        c = r["calculations"]
        self.assertEqual(c["upperBoundMinor"], 5_000_000)
        self.assertEqual(c["bindingLimits"], ["rosterUpperBound"])
        self.assertIsNone(c["ceilingComponents"]["reviewer"])
        self.assertIsNone(c["maximumMinor"])

    def test_factoring_limit_reopens_for_changed_debtor(self):
        p, q = case("factor"), case("factor")
        q["proposal"]["roles"]["buyer"] = "reseller"
        q["proposal"]["revision"] += 1
        pair = compare(p, q)
        self.assertIn("exposure", pair["current"]["open"])
        self.assertIn("capital-cap", {v["id"] for v in pair["reconsidered"]})
        self.assertNotIn("capital-cap", pair["retainedSupport"])


class CashLadder(TestCase):
    def test_missing_committed_receipt_only_affects_later_settlement_scenario(self):
        p = case("advance")
        p["finance"]["ladder"] = [
            flow("in", "2026-12-15", None, "receipt"),
            flow("other", "2026-12-15", 100, "receipt"),
            flow("out", "2026-12-16", 100),
        ]
        r = review(p)
        self.assertIn("capital-stress", r["blocking"])
        c = r["calculations"]
        a, b = c["ladder"]
        self.assertEqual(c["reserveCeilingMinor"], 3_499_900)
        self.assertIsNone(a["excludedReceiptsMinor"])
        self.assertEqual(a["ifPriorReceiptsSettleMinor"], 3_000_000)
        self.assertIsNone(b["ifPriorReceiptsSettleMinor"])
        self.assertEqual(b["exactAfterMinor"], 2_999_900)
        # Forecasts are excluded even from the committed-receipts scenario.
        p["finance"]["ladder"][0]["basis"] = "forecast"
        c = review(p)["calculations"]
        self.assertIsNone(c["ladder"][0]["excludedReceiptsMinor"])
        self.assertEqual(c["ladder"][1]["ifPriorReceiptsSettleMinor"], 3_000_000)
        self.assertEqual(c["gapAtLeastMinor"], 100)

    def test_intervening_obligations_and_endpoints(self):
        p = case("advance")
        p["actionDate"] = "2026-12-17"
        p["finance"]["ladder"] = [
            flow("before", "2026-12-14", 777),
            flow("in", "2026-12-15", 100, "receipt", "forecast"),
            flow("out", "2026-12-16", 100),
            flow("last", "2027-01-15", 1),
            flow("after", "2027-01-16", 999),
        ]
        r = review(p)
        self.assertIn("capital-stress", r["blocking"])
        c = r["calculations"]
        self.assertEqual(c["reserveCeilingMinor"], 3_499_899)
        self.assertEqual(c["outsideHorizon"], ["after", "before"])
        self.assertEqual([(x["day"], x["exactAfterMinor"]) for x in c["ladder"]],
                         [(-2, 6_500_000), (-1, 6_499_900), (0, 2_999_900), (29, 2_999_899)])
        self.assertEqual(c["ladder"][2]["ifPriorReceiptsSettleMinor"], 2_999_900)
        # The order of rows and an unavailable observation cannot alter this review.
        p["finance"]["ladder"].reverse()
        p["finance"]["ladder"].append(flow("late", "2026-12-16", 401, known="2026-12-16"))
        later = evaluate(p)
        self.assertEqual(c, later["calculations"])
        self.assertEqual(r["checks"], later["checks"])

    def test_unknown_intervening_cost_preserves_known_shortfall(self):
        p = case("advance")
        p["actionDate"] = "2026-12-17"
        p["finance"]["ladder"] = [flow("missing", "2026-12-15", None)]
        r = review(p)
        self.assertIn("capital-stress", r["open"])
        self.assertIsNone(r["calculations"]["reserveSatisfiedAtZero"])
        p["finance"]["ladder"].append(flow("known", "2026-12-16", 1))
        r = review(p)
        c = r["calculations"]
        self.assertEqual(c["upperBoundMinor"], 3_499_999)
        self.assertIn("capital-stress", r["blocking"])
        self.assertEqual(c["bindingLimits"], ["reserveUpperBound"])
        self.assertEqual(c["gapAtLeastMinor"], 1)
        self.assertIsNone(c["maximumMinor"])
        self.assertIsNone(c["reserveCeilingMinor"])
        self.assertIsNone(c["ladder"][-1]["exactAfterMinor"])
        self.assertEqual(c["ladder"][-1]["atMostAfterMinor"], 2_999_999)

    def test_integration_and_proposal_only_on_action_day(self):
        p = case("acquire")
        p["actionDate"] = "2026-12-16"
        p["terms"]["integrateMinor"] = 100
        p["finance"]["ladder"] = [flow("receipt", "2026-12-15", 100, "receipt")]
        a, b = review(p)["calculations"]["ladder"]
        self.assertEqual(a["knownCostMinor"], 8_500_000)
        self.assertEqual(a["exactAfterMinor"], 6_500_000)
        self.assertEqual(b["knownCostMinor"], 8_500_100)
        self.assertEqual(b["exactAfterMinor"], 2_999_900)
        self.assertEqual(b["ifPriorReceiptsSettleMinor"], 3_000_000)

    def test_full_ladder_and_late_observation(self):
        p = case("advance")
        start = date.fromisoformat(p["asOf"])
        p["actionDate"] = (start + timedelta(days=65)).isoformat()
        p["finance"]["ladder"] = [flow(f"f-{i}", (start + timedelta(days=i)).isoformat(), 1)
                                  for i in range(64)]
        c = review(p)["calculations"]
        self.assertEqual(len(c["ladder"]), 65)
        self.assertEqual(c["reserveCeilingMinor"], 3_499_936)
        p = case("advance")
        p["asOf"] = "2026-12-16"
        p["finance"]["ladder"] = [flow("late", p["actionDate"], 1, known=p["asOf"])]
        r = schema.report(evaluate(p))
        self.assertIn("capital-stress", r["blocking"])
        self.assertNotIn("capital-stress", r["historical"]["blocking"])


class ExactSensitivity(TestCase):
    def test_break_even_despite_rounded_components(self):
        p = case("advance")
        p["proposal"]["amountMinor"] = 3_499_903
        p["finance"]["metrics"].update(projectBps=665, alternativeBps=500, pdBps=300, lgdBps=5500)
        s = review(p)["calculations"]["sensitivity"]
        self.assertEqual([s[k] for k in ("assumedProjectBenefitMinor", "opportunityCostMinor",
                                        "incrementalLossMinor")], [232_744, 174_995, 57_748])
        self.assertEqual(s["incrementalBeforeRiskMinor"], 57_748)
        self.assertEqual(s["afterIllustrativeLossMinor"], 0)

    def test_decimal_crosscheck_signed_amounts_and_ties(self):
        # Decimal reference uses annual inputs so all divisions terminate exactly.
        p = case("advance")
        m = p["finance"]["metrics"]
        base = dict(grossMinor=7_000_000, uncoveredDays=1)
        for amount in (1, 2, 50, 3_499_903, 10**12 - 1):
            p["proposal"]["amountMinor"] = amount
            for project in (-10_000, -5_000, 0, 665, 5000, 50_000):
                for alternative in (0, 500, 5000):
                    for pd, lgd in ((0, 0), (300, 5500), (5000, 10_000)):
                        m.update(projectBps=project, alternativeBps=alternative, pdBps=pd, lgdBps=lgd)
                        out = economics._metrics(p, base)
                        net = Decimal(amount) * (project - alternative) / 10_000
                        loss = Decimal(amount) * pd * lgd / 10**8
                        self.assertEqual(out["incrementalBeforeRiskMinor"], nearest(net))
                        self.assertEqual(out["afterIllustrativeLossMinor"], nearest(net - loss))
        m["pdBps"] = None
        self.assertIsNone(economics._metrics(p, base)["afterIllustrativeLossMinor"])
        m.update(pdBps=100, valuationDays=180)
        s = economics._metrics(p, base)
        self.assertIsNone(s["incrementalLossMinor"])
        self.assertIsNone(s["afterIllustrativeLossMinor"])
        self.assertIsNotNone(s["incrementalBeforeRiskMinor"])

    def test_negative_carry_distinguishes_net_from_gross(self):
        p = case("reserve")
        m = p["finance"]["metrics"]
        m.update(stockCostMinor=22_000_000, purchaseCommitmentMinor=100_000, carryBps=-500, carryDays=365)
        s = review(p)["calculations"]["strandingScenario"]
        self.assertEqual(s["carryMinor"], -1_100_000)
        self.assertEqual(s["exitWithCarryMinor"], 12_125_000)
        self.assertEqual(s["grossCashIfPerformanceRequiredMinor"], 100_000)
        self.assertEqual(economics.exit_cash(p), 25_000)
        m["carryDays"] = None
        self.assertIsNone(economics.stranded(p)["grossCashIfPerformanceRequiredMinor"])
        self.assertIsNone(economics.exit_cash(p))

    def test_half_cent_carry_and_exit_charge_in_linked_review(self):
        bundle = facility_examples.fixture("restored")
        p = bundle["packets"]["export"]
        p["finance"]["metrics"].update(stockCostMinor=1, purchaseCommitmentMinor=1, carryBps=5000,
                                        carryDays=365, resaleBps=5000, cancelBps=5000)
        s = economics.stranded(p)
        self.assertEqual([s[k] for k in ("strandedStockMinor", "carryMinor", "negotiatedExitCostMinor")],
                         [1, 1, 1])
        self.assertEqual(s["exitWithCarryMinor"], 2)
        self.assertEqual(s["grossCashIfPerformanceRequiredMinor"], 2)
        self.assertEqual(economics.exit_cash(p), 1)
        self.assertIsNone(facility.review(bundle)["conditionalExitCashMinor"])
        b = bundle["review"]
        b["subject"] = facility.common_basis(bundle["packets"], bundle["pool"], b)
        self.assertEqual(facility.review(bundle)["conditionalExitCashMinor"], 1)

    def test_wire_boundary_keeps_exact_minor_units(self):
        for total in (MAX_INTEGER - 1, MAX_INTEGER, MAX_INTEGER + 1, 10_000 * (10**12 - 1) + 70_000,
                      36_501 * 10**12):
            with self.subTest(total=total):
                p = case("advance")
                days = min(36_500, total // 10**12)
                p["finance"].update(stockDays=0, restoreDays=days)
                p["finance"]["metrics"].update(downtimeDayMinor=10**12, replaceMinor=total - days * 10**12)
                r = review(p)
                s = r["calculations"]["sensitivity"]
                value = s["interruptionWithReplacementMinor"]
                self.assertIs(type(value), int if total <= MAX_INTEGER else str)
                self.assertEqual(int(value), total)
                self.assertEqual(decode(canonical(r)), r)
                self.assertIn("capital-recovery", r["blocking"])
                self.assertFalse(any(r["permissions"].values()))
        p["finance"]["metrics"]["replaceMinor"] = None
        self.assertIsNone(review(p)["calculations"]["sensitivity"]["interruptionWithReplacementMinor"])
