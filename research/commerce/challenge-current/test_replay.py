"""Negative controls for the replay package only. These are outside the scored sets."""
from copy import deepcopy
import json
import lzma
import unittest

from frozen import HERE, canon, digest, from_lines, load
from run import read
from score import bind, summary


class ReplayControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.groups = load()
        cls.archive = read()
        cls.index = json.loads((HERE / "catalog.json").read_bytes())
        cls.raw = lzma.decompress((HERE / "requests.jsonl.xz").read_bytes())

    def test_substitution_even_with_new_catalog_hash(self):
        lines = self.raw.splitlines(keepends=True)
        index = deepcopy(self.index)
        item = json.loads(lines[0])
        item["proposal"]["amountMinor"] += 1
        lines[0] = canon(item) + b"\n"
        index[0].update(inputSha256=digest(item), bytes=len(lines[0]) - 1)
        with self.assertRaisesRegex(ValueError, "original digest"):
            from_lines(b"".join(lines), index)

    def test_label_drift(self):
        index = deepcopy(self.index)
        index[-1]["expected"][0] = "human-review"
        with self.assertRaisesRegex(ValueError, "access key"):
            from_lines(self.raw, index)

    def test_membership(self):
        rows = self.archive["observations"]
        for altered in (rows[:-1], [rows[0], *rows[:-1]], [*rows, rows[-1]]):
            with self.assertRaises(ValueError):
                bind(self.groups, {**self.archive, "observations": altered})

    def test_money_fields_survive_valid_receipts(self):
        # Simulate a reproducible and internally hashed wrong one-cent cash output.
        rows = list(self.archive["observations"])
        index = next(i for i, r in enumerate(rows) if r["id"] == "M04")
        rows[index] = item = deepcopy(rows[index])
        reply = item["first"]["result"]
        reply["calculations"]["afterMinor"] += 1
        reply["digest"] = digest({k: v for k, v in reply.items() if k != "digest"})
        item["replaySha256"] = digest(item["first"])
        score, failures, _ = summary(self.groups, {**self.archive, "observations": rows})
        self.assertEqual({r["id"] for r in failures}, {"M04", "W03", "W06"})
        self.assertEqual(score["sets"]["funding"]["exactMatches"], 19)
        self.assertEqual(score["sets"]["funding"]["matchingRoutes"], 20)
        self.assertIn("stressedCash", score["funding"]["candidate"]["differences"]["M04"])

    def test_repeat_is_graded(self):
        rows = list(self.archive["observations"])
        rows[0] = {**rows[0], "replaySha256": "0" * 64}
        report, failures, _ = summary(self.groups, {**self.archive, "observations": rows})
        self.assertEqual(report["sets"]["evidence"]["stableRepeats"], 59)
        self.assertIn("replay", report["receipts"]["errors"]["E01"])
        self.assertEqual([r["id"] for r in failures], ["E01", "W03", "W06"])


if __name__ == "__main__":
    unittest.main()
