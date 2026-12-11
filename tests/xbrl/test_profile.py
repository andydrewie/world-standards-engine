from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest

from adapters.xbrl import (
    ARELLE_VERSION,
    ISO_CURRENCY,
    TAXONOMY_ENTRY,
    TAXONOMY_NAMESPACE,
    XbrlValidationError,
    read_report,
    validate_report,
    write_result,
)


FIXTURES = Path(__file__).with_name("fixtures")
ENTITY = {"scheme": "https://example.org/fictitious-enterprise-id", "identifier": "FORMOSA-INSPECTION"}


class XbrlProfileTests(unittest.TestCase):
    def test_valid_report_preserves_assertion_context_and_provenance(self):
        path = FIXTURES / "valid.json"
        report = read_report(path)
        self.assertEqual(report["reportDigest"], sha256(path.read_bytes()).hexdigest())
        self.assertTrue(report["validation"]["processorCompleted"])
        self.assertTrue(report["validation"]["taxonomyResolved"])
        self.assertEqual(report["validation"]["processor"]["version"], ARELLE_VERSION)
        approval, cost = report["assertions"]
        self.assertEqual(approval["entity"], ENTITY)
        self.assertEqual(approval["value"], "true")
        self.assertEqual(approval["period"], "2027-12-11T00:00:00")
        self.assertEqual(approval["datatype"]["localName"], "booleanItemType")
        self.assertEqual(approval["dimensions"], [{
            "name": {"namespace": TAXONOMY_NAMESPACE, "localName": "RevisionAxis"},
            "value": "inspection-v2",
        }])
        self.assertEqual(cost["period"], "2027-12-11T00:00:00/2028-01-01T00:00:00")
        self.assertEqual(cost["unit"], {"namespace": ISO_CURRENCY, "localName": "EUR"})
        self.assertEqual(cost["value"], "125000.37")
        self.assertEqual(cost["decimals"], 2)
        self.assertEqual(cost["assertionKind"], "estimate")
        self.assertEqual(cost["provenance"]["reportDigest"], report["reportDigest"])
        self.assertEqual(read_report(FIXTURES / "valid-approval-absent.json")["assertions"][0]["value"], "false")

    def test_nil_and_omitted_fact_are_distinct(self):
        source = FIXTURES / "valid-nil.json"
        report = read_report(source)
        self.assertTrue(report["assertions"][1]["nil"])
        self.assertIsNone(report["assertions"][1]["value"])
        self.assertFalse(report["assertions"][1]["decimalsPresent"])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "omitted.json"
            document = json.loads(source.read_bytes())
            del document["facts"]["fCost"]
            path.write_text(json.dumps(document))
            self.assertEqual([fact["factId"] for fact in read_report(path)["assertions"]], ["fApproval"])

    def test_rounded_consistent_duplicates_remain_separate_assertions(self):
        facts = read_report(FIXTURES / "valid-rounded-duplicates.json")["assertions"]
        self.assertEqual([(fact["value"], fact["decimals"]) for fact in facts[1:]], [
            ("125000.37", 2), ("125000.4", 1),
        ])

    def test_invalid_reports_require_meaningful_processor_diagnostics(self):
        expected = {
            "inconsistent-duplicates.json": "oime:disallowedDuplicateFacts",
            "invalid-concept.json": "oime:unknownConcept",
            "invalid-currency.json": "utre:error-NumericFactUtrInvalid",
            "invalid-datatype.json": "xbrlje:invalidFactValue",
            "invalid-period.json": "oime:invalidPeriodDimension",
            "invalid-revision-dimension.json": "xbrldie:PrimaryItemDimensionallyInvalidError",
            "invalid-unit.json": "oimce:invalidUnitStringRepresentation",
            "unresolved-taxonomy.json": "oime:invalidTaxonomy",
        }
        for name, code in expected.items():
            with self.subTest(name=name):
                validation = validate_report(FIXTURES / name)
                self.assertTrue(validation["processorCompleted"])
                self.assertFalse(validation["valid"])
                self.assertIn(code, {entry["code"] for entry in validation["diagnostics"] if entry["severity"] == "error"})
        with self.assertRaises(XbrlValidationError):
            read_report(FIXTURES / "inconsistent-duplicates.json")

    def test_missing_entity_cannot_enter_the_decision_profile(self):
        document = json.loads((FIXTURES / "valid.json").read_bytes())
        del document["facts"]["fCost"]["dimensions"]["entity"]
        with tempfile.TemporaryDirectory() as directory:
            candidate = Path(directory) / "unscoped.json"
            candidate.write_text(json.dumps(document))
            result = validate_report(candidate)
            self.assertFalse(result["valid"])
            self.assertIn("wse:missingFactContext", {entry["code"] for entry in result["diagnostics"]})

    def test_omitted_facts_object_cannot_bypass_the_profile(self):
        document = json.loads((FIXTURES / "valid.json").read_bytes())
        del document["facts"]
        with tempfile.TemporaryDirectory() as directory:
            candidate = Path(directory) / "no-facts-object.json"
            candidate.write_text(json.dumps(document))
            result = validate_report(candidate)
            self.assertTrue(result["processorCompleted"])
            self.assertFalse(result["valid"])
            self.assertIn("wse:missingFactsObject", {entry["code"] for entry in result["diagnostics"]})

    def test_report_cannot_select_a_remote_or_traversal_taxonomy(self):
        document = json.loads((FIXTURES / "valid.json").read_bytes())
        with tempfile.TemporaryDirectory() as directory:
            candidate = Path(directory) / "unsafe.json"
            for selector in ("../../wse-1.0.0.xsd", "https://example.org/wse-1.0.0.xsd"):
                with self.subTest(selector=selector):
                    document["documentInfo"]["taxonomy"] = [selector]
                    candidate.write_text(json.dumps(document))
                    result = validate_report(candidate)
                    self.assertFalse(result["valid"])
                    self.assertFalse(result["processorCompleted"])
                    self.assertEqual(result["diagnostics"][0]["code"], "wse:unsafeTaxonomySelector")

    def test_export_revalidates_reports_and_resolves_colocated_taxonomy(self):
        assessment = {
            "decisionId": "shipment-2027-12-11",
            "reportingEntity": ENTITY,
            "actionDate": "2027-12-11",
            "status": "review-required",
            "alternatives": [
                {"findings": [{"ruleId": "release"}]},
                {"findings": [{"ruleId": "release"}, {"ruleId": "recordkeeping"}]},
            ],
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "out" / "assessment.json"
            validation = write_result(assessment, path)
            self.assertTrue(validation["valid"])
            self.assertTrue(path.with_name(TAXONOMY_ENTRY).is_file())
            self.assertEqual(read_report(path)["reportDigest"], validation["reportDigest"])
            count, status = read_report(path)["assertions"]
            self.assertEqual(count["value"], "2")
            self.assertEqual(status["value"], "review-required")
            self.assertEqual(status["entity"], ENTITY)
            self.assertEqual(status["dimensions"][0]["value"], assessment["decisionId"])
            own_taxonomy = path.with_name(TAXONOMY_ENTRY)
            own_taxonomy.write_text("Other taxonomy")
            with self.assertRaisesRegex(ValueError, "destination conflicts"):
                write_result(assessment, path)
            self.assertEqual(own_taxonomy.read_text(), "Other taxonomy")
