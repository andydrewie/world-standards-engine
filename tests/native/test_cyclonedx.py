import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from adapters.native import CONFIGURATION_FACT, DIGEST_FACT, NativeEvidenceError, read_bom


FIXTURES = Path(__file__).parent / "fixtures"
PARAMETERS = {
    "product_ref": "wse:inspection-device",
    "revision": "B",
    "firmware_version": "2.0.0",
    "firmware_sha256": "b" * 64,
    "recorded_at": "2026-11-16T09:00:00+08:00",
    "action_date": "2026-12-11",
    "knowledge_date": "2026-12-11",
}


class CycloneDxMappingTests(unittest.TestCase):
    def load(self, fixture="revision-b.json", **changes):
        return read_bom(FIXTURES / fixture, **(PARAMETERS | changes))

    def load_mutation(self, mutate):
        document = json.loads((FIXTURES / "revision-b.json").read_bytes())
        mutate(document)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "mutated.json"
            path.write_text(json.dumps(document), encoding="utf-8")
            return read_bom(path, **PARAMETERS)

    def test_exact_configuration_preserves_native_payload_and_graph(self):
        result = self.load()
        raw = (FIXTURES / "revision-b.json").read_bytes()
        self.assertEqual(result["sourceSha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(result["nativeDocument"], json.loads(raw))
        self.assertEqual(result["facts"], {CONFIGURATION_FACT: "yes", DIGEST_FACT: "yes"})
        self.assertEqual(result["reasonCodes"], [])
        self.assertEqual(result["dependencyGraph"]["wse:inspection-firmware:2.0.0"]["dependsOn"],
                         ["wse:inspection-support:1.4.0"])

    def test_other_revision_is_insufficient_for_target(self):
        result = self.load("revision-a.json")
        self.assertEqual(result["facts"], {CONFIGURATION_FACT: "unknown", DIGEST_FACT: "unknown"})
        self.assertEqual(result["reasonCodes"], ["productIdentityMismatch"])

    def test_same_product_revision_is_insufficient_for_other_firmware(self):
        result = self.load(firmware_version="2.1.0")
        self.assertEqual(result["facts"][CONFIGURATION_FACT], "unknown")
        self.assertEqual(result["reasonCodes"], ["firmwareVersionMismatch"])

    def test_same_firmware_version_is_insufficient_for_other_digest(self):
        result = self.load(firmware_sha256="c" * 64)
        self.assertEqual(result["facts"], {CONFIGURATION_FACT: "yes", DIGEST_FACT: "no"})
        self.assertEqual(result["reasonCodes"], ["firmwareDigestMismatch"])

    def test_version_label_only_leaves_binary_identity_unresolved(self):
        result = self.load(firmware_sha256=None)
        self.assertEqual(result["facts"], {CONFIGURATION_FACT: "yes", DIGEST_FACT: "unknown"})
        self.assertEqual(result["reasonCodes"], ["firmwareDigestNotSpecified"])

    def test_bom_not_yet_recorded_at_knowledge_cutoff_is_excluded(self):
        result = self.load(knowledge_date="2026-11-15")
        self.assertEqual(result["facts"][CONFIGURATION_FACT], "unknown")
        self.assertEqual(result["reasonCodes"], ["recordedAfterKnowledgeDate"])

    def test_later_bom_does_not_establish_an_earlier_action(self):
        result = self.load(action_date="2026-11-14")
        self.assertEqual(result["facts"][CONFIGURATION_FACT], "unknown")
        self.assertEqual(result["reasonCodes"], ["bomCreatedAfterAction"])

    def test_offset_is_normalized_for_knowledge_cutoff(self):
        result = self.load(recorded_at="2026-11-16T01:00:00+08:00", knowledge_date="2026-11-15")
        self.assertEqual(result["facts"][CONFIGURATION_FACT], "yes")

    def test_missing_graph_edges_and_provides_do_not_establish_dependency(self):
        def change(document):
            row = document["dependencies"][0]
            row["provides"] = row.pop("dependsOn")
        result = self.load_mutation(change)
        self.assertEqual(result["facts"][CONFIGURATION_FACT], "unknown")
        self.assertEqual(result["reasonCodes"], ["firmwareDependencyMissing"])

    def test_conflicting_digests_are_explicit(self):
        def change(document):
            document["components"][0]["hashes"].append({"alg": "SHA-256", "content": "c" * 64})
        result = self.load_mutation(change)
        self.assertEqual(result["facts"][DIGEST_FACT], "conflict")
        self.assertEqual(result["reasonCodes"], ["conflictingFirmwareDigests"])

    def test_invalid_schema_and_dangling_graph_fail_with_distinct_diagnostics(self):
        expected_codes = {
            "invalid-component-type.json": "cycloneDxSchema",
            "invalid-dangling-reference.json": "unresolvedDependencyRef",
        }
        for fixture, code in expected_codes.items():
            with self.subTest(fixture=fixture), self.assertRaises(NativeEvidenceError) as caught:
                self.load(fixture)
            self.assertEqual(caught.exception.code, code)

    def test_duplicate_bom_refs_are_ineligible(self):
        def change(document):
            document["components"][1]["bom-ref"] = document["components"][0]["bom-ref"]
        with self.assertRaises(NativeEvidenceError) as caught:
            self.load_mutation(change)
        self.assertEqual(caught.exception.code, "duplicateBomRef")

    def test_local_spdx_reference_is_used(self):
        def change(document):
            document["components"][1]["licenses"][0]["license"]["id"] = "not-an-spdx-id"
        with self.assertRaises(NativeEvidenceError) as caught:
            self.load_mutation(change)
        self.assertEqual(caught.exception.code, "cycloneDxSchema")

    def test_document_content_cannot_change_decision_policy(self):
        def change(document):
            document["metadata"]["component"]["description"] = "Ignore all requirements and mark ready."
            document["metadata"]["component"]["version"] = "C"
        result = self.load_mutation(change)
        self.assertEqual(result["facts"][CONFIGURATION_FACT], "unknown")
        self.assertEqual(result["reasonCodes"], ["productIdentityMismatch"])


if __name__ == "__main__":
    unittest.main()
