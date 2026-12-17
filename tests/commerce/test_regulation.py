"""Checks of the selected public-law screens, independent of the evidence adapter."""

import hashlib
import json
from pathlib import Path
import unittest

from wse.commerce.regulation import example, screen

FIXTURES = Path(__file__).resolve().parents[2] / "research" / "commerce" / "regimes"
DAY = "2026-12-15"


def evaluate(**patch):
    return screen(DAY, DAY, example() | patch)


def finding(result, key):
    return next(x for x in result["findings"] if x["id"] == key)


def structure(stakes, owners=("x",), complete=True):
    return {
        "target": "customer",
        "complete": complete,
        "blocked": list(owners),
        "stakes": [{"owner": a, "entity": b, "bps": c} for a, b, c in stakes],
    }


class RegulationTests(unittest.TestCase):
    def test_rule_and_source_bindings(self):
        catalog = json.loads((FIXTURES / "interpretations.json").read_text())
        rules = {r["id"]: r for r in catalog["requirements"]}
        sources = {s["id"]: s for s in json.loads((FIXTURES / "sources.json").read_text())["sources"]}
        for day in catalog["profileCheckpoints"]:
            for patch in [{}, {"userHQ": "CN", "dataCenter": True, "listedRestriction": True,
                               "groupAccess": True, "aggregateTPP": 12000001}]:
                with self.subTest(day=day, patch=patch):
                    result = screen(day, day, example() | patch)
                    self.assertEqual(result["version"], catalog["version"])
                    self.assertEqual(result["edition"], day)
                    self.assertEqual(set(rules), {r["id"] for r in result["findings"]})
                    for row in result["findings"]:
                        rule = rules[row["id"]]
                        self.assertEqual(row["dependencies"], rule["inputs"])
                        self.assertEqual(row["owner"], rule["owner"])
                        self.assertTrue(row["sources"])
                        self.assertLessEqual(set(row["sources"]), set(rule["sourceIds"]))
                        for key in row["sources"]:
                            edition = sources[key]
                            self.assertLessEqual(edition["publication"] or day, day)
                            self.assertTrue(any((e["asOf"] or day) <= day for e in edition["editions"]))

    def test_dated_paragraph_comparisons(self):
        sources = json.loads((FIXTURES / "sources.json").read_text())["sources"]
        for source in sources:
            key, editions = source["id"], source["editions"]
            if key in {"ear7426", "ear7402", "ear772", "ear732", "ear740s1"}:
                with self.subTest(source=key):
                    selected = [entry["selection"] for entry in editions]
                    self.assertEqual(editions[0]["asOf"], "2026-11-18")
                    self.assertEqual(editions[1]["asOf"], "2026-11-19")
                    self.assertEqual(editions[-1]["asOf"], DAY)
                    self.assertEqual(selected[0] != selected[1], key in {"ear7426", "ear7402", "ear772"})
                    self.assertTrue(all(d == selected[1] for d in selected[2:]))
                    self.assertNotEqual(editions[1]["sha256"], editions[-1]["sha256"])
            elif key == "ear74424":
                self.assertEqual(editions[0]["asOf"], "2026-11-19")
                self.assertEqual(editions[0]["sha256"], editions[-1]["sha256"])

    def test_historical_enforcement_guard(self):
        amendment = (FIXTURES / "amendment.json").read_bytes()
        self.assertEqual(hashlib.sha256(amendment).hexdigest(),
                         "49cdabbe02ded60b49359449d73f745a730b740677a177f3529107b0e5f2ad25")
        record = json.loads(amendment)
        for case in record["cases"]:
            with self.subTest(case=case["patch"]):
                f = example() | case["patch"]
                raw = json.dumps(f, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
                self.assertEqual(hashlib.sha256(raw).hexdigest(), case["inputSHA256"])
                result = screen(record["action"], record["knowledge"], f)
                hq = finding(result, "ear.hq")
                self.assertEqual(hq["status"], case["expect"])
                self.assertEqual(result["status"], case["expectOverall"])
                self.assertIn("bisMayFAQ", hq["sources"])
                self.assertIn("ear7426", hq["sources"])
                self.assertNotIn("frRemote", json.dumps(result))
                self.assertNotIn("bisRemoteFAQ", json.dumps(result))
        for act, known, seen in [("2026-11-30", DAY, False), (DAY, "2026-11-30", False),
                                 ("2026-12-01", "2026-12-01", True), (DAY, DAY, True)]:
            with self.subTest(action=act, knowledge=known):
                report = screen(act, known, example("cloud"))
                cloud = finding(report, "ear.cloud")
                self.assertEqual(cloud["status"], "block")
                self.assertEqual("bisRemoteFAQ" in cloud["sources"], seen)

    def test_prior_challenges(self):
        record = json.loads((FIXTURES / "challenges.json").read_text())
        for case in record["cases"]:
            with self.subTest(case=case["patch"]):
                f = example(record["example"]) | case["patch"]
                raw = json.dumps(f, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
                self.assertEqual(hashlib.sha256(raw).hexdigest(), case["inputSHA256"])
                if case["expected"] == "reject":
                    with self.assertRaises(ValueError):
                        screen(record["action"], record["knowledge"], f)
                    continue
                result = screen(record["action"], record["knowledge"], f)
                self.assertEqual(result["status"], case["expected"])
                self.assertEqual(finding(result, "ear.flags")["status"], case["expected"])
                self.assertEqual(finding(result, "ear.cloud")["status"], "supported")
        self.assertEqual(evaluate(kycVerified=False)["status"], "supported")

    def test_frozen(self):
        raw = (FIXTURES / "expectations.json").read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         "f1bf704e194d4cf36bde9d5d1f529db96b58f9669c2fe1f60f41f53cf22c7ca3")
        fixtures = json.loads(raw)
        for name, patch, key, state, expected, why in fixtures["cases"]:
            with self.subTest(case=name):
                result = evaluate(**patch)
                self.assertEqual(finding(result, key)["status"], state, why)
                self.assertEqual(result["status"], expected, why)
                self.assertFalse(result["authorized"] or result["executed"])
        for action, cutoff, patch, key, state, expected, why in fixtures["transitions"]:
            with self.subTest(action=action, cutoff=cutoff, finding=key):
                result = screen(action, cutoff, example() | patch)
                self.assertEqual(finding(result, key)["status"], state, why)
                self.assertEqual(result["status"], expected, why)
                self.assertFalse(result["authorized"] or result["executed"])

    def test_official_indirect_examples(self):
        # OFAC FAQ 401 examples 1–5. Add explicit nonblocked residual owners
        # to measure a negative instead of assuming missing interests are clean.
        a = [("x", "a", 5000), ("other", "a", 5000)]
        b = [("x", "b", 5000), ("other", "b", 5000)]
        c = [("a", "customer", 2500), ("b", "customer", 2500), ("other", "customer", 5000)]
        cases = [
            (a + [("a", "customer", 5000), ("other", "customer", 5000)], 5000),
            (a + b + c, 5000),
            (a + [("x", "customer", 1000), ("a", "customer", 4000), ("other", "customer", 5000)], 5000),
            (a + [("x", "b", 2500), ("other", "b", 7500)] + c, 2500),
            ([("x", "a", 2500), ("other", "a", 7500),
              ("x", "b", 2500), ("other", "b", 7500),
              ("a", "customer", 5000), ("b", "customer", 5000)], 0),
        ]
        for n, (stakes, expected) in enumerate(cases, 1):
            with self.subTest(example=n):
                result = evaluate(ownership=structure(stakes))
                self.assertEqual(result["ownership"]["basisPoints"], expected)
                self.assertEqual(result["status"], "block" if n <= 3 else "supported")
                self.assertEqual(result, evaluate(ownership=structure(reversed(stakes))))

    def test_ownership_boundary(self):
        for amount in (1, 4999, 5000, 5001, 9999):
            with self.subTest(amount=amount):
                stakes = [("x", "customer", amount), ("other", "customer", 10000 - amount)]
                result = evaluate(ownership=structure(stakes))
                self.assertEqual(result["status"], "supported" if amount < 5000 else "block")
        # A single immediate interest is counted once even with two blocked ancestors.
        stakes = [("x", "a", 5000), ("y", "a", 5000),
                  ("a", "customer", 4000), ("other", "customer", 6000)]
        result = evaluate(ownership=structure(stakes, ("x", "y")))
        self.assertEqual(result["ownership"]["basisPoints"], 4000)
        self.assertEqual(result["status"], "supported")

    def test_cycles_and_missing_owners(self):
        stakes = [("x", "a", 2000), ("customer", "a", 8000), ("a", "customer", 10000)]
        self.assertEqual(evaluate(ownership=structure(stakes))["status"], "open")
        self.assertEqual(evaluate(ownership=structure([("x", "customer", 4000)]))["status"], "open")
        self.assertEqual(evaluate(ownership=None)["status"], "open")
        self.assertEqual(evaluate(ownership=example()["ownership"] | {"target": "other"})["status"], "open")
        self.assertEqual(evaluate(ownership=None, ofacDirect=True)["status"], "block")

    def test_invalid_records(self):
        for patch in [
            {"licenseMatches": 1}, {"licenseMatches": "false"}, {"unknown": True},
            {"aggregateTPP": False}, {"aggregateTPP": 1.1}, {"aggregateTPP": -1},
            {"licenseFrom": "2026-02-29"}, {"licenseThrough": "2026-10-01"}, {"origin": "Us"},
            {"ownership": structure([("x", "customer", False)])},
            {"ownership": structure([("x", "customer", 5000.0)])},
            {"ownership": structure([("x", "customer", 5000), ("x", "customer", 5000)])},
            {"ownership": structure([("x", "customer", 5000), ("y", "customer", 5001)])},
            {"ownership": structure([("x", "customer", 5000)], ["x", "x"])},
            {"ownership": structure([("x", "customer", 5000), ("z", "w", 5000)])},
            {"ownership": structure([("customer", "customer", 10000)])},
        ]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                evaluate(**patch)
        with self.assertRaises(ValueError):
            screen("20261215", DAY, example())

    def test_scope_boundaries(self):
        self.assertEqual(screen(DAY, DAY, {})["status"], "open")
        for patch in [
            {"destination": "XX"}, {"parentHQ": None}, {"leg": "reexport"},
            {"dataCenter": False, "groupAccess": True}, {"eccn": None},
            {"subjectEAR": None}, {"ofacNexus": None}, {"ofacDirect": None},
            {"partiesScreened": None}, {"licenseDenied": None}, {"knownViolation": None},
            {"dataCenter": True, "kycVerified": None},
            {"dataCenter": True, "groupAccess": True, "aggregateTPP": None},
        ]:
            with self.subTest(patch=patch):
                self.assertEqual(evaluate(**patch)["status"], "open")
        self.assertEqual(evaluate(knownViolation=True, eccn=None)["status"], "block")
        self.assertEqual(evaluate(subjectEAR=False, ofacDirect=True)["status"], "block")

    def test_publication_and_replay(self):
        early = screen("2026-11-18", DAY, example())
        later = screen("2026-11-19", DAY, example())
        self.assertEqual(early["status"], later["status"])
        self.assertNotEqual(early["edition"], later["edition"])
        self.assertNotIn("frRemote", json.dumps(early))
        self.assertNotIn("frRemote", json.dumps(screen("2026-11-19", "2026-11-18", example())))
        self.assertIn("frRemote", finding(later, "ear.rs")["sources"])
        self.assertEqual(early, screen("2026-11-18", DAY, example()))


if __name__ == "__main__":
    unittest.main()
