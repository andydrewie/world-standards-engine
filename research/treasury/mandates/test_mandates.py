"""Reproduction and negative controls for the published mandate study."""

from collections import Counter
from copy import deepcopy
import json
import unittest

from .replay import portable_digest, replay, result_digest
from .verify import HERE, check, scenarios, verified_rows


class MandateStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = verified_rows()
        cls.summary = json.loads((HERE / "exhibit.json").read_bytes())

    def test_controlled_pairs(self):
        for (key, profile, mode, *_), data in scenarios():
            if mode != "existing":
                continue
            original = json.loads((HERE.parent / "examples" / f"{key}.request.json").read_bytes())
            if profile == "balanced":
                self.assertEqual(data, original)
            for dossier, prior in zip(data["dossiers"], original["dossiers"], strict=True):
                self.assertEqual(dossier["capital"]["intent"]["appetite"], profile)
                dossier["capital"]["intent"]["appetite"] = "balanced"
                dossier["previousSha256"] = prior["previousSha256"]
            data["register"]["expectedSha256"] = original["register"]["expectedSha256"]
            self.assertEqual(data, original, key)
        pairs = self.summary["paired"]
        self.assertEqual(sum(p["balanced"] != p["guarded"] for p in pairs), 4)
        self.assertEqual(sum(bool(p["additional"]) for p in pairs), 6)
        self.assertEqual(self.summary["limit"], {"hold-proposal": 26, "reassess": 24})
        sizes = Counter()
        for group in self.summary["stops"]:
            self.assertIn("gross-limit", group["reasons"])
            sizes[len(group["reasons"])] += group["count"]
        self.assertEqual(len(self.summary["stops"]), 8)
        self.assertEqual(sizes, {1: 9, 2: 20, 3: 16, 4: 5})

    def test_reject_inconsistent_exhibit(self):
        for edit in (
            lambda s: s["limitFields"].__setitem__(0, "minimumCashUsd"),
            lambda s: s["scope"].update(fictional=False),
            lambda s: s["all"].update(reassess=0),
            lambda s: s["stops"][0].update(count=25),
            lambda s: s["paired"][0].update(balancedDigest=s["paired"][1]["balancedDigest"]),
            lambda s: s["paired"][-1].update(additional=[]),
        ):
            wrong = deepcopy(self.summary)
            edit(wrong)
            with self.assertRaisesRegex(ValueError, "exhibit"):
                check(self.rows, wrong)

    def test_reject_lost_restriction_and_authority(self):
        stale = next(i for i, r in enumerate(self.rows)
                     if r["label"][0] == "limit" and r["actual"]["historicalOnly"])
        for edit in (lambda a: a["blocking"].remove("gross-limit"),
                     lambda a: a["permissions"].update(approve=True),
                     lambda a: a.update(handoff="hold-proposal")):
            wrong = deepcopy(self.rows)
            edit(wrong[stale]["actual"])
            with self.assertRaisesRegex(ValueError, "observation"):
                check(wrong, self.summary)

    def test_build_variation_preserves_other_differences(self):
        record = json.loads((HERE.parent / "examples" / "limit.result.json").read_bytes())
        before = portable_digest(record)
        record["base"]["native"]["execution"]["evidenceBinarySha256"] = "0" * 64
        record["base"]["digest"] = result_digest(record["base"])
        record["digest"] = result_digest(record)
        self.assertEqual(portable_digest(record), before)
        record["exposure"]["grossMinor"] -= 1
        self.assertNotEqual(portable_digest(record), before)

    def test_live_evaluator(self):
        count, _ = replay()
        self.assertEqual(count, 300)
