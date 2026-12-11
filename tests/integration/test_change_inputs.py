"""Checks on processor-validated synthetic inputs, separate from the decision oracle."""

from copy import deepcopy
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from adapters.xbrl import read_report, XbrlValidationError
from wse import change_inputs
from wse.records import ROOT, canonical, digest, load


def read(company="tsmc", option="switch", knowledge="2026-12-12", firmware="current", approval="current"):
    return change_inputs.read_inputs(company, option, knowledge, firmware, approval)


class ChangeInputTests(unittest.TestCase):
    def mutable_fixture(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        directory = shutil.copytree(change_inputs.DIRECTORY, root / "trial")
        self.enterContext(patch.multiple(change_inputs, ROOT=root, DIRECTORY=directory))
        return directory

    def test_company_and_revision_specific_report_selection(self):
        for company in ("tsmc", "umc"):
            for option, revision, amount in (("switch", "R2", 160000), ("retain", "R1", 220000), ("backup", "B1", 310000)):
                with self.subTest(company=company, option=option):
                    result = read(company, option)
                    self.assertEqual(result["reportingEntity"]["identifier"], company + "-trial")
                    self.assertEqual(result["costTwd"], amount)
                    self.assertEqual(result["facts"], {"supplierApproved": "yes", "configuration": "yes", "digest": "yes"})
                    approval, estimate, controller = result["evidence"]
                    for record in result["evidence"]:
                        self.assertTrue(record["synthetic"])
                        self.assertEqual(record["sha256"], digest((ROOT / record["path"]).read_bytes()))
                    self.assertEqual(approval["details"]["matchedFactIds"], [f"{company}-{revision}"])
                    self.assertTrue(approval["details"]["validation"]["valid"])
                    self.assertTrue(estimate["details"]["validation"]["valid"])
                    self.assertEqual(estimate["details"]["assertion"]["entity"], result["reportingEntity"])
                    self.assertEqual(controller["details"]["trial"], {
                        "entity": result["reportingEntity"], "option": option, "materialRevision": revision,
                    })
                    self.assertEqual(controller["details"]["inventory"]["nativeDocument"], load(ROOT / controller["path"]))

    def test_absent_or_unrelated_approval_is_distinct_from_denial(self):
        for mode, expected in (("old", "unknown"), ("missing", "unknown"), ("denied", "no")):
            with self.subTest(approval=mode):
                result = read(approval=mode)
                self.assertEqual(result["facts"]["supplierApproved"], expected)
                self.assertEqual(result["costTwd"], 160000)
        with self.assertRaisesRegex(ValueError, "Knowledge date"):
            read(knowledge="2026-12-11")

    def test_revalidation_and_no_approval_transfer_between_companies(self):
        path = self.mutable_fixture() / "approval-current.json"
        self.assertEqual(read()["facts"]["supplierApproved"], "yes")
        claims = load(path)
        del claims["facts"]["tsmc-R2"]
        path.write_bytes(canonical(claims))
        self.assertEqual(read("tsmc")["facts"]["supplierApproved"], "unknown")
        self.assertEqual(read("umc")["facts"]["supplierApproved"], "yes")
        claims["facts"]["umc-R2"]["value"] = "approved"
        path.write_bytes(canonical(claims))
        with self.assertRaises(XbrlValidationError):
            read("umc")

    def test_controller_revision_cannot_establish_artifact_identity_alone(self):
        for mode, fit, artifact, reason in (
            ("changed", "yes", "no", "firmwareDigestMismatch"),
            ("conflict", "yes", "conflict", "conflictingFirmwareDigests"),
            ("missing", "unknown", "unknown", "inventoryMissing"),
        ):
            with self.subTest(firmware=mode):
                result = read(firmware=mode)
                self.assertEqual(result["facts"]["configuration"], fit)
                self.assertEqual(result["facts"]["digest"], artifact)
                self.assertEqual(result["evidence"][2]["reasonCodes"], [reason])

    def test_later_inventory_cannot_leak_into_earlier_snapshots(self):
        def dated(knowledge):
            return change_inputs.read_inputs(
                "umc", "switch", knowledge, "changed", "current", controller_recorded="2026-12-18",
            )

        before = dated("2026-12-17")
        self.assertEqual(before["facts"]["digest"], "unknown")
        self.assertIsNone(before["evidence"][2]["sha256"])
        self.assertNotIn("inventory", before["evidence"][2]["details"])
        after = dated("2026-12-18")
        self.assertEqual(after["facts"]["digest"], "no")
        self.assertEqual(after["evidence"][2]["recordedAt"], "2026-12-18")
        self.assertEqual(after["evidence"][2]["details"]["inventory"]["recordedAt"], "2026-12-18")

    def test_estimates_must_belong_to_the_alternative(self):
        directory = self.mutable_fixture()
        shutil.copyfile(directory / "estimate-retain.json", directory / "estimate-switch.json")
        with self.assertRaisesRegex(ValueError, "option binding"):
            read()

    def test_unsupported_estimate_context_cannot_drive_ranking(self):
        directory = self.mutable_fixture()
        path, scope = directory / "estimate-switch.json", directory / "estimate-scope.json"
        original, binding = load(path), load(scope)
        for field, value in (("unit", "iso4217:EUR"), ("decimals", -1),
                             ("period", "2027-01-15T00:00:00/2027-02-16T00:00:00"),
                             ("entity", "trial:other-trial"), ("value", "160000.4")):
            with self.subTest(field=field):
                report = deepcopy(original)
                fact = report["facts"]["tsmc-R2"]
                target = fact if field in ("value", "decimals") else fact["dimensions"]
                target[field] = value
                path.write_bytes(canonical(report))
                binding["options"]["switch"]["reportSha256"] = digest(path.read_bytes())
                scope.write_bytes(canonical(binding))
                with self.assertRaisesRegex(ValueError, "scoped remediation|whole TWD|integral in TWD"):
                    read()

    def test_export_is_processor_validated_and_refers_to_synthetic_entity(self):
        entity = read("umc")["reportingEntity"]
        result = {
            "decisionId": "trial-13", "reportingEntity": entity,
            "actionDate": "2027-01-15", "status": "review-required",
            "alternatives": [{"findings": [{"ruleId": "approval"}]},
                             {"findings": [{"ruleId": "approval"}, {"ruleId": "inventory"}]}],
        }
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "assessment.json"
            validation = change_inputs.export_result(result, path)
            self.assertTrue(validation["valid"])
            report = read_report(path)
            self.assertEqual(report["reportDigest"], validation["reportDigest"])
            facts = {row["factId"]: row for row in report["assertions"]}
            self.assertEqual(facts["assessmentStatus"]["entity"], entity)
            self.assertEqual(facts["assessmentStatus"]["value"], "review-required")
            self.assertEqual(facts["assessedRuleCount"]["value"], "2")
