"""Independent finite and adversarial checks of the public-data analysis."""
from collections import defaultdict
from copy import deepcopy
from itertools import product
import unittest

from geography import Measure, bounds, compare
from revisions import version_day, version_metadata
from verify import HERE, calendar, catalog, digest, load, source_text, validate_entries, verify_windows


class Snapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.receipts = load(HERE / "sources.json")
        cls.docs = catalog(cls.receipts)
        cls.rows = load(HERE / "ecosystem.json")
        cls.spans = cls.receipts["passages"]
        cls.tables = load(HERE / "tables.json")

    def test_all_dates_and_output_denominators(self):
        for cutoff, count in (("2025-11-18", 0), ("2025-11-19", 4),
                              ("2026-02-24", 4), ("2026-02-25", 7),
                              ("2026-05-19", 7), ("2026-05-20", 9),
                              ("2026-08-25", 9), ("2026-08-26", 11)):
            with self.subTest(cutoff=cutoff):
                rows = compare(self.tables, self.docs, cutoff)
                self.assertEqual(len(rows), count)
                self.assertTrue(all(row["available"] <= cutoff for row in rows.values()))
        for invalid in ("2025-02-29", "2025-9-3", "20250501"):
            with self.assertRaises(ValueError):
                calendar(invalid)

    def test_unavailable_input_neither_required_nor_read(self):
        earlier = "2025-11-19"
        partial = {k: t for k, t in self.tables.items()
                   if self.docs[t["source"]]["known"] <= earlier}
        corrupt_future = deepcopy(partial)
        for k in ("K26", "Q271", "Q272", "Q273"):
            corrupt_future[k] = None
        early = compare(partial, self.docs, earlier)
        self.assertEqual(early, compare(corrupt_future, self.docs, earlier))
        self.assertEqual(early, compare(self.tables, self.docs, earlier))
        self.assertEqual(early["26H1"]["changeUSDm"][2], 5353)
        self.assertNotIn("26Q2", early)

    def test_comparatives_are_an_independent_check_on_differences(self):
        observed = compare(self.tables, self.docs)
        for label in ("26H1", "26Q2"):
            first = observed[label]
            direct = observed[label + "-direct"]
            self.assertLess(first["available"], direct["available"])
            self.assertEqual(first["headquartersUSDm"], direct["headquartersUSDm"])
            self.assertLess(first["roundingUSDm"][0], direct["roundingUSDm"][0])
        # Each margin still sums to the right total. Only a history check catches this.
        corrupt = deepcopy(self.tables)
        corrupt["Q272"]["USDm"]["TW"][1] += 1
        corrupt["Q272"]["USDm"]["US"][1] -= 1
        self.assertEqual(compare(self.tables, self.docs, "2026-08-25"),
                         compare(corrupt, self.docs, "2026-08-25"))
        with self.assertRaisesRegex(ValueError, "disagrees"):
            compare(corrupt, self.docs, "2026-08-26")

    def test_original_billing_presentation_survives_label_split(self):
        # K24 combined Singapore and Other. K25 broke them out in a comparative.
        original = self.tables["K24"]["USDm"]
        later = self.tables["K25"]["USDm"]
        self.assertNotIn("SG", original)
        self.assertEqual(original["Other"][0], later["SG"][1] + later["Other"][1])
        change = deepcopy(self.tables)
        change["K25"]["USDm"]["SG"][1] -= 1
        change["K25"]["USDm"]["US"][1] += 1
        with self.assertRaisesRegex(ValueError, "comparatives changed"):
            compare(change, self.docs)

    def test_mismatched_period_or_population(self):
        for patch in ("date", "basis", "world"):
            corrupt = deepcopy(self.tables)
            if patch == "date":
                corrupt["K26"]["ends"][1] = "2025-01-31"
            elif patch == "basis":
                corrupt["K26"]["basis"] = "B"
            else:
                corrupt["K26"]["USDm"]["US"][1] += 1
                corrupt["K26"]["USDm"]["World"][1] += 1
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                compare(corrupt, self.docs)

    def test_modification_day_and_time_zone(self):
        tags = b'<meta property="article:published_time" content="2023-05-10T21:04:04-0400">'
        self.assertEqual(version_day("2023-05-10", version_metadata(tags)), "2023-05-11")
        changed = deepcopy(self.receipts)
        doc = next(v for v in changed["sourceRecords"] if v["id"] == "DN-FOX24")
        self.assertGreater(doc["known"], doc["printed"])
        doc["known"] = doc["printed"]
        with self.assertRaisesRegex(ValueError, "release date"):
            catalog(changed)

    def test_alias_and_clock_edits(self):
        for field, value in (("source", "DN-NV-K22"), ("known", "2023-01-01"),
                             ("root", "DIFFERENT"), ("sha256", "0" * 64)):
            changed = list(self.rows)
            changed[2] = dict(changed[2], **{field: value})
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_entries(changed, self.docs, self.spans)
        bad = deepcopy(self.receipts)
        source = next(d for d in bad["sourceRecords"] if d["id"] == "DN-CWMS")
        source["known"] = "2023-02-22"
        with self.assertRaisesRegex(ValueError, "clock"):
            catalog(bad)

    def test_body_and_passage_are_checked_separately(self):
        raw = b"<p>Billed in one place</p>"
        doc = {"id": "test", "bytes": len(raw), "sha256": digest(raw),
               "normalizedSha256": digest(b"Billed in one place"), "filing": {}}
        self.assertEqual(source_text(doc, raw), "Billed in one place")
        with self.assertRaisesRegex(ValueError, "bytes changed"):
            source_text(doc, raw.replace(b"one", b"two"))
        with self.assertRaisesRegex(ValueError, "passage changed"):
            verify_windows("different text", "DN-005", self.spans["DN-005"])
        # Self-consistent hash over an unrelated span fails the subject checks.
        with self.assertRaisesRegex(ValueError, "missing terms"):
            verify_windows("test", "DN-005", [{"start": 0, "stop": 4, "sha256": digest(b"test")}])


class Arithmetic(unittest.TestCase):
    @staticmethod
    def unit(v, radii=(0, 0, 0, 0)):
        return Measure(v, radii, sum(v), 0, "2000-01-01", "test")

    def test_all_four_unit_assignments(self):
        # Compare the formula to minimum Hamming cost over every paired assignment.
        # The enumeration uses no formula for reclassification cost.
        best, worst = {}, {}
        for pair in product(range(16), repeat=4):
            old = tuple(x // 4 for x in pair)
            new = tuple(x % 4 for x in pair)
            margins = tuple(tuple(v.count(label) for label in range(4)) for v in (old, new))
            cost = sum(x != y for x, y in zip(old, new, strict=True))
            best[margins] = min(cost, best.get(margins, 4))
            worst[margins] = max(cost, worst.get(margins, 0))
        self.assertEqual(len(best), 1225)
        for (a, b), score in best.items():
            result = bounds(self.unit(a), self.unit(b))
            self.assertEqual(result["minimumUSDm"], score)
        same = ((1, 1, 1, 1),) * 2
        self.assertEqual((best[same], worst[same]), (0, 4))

    def test_half_unit_uncertainty(self):
        # Exhaust the half-million lattice near two small equal-total vectors.
        left = self.unit((3, 4, 6, 8), (1, 1, 1, 2))
        right = self.unit((4, 6, 7, 4), (1, 1, 1, 1))
        lo, hi = bounds(left, right)["roundingUSDm"]

        def possibilities(item):
            neighbors = defaultdict(list)
            for steps in product(*(range(-e, e + 1) for e in item.radius)):
                actual = tuple(x + d / 2 for x, d in zip(item.vector, steps, strict=True))
                neighbors[sum(actual)].append(actual)
            return neighbors

        l, r = possibilities(left), possibilities(right)
        outcomes = [sum(abs(x - y) for x, y in zip(a, b, strict=True)) / 2
                    for total in l.keys() & r.keys() for a in l[total] for b in r[total]]
        self.assertGreater(len(outcomes), 1000)
        self.assertLessEqual(lo, min(outcomes))
        self.assertGreaterEqual(hi, max(outcomes))


if __name__ == "__main__":
    unittest.main(verbosity=2)
