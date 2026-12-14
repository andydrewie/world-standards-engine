"""Keep the independent buyer evidence expectations in routine verification."""
from gzip import decompress
from hashlib import sha256
import json
from unittest import TestCase

from wse import treasury
from wse.records import ROOT, canonical

LOCATION = ROOT / "research/treasury/crosscheck"
LOCKS = {
    "main": "38c4960f9cf4ca17fc28e6d157c71b51eb59bbbb2a4f7c896651e8c2a0c9a00c",
    "roles": "2cde2146eecf6c913bf6d7dde2fd731906e7a8c066718960569980d7e5c11dde",
}


def run(data):
    try:
        return treasury.evaluate(data)
    except treasury.TreasuryError as error:
        return error.response()


class CrossCheck(TestCase):
    def test_independent_expectations(self):
        count = 0
        for name, lock in LOCKS.items():
            raw = (LOCATION / (name + ".json")).read_bytes()
            self.assertEqual(sha256(raw).hexdigest(), lock)
            manifest = json.loads(raw)
            for path, checksum in manifest["sources"].items():
                self.assertEqual(sha256((ROOT / path).read_bytes()).hexdigest(), checksum, path)
            cases = json.loads(decompress((LOCATION / (name + ".json.gz")).read_bytes()))
            for row, data in zip(manifest["cases"], cases, strict=True):
                count += 1
                with self.subTest(case=row["id"]):
                    self.assertEqual(treasury.sha(data), row["inputSha256"])
                    expected = row["expectation"]
                    self.assertEqual(canonical(result := run(data)), canonical(run(data)))
                    self.assertEqual(treasury.sha(data), row["inputSha256"])
                    if expected["handoff"] == "reject":
                        self.assertEqual(set(result), {"version", "error", "message"})
                        self.assertIn(result["error"], ("input", "file", "terms", "controls"))
                        continue
                    self.assertEqual(result["requestSha256"], row["inputSha256"])
                    self.assertEqual(result["digest"], treasury.sha({k:v for k,v in result.items() if k != "digest"}))
                    self.assertEqual(len(result["checks"]), 12)
                    self.assertEqual(result["permissions"], {"publish":False, "execute":False, "approve":False})
                    self.assertEqual(result["historicalOnly"], expected["handoff"] == "reassess")
                    for key in ("handoff", "status", "open", "blocking", "staleReasons"):
                        value = result[key]
                        self.assertEqual(sorted(value) if type(value) is list else value, expected[key])
                    self.assertTrue(set(expected["witness"]) <= {ref for item in result["checks"]
                                     if item["state"] == "block" for ref in item["refs"]})
                    for item in result["checks"]:
                        key = item["id"]
                        self.assertEqual(item["state"], "block" if key in expected["blocking"] else
                                         "open" if key in expected["open"] else "supported")
                    base = result["base"]["native"]["findings"]
                    self.assertEqual([f["evaluation"] for f in base], ["satisfied"] * 12)
        self.assertEqual(count, 66)
