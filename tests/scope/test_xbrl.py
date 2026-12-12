"""Independently exercise Scope 1 OIM and the narrower WSE mapping."""
from base64 import b64encode
from copy import deepcopy
from io import BytesIO
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from adapters.xbrl import XbrlValidationError
from wse.records import canonical, decode_json, digest
from wse import scope_xbrl as x


SAMPLE = (x.TAXONOMY / "example.json").read_bytes()
FIELDS = {
    "scheme": "https://example.org/entities", "identifier": "34561123", "metric": "Scope1",
    "amount": "342.500", "unit": "tCO2e", "population": "East site • line 4",
    "start": "2025-01-01", "end": "2025-12-31",
}
TARGET = dict(FIELDS, name="範例有限公司", preparer="財務部", level="reasonable",
              purpose="內部審查", party="風險部門", cutoff="2026-10-15")
# Transport controls exercise a projection of declared results. Native evaluation
# and source bindings are tested separately on the real assessment path.
RESULT = {
    "policy": "scope1-fit/1",
    "candidates": [
        {"id": "c1", "technical": "match", "reliance": "unresolved"},
        {"id": "c2", "technical": "mismatch", "reliance": "restricted"},
        {"id": "c3", "technical": "withdrawn", "reliance": "unresolved"},
    ],
}


class ScopeXbrl(unittest.TestCase):
    def rejected(self, data, code, processor=True):
        with self.assertRaises(XbrlValidationError) as failure:
            x.import_claim(data)
        validation = failure.exception.validation
        self.assertFalse(validation["valid"])
        self.assertIn(code, {d["code"] for d in validation["diagnostics"]})
        self.assertEqual(processor, validation["processorCompleted"])
        self.assertEqual(processor, validation["taxonomyResolved"])

    def test_exact_context_scale_and_byte_identity(self):
        imported = x.import_claim(SAMPLE)
        self.assertEqual(imported["fields"], FIELDS)
        receipt = imported["receipt"]
        self.assertTrue(receipt["valid"] and receipt["taxonomyResolved"] and receipt["mappingMatched"])
        self.assertEqual(receipt["diagnostics"], [])
        self.assertEqual(receipt["loadedFacts"], 1)
        self.assertEqual(receipt["processor"]["version"], "2.48.1")
        self.assertFalse(receipt["issuerFiling"])
        self.assertEqual(receipt["reportDigest"], digest(SAMPLE))
        self.assertEqual(receipt["originalFact"], decode_json(SAMPLE)["facts"]["scope1"])
        self.assertEqual(receipt["originalFact"]["decimals"], 3)
        self.assertEqual(decode_json(x.assertion_bytes(TARGET)), decode_json(SAMPLE))
        for changes in [
            {"amount": "0.00"}, {"amount": "0"}, {"amount": "1" * 40},
            {"unit": "kgCO2e"}, {"identifier": "000168"}, {"scheme": "urn:example:registry"},
            {"start": "2024-02-29", "end": "2024-02-29"}, {"population": "彰化廠 A  &  B"},
        ]:
            with self.subTest(changes=changes):
                fields = dict(FIELDS, **changes)
                self.assertEqual(x.import_claim(x.assertion_bytes(fields))["fields"], fields)

    def test_no_normalization_of_invalid_scope_or_accuracy(self):
        for change in [
            {"scheme": "http://www.w3.org/2001/XMLSchema"},
            {"scheme": "http://www.xbrl.org/2003/instance"},
            {"scheme": "http://www.xbrl.org/2003/iso4217"},
            {"scheme": "local"}, {"identifier": "A:B"}, {"population": "!" + FIELDS["population"]},
            {"population": "site\nB"}, {"population": "  site"}, {"start": "2025-02-29"},
            {"start": "2026-01-01"}, {"end": "9999-12-31"}, {"unit": "MWh"},
            {"amount": "1" * 41}, {"amount": 0}, {"amount": None}, {"amount": "1e-2"},
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                x.validate_fields(dict(TARGET, **change))

    def test_processor_rejects_invalid_concept_duration_and_dimensions(self):
        for key, value, diagnostic in (
            ("concept", "wse:Other", "oime:unknownConcept"),
            ("period", "2025-12-31T00:00:00", "oime:invalidPeriodDimension"),
            ("wse:OtherAxis", "Parent", "oime:unknownDimension"),
            ("wse:PopulationAxis", None, "xbrldie:PrimaryItemDimensionallyInvalidError"),
        ):
            with self.subTest(key=key):
                doc = decode_json(SAMPLE)
                dims = doc["facts"]["scope1"]["dimensions"]
                if value is None:
                    del dims[key]
                else:
                    dims[key] = value
                self.rejected(canonical(doc), diagnostic)
        doc = decode_json(SAMPLE)
        doc["facts"]["scope1"]["value"] = "NaN"
        self.rejected(canonical(doc), "xbrlje:invalidFactValue")

    def test_no_pooling_deduplication_or_accuracy_loss(self):
        for value in ["342.500", "342.501"]:
            doc = decode_json(SAMPLE)
            doc["facts"]["extra"] = dict(doc["facts"]["scope1"], value=value)
            self.rejected(canonical(doc), "oime:disallowedDuplicateFacts")
        doc["facts"]["extra"]["dimensions"] = dict(
            doc["facts"]["scope1"]["dimensions"], entity="entity:other")
        self.rejected(canonical(doc), "scope:mapping")
        for edit in [
            dict(value=None), dict(value="342.50"), dict(decimals=2), dict(decimals=4),
            dict(value="-342.500"), dict(value="0342.500"),
        ]:
            doc = decode_json(SAMPLE)
            doc["facts"]["scope1"].update(edit)
            self.rejected(canonical(doc), "scope:mapping")
        for value in ("342.500", None):
            doc = decode_json(SAMPLE)
            fact = doc["facts"]["scope1"]
            fact.pop("decimals")
            fact["value"] = value
            self.rejected(canonical(doc), "scope:mapping")
        doc = decode_json(SAMPLE)
        doc["facts"]["scope1"]["dimensions"]["unit"] = "utr:MWh"
        self.rejected(canonical(doc), "scope:mapping")

    def test_unsafe_selectors_duplicate_keys_and_out_of_profile_data_never_reach_processor(self):
        with patch.object(x, "_process") as mock:
            doc = decode_json(SAMPLE)
            doc["documentInfo"]["taxonomy"] = ["https://example.invalid/unreviewed.xsd"]
            self.rejected(canonical(doc), "scope:profile", False)
            for data in [
                SAMPLE.replace(b'"facts":', b'"facts":{}, "facts":'),
                SAMPLE.replace(b'"decimals": 3', b'"decimals": true'),
                SAMPLE.replace(b'"342.500"', b'"1e900000000"'),
                SAMPLE.replace(b'"342.500"', b'342.500'),
                SAMPLE.replace(b'"value":', b'"links":{}, "value":'),
                b'\xff', b'[]', b'{}' + b' ' * 65535,
            ]:
                self.rejected(data, "scope:profile", False)
            with patch.dict(x.PINS, {x.ENTRY: "0" * 64}), self.assertRaisesRegex(ValueError, "taxonomy"):
                x.import_claim(SAMPLE)
            mock.assert_not_called()

    def test_archive_preserves_scoped_findings_and_reusable_assertion(self):
        blob = x.review_zip(TARGET, RESULT)
        self.assertEqual(blob, x.review_zip(TARGET, RESULT))
        with ZipFile(BytesIO(blob)) as archive:
            files = {name: archive.read(name) for name in archive.namelist()}
        receipt = decode_json(files["validation.json"])
        claim = x.import_claim(files["assertion.json"])
        self.assertEqual(claim["fields"], FIELDS)
        self.assertEqual(receipt["assertion"], claim["receipt"])
        self.assertTrue(receipt["valid"] and receipt["mappingMatched"])
        self.assertEqual(receipt["loadedFacts"], 12)
        self.assertEqual(receipt["diagnostics"], [])
        self.assertEqual(receipt["mappingSha256"], digest(files["mapping.json"]))
        self.assertEqual(receipt["reportDigest"], digest(files["review.json"]))
        self.assertEqual({key: digest(files[key]) for key in x.PINS}, x.PINS)
        mapping = decode_json(files["mapping.json"])
        self.assertFalse(mapping["executionAuthorized"] or mapping["issuerFiling"])
        self.assertEqual(mapping["resultSha256"], digest(canonical(RESULT)))
        self.assertEqual(mapping["targetSha256"], digest(canonical(TARGET)))
        report = decode_json(files["review.json"])
        facts = report["facts"]
        self.assertEqual(facts["scope1"], decode_json(SAMPLE)["facts"]["scope1"])
        for key in ("purpose", "party", "cutoff", "level"):
            self.assertEqual(facts[key]["value"], TARGET[key])
        self.assertEqual(facts["policy"]["value"], RESULT["policy"])
        for i, row in enumerate(RESULT["candidates"], 1):
            for key in ("technical", "reliance"):
                fact = facts[f"{key}-{i}"]
                self.assertEqual(fact["value"], row[key])
                self.assertEqual(fact["dimensions"]["wse:CandidateAxis"], row["id"])
                self.assertEqual(fact["dimensions"]["wse:PopulationAxis"], FIELDS["population"])
        # A taxonomy-valid string still cannot replace the supplied assessment.
        facts["reliance-1"]["value"] = "authorized"
        with self.assertRaises(XbrlValidationError) as error:
            x.validate_report(canonical(report), TARGET, RESULT)
        self.assertEqual([d["code"] for d in error.exception.validation["diagnostics"]], ["scope:mapping"])
        invalid = deepcopy(RESULT)
        invalid["candidates"][0]["reliance"] = "authorized"
        with self.assertRaises(ValueError):
            x.review_zip(TARGET, invalid)


class ScopeXbrlBridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from apps.scope.example import example
        from wse.scope import assess

        cls.draft = deepcopy(example()["versions"][1]["draft"])
        cls.original = x.assertion_bytes(cls.draft["target"]) + b"\n"
        cls.draft["xbrl"] = b64encode(cls.original).decode()
        cls.packet = assess(cls.draft)

    def test_changed_material_inputs_reach_lean_without_rewriting_source(self):
        from wse.scope import assess, reopen

        review = self.packet["versions"][0]
        self.assertEqual([(c["technical"], c["reliance"]) for c in review["result"]["candidates"]],
                         [("match", "unresolved"), ("mismatch", "unresolved")])
        # WSE controls change one fact aspect at a time. The July engagement
        # and October opinion have independent evidence for the same issuer.
        for key, value, expected in (
            ("amount", "2196516.010", {"amount": "no"}),
            ("identifier", "0001046178", {"issuer": "no"}),
            ("scheme", "http://www.sec.gov/CIK", {"issuer": "no"}),
            ("start", "2025-02-01", {"period": "no"}),
            ("population", "All sites", {"boundary": "no"}),
            ("unit", "kgCO2e", {"unit": "no", "amount": "unknown"}),
        ):
            with self.subTest(key=key):
                doc = decode_json(self.original)
                fact = doc["facts"]["scope1"]
                dims = fact["dimensions"]
                if key == "amount":
                    fact.update(value=value, decimals=3)
                elif key == "scheme":
                    doc["documentInfo"]["namespaces"]["entity"] = value
                elif key == "identifier":
                    dims["entity"] = "entity:" + value
                elif key == "start":
                    dims["period"] = value + "T00:00:00/2026-01-01T00:00:00"
                elif key == "population":
                    dims["wse:PopulationAxis"] = value
                else:
                    dims["unit"] = "wse:" + value
                draft = deepcopy(self.draft)
                draft["reason"] = "Synthetic XBRL change " + key
                draft["xbrl"] = b64encode(canonical(doc)).decode()
                with self.assertRaisesRegex(ValueError, "Re-import"):
                    assess(draft, self.packet)
                draft["target"][key] = value
                revised = assess(draft, self.packet)
                result = revised["versions"][-1]["result"]
                self.assertEqual(result["candidates"][0]["technical"], "mismatch")
                self.assertNotEqual(result["query"], review["result"]["query"])
                self.assertEqual({c["facet"]: c["after"] for c in result["changes"] if c["id"] == "c1"}, expected)
                self.assertEqual(reopen(revised)["versions"][0], review)

    def test_cli_preserves_native_bindings_and_export(self):
        from wse.scope import export

        def cli(*args):
            return subprocess.check_output([sys.executable, "-m", "wse.scope", *args], cwd=x.ROOT)

        with TemporaryDirectory() as tmp:
            source = Path(tmp) / "draft.json"
            source.write_bytes(canonical(self.draft))
            raw = cli("assess", source)
            packet = Path(tmp) / "packet.json"
            packet.write_bytes(raw)
            self.assertEqual(decode_json(raw), self.packet)
            blob = cli("export", packet, "--format", "zip")
            self.assertEqual(blob, export(self.packet, 1, "zip"))
        version = self.packet["versions"][0]
        with ZipFile(BytesIO(blob)) as archive:
            mapping = decode_json(archive.read("mapping.json"))
            report = decode_json(archive.read("review.json"))
            claim = archive.read("assertion.json")
        self.assertEqual(mapping["packetVersionSha256"], version["hash"])
        self.assertEqual(mapping["originalReportSha256"], digest(self.original))
        self.assertEqual(mapping["inputSha256"], digest(claim))
        self.assertNotEqual(digest(self.original), digest(claim))
        self.assertEqual(decode_json(self.original), decode_json(claim))
        for n, row in enumerate(mapping["candidates"], 1):
            expected = self.draft["candidates"][n-1]
            self.assertEqual(row["id"], expected["id"])
            self.assertEqual(row["sourceSha256"], expected["extraction"]["sha256"])
            for key in ("technical", "reliance"):
                self.assertEqual(report["facts"][f"{key}-{n}"]["value"], row[key])
