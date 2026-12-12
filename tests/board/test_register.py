"""Cross-lane checks for the selected historical evidence, separate from prospective decisions."""
from datetime import date
import json
from pathlib import Path
import re
import unittest

BASE = Path(__file__).resolve().parents[2] / "research/board/incidents"


class HistoricalRecords(unittest.TestCase):
    def test_source_coverage_and_selection(self):
        index = (BASE / "README.md").read_text(encoding="utf-8")
        for path in re.findall(r"\]\(([^)#]+)\)", index):
            if not path.startswith("https://"):
                self.assertTrue((BASE / path).is_file(), path)
        records, orders = set(), set()
        for path in BASE.glob("*.json"):
            for row in json.loads(path.read_text(encoding="utf-8")):
                key = row["id"]
                with self.subTest(record=key):
                    self.assertNotIn(key, records)
                    records.add(key)
                    self.assertEqual(index.count(f"`{key}`"), 1)
                    if row["order"] is not None:
                        # An equal amount across different orders can be legitimate.
                        order = (row["jurisdiction"], row["order"])
                        self.assertNotIn(order, orders)
                        orders.add(order)
                    for field in ("title", "finding", "intervention", "limit"):
                        english, chinese = row[field]
                        self.assertRegex(english, "[A-Za-z]")
                        self.assertRegex(chinese, "[一-鿿]")
                    for field in ("entity", "relationship", "agency", "edition", "before", "private",
                                  "later", "reconstruction", "prerequisite", "evidence", "current", "sources"):
                        self.assertTrue(row[field], field)
                    for field in ("conduct", "decision", "publication", "penaltyDate", "appeal", "reversal",
                                  "payment", "remediation", "statutoryExposure", "remediationCost",
                                  "forecastLoss", "demonstratedAvoidedLoss"):
                        self.assertIn(field, row)
                    if row["publication"] and row["penaltyDate"]:
                        self.assertGreaterEqual(date.fromisoformat(row["publication"]),
                                                date.fromisoformat(row["penaltyDate"]))
                    if row["penalty"]["amount"] is not None:
                        self.assertTrue(row["penalty"]["currency"])
                    if row["statutoryExposure"] is not None:
                        exposure = row["statutoryExposure"]
                        self.assertTrue(exposure["condition"])
                        self.assertLessEqual(exposure["low"], exposure["high"])
                    for source in row["sources"]:
                        self.assertTrue(source["url"].startswith("https://"))
                        self.assertTrue(source["locator"] and source["rights"])
                        self.assertRegex(source["sha256"], r"^[0-9a-f]{64}$")
                        date.fromisoformat(source["retrieved"])

        # Keep the original six leads and the additional proceedings, including the reversal.
        original = {
            "env-mailiao", "env-ash-reversed", "env-ash-followup", "env-steel", "env-sampling",
            "bank-fubon-2012", "bank-ctbc-2026", "bank-cathay-2022", "bank-cathay-2025",
            "labor-tsmc-month", "labor-tsmc-park", "labor-tsmc-18b", "labor-tsmc-valve",
            "labor-umc-rest", "labor-wistron-day", "labor-cht-consent", "rights-umc",
        }
        self.assertTrue(original <= records, original - records)
