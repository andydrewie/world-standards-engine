"""Declared route arithmetic and missing-data boundaries for the chain review."""

from copy import deepcopy
from decimal import localcontext
from fractions import Fraction
import unittest

from wse.freight import EXAMPLE, compare


class FreightTests(unittest.TestCase):
    def test_frozen_illustration_and_reverse(self):
        # Hand totals in research/chain/acceptance.md include both road legs.
        d = deepcopy(EXAMPLE)
        self.assertEqual(compare(d), dict(currentKg="220", proposalKg="4810", deltaKg="4590",
                                          deltaCost="4500", daysSaved=20))
        self.assertEqual(d, EXAMPLE)
        d["current"], d["proposal"] = d["proposal"], d["current"]
        self.assertEqual(compare(d), dict(currentKg="4810", proposalKg="220", deltaKg="-4590",
                                          deltaCost="-4500", daysSaved=-20))

    def test_unknown_leg_affects_only_its_total_and_emissions_delta(self):
        d = deepcopy(EXAMPLE)
        d["proposal"]["legs"][1]["intensity"] = None
        self.assertEqual(compare(d), dict(currentKg="220", proposalKg=None, deltaKg=None,
                                          deltaCost="4500", daysSaved=20))
        d["current"]["legs"][0]["intensity"] = None
        self.assertIsNone(compare(d)["currentKg"])
        # A missing factor must not bypass validation of the remaining legs.
        d["current"]["legs"][-1]["km"] = "0"
        with self.assertRaises(ValueError):
            compare(d)

    def test_zero_is_an_explicit_input_and_mass_includes_packaging(self):
        d = deepcopy(EXAMPLE)
        d.update(currency="TWD", massKg="250.50")
        d["proposal"].update(days=0, cost="0.0", legs=[dict(mode="rail", km="1", intensity="0")])
        self.assertEqual(compare(d), dict(currentKg="55.11", proposalKg="0", deltaKg="-55.11",
                                          deltaCost="-900", daysSaved=24))

    def test_uk_bound_factor_sensitivity(self):
        # DESNZ 2026 v1. Cell locators and assumed leg scope in research/chain/freight.md.
        d = deepcopy(EXAMPLE)
        road = dict(mode="road", km="100", intensity="127.15")
        d["basis"] = "UK 2026 freight plus well-to-tank including aviation RF"
        d["current"]["legs"] = [dict(mode="sea", km="10000", intensity="15.53"), road]
        d["proposal"]["legs"] = [dict(mode="air", km="8000", intensity="1034.55"), road]
        self.assertEqual(compare(d), dict(currentKg="168.015", proposalKg="8289.115",
                                          deltaKg="8121.1", deltaCost="4500", daysSaved=20))
        d["basis"] = "UK 2026 freight plus well-to-tank excluding aviation RF"
        d["proposal"]["legs"][0]["intensity"] = "666.46"
        self.assertEqual(compare(d)["deltaKg"], "5176.38")

    def test_exact_across_full_bounds_under_low_ambient_precision(self):
        d = deepcopy(EXAMPLE)
        x = "9999999999999999.999999"
        y = "0.000001"
        d["massKg"] = x
        d["current"].update(cost=x, legs=[dict(mode="air", km=x, intensity=x)] * 64)
        d["proposal"].update(cost=y, legs=[dict(mode="sea", km=y, intensity=y)])
        with localcontext() as context:
            context.prec = 4
            r = compare(d)
        expected = (Fraction(x)*Fraction(y)**2 - 64*Fraction(x)**3) / 1_000_000
        self.assertEqual(Fraction(r["deltaKg"]), expected)
        self.assertEqual(r["deltaCost"], "-9999999999999999.999998")
        d["massKg"] = y
        self.assertEqual(compare(d)["proposalKg"], "0.000000000000000000000001")

    def test_bad_inputs_raise_localized_errors(self):
        bad = [
            ("massKg", None), ("massKg", "0.00"), ("massKg", "1e3"), ("massKg", " 1"),
            ("massKg", "1.0000001"), ("massKg", "9"*17), ("massKg", 12.34),
            ("basis", ""), ("basis", "   "), ("basis", "a\nb"), ("currency", "EUR"),
            ("current", None), ("proposal.cost", "-0.01"), ("current.cost", True),
            ("current.days", 1.5), ("proposal.days", False), ("current.days", -1),
            ("current.days", 2**53), ("proposal.legs", []), ("current.legs", {}),
            ("proposal.legs", EXAMPLE["proposal"]["legs"] * 22),
            ("leg.mode", "bike"), ("leg.km", "0"), ("leg.intensity", "NaN"),
            ("leg.intensity", -1), ("leg.intensity", "∞"), ("leg.intensity", "０"),
            ("leg.intensity", "1.2\n"), ("leg.intensity", "-1"), ("leg.intensity", ""),
            ("leg.extra", True), ("proposal.extra", False), ("extra", False),
        ]
        for field, value in bad:
            d = deepcopy(EXAMPLE)
            owner, _, key = field.rpartition(".")
            obj = d["proposal"]["legs"][0] if owner == "leg" else d[owner] if owner else d
            obj[key] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, r"[A-Za-z].*請"):
                compare(d)
        d = deepcopy(EXAMPLE)
        del d["proposal"]["legs"][0]["intensity"]
        with self.assertRaises(ValueError):
            compare(d)
