"""Exact, conditional economics on already-dated fictitious journals."""
from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from itertools import product
import json
from unittest import TestCase
from unittest.mock import patch

from research.commerce.option import check
from wse.commerce import intervention, ledger, option, scenarios, wire


def holds(rule, threshold, amount):
    if rule == "always":
        return True
    if rule == "never":
        return False
    if rule == "at-least":
        return amount >= threshold
    if rule == "at-most":
        return amount <= threshold
    raise AssertionError(rule)


class Arithmetic(TestCase):
    def test_integer_boundaries_by_enumeration(self):
        for before, after, cost, high in product((False, True), (False, True), range(-9, 10), range(10)):
            r = option._switch(before, after, cost, high)
            values, winning = [], []
            for g in range(high + 1):
                baseline = g if before else 0
                alternative = g if after else 0
                net = alternative - baseline - cost
                values.append(net)
                if net > 0:
                    winning.append(g)
                self.assertEqual(net >= 0, holds(r["breakEvenRule"], r["breakEvenMinor"], g))
            self.assertEqual([min(values), max(values)], r["netRangeMinor"])
            self.assertEqual(max(values) >= 0, r["canBreakEvenWithinRange"])
            self.assertEqual([min(winning), max(winning)] if winning else None,
                             r["profitableStakeRangeMinor"])
            self.assertEqual(values[0], r["netIfNoRemedyMinor"])
            self.assertEqual(values[-1], r["netIfEffectiveMinor"])

    def test_daily_cost_and_fee_boundaries_by_enumeration(self):
        for extra, cost in product(range(-5, 6), range(-12, 13)):
            rule, bound = option._daily_limit(extra, cost)
            for price in range(16):
                net = -cost - extra * price
                self.assertEqual(net >= 0, holds(rule, bound, price))
                for fee in (0, 6, 13):
                    cap = option._fee_limit(net - fee, fee)
                    if cap is None:
                        self.assertLess(net, 0)
                    else:
                        self.assertEqual(net - cap, 0)
                        self.assertEqual(net - (cap + 1), -1)

    def test_multiple_clocks_are_not_summed(self):
        d = option._comparison_clock({"x": "2025-07-09", "y": "2025-07-09"},
                                     {"x": "2025-07-08", "y": "2025-07-06"})
        self.assertEqual([1, 3], d["distinctLeadsDays"])
        self.assertIsNone(d["sameRecordLeadDays"])


class Records(TestCase):
    def test_frozen_outputs(self):
        self.assertEqual(check.FIRST_HASH, check.digest(check.FIRST))
        archive = json.loads(check.FIRST.read_bytes())["result"]
        current = check.evaluate()
        self.assertEqual([], current["failed"])
        self.assertEqual(16 * 12, current["cases"] * current["fieldsPerRow"])
        self.assertEqual(archive, current)

    def test_defaults_fees_and_permission_intervals(self):
        # Selecting the earliest active grant can be billed exactly at its first use only
        # because no later channel can restart an observation in these frozen materials.
        for scene in scenarios.SCENES:
            for e in scenarios.synthetic(scene)["entries"]:
                grants = {}
                for g in e["grants"]:
                    self.assertIsNone(g["revoked"])
                    self.assertEqual(g["until"], grants.setdefault(g["reader"], g["until"]))
        r = option.summary("receipt", "2025-06-08")
        settings = option._settings()["default"]
        for key, value in settings.items():
            self.assertEqual(value, r.get(key, r["assumptions"].get(key)))
        self.assertEqual(23000, r["conditions"]["D"]["costMinor"])
        self.assertEqual(15000, r["conditions"]["C"]["costMinor"])
        self.assertEqual(0, r["conditions"]["A"]["costMinor"])
        self.assertIsNone(r["comparison"]["sameRecordLeadDays"])
        self.assertEqual(1, r["comparison"]["additionalRecords"])
        self.assertEqual(23000, r["comparison"]["breakEvenMinor"])
        self.assertEqual(-23000, r["comparison"]["netIfNoRemedyMinor"])
        self.assertEqual(9_977_000, r["comparison"]["netIfEffectiveMinor"])
        self.assertEqual([23001, 10_000_000], r["comparison"]["profitableStakeRangeMinor"])
        self.assertEqual(0, r["comparison"]["extraUnreadyDays"])

    def test_no_earlier_foreknowledge(self):
        def without_names(scene, when):
            r = option.summary(scene, when)
            return {k: v for k,v in r.items() if k not in ("scene", "digest")}

        self.assertEqual(without_names("receipt", "2025-06-09"), without_names("clerical", "2025-06-09"))
        self.assertEqual(without_names("clean", "2025-06-10"), without_names("unreported", "2025-06-10"))
        with patch.object(scenarios, "experiment", wraps=scenarios.experiment) as trial:
            r = option.summary("receipt", "2025-06-05")
            self.assertTrue(trial.called)
            self.assertTrue(all(call.args[1] <= "2025-06-05" for call in trial.call_args_list))
            self.assertEqual("before-deadline", r["comparison"]["status"])
            self.assertEqual([], r["sensitivity"])
            self.assertIsNone(r["comparison"]["netIfEffectiveMinor"])
            self.assertIsNone(r["conditions"]["C"]["firstSignalOn"])
            self.assertIsNone(r["conditions"]["D"]["unreadyDays"])

    def test_withdrawal_and_correction(self):
        corrected = option.summary("clerical", "2025-06-10")
        expired = option.summary("withdrawal", "2025-06-10")
        for r in (corrected, expired):
            view = r["conditions"]["D"]
            self.assertEqual(23000, view["costMinor"])
            self.assertEqual(0, view["activeFileCostMinor"])
            self.assertIsNone(view["firstSignalOn"])
            self.assertFalse(r["comparison"]["candidateTimely"])
            self.assertEqual(-23000, r["comparison"]["netIfEffectiveMinor"])
            self.assertEqual(-423000, r["comparison"]["netIfLegitimateMinor"])
            for old in ("OtherDepot", "yard-count", "2025-06-04", "receiving-audit"):
                self.assertNotIn(old, json.dumps(r))
        self.assertEqual(["restriction"], expired["conditions"]["D"]["blocking"])
        self.assertEqual([], corrected["conditions"]["D"]["blocking"])
        self.assertTrue(expired["comparison"]["censored"])
        self.assertFalse(corrected["comparison"]["censored"])

    def test_access_and_time_alone(self):
        r = option.summary("receipt", "2025-06-08", baseline="C", baseline_days=2, review_days=2)
        self.assertEqual(3, r["comparison"]["sameRecordLeadDays"])
        self.assertEqual(0, r["comparison"]["additionalRecords"])
        self.assertEqual([0, 0, 1, 1, 1, 0], [v["timelyDifference"] for v in r["matchedLagSensitivity"]])
        self.assertEqual([1, 1, 1, 1, 1, 0], [v["timelyDifference"] for v in r["sensitivity"]])
        self.assertEqual(9_992_000, r["comparison"]["totalFeeLimitsMinor"]["effective"])
        self.assertIsNone(r["comparison"]["totalFeeLimitsMinor"]["noRemedy"])
        self.assertEqual(9_992_000, r["comparison"]["netIfEffectiveMinor"])
        for fee, expected in ((9_991_999, 1), (9_992_000, 0), (9_992_001, -1)):
            alt = option.summary("receipt", "2025-06-08", baseline="C", baseline_days=2,
                                 review_days=2, extra_fee_minor=fee)
            self.assertEqual(expected, alt["comparison"]["netIfEffectiveMinor"])
            self.assertEqual(r["conditions"], alt["conditions"])
            self.assertEqual(r["comparison"]["totalFeeLimitsMinor"], alt["comparison"]["totalFeeLimitsMinor"])

    def test_legitimate_stress_and_censoring(self):
        for scene in ("missing", "circular"):
            r = option.summary(scene, "2025-06-10", candidate="C")
            c = r["comparison"]
            self.assertTrue(c["censored"])
            self.assertEqual(-2, c["extraUnreadyDays"])
            self.assertEqual(-15000, c["netIfNoRemedyMinor"])
            self.assertEqual(385000, c["netIfLegitimateMinor"])
            self.assertEqual("at-least", c["legitimateDailyRule"])
            self.assertEqual(7500, c["legitimateDailyBoundMinor"])
            self.assertEqual(385000, c["totalFeeLimitsMinor"]["legitimate"])
            self.assertFalse(c["candidateTimely"])
        for daily, expected in ((7499, -2), (7500, 0), (7501, 2)):
            c = option.summary("missing", "2025-06-10", candidate="C",
                               daily_cost_minor=daily)["comparison"]
            self.assertEqual(expected, c["netIfLegitimateMinor"])

    def test_watch_reopens_and_no_imputed_valuation(self):
        r = option.summary("instruction", "2025-04-11")
        for name in "ACD":
            self.assertEqual("2025-04-09", r["conditions"][name]["firstSignalOn"])
            self.assertEqual({"permission","restriction"}, set(r["conditions"][name]["open"]))
        self.assertIsNone(r["conditions"]["B"]["firstSignalOn"])
        self.assertEqual(0, r["comparison"]["sameRecordLeadDays"])
        self.assertEqual(0, r["comparison"]["netIfEffectiveMinor"])
        for scene, args in (("valuation", {}), ("receipt", {"baseline": "B"}), ("clean", {"candidate": "B"})):
            r = option.summary(scene, "2025-06-10", **args)
            self.assertEqual("valuation-missing", r["comparison"]["status"])
            self.assertIsNone(r["comparison"]["netIfEffectiveMinor"])
            self.assertIsNone(r["comparison"]["netIfLegitimateMinor"])
            self.assertEqual([], r["matchedLagSensitivity"])
            self.assertIsNone(r["conditions"]["B"]["exposureMinor"])
        for role in intervention.ACTORS[1:]:
            r = option.summary("receipt", "2025-06-08", actor=role)
            self.assertEqual("role-unpriced", r["comparison"]["status"])
            self.assertIsNone(r["comparison"]["netIfNoRemedyMinor"])
            self.assertIsNone(r["comparison"]["incrementalCostMinor"])

    def test_cap_no_authority_and_no_poisoned_history(self):
        a = option.summary("tenant", "2026-12-15", stake_minor=10**12, daily_cost_minor=10**12)
        self.assertEqual(320_000_000, a["capital"]["unreleasedMinor"])
        self.assertEqual(120_000_000, a["comparison"]["testedStakeMinor"])
        self.assertEqual(7 * 10**12, a["comparison"]["delayCostMinor"])
        self.assertIsNone(a["capital"]["verifiedAvoidableMinor"])
        self.assertEqual(10, a["comparison"]["sameRecordLeadDays"])
        self.assertIsNone(a["comparison"]["actualBenefitMinor"])
        self.assertFalse(a["assumptions"]["externalInputsAuthenticated"])
        self.assertFalse(a["assumptions"]["amendmentRightEstablished"])
        self.assertFalse(any(a["permissions"].values()))
        self.assertTrue(all(item["sameFileAgreement"] for item in a["conditions"].values()))
        digest = a["digest"]
        self.assertEqual(digest, wire.sha({k: v for k,v in a.items() if k!="digest"}))
        a["permissions"]["release"] = True
        a["conditions"]["D"]["costMinor"] = 0
        a["limits"]["en"].clear()
        b = option.summary("tenant", "2026-12-15", stake_minor=10**12, daily_cost_minor=10**12)
        self.assertEqual(digest, b["digest"])
        self.assertEqual(ledger.DENIED, b["permissions"])
        self.assertEqual(23000, b["conditions"]["D"]["costMinor"])

    def test_input_and_integrity_guards(self):
        for arg in ("review_days", "baseline_days", "daily_cost_minor", "stake_minor", "extra_fee_minor"):
            for value in (-1, 0.1, True, 10**12+1, "0"):
                with self.assertRaises(ValueError):
                    option.summary("receipt", **{arg: value})
        for args in (dict(scene="issuer"), dict(scene="receipt", as_of="2025-06-01"),
                     dict(scene="receipt", as_of="2025-06-11"), dict(scene="receipt", as_of=""),
                     dict(scene="receipt", baseline="B1"), dict(scene="receipt", candidate=None),
                     dict(scene="receipt", actor="somebody"), dict(scene="receipt", review_days=367)):
            with self.assertRaises(ValueError):
                option.summary(**args)
        for attr in ("SETTINGS_HASH", "JOURNAL_HASH"):
            with patch.object(option, attr, "0"*64), self.assertRaises(ValueError):
                option.summary("receipt")
        with patch.object(scenarios, "experiment", return_value={"matched": False}), self.assertRaises(ValueError):
            option.summary("receipt")

    def test_command(self):
        args = ["option", "receipt", "--as-of", "2025-06-08", "--baseline", "C",
                "--review-days", "2", "--baseline-days", "2"]
        for flag, needle in (("--json", '"breakEvenMinor": 8000'), ("--zh", "損益兩平所需金額 至少 USD 80.00")):
            stream = StringIO()
            with patch("sys.argv", [*args, flag]), redirect_stdout(stream):
                option.main()
            self.assertIn(needle, stream.getvalue())
        with patch("sys.argv", [*args,"--stake-minor","-1"]), redirect_stderr(StringIO()), self.assertRaises(SystemExit):
            option.main()
