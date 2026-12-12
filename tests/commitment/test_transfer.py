"""The independently prepared exercise is an additional case, outside the frozen denominator."""
from unittest import TestCase

from cases.commitment.replay import run


class Transfer(TestCase):
    def test_buyer_change_reverses_preference_but_preserves_resolution(self):
        doc = run()
        versions = doc["versions"]
        self.assertEqual([v["assessment"]["recommendation"]["alternativeId"] for v in versions],
                         ["full","weekday","full"])
        for v in versions[1:]:
            self.assertEqual(v["unchangedFindings"],47)
            self.assertEqual([(c["option"],c["ruleId"]) for c in v["changes"]],[("weekday","customer")])
        self.assertEqual(doc["decision"]["version"],2)
        self.assertEqual(doc["decision"]["option"],"weekday")
        self.assertEqual(doc["reopen"],["weekday/customer"])
        self.assertFalse(doc["executionAuthorized"])
