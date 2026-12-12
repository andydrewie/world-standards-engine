"""Exercises the offline processor and independent source/aggregation boundary."""
from io import BytesIO
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from wse import replay_xbrl as export
from wse.records import ROOT, canonical, decode_json, digest


class ElectricityReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = export.zip_bytes()
        with ZipFile(BytesIO(cls.bundle)) as zip_file:
            cls.members = {name: zip_file.read(name) for name in zip_file.namelist()}
        cls.raw = cls.members["report.json"]

    def test_positive_and_lineage(self):
        receipt = decode_json(self.members["validation.json"])
        self.assertEqual(receipt, dict(export.validate_report(self.raw),
                                      mappingSha256=digest(self.members["mapping.json"])))
        self.assertTrue(receipt["valid"] and receipt["taxonomyResolved"] and receipt["mappingMatched"])
        self.assertEqual(receipt["diagnostics"], [])
        self.assertEqual(receipt["loadedFacts"], 8)
        self.assertEqual(receipt["reportDigest"], digest(self.raw))
        self.assertEqual(receipt["taxonomy"]["sha256"][export.ENTRY], digest(self.members[export.ENTRY]))
        mapping = decode_json(self.members["mapping.json"])
        self.assertEqual(mapping["sourceSha256"], digest(self.members["sources.json"]))
        self.assertFalse(mapping["issuerFiling"])
        self.assertEqual(mapping["completeAsOf"], "2026-08-06")
        facts = decode_json(self.raw)["facts"]
        self.assertEqual(set(facts), set(mapping["facts"]))
        # FY24 PDF p.105, FY25 PDF pp.105 and 111. Use the UMC segments alone.
        for year, amounts in [(2024, (2781600, 122407, 2904007, 1334802)),
                              (2025, (2871662, 245042, 3116704, 1280964))]:
            for item, expected in zip(("purchased", "renewable", "use", "market"), amounts):
                key = f"{item}-{year}"
                record = facts[key]
                self.assertEqual(record["value"], str(expected))
                d = record["dimensions"]
                self.assertEqual(d["entity"], "company:47217677")
                self.assertEqual(d["period"], f"{year}-01-01T00:00:00/{year+1}-01-01T00:00:00")
                self.assertEqual(d["unit"], "utr:tCO2e" if item == "market" else "utr:MWh")
                lineage = mapping["facts"][key]
                if item == "use":
                    self.assertEqual(sum(int(facts[k]["value"]) for k in lineage["addends"]), expected)
                else:
                    source = decode_json(self.members["sources.json"])
                    for part in lineage["pointer"].lstrip("/").split("/"):
                        source = source[part]
                    self.assertEqual(source, expected)
                    if item == "market":
                        self.assertEqual(lineage["knownBy"], "2026-08-06")
                        self.assertIn("UMC-2025-EN-elink.pdf#page=105", lineage["url"])

    def test_arelle_rejects_invalid_facts(self):
        for dimension, replacement, code in (
            ("unit", "utr:MWh", "utre:error-NumericFactUtrInvalid"),
            ("period", "2026-01-01T00:00:00", "oime:invalidPeriodDimension"),
            ("concept", "wse:UnknownEmissions", "oime:unknownConcept"),
        ):
            with self.subTest(dimension=dimension):
                doc = decode_json(self.raw)
                doc["facts"]["market-2025"]["dimensions"][dimension] = replacement
                result = export.validate_report(canonical(doc))
                self.assertFalse(result["valid"])
                self.assertTrue(result["processorCompleted"] and result["taxonomyResolved"])
                self.assertIn(code, {d["code"] for d in result["diagnostics"]})

    def test_well_formed_values_outside_parent_mapping(self):
        # These can pass XBRL validation alone. Preserve the original disclosure boundary.
        changes = {
            "all subsidiaries": lambda f: f["market-2025"].update(value="1376982"),
            "group electricity": lambda f: f["use-2024"].update(value="3883548"),
            "double-count solar": lambda f: f["use-2025"].update(value=str(3116704 + 15961)),
            "different issuer": lambda f: f["use-2025"]["dimensions"].update(entity="company:22099131"),
            "missing amount": lambda f: f.pop("renewable-2025"),
            "different year": lambda f: f["market-2024"]["dimensions"].update(
                period="2023-01-01T00:00:00/2024-01-01T00:00:00"),
        }
        for label, change in changes.items():
            with self.subTest(label=label):
                doc = decode_json(self.raw)
                change(doc["facts"])
                result = export.validate_report(canonical(doc))
                self.assertFalse(result["valid"] or result["mappingMatched"])
                self.assertEqual([d["code"] for d in result["diagnostics"]], ["replay:factMismatch"])

    def test_reject_unreviewed_inputs(self):
        doc = decode_json(self.raw)
        doc["documentInfo"]["taxonomy"] = ["other.xsd"]
        result = export.validate_report(canonical(doc))
        self.assertFalse(result["processorCompleted"] or result["valid"])
        for key in ("SCHEMA_HASH", "SOURCE_HASH"):
            with patch.object(export, key, "0" * 64), self.assertRaisesRegex(ValueError, "Review"):
                export.zip_bytes()

    def test_fresh_cli_is_byte_identical(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "umc-parent-xbrl.zip"
            subprocess.run([sys.executable, "-m", "wse.replay_xbrl", str(path)],
                           check=True, capture_output=True, cwd=ROOT, timeout=60)
            self.assertEqual(path.read_bytes(), self.bundle)


if __name__ == "__main__":
    unittest.main()
