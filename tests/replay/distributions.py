"""Pinned TWSE observations and synthetic challenges to the reconciliation."""
from collections import Counter
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from wse.distributions import SNAPSHOT, _evaluate, distributions
from wse.records import ROOT, load


class Distributions(unittest.TestCase):
    def setUp(self):
        self.entries = distributions()
        self.snapshot = load(SNAPSHOT)
        self.issuers = {r["code"]: r for r in load(ROOT / "research/board/entities.json")}

    def test_denominators_periods_and_dates(self):
        ordinary = Counter(r["code"] for r in self.entries)
        self.assertEqual(set(ordinary), set(self.issuers))
        self.assertEqual(len(ordinary), 20)
        self.assertEqual(len(self.entries), 25)
        self.assertEqual({k: v for k, v in ordinary.items() if v > 1}, {"2330": 4, "2382": 2, "2454": 2})
        self.assertEqual(Counter(r["stage"] for r in self.entries), {"董事會決議": 14, "股東會確認": 11})
        tsmc = next(r for r in self.entries if r["boardDate"] == "2026-11-10")
        self.assertEqual(tsmc["code"], "2330")
        self.assertEqual(tsmc["period"], "2026 第3季 (2026-07-01 – 2026-09-30)")
        self.assertEqual(tsmc["cash"], 233_391_284_730)
        self.assertIsNone(tsmc["shareholderDate"])
        self.assertEqual(tsmc["receipt"]["tableDate"], "2026-12-11")
        self.assertEqual(tsmc["receipt"]["knownBy"], "2026-12-12")
        self.assertEqual(tsmc["receipt"]["rowIndex"], 330)
        self.assertEqual([(r["code"], r["boardDate"]) for r in self.entries if r["cash"] == 0],
                         [("2382", "2026-08-13")])

    def test_nine_class_rows_and_capital_source_explain_five_initial_differences(self):
        differences = {r["code"]: r for r in self.entries if r["residual"] != 0}
        self.assertEqual({code: r["classCash"] for code, r in differences.items()}, {
            "1101": {"1101B": 405_250_000},
            "2002": {"2002A": 53_575_199},
            "2881": {"2881A": 1_649_250_000, "2881B": 1_714_886_961, "2881C": 599_994_000},
            "2882": {"2882A": 2_104_915_800, "2882B": 1_596_460_274},
            "2891": {"2891B": 931_990_680, "2891C": 319_987_200},
        })
        tcc = differences["1101"]
        self.assertEqual(tcc["shareholderDate"], "2026-05-22")
        self.assertEqual(tcc["residual"], -5_589_295_394)
        self.assertEqual(tcc["adjusted"], -5_994_545_394)
        self.assertEqual(tcc["impliedCapitalCash"], 5_994_545_394)
        self.assertEqual(sum(len(r["classCash"]) for r in self.entries), 9)
        for r in self.entries:
            self.assertEqual(set(r["receipt"]["classRows"]), set(r["classCash"]))
            self.assertEqual(r["finalResidual"], 0)
            self.assertEqual(r["shares"], 0)

    def test_counterexample_one_dollar_change_reopens_only_one_decision(self):
        self.snapshot["rows"][1]["values"][17] = "405250001"
        changed = _evaluate(self.snapshot, self.issuers)
        self.assertEqual(changed[0]["finalResidual"], -1)
        self.assertEqual(changed[1:], self.entries[1:])

    def test_mixed_capital_source_and_missing_are_not_zero(self):
        self.snapshot["rows"][0]["values"][14] = "0.10"
        changed = _evaluate(self.snapshot, self.issuers)
        self.assertIsNone(changed[0]["impliedCapitalCash"])
        self.assertIsNone(changed[0]["finalResidual"])
        self.snapshot["rows"][0]["values"][17] = ""
        with self.assertRaisesRegex(ValueError, "amount"):
            _evaluate(self.snapshot, self.issuers)

    def test_conflicting_class_or_scope_cannot_be_netted(self):
        for field, value in ((2, "台泥"), (6, "1130101~1131231"), (8, "1150312"),
                             (9, "1150523"), (12, "15455807488"), (16, "0.01")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                snapshot = load(SNAPSHOT)
                snapshot["rows"][1]["values"][field] = value
                _evaluate(snapshot, self.issuers)

    def test_withdrawn_duplicate_or_changed_source_needs_review(self):
        for replacement in ([], [self.snapshot["rows"][1]] * 2):
            with self.assertRaises(ValueError):
                snapshot = load(SNAPSHOT)
                snapshot["rows"][1:2] = replacement
                _evaluate(snapshot, self.issuers)
        with self.assertRaisesRegex(ValueError, "Different original"):
            distributions(original=SNAPSHOT)


if __name__ == "__main__":
    unittest.main()
