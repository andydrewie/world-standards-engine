"""Synthetic benchmark independent of WSE's decision classifier."""
from hashlib import sha256
import json
from pathlib import Path
import unittest

from research.commitment.pilot.score import freeze, score, unique

ROOT = Path(__file__).parent
LOCK = "8d5c4b5aa092f639693b847c28ebaa019bfbc519eac32cb548e71929150d11f7"


class PairTest(unittest.TestCase):
    def setUp(self):
        self.case = json.loads((ROOT / "example.json").read_text(), object_pairs_hook=unique)
        self.ref = self.case["reference"]

    def test_visible_material(self):
        for stage in ["initial", "change"]:
            visible = (ROOT / f"{stage}.txt").read_bytes()
            self.assertEqual(sha256(visible).hexdigest(), self.ref[stage]["additions"][0]["sha256"])
        self.assertEqual(freeze(self.ref)["reference"], LOCK)
        self.ref["change"]["cutoff"] = "2026-12-15"
        self.assertEqual(freeze(self.ref)["initial"], self.case["usual"]["initial"])
        with self.assertRaisesRegex(ValueError, "change packet"):
            score(self.case)

    def test_expected_comparison(self):
        result = score(self.case, LOCK)
        usual, assisted = result["arms"].values()
        self.assertEqual(usual["prerequisites"]["missed"], ["buyer"])
        self.assertEqual(usual["prerequisites"]["incorrectOfAdjudicatedReports"], [1, 3])
        self.assertEqual(usual["changeImpact"]["missed"], ["roster"])
        self.assertEqual(usual["changeImpact"]["incorrect"], ["power"])
        self.assertIsNone(usual["resolvedMinutes"])
        self.assertEqual(assisted["changeImpact"]["foundOfRequired"], [2, 2])
        self.assertEqual(assisted["prerequisites"]["unscoredReports"], ["funds"])
        self.assertEqual(assisted["prerequisites"]["incorrectOfAdjudicatedReports"], [0, 3])
        self.assertGreater(assisted["prepareMinutes"], usual["prepareMinutes"])

    def test_open_denominators(self):
        self.case["assisted"]["warnings"] = ["funds", "unknown-risk"]
        result = score(self.case)
        self.assertTrue(result["reviewNewReports"])
        metric = result["arms"]["assisted"]["prerequisites"]
        self.assertEqual(metric["incorrectOfAdjudicatedReports"], [0, 0])
        self.assertEqual(metric["foundOfRequired"], [0, 3])
        self.assertEqual(metric["outOfRegister"], ["unknown-risk"])

    def test_lookahead_or_missing_arm(self):
        self.ref["initial"]["additions"][0]["known"] = "2026-12-14"
        with self.assertRaisesRegex(ValueError, "knowledge window"):
            score(self.case)
        self.ref["initial"]["additions"][0]["known"] = "2026-12-12"
        self.case["usual"]["warnings"] = None
        with self.assertRaises(ValueError):
            score(self.case)

    def test_no_adoption_or_relabel(self):
        self.case["followUp"]["secondPacket"] = "EXAMPLE-2"
        self.assertIsNone(score(self.case)["followUp"])
        self.case["followUp"]["secondPacket"] = "EXAMPLE-1"
        with self.assertRaisesRegex(ValueError, "same proposal"):
            score(self.case)
        self.ref["kind"] = "authorized"
        for old in (None, LOCK):
            with self.assertRaisesRegex(ValueError, "retained"):
                score(self.case, old)
        self.case["followUp"]["secondPacket"] = None
        lock = freeze(self.ref)["reference"]
        self.assertEqual(score(self.case, lock)["followUp"]["sponsor"], "unknown")
        self.ref["issues"]["buyer"]["required"] = False
        with self.assertRaisesRegex(ValueError, "retained"):
            score(self.case, lock)

    def test_no_double_counts(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            json.loads('{"usual":1,"usual":2}', object_pairs_hook=unique)
        self.case["usual"]["warnings"].append("roster")
        with self.assertRaises(ValueError):
            score(self.case)
