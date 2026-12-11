import unittest

from operations.review_drill import frozen_fixture, run_review_drill
from wse.review import bind_rule_reviews, select_review


class InterpretationReviewTests(unittest.TestCase):
    def test_frozen_catalog_revision_reaches_the_live_evaluator_and_replay(self):
        result = run_review_drill()
        self.assertNotEqual(result["sameDateUnamendedInputSha256"], result["replayedInputSha256"])
        self.assertTrue(result["earlierSnapshotReproduced"])
        self.assertTrue(result["sameProfileUnrelatedConclusionsPreserved"])
        self.assertEqual(result["replayedReviewDependency"]["version"], "1.0.1")

    def test_later_knowledge_does_not_move_the_effective_date(self):
        revision = frozen_fixture()["reviewRevision"]
        interpretation = {
            "id": "synthetic", "version": "1.0.0", "review": {"status": "research-modeled"},
            "reviewRevisions": [revision],
        }
        historical = select_review(
            interpretation, action_date="2027-12-10", knowledge_date=revision["recordedAt"],
        )
        self.assertEqual(historical["version"], "1.0.0")
        self.assertEqual(historical["evaluatorState"], "research")

    def test_ambiguous_review_history_is_rejected(self):
        revision = frozen_fixture()["reviewRevision"]
        interpretation = {
            "id": "synthetic", "version": "1.0.0",
            "reviewRevisions": [revision, {**revision, "version": "1.0.2"}],
        }
        with self.assertRaisesRegex(ValueError, "Ambiguous review history"):
            select_review(interpretation, action_date="2027-12-11", knowledge_date="2027-12-12")

    def test_catalog_state_overrides_a_rule_claim_and_requires_review_provenance(self):
        rule = {"id": "synthetic-rule", "interpretationId": "synthetic",
                "interpretationReview": "practitioner-reviewed"}
        interpretation = {"id": "synthetic", "version": "1.0.0", "review": {
            "status": "practitioner-reviewed", "practitionerStatus": "reviewed",
        }}
        options = {"action_date": "2027-12-11", "knowledge_date": "2027-12-11"}
        bound, _ = bind_rule_reviews([rule], {"synthetic": interpretation}, **options)
        self.assertEqual(bound[0]["interpretationReview"], "unresolved")
        interpretation["review"]["practitionerReviewer"] = "Synthetic test practitioner"
        bound, _ = bind_rule_reviews([rule], {"synthetic": interpretation}, **options)
        self.assertEqual(bound[0]["interpretationReview"], "practitioner-reviewed")


if __name__ == "__main__":
    unittest.main()
