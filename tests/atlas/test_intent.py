"""Mandates are declared, dated context. Findings still come from the Lean review."""

from copy import deepcopy
import unittest

from wse import atlas
from wse.atlas_browser import TASKS
from wse.records import ROOT, load

TODAY = atlas.SNAPSHOT
TOMORROW = "2026-12-15"
TIERS = "nist-sp-1326.tiers"
ARGS = ["start", "--proposal", "Second supplier", "--entity", "Example Co", "--site", "Line 7",
        "--period", "2027", "--action-date", "2027-01-01",
        "--intent", str(ROOT / "research/atlas/intent.json")]


class IntentReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = atlas.catalog()
        cls.packet = atlas.dispatch([*ARGS, "--source", "nist-sp-1326"])

    def add(self, packet, lane, state, when=TODAY, key=TIERS):
        return atlas.record(packet, self.sources, key=key, lane=lane, state=state, recorded=when,
                            reviewer="Supply review team", ref="Test case " + state)

    def test_shared_foundry_is_a_lead_only(self):
        report = atlas.assess(self.packet, self.sources, TODAY)
        self.assertEqual(report["schema"], "wse-source-result/2")
        b = report["decisionBrief"]
        self.assertEqual(set(b), {"intent", "authority", "compliance", "integrity", "resilience",
                                  "economics", "stewardship", "adaptability"})
        self.assertEqual(b["compliance"]["selectedFindings"], {"unresolved": 5})
        self.assertIn(TIERS, b["compliance"]["followUp"])
        link, = b["resilience"]["sharedDependencies"]
        self.assertEqual((link["kind"], link["resource"]), ("foundry", "fab-07"))
        self.assertEqual(link["suppliers"], ["supplier-a", "supplier-b"])
        self.assertEqual(len(link["references"]), 2)
        self.assertFalse(b["authority"]["executionAuthorized"])
        self.assertFalse(b["resilience"]["independenceEstablished"])
        self.assertEqual(b["integrity"]["packetSha256"], report["visiblePacketSha256"])

    def test_review_veto_and_replay(self):
        scoped = self.add(self.packet, "scope", "yes")
        adverse = self.add(scoped, "evidence", "no")
        report = atlas.review(adverse, self.sources, TODAY)
        self.assertEqual(report["counts"], {"condition-unmet": 1, "unresolved": 4})
        self.assertIn(TIERS, report["decisionBrief"]["compliance"]["followUp"])
        opposed = self.add(adverse, "evidence", "yes")
        conflict = atlas.review(opposed, self.sources, TODAY)
        self.assertEqual(conflict["decisionBrief"]["integrity"]["disputed"], [TIERS])
        agreed = self.add(scoped, "evidence", "yes")
        initial = atlas.review(agreed, self.sources, TODAY)
        self.assertNotIn(TIERS, initial["decisionBrief"]["compliance"]["followUp"])
        revoked = self.add(agreed, "evidence", "withdrawn", TOMORROW)
        updated = atlas.assess(revoked, self.sources, TOMORROW, TODAY)
        self.assertEqual(updated["comparison"]["previousSha256"], initial["visiblePacketSha256"])
        change, = updated["comparison"]["changed"]
        self.assertEqual(change["key"], TIERS)
        self.assertEqual(updated["comparison"]["unchanged"], 4)
        self.assertIn(TIERS, updated["decisionBrief"]["compliance"]["followUp"])
        self.assertEqual(initial["counts"]["satisfied"], 1)
        self.assertFalse(initial["executionAuthorized"])

    def test_changed_mandate_cannot_reuse_findings(self):
        positive = self.add(self.add(self.packet, "scope", "yes"), "evidence", "yes")
        for field, replacement in (("values", ["Favor price"]), ("owner", "New committee"),
                                   ("dependencies", []), ("version", "Revision 2")):
            with self.subTest(field=field):
                p = deepcopy(positive)
                p["context"]["intent"][field] = replacement
                report = atlas.review(p, self.sources, TODAY)
                f = next(f for f in report["findings"] if f["ruleId"] == TIERS)
                self.assertEqual(f["evaluation"], "unresolved")
                self.assertEqual(f["scopeReview"]["fit"], "wrong-scope")
                self.assertEqual(f["evidenceReview"]["fit"], "wrong-scope")

    def test_declarations_cannot_backdate_or_claim_authority(self):
        future = deepcopy(self.packet)
        future["context"]["intent"]["declaredOn"] = TOMORROW
        with self.assertRaisesRegex(ValueError, "predates"):
            atlas.review(future, self.sources, TODAY)
        with self.assertRaisesRegex(ValueError, "predates"):
            self.add(future, "scope", "yes")
        for change in ({"executionAuthorized": True}, {"owner": "unknown"}, {"values": []},
                       {"declaredOn": "2027-01-02"}, {"dependencies": [{}]}):
            p = deepcopy(self.packet)
            p["context"]["intent"].update(change)
            with self.assertRaises(ValueError):
                atlas.validate(p, self.sources)
        with self.assertRaises(ValueError):
            atlas.validate({**self.packet, "schema": atlas.SCHEMA}, self.sources)

    def test_no_inference_from_missing_or_different_ids(self):
        p = atlas.dispatch([*ARGS, "--source", "isa-200"])
        intent = p["context"]["intent"]
        a, b = intent["dependencies"][:2]
        for links in ([], [a], [a, dict(b, kind="warehouse")], [a, dict(b, resource="other-fab")]):
            intent["dependencies"] = links
            bview = atlas.review(p, self.sources, TODAY)["decisionBrief"]
            self.assertEqual(bview["compliance"]["manualSources"], ["isa-200"])
            self.assertFalse(bview["resilience"]["independenceEstablished"])
            self.assertFalse(bview["resilience"]["sharedDependencies"])
        intent["dependencies"] = [a, dict(a, ref="Second report")]
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            atlas.validate(p, self.sources)

    def test_brief_edits_do_not_mutate_the_packet_view(self):
        p = atlas.dispatch([*ARGS, "--source", "isa-200"])
        report = atlas.review(p, self.sources, TODAY)
        report["decisionBrief"]["stewardship"]["values"].clear()
        report["decisionBrief"]["compliance"]["manualSources"].clear()
        self.assertEqual(report["context"], p["context"])
        self.assertEqual(report["coverageGaps"], ["isa-200"])

    def test_task_pins_only_selected_editions(self):
        p = atlas.dispatch([*ARGS, "--task", "hardware"])
        self.assertEqual([s["id"] for s in p["sources"]], sorted(TASKS["hardware"]["ids"]))
        self.assertEqual(p["context"]["intent"], load(ROOT / "research/atlas/intent.json"))
        self.assertFalse(p["records"])
        with self.assertRaisesRegex(ValueError, "Choose a task"):
            atlas.dispatch([*ARGS, "--task", "everything"])
