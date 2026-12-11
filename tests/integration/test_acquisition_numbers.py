"""Check exact amount, lookback and precision boundaries before Lean evaluation."""

from unittest import TestCase

from wse.acquisition_numbers import thresholds


ZERO_HISTORY = {"appraisal": "0", "approval": "0", "disclosure": "0"}


def transaction(amount, *, asset="operating-equipment", counterparty=ZERO_HISTORY, project=None):
    return {
        "amountTwd": amount,
        "assetKind": asset,
        "history": {"sameCounterpartyTwd": counterparty, "sameProjectTwd": project},
    }


class AcquisitionNumbersTests(TestCase):
    def test_exact_fixed_thresholds_are_inclusive(self):
        for amount_before, amount_at, key in (
            ("299999999", "300000000", "tw.acquire.approval.fixed300m"),
            ("999999999", "1000000000", "tw.acquire.appraisal.fixed1b"),
        ):
            with self.subTest(key=key):
                self.assertEqual(thresholds(transaction(amount_before), {})[0][key], "no")
                self.assertEqual(thresholds(transaction(amount_at), {})[0][key], "yes")

    def test_ratios_use_exact_integer_comparison(self):
        denominators = {
            "paidInCapital": {"valueTwd": "1000000000"},
            "totalAssets": {"valueTwd": "2000000000"},
        }
        for key in ("tw.acquire.approval.capital20", "tw.acquire.appraisal.assets10"):
            with self.subTest(key=key):
                self.assertEqual(thresholds(transaction("199999999"), denominators)[0][key], "no")
                self.assertEqual(thresholds(transaction("200000000"), denominators)[0][key], "yes")

    def test_rounding_interval_can_straddle_the_inclusive_boundary(self):
        denominators = {"paidInCapital": {"valueTwd": "1000000000", "precisionTwd": 1}}
        key = "tw.acquire.approval.capital20"
        self.assertEqual(thresholds(transaction("199999999"), denominators)[0][key], "no")
        facts, rows = thresholds(transaction("200000000"), denominators)
        self.assertEqual(facts[key], "unknown")
        result = next(row for row in rows if row["id"] == key)
        self.assertEqual(result["reason"], "reported-precision-straddles-threshold")
        self.assertEqual(result["comparison"]["denominatorInterval"]["minimumNumeratorTwd"], "1999999999")
        self.assertEqual(result["comparison"]["denominatorInterval"]["maximumNumeratorTwd"], "2000000001")
        self.assertEqual(thresholds(transaction("200000001"), denominators)[0][key], "yes")

    def test_lookback_groups_are_separate_and_exclusions_are_category_specific(self):
        facts, rows = thresholds(transaction(
            "250000000",
            asset="real-property",
            counterparty={"appraisal": "29000000", "approval": "61000000", "disclosure": "0"},
            project={"appraisal": "30000000", "approval": "0", "disclosure": "61000000"},
        ), {})
        self.assertEqual(facts["tw.acquire.appraisal.fixed300m"], "no")
        self.assertEqual(facts["tw.acquire.approval.fixed300m"], "yes")
        self.assertEqual(facts["tw.acquire.disclosure.fixed300m"], "yes")
        row = next(row for row in rows if row["id"] == "tw.acquire.appraisal.fixed300m")
        self.assertEqual(row["basis"]["maximumAmountTwd"], "280000000")
        self.assertEqual(
            [lane["includingCurrentTwd"] for lane in row["basis"]["historyLanes"]],
            ["279000000", "280000000"],
        )

    def test_missing_history_cannot_displace_a_known_trigger(self):
        fields = dict(asset="real-property", counterparty=None, project=None)
        under, _ = thresholds(transaction("299999999", **fields), {})
        meets, _ = thresholds(transaction("300000000", **fields), {})
        self.assertEqual(under["tw.acquire.approval.fixed300m"], "unknown")
        self.assertEqual(meets["tw.acquire.approval.fixed300m"], "yes")
        self.assertEqual(meets["tw.acquire.approval.capital20"], "unknown")
        self.assertEqual(meets["tw.acquire.appraisal.fixed1b"], "unknown")

    def test_equipment_has_no_real_property_lookback_lane(self):
        facts, rows = thresholds(transaction(
            "250000000", project={"appraisal": "100000000", "approval": "100000000", "disclosure": "100000000"},
        ), {})
        self.assertEqual(facts["tw.acquire.approval.fixed300m"], "no")
        row = next(row for row in rows if row["id"] == "tw.acquire.approval.fixed300m")
        self.assertEqual([lane["id"] for lane in row["basis"]["historyLanes"]], ["sameCounterpartyTwd"])

    def test_inputs_reject_noncanonical_or_nonpositive_amounts(self):
        for invalid in (300000000, "0", "0300000000", "300000000.0", "-300000000", "３００００００００"):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    thresholds(transaction(invalid), {})
