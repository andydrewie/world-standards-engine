"""Exercise the published report artifacts and Arelle, including adverse mutations."""
from copy import deepcopy
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from adapters.board_xbrl import PINS, TAXONOMY, validate_report, zip_bytes
from wse.board import assess, example
from wse.records import canonical, decode_json, digest


def unpack(data):
    with ZipFile(BytesIO(data)) as z:
        return {name: z.read(name) for name in z.namelist()}


class BoardReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = example("labor")
        cls.a = assess(cls.p)
        cls.archive = zip_bytes(cls.p, cls.a)
        cls.files = unpack(cls.archive)
        cls.document = decode_json(cls.files["assessment.json"])

    def test_archive_replays_and_loads_all_facts(self):
        # A simulated decision changes the evidence resolver receipt only.
        revised = assess(self.p, decision="conditional")
        self.assertNotEqual(self.a["execution"]["evidenceInputSha256"],
                            revised["execution"]["evidenceInputSha256"])
        self.assertEqual(self.archive, zip_bytes(self.p, revised))
        receipt = decode_json(self.files["validation.json"])
        self.assertTrue(receipt["processorCompleted"])
        self.assertTrue(receipt["taxonomyResolved"])
        self.assertTrue(receipt["mappingMatched"])
        self.assertTrue(receipt["valid"])
        self.assertEqual(receipt["loadedFacts"], 21)
        self.assertEqual(receipt["processor"]["version"], "2.48.1")
        self.assertEqual(receipt["diagnostics"], [])
        self.assertEqual(receipt["reportDigest"], digest(self.files["assessment.json"]))
        self.assertEqual(receipt["mappingSha256"], digest(self.files["mapping.json"]))
        self.assertEqual({k: digest(self.files[k]) for k in PINS}, PINS)
        mapping = decode_json(self.files["mapping.json"])
        self.assertFalse(mapping["executionAuthorized"])
        self.assertEqual(mapping["commitments"]["assurance"], "none")
        source = mapping["issuerSourceForPreference"]
        self.assertEqual(source["entity"], {"scheme": "http://www.sec.gov/CIK", "identifier": "0001046179"})
        self.assertEqual(source["boundary"], "FY2025 consolidated group")
        self.assertEqual(source["contextId"], "c-3")
        self.assertEqual(source["factId"], "f-132")
        self.assertEqual(source["period"], "2026-01-01T00:00:00")
        facts = self.document["facts"]
        self.assertEqual(facts["preferenceLimit"]["value"], str(int(source["value"]) // 10000))
        self.assertEqual(facts["priceDate"]["value"], "2026-12-12")
        self.assertEqual(facts["assessedRuleCount"]["value"], "9")
        self.assertEqual(facts["assessmentStatus"]["value"], "blocked-under-assessed-rules")
        self.assertEqual(facts["selected"]["value"], "phased")
        self.assertEqual(facts["low-phased"]["value"], "500000000")
        self.assertEqual(facts["high-phased"]["value"], "560000000")
        self.assertEqual(facts["high-phased"]["dimensions"], {
            "board:DecisionAxis": self.a["decisionId"], "board:PlanAxis": "phased",
            "entity": "company:22099131", "period": "2027-01-15T00:00:00",
            "unit": "iso4217:TWD", "concept": "board:CommitmentHighEstimate",
        })

    def test_missing_commitments_carry_no_implied_zero(self):
        p = deepcopy(self.p)
        p["options"][0].update(low=None, high=None)
        p["options"][1].update(low=0, high=0)
        p["capBps"] = None
        out = unpack(zip_bytes(p, assess(p)))
        facts = decode_json(out["assessment.json"])["facts"]
        mapping = decode_json(out["mapping.json"])
        self.assertNotIn("low-rush", facts)
        self.assertNotIn("high-rush", facts)
        self.assertEqual(facts["low-relay"]["value"], "0")
        self.assertEqual(facts["high-relay"]["value"], "0")
        self.assertEqual(mapping["missingEstimateFor"], ["rush"])
        self.assertIsNone(mapping["issuerSourceForPreference"])
        self.assertNotIn("preferenceLimit", facts)

    def _mutate(self, dimension, value):
        candidate = deepcopy(self.document)
        dims = candidate["facts"]["high-phased"]["dimensions"]
        if value is None:
            del dims[dimension]
        else:
            dims[dimension] = value
        receipt = validate_report(canonical(candidate), self.p, self.a)
        self.assertTrue(receipt["processorCompleted"] and receipt["taxonomyResolved"])
        self.assertFalse(receipt["valid"])
        return {d["code"] for d in receipt["diagnostics"]}

    def test_processor_rejects_nonmonetary_unit_and_missing_plan_axis(self):
        self.assertIn("xbrl.4.8.2:monetaryFactUnit-notMonetaryMeasure",
                      self._mutate("unit", "company:crew"))
        self.assertIn("xbrldie:PrimaryItemDimensionallyInvalidError", self._mutate("board:PlanAxis", None))

    def test_schema_valid_does_not_establish_mapping(self):
        for key, bad in [("unit", "iso4217:USD"), ("entity", "company:47217677"),
                         ("board:PlanAxis", "another"), ("period", "2027-01-16T00:00:00"),
                         ("board:DecisionAxis", "old")]:
            with self.subTest(key=key):
                self.assertEqual(self._mutate(key, bad), {"board:factMismatch"})
        candidate = deepcopy(self.document)
        candidate["facts"]["high-phased"]["value"] = "1"
        receipt = validate_report(canonical(candidate), self.p, self.a)
        self.assertFalse(receipt["mappingMatched"])
        self.assertFalse(receipt["valid"])

    def test_reject_profile_redirection_and_changed_taxonomy(self):
        candidate = deepcopy(self.document)
        candidate["documentInfo"]["taxonomy"] = ["unknown.xsd"]
        receipt = validate_report(canonical(candidate), self.p, self.a)
        self.assertFalse(receipt["processorCompleted"] or receipt["valid"])
        with TemporaryDirectory() as tmp:
            for name in PINS:
                (Path(tmp) / name).write_bytes((TAXONOMY / name).read_bytes() + b" ")
            with patch("adapters.board_xbrl.TAXONOMY", Path(tmp)), self.assertRaisesRegex(ValueError, "checksum"):
                zip_bytes(self.p, self.a)

    def test_stale_and_tampered_assessments_fail_before_export(self):
        with self.assertRaisesRegex(ValueError, "fresh evaluation"):
            zip_bytes(dict(self.p, priceDate="2026-12-11"), self.a)
        changed = deepcopy(self.a)
        changed["finance"]["estimates"][0]["low"] = 0
        with self.assertRaisesRegex(ValueError, "fresh evaluation"):
            zip_bytes(self.p, changed)
