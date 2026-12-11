"""Keep valid unreviewed dates from creating simulated statutory events."""

import unittest

from wse.taiwan import assess


class AcquisitionEditionWindowTests(unittest.TestCase):
    def test_extreme_valid_dates_remain_unreviewed_without_fabricated_occurrence(self):
        for date in ("0001-01-01", "9999-12-31"):
            with self.subTest(date=date):
                result = assess("umc", "related-party-acquisition", {"variant": "equipment-aggregated", "actionDate": date})
                self.assertEqual(result["status"], "review-required")
                self.assertTrue(result["coverageGaps"])
                self.assertNotIn("occurrence", result["evidence"]["acquisition"]["timeline"])
                self.assertIsNone(result["evidence"]["acquisition"]["lookback"]["entries"])
