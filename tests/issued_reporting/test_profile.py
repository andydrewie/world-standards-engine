from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from adapters.issued_reporting import (
    ARTIFACTS,
    DEI_NAMESPACE,
    ENTRY_POINTS,
    GAAP_NAMESPACE,
    PROFILE,
    SRT_NAMESPACE,
    XbrlValidationError,
    artifact_path,
    cache_directory,
    read_report,
    validate_report,
)
from wse.records import load


FIXTURES = Path(__file__).parent / "fixtures"
FULL = FIXTURES / "valid-two-year.json"


class IssuedTaxonomyProfileTest(unittest.TestCase):
    def test_preserves_concepts_periods_entity_units_and_provenance(self):
        report = read_report(FULL)
        validation = report["validation"]
        facts = {fact["factId"]: fact for fact in report["assertions"]}
        self.assertEqual(validation["profile"], PROFILE)
        self.assertTrue(validation["taxonomyResolved"])
        self.assertTrue(validation["processorCompleted"])
        self.assertEqual(validation["taxonomy"]["entryPoints"], list(ENTRY_POINTS))
        self.assertEqual(set(validation["taxonomy"]["sha256"]), {doc["url"] for doc in ARTIFACTS})
        self.assertEqual(facts["filingForm"]["concept"], {"namespace": DEI_NAMESPACE, "localName": "DocumentType"})
        self.assertEqual(facts["filingForm"]["value"], "10-K")
        self.assertEqual(facts["filingForm"]["period"], "2025-01-01T00:00:00/2026-01-01T00:00:00")
        self.assertEqual(facts["fiscalYearClose"]["value"], "2025-12-31")
        self.assertEqual(facts["assets2024"]["period"], "2025-01-01T00:00:00")
        assets = facts["assets2025"]
        self.assertEqual(assets["period"], "2026-01-01T00:00:00")
        self.assertEqual(assets["concept"], {"namespace": GAAP_NAMESPACE, "localName": "Assets"})
        self.assertEqual(assets["unit"], {"namespace": "http://www.xbrl.org/2003/iso4217", "localName": "USD"})
        self.assertEqual(assets["entity"], {"scheme": "http://www.sec.gov/CIK", "identifier": "0000000000"})
        self.assertEqual(assets["value"], "17400000")
        self.assertEqual(assets["decimals"], 0)
        self.assertEqual(assets["dimensions"], [])
        self.assertEqual(assets["provenance"]["reportDigest"], report["reportDigest"])

    def test_accepts_parent_only_scope_and_preserves_the_explicit_member(self):
        report = read_report(FIXTURES / "valid-parent-only-prior.json")
        facts = {fact["factId"]: fact for fact in report["assertions"]}
        self.assertEqual(facts["assets2024"]["dimensions"], [{
            "name": {"namespace": SRT_NAMESPACE, "localName": "ConsolidationItemsAxis"},
            "value": "srt:ParentCompanyMember",
            "valueQName": {"namespace": SRT_NAMESPACE, "localName": "ParentCompanyMember"},
        }])
        self.assertEqual(facts["assets2025"]["dimensions"], [])

    def test_validator_accepts_profile_with_missing_prior_anchors(self):
        report = read_report(FIXTURES / "valid-missing-prior.json")
        self.assertEqual(
            {fact["factId"] for fact in report["assertions"]},
            {"assets2025", "liabilitiesAndEquity2025", "filingForm", "fiscalYearClose", "registrantCik"},
        )

    def test_issued_schema_rejects_invalid_values_contexts_and_units(self):
        cases = (
            ("concept", {"concept": "us-gaap:UndefinedAssets"}, "oime:unknownConcept"),
            ("period", {"period": "2025-01-01T00:00:00/2026-01-01T00:00:00"}, "oime:invalidPeriodDimension"),
            ("unit", {"unit": "xbrl:shares"}, "utre:error-NumericFactUtrInvalid"),
            ("member", {"srt:ConsolidationItemsAxis": "srt:NoSuchMember"}, "xbrldie:ExplicitMemberUndefinedQNameError"),
            ("value", "incorrect", "xbrlje:invalidFactValue"),
            ("duplicate", "18500000", "oime:disallowedDuplicateFacts"),
        )
        with tempfile.TemporaryDirectory() as dir_path:
            for name, delta, diagnostic in cases:
                with self.subTest(failure=name):
                    document = load(FULL)
                    if name == "value":
                        document["facts"]["fiscalYearClose"]["value"] = delta
                    elif name == "duplicate":
                        duplicate = deepcopy(document["facts"]["assets2025"])
                        duplicate["value"] = delta
                        document["facts"]["conflictingAssets"] = duplicate
                    else:
                        document["facts"]["assets2025"]["dimensions"].update(delta)
                    path = Path(dir_path) / f"{name}.json"
                    path.write_text(json.dumps(document), encoding="utf-8")
                    validation = validate_report(path)
                    self.assertTrue(validation["processorCompleted"])
                    self.assertFalse(validation["valid"])
                    self.assertIn(diagnostic, {item["code"] for item in validation["diagnostics"]})
                    with self.assertRaises(XbrlValidationError):
                        read_report(path)

    def test_rejects_taxonomy_substitution_before_processor_load(self):
        document = load(FULL)
        document["documentInfo"]["taxonomy"][1] = "https://example.invalid/unsupported.xsd"
        with tempfile.TemporaryDirectory() as dir_path:
            path = Path(dir_path) / "substitution.json"
            path.write_text(json.dumps(document), encoding="utf-8")
            validation = validate_report(path)
        self.assertFalse(validation["processorCompleted"])
        self.assertEqual(validation["diagnostics"][0]["code"], "wse:unsupportedTaxonomy")

    def test_missing_or_modified_taxonomy_fails_closed(self):
        with tempfile.TemporaryDirectory() as dir_path:
            cache_dir = Path(dir_path)
            missing = validate_report(FULL, cache_dir=cache_dir)
            self.assertFalse(missing["taxonomyResolved"])
            self.assertEqual(missing["diagnostics"][0]["code"], "wse:issuedTaxonomyUnavailable")
            for artifact in ARTIFACTS:
                if artifact["acquisition"] != "issuer":
                    continue
                path = artifact_path(cache_dir, artifact["url"])
                path.parent.mkdir(parents=True, exist_ok=True)
                contents = artifact_path(cache_directory(), artifact["url"]).read_bytes()
                path.write_bytes(contents if artifact["url"] != ENTRY_POINTS[0] else contents[:-1] + b"0")
            changed = validate_report(FULL, cache_dir=cache_dir)
            self.assertFalse(changed["processorCompleted"])
            self.assertFalse(changed["valid"])
            self.assertEqual(changed["diagnostics"][0]["code"], "wse:issuedTaxonomyUnavailable")
            self.assertIn("SHA-256", changed["diagnostics"][0]["message"])


if __name__ == "__main__":
    unittest.main()
