"""Trust boundaries outside the original challenge."""
from copy import deepcopy
import unittest

from wse.commitment import assess, example, evidence
from wse.meeting import template
from wse.followthrough import journey, start, step, reopen


class Packet(unittest.TestCase):
    def test_empty_draft(self):
        p = template()
        self.assertEqual(p["records"],[])
        self.assertEqual(assess(p)["recommendation"]["eligibleIds"],[])
        self.assertIsNone(p["options"][1]["rights"]["domestic"])

    def test_scope_cannot_be_inferred_from_grant(self):
        for name, state in ((None,"missing"),(False,"outside")):
            p = example()
            p["options"][1]["rights"]["domestic"] = name
            p["records"].append(evidence(p,"relay","customer","yes","SIM approval"))
            a = assess(p)
            self.assertNotIn("relay",a["recommendation"]["eligibleIds"])
            findings = a["alternatives"][1]["findings"]
            self.assertEqual(next(f["coverage"] for f in findings if f["ruleId"]=="rights.boundary"),state)

    def test_branch_separation(self):
        original, buyer, decision, withdrawal, delivered = journey()
        self.assertEqual(withdrawal["decision"]["consideredHead"],buyer["head"])
        self.assertEqual(withdrawal["events"][:len(decision["events"])], decision["events"])
        self.assertEqual(delivered["events"][:len(decision["events"])], decision["events"])
        with self.assertRaises(ValueError):
            reopen(decision,delivered["head"])
        self.assertEqual(withdrawal["reopen"], ["relay/environment.deadline"])
        self.assertEqual(withdrawal["versions"][-1]["unchangedFindings"],71)
        self.assertEqual(delivered["observations"][0]["vsPlan"],4)
        self.assertIsNone(original["decision"])

    def test_amendment_and_knowledge_limits(self):
        d = start(example())
        p = deepcopy(d["versions"][0]["proposal"])
        p["records"][0]["state"] = "withdrawn"
        with self.assertRaises(ValueError):
            step(d,dict(type="revise",proposal=p,reason="Alter a past record"))
        p = example()
        p["records"].append(evidence(p,"relay","customer","yes","SIM approval","2026-12-14"))
        with self.assertRaises(ValueError):
            start(p)
        self.assertEqual(assess(p),assess(example()))

    def test_unchanged_equipment_cannot_replace_external_approval(self):
        p = example()
        p["cutoff"] = "2026-12-14"
        p["records"].append(evidence(p,"relay","customer","yes","SIM buyer"))
        p["records"].append(evidence(p,"relay","environment.industry","no","SIM regulator"))
        a = assess(p)
        self.assertEqual(a["alternatives"][1]["status"],"blocked-under-assessed-rules")
        self.assertNotIn("relay",a["recommendation"]["eligibleIds"])
