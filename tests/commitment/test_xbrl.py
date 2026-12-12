"""The joint assessment projects each plan once under the pinned WSE taxonomy."""
from copy import deepcopy
from io import BytesIO
import subprocess
import sys
import unittest
from zipfile import ZipFile

from adapters.board_xbrl import commitment_zip, validate_commitment_report
from wse.commitment import assess, evidence, example
from wse.records import canonical, decode_json, digest


class CommitmentReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = example()
        cls.a = assess(cls.p)
        cls.archive = commitment_zip(cls.p, cls.a)
        with ZipFile(BytesIO(cls.archive)) as bundle:
            cls.report = bundle.read("assessment.json")
            cls.receipt = decode_json(bundle.read("validation.json"))
            cls.mapping = decode_json(bundle.read("mapping.json"))

    def test_joint_assessment_and_one_range_per_plan(self):
        facts = decode_json(self.report)["facts"]
        self.assertTrue(self.receipt["valid"])
        self.assertEqual(self.receipt["loadedFacts"], len(facts))
        self.assertEqual(self.receipt["reportDigest"], digest(self.report))
        self.assertEqual(self.mapping["model"], "commitment/1.0")
        self.assertIs(self.mapping["executionAuthorized"], False)
        self.assertEqual(self.mapping["issuerSourceForPreference"]["boundary"], "FY2025 consolidated group")
        self.assertEqual(facts["proposal"]["value"], self.p["id"])
        self.assertEqual(facts["assessmentStatus"]["value"], self.a["status"])
        self.assertEqual(facts.get("selected", {}).get("value"), self.a["recommendation"]["alternativeId"])
        for entry in facts.values():
            self.assertEqual(entry["dimensions"]["entity"], "company:22099131")
            self.assertEqual(entry["dimensions"]["board:DecisionAxis"], self.a["decisionId"])
        for name, field in (("Low", "low"), ("High", "high")):
            items = [f for f in facts.values() if f["dimensions"]["concept"] == f"board:Commitment{name}Estimate"]
            self.assertEqual(len(items), 3)
            self.assertEqual({f["dimensions"]["board:PlanAxis"]: int(f["value"]) for f in items},
                             {o["id"]: o[field] for o in self.p["options"]})
        for plan in self.a["alternatives"]:
            self.assertEqual(facts["status-" + plan["id"]]["value"], plan["status"])

    def test_cold_replay(self):
        # Rebuild from the serialized proposal and result with fresh Lean and Arelle processes.
        code = """
from adapters.board_xbrl import commitment_zip
from wse.records import decode_json, digest
import sys
print(digest(commitment_zip(*decode_json(sys.stdin.buffer.read()))))
"""
        result = subprocess.run([sys.executable, "-c", code], input=canonical([self.p, self.a]),
                                capture_output=True, check=True, timeout=60)
        self.assertEqual(result.stdout.decode().strip(), digest(self.archive))

    def test_stale_assessments_and_forged_permission_are_rejected(self):
        other = deepcopy(self.p)
        other["id"] = "ANOTHER-PROPOSAL"
        with self.assertRaisesRegex(ValueError, "fresh evaluation"):
            commitment_zip(other, self.a)
        with self.assertRaisesRegex(ValueError, "fresh evaluation"):
            commitment_zip(self.p, dict(self.a, executionAuthorized=True))

    def test_customer_withdrawal_reopens_the_recommended_plan(self):
        p = deepcopy(self.p)
        self.assertNotIn("selected", decode_json(self.report)["facts"])
        p["cutoff"] = "2026-12-13"
        p["records"].append(evidence(p, "relay", "customer", "yes", "SIM/consent"))
        with ZipFile(BytesIO(commitment_zip(p, assess(p)))) as z:
            old = z.read("assessment.json")
        self.assertEqual(decode_json(old)["facts"]["selected"]["value"], "relay")
        p["cutoff"] = "2026-12-14"
        p["records"].append(evidence(p, "relay", "customer", "withdrawn", "SIM/recall"))
        current = assess(p)
        self.assertFalse(validate_commitment_report(old, p, current)["valid"])
        with ZipFile(BytesIO(commitment_zip(p, current))) as z:
            facts = decode_json(z.read("assessment.json"))["facts"]
        self.assertNotIn("selected", facts)
        self.assertEqual(facts["status-relay"]["value"], "review-required")
        self.assertEqual(facts["high-relay"]["value"], decode_json(old)["facts"]["high-relay"]["value"])

    def test_stale_plan_and_malformed_monetary_fact(self):
        # The processor can load a previous version's plan identifier. WSE must
        # independently reject that otherwise valid context.
        for dimension, value, code in [
            ("board:PlanAxis", "retired-plan", "board:factMismatch"),
            ("unit", "company:shift", "xbrl.4.8.2:monetaryFactUnit-notMonetaryMeasure"),
        ]:
            with self.subTest(dimension=dimension):
                report = decode_json(self.report)
                report["facts"]["high-" + self.p["options"][0]["id"]]["dimensions"][dimension] = value
                receipt = validate_commitment_report(canonical(report), self.p, self.a)
                self.assertTrue(receipt["processorCompleted"] and receipt["taxonomyResolved"])
                self.assertFalse(receipt["valid"])
                self.assertIn(code, [d["code"] for d in receipt["diagnostics"]])
