"""Gross buyer exposure and the evidence boundary of a guarantee claim."""

import unittest

from wse.atlas_exposure import exposure_summary, validate_exposure


SAMPLE = {
    "currency": "TWD",
    "advanceMinor": 70,
    "existingMinor": 30,
    "limitMinor": 100,
    "claimedGuaranteeMinor": 0,
    "guaranteeRef": None,
}


class ExposureReview(unittest.TestCase):
    def test_gross_comparison_uses_exact_minor_units(self):
        for advance, existing, limit, status, excess in (
            (0, 0, 0, "within", 0),
            (69, 30, 100, "within", 0),
            (70, 30, 100, "within", 0),
            (71, 30, 100, "exceeded", 1),
            (1, 2**54, 2**54, "exceeded", 1),
        ):
            with self.subTest(advance=advance, existing=existing):
                data = dict(SAMPLE, advanceMinor=advance, existingMinor=existing, limitMinor=limit)
                report = exposure_summary(data)
                self.assertEqual(report["grossMinor"], advance + existing)
                self.assertEqual(report["lowerBoundMinor"], advance + existing)
                self.assertEqual(report["limitStatus"], status)
                self.assertEqual(report["minimumExcessMinor"], excess)
                self.assertEqual(report["currency"], "TWD")

    def test_missing_exposure_only_supports_a_lower_bound(self):
        for advance, status, minimum in ((0, "unknown", 0), (100, "unknown", 0), (101, "exceeded", 1)):
            with self.subTest(advance=advance):
                report = exposure_summary(dict(SAMPLE, advanceMinor=advance, existingMinor=None))
                self.assertIsNone(report["grossMinor"])
                self.assertEqual(report["lowerBoundMinor"], advance)
                self.assertEqual(report["limitStatus"], status)
                self.assertEqual(report["minimumExcessMinor"], minimum)

    def test_missing_limit_never_becomes_zero_or_unlimited(self):
        for existing, gross in ((None, None), (0, 70), (30, 100)):
            with self.subTest(existing=existing):
                report = exposure_summary(dict(SAMPLE, existingMinor=existing, limitMinor=None))
                self.assertEqual(report["grossMinor"], gross)
                self.assertIsNone(report["minimumExcessMinor"])
                self.assertEqual(report["limitStatus"], "unknown")

    def test_parent_guarantee_never_offsets_the_exposure(self):
        data = dict(SAMPLE, advanceMinor=90, claimedGuaranteeMinor=500, guaranteeRef="Parent letter 2")
        before = data.copy()
        report = exposure_summary(data)
        self.assertEqual(report["grossMinor"], 120)
        self.assertEqual(report["minimumExcessMinor"], 20)
        self.assertEqual(report["limitStatus"], "exceeded")
        self.assertEqual(report["guaranteeCreditedMinor"], 0)
        self.assertEqual(report["claimedGuaranteeMinor"], 500)
        self.assertEqual(report["guaranteeRef"], "Parent letter 2")
        self.assertEqual(data, before)
        self.assertEqual(report, exposure_summary(dict(reversed(list(data.items())))))

    def test_rejects_missing_or_extra_fields_and_malformed_money(self):
        bad = [None, [], "TWD", dict(SAMPLE, fxRate=1), dict(SAMPLE, execute=True)]
        bad.extend({k: v for k, v in SAMPLE.items() if k != field} for field in SAMPLE)
        bad.extend(dict(SAMPLE, currency=x) for x in ("usd", "EUR ", "AB", "ＵＳＤ", 12, None))
        for field in ("advanceMinor", "existingMinor", "limitMinor", "claimedGuaranteeMinor"):
            bad.extend({**SAMPLE, field: x} for x in (-1, False, True, 0.0, "1", [1], {"EUR": 1}))
        bad.extend([dict(SAMPLE, advanceMinor=None), dict(SAMPLE, claimedGuaranteeMinor=None)])
        for data in bad:
            with self.subTest(data=data), self.assertRaises(ValueError):
                validate_exposure(data)

    def test_summary_revalidates_guarantee_references(self):
        for claim, ref in ((0, "stale"), (0, ""), (1, None), (1, ""), (1, " "), (1, "a\nb"), (1, 7)):
            with self.subTest(claim=claim, ref=ref), self.assertRaisesRegex(ValueError, "guaranteeRef"):
                exposure_summary(dict(SAMPLE, claimedGuaranteeMinor=claim, guaranteeRef=ref))
