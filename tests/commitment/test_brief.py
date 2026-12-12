"""What the chair, proposal owner and reviewer receive in each exported brief."""
from copy import deepcopy
import unittest

from wse.commitment import example
from wse.commitment_brief import brief
from wse.followthrough import journey, reopen, start, step


class DirectorBrief(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.draft, cls.reviewed, cls.meeting, cls.withdrawn, cls.outcome = journey()

    def test_evidence_changes_assessment_and_preserves_dissent(self):
        original = brief(self.draft)
        for phrase in ("Outside current capability", "Conflicting evidence", "Missing evidence",
                       "Peak day · 750 min", "1 day to spare", "11 days late",
                       "No eligible option", "No decision recorded", "No company participation"):
            self.assertIn(phrase, original)
        self.assertNotIn("SIM/Buyer/rider-12", original)
        for language, preference in (("en", "Only option within filters · Partner line"),
                                     ("zh-Hant", "唯一符合篩選條件的方案 · 協力產線")):
            with self.subTest(language):
                text = brief(self.reviewed, language)
                self.assertIn(preference, text)
                self.assertIn("SIM/Buyer/rider-12", text)
                self.assertIn(self.draft["challenges"][0]["text"], text)
                self.assertNotIn(self.meeting["decision"]["text"], text)

    def test_conditional_choice_survives_both_continuations(self):
        d = self.meeting["decision"]
        for language in ("en", "zh-Hant"):
            for doc in (self.withdrawn, self.outcome):
                text = brief(doc, language)
                for key in ("text", "owner", "due", "condition", "decisionId", "consideredHead"):
                    self.assertIn(d[key], text)
                self.assertIn(doc["head"], text)
                self.assertEqual(text, brief(reopen(doc), language))
        withdrawn = brief(self.withdrawn)
        self.assertIn("Review required · relay/environment.deadline", withdrawn)
        self.assertIn("environment.agency · Unknown · Withdrawn", withdrawn)
        self.assertIn("pcode=O0090001", withdrawn)
        self.assertNotIn("SIM/receiving+ledger/17", withdrawn)
        outcome = brief(self.outcome, "zh-Hant")
        for phrase in ("須重新審議 · relay/delivery · relay/funding", "SIM/test-slot/8",
                       "模擬交付 · 2027-02-08 · 延遲 3 天", "與計畫日差 +4",
                       "742,000,000", "+32,000,000", "SIM/receiving+ledger/17"):
            self.assertIn(phrase, outcome)
        self.assertNotIn("SIM/Agency/withdraw-4", outcome)

    def test_missing_values_and_distinct_labels(self):
        p = example()
        p.update(id="SITE-C", owner="Facilities", action="Reserve another site.", basis=None,
                 route="unknown", records=[], capBps=None)
        p["options"].reverse()
        p["options"][0].update(low=None, high=None, days=None, id="dry", label="Dry run")
        text = brief(start(p))
        self.assertIn("Dry run [dry]", text)
        self.assertIn("dry · Unknown · Delivery date unknown", text)
        self.assertIn("Route open", text)
        self.assertIn("Facilities", text)
        self.assertNotIn("None", text)
        self.assertNotIn("LINE-07", text)
        self.assertNotIn("Spending preference", text)

    def test_revised_authority_and_multiple_objections(self):
        doc = step(self.meeting, dict(type="challenge", target="proposal", kind="question",
                   author="Operations", text="Does this cover a substitute partner?"))
        p = deepcopy(doc["versions"][-1]["proposal"])
        p.update(route="manager", basis="New terms requiring review")
        text = brief(step(doc, dict(type="revise", proposal=p, reason="Revisit mandate")))
        self.assertIn("Proposed route · Delegated manager", text)
        self.assertIn("New terms requiring review", text)
        self.assertIn("v2 · 2026-12-14 · Board", text)
        self.assertIn("SIM · articles A2", text)
        self.assertIn("relay/governance", text)
        for challenge in doc["challenges"]:
            self.assertIn(challenge["text"], text)


if __name__ == "__main__":
    unittest.main()
