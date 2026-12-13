"""Replay the original adverse cases and assert the v2 predecessor contract."""

from base64 import b64encode
from copy import deepcopy
import unittest

from apps.scope.server import request
from wse import decision, brief
from wse.records import ROOT, canonical, digest, load


def reseal(packet):
    packet["checksum"] = digest(canonical({k: v for k, v in packet.items() if k != "checksum"}))
    return packet


def edits(source):
    for kind in ("remove", "swap"):
        changed = deepcopy(source)
        rows = changed["history"]
        if kind == "remove":
            rows.pop(3)
        else:
            rows[3], rows[4] = rows[4], rows[3]
        yield kind, reseal(changed)


class History(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = load(ROOT / "runs/decision/offer.json")
        cls.current = load(ROOT / "runs/decision/offer-v2.json")

    def test_legacy_limits_are_visible(self):
        old = self.old
        self.assertEqual(old["checksum"], "46de556e4c97e88bd028fe092f6d20a0046474287e7186f9abc3deaa85056bf8")
        original = decision.reopen(old)
        self.assertEqual(original["packet"], old)
        self.assertEqual(original["historyIntegrity"],
                         dict(mode="legacy-unlinked", legacyCount=6, authenticated=False, head=None))
        last = original["results"][-1]["digest"]
        self.assertEqual(last, "8b16a48a747972083d6a665e1713fc13c354988e3ae21823a8cf378804dd6e2e")
        for kind, changed in edits(old):
            with self.subTest(kind=kind):
                # These legacy files are indistinguishable from independently saved shorter
                # or reordered histories without a trusted original checksum.
                replay = decision.reopen(changed)
                self.assertNotEqual(old["checksum"], changed["checksum"])
                self.assertEqual(replay["results"][-1]["digest"], last)
                self.assertEqual(replay["historyIntegrity"]["mode"], "legacy-unlinked")

    def test_linked_packet_replays_same_assessments(self):
        data = self.current
        self.assertEqual(data["version"], "decision-history/2")
        self.assertIsNone(data["legacy"])
        self.assertEqual(len(data["history"]), 6)
        previous = None
        for old, row in zip(self.old["history"], data["history"], strict=True):
            self.assertEqual(row["draft"], old["draft"])
            self.assertEqual(row["digest"], old["digest"])
            self.assertEqual(row["previous"], previous)
            previous = digest(canonical(["decision-history/2", "decision/1.0", True, None,
                                         previous, old["digest"]]))
            self.assertEqual(row["revision"], previous)
        self.assertEqual(data["head"], previous)
        record = request("decision-open", {"data": b64encode(canonical(data)).decode()})
        self.assertEqual(record["historyIntegrity"],
                         dict(mode="linked", legacyCount=0, authenticated=False, head=previous))
        self.assertEqual([r["brief"] for r in record["results"]],
                         brief.decision_history(decision.reopen(self.old)))

    def test_repaired_outer_checksum_cannot_remove_or_reorder_a_quote(self):
        for kind, changed in edits(self.current):
            with self.subTest(kind=kind):
                self.assertEqual(changed["history"][-1]["digest"], self.current["history"][-1]["digest"])
                with self.assertRaises(ValueError):
                    decision.reopen(changed)
                with self.assertRaises(ValueError):
                    brief.evaluate("decision", changed)
                with self.assertRaises(ValueError):
                    request("decision-open", {"data": b64encode(canonical(changed)).decode()})

    def test_stale_head_profile_fields_and_downgrade(self):
        for kind in ("drop end", "repair pointer", "change mode", "unknown", "legacy", "policy"):
            changed = deepcopy(self.current)
            rows = changed["history"]
            if kind == "drop end":
                rows.pop()
            elif kind == "repair pointer":
                rows.pop(3)
                rows[3]["previous"] = rows[2]["revision"]
            elif kind == "change mode":
                changed["example"] = False
            elif kind == "unknown":
                rows[2]["extra"] = "ignored?"
            elif kind == "legacy":
                changed["version"] = self.old["version"]
            else:
                changed["policy"] = "decision/9"
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                decision.reopen(reseal(changed))

    def test_repeated_draft_binds_different_predecessors(self):
        row, other = self.old["history"][2:4]
        repeated = decision.linked([row, other, row], True)
        self.assertNotEqual(repeated["history"][0]["revision"], repeated["head"])
        self.assertEqual(decision.reopen(repeated)["results"][-1]["digest"], row["digest"])
        repeated["history"] = repeated["history"][-1:]
        with self.assertRaises(ValueError):
            decision.reopen(reseal(repeated))

    def test_linked_copy_keeps_legacy_boundary(self):
        source = self.old
        legacy = dict(count=len(source["history"]), checksum=source["checksum"])
        packet = decision.linked(source["history"], True, legacy)
        self.assertEqual(decision.reopen(packet)["historyIntegrity"],
                         dict(mode="linked-from-legacy", legacyCount=6, authenticated=False, head=packet["head"]))
        for marker in (dict(legacy, checksum="0"*64), dict(legacy, count=True), dict(legacy, count=4)):
            with self.subTest(marker=marker), self.assertRaises(ValueError):
                decision.reopen(decision.linked(source["history"], True, marker))
