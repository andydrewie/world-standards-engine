from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from operations.journal import Journal
from operations.taiwan_history import ELECTRONIC_FILING, TaiwanHistory, electronic_filing_change
from wse.records import canonical
from wse.taiwan import assess


WORKFLOW = "regulatory-change"
ORIGINAL = {"variant": "next-cycle", "knowledgeDate": "2026-02-05"}
ISSUED = "2026-12-11T10:00:00Z"
CONTAINED = "2026-12-11T11:00:00Z"
REPLAYED = "2026-12-11T12:00:00Z"
INCIDENT = "fsc-art29-knowledge-activation"


class TaiwanHistoryTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.path = Path(scratch.name) / "assessments.jsonl"
        self.history = TaiwanHistory(self.path)
        self.change = electronic_filing_change()

    def contain(self, assessment_hash, change=None):
        return self.history.contain(
            INCIDENT, assessment_hash, change or self.change,
            reason="Activate scoped FY2026 electronic filing evidence after the FSC amendment became knowable",
            artifact="cases/taiwan/law/changes.json#tw.fsc.electronic-reporting.2026",
            recorded_at=CONTAINED,
        )

    def test_activation_replays_both_companies_and_preserves_independent_records(self):
        originals = {company: self.history.issue(company, WORKFLOW, ORIGINAL, recorded_at=ISSUED)
                     for company in ("tsmc", "umc")}
        independent = self.history.issue("umc", "cross-border-operation", recorded_at=ISSUED)
        prior_period = self.history.issue("tsmc", WORKFLOW, {
            "actionDate": "2027-03-31", "knowledgeDate": "2026-02-05",
        }, recorded_at=ISSUED)
        beyond_effective_window = self.history.issue("umc", WORKFLOW, {
            **ORIGINAL, "actionDate": "2028-03-31",
        }, recorded_at=ISSUED)
        publication_boundary = self.history.issue("tsmc", WORKFLOW, {
            **ORIGINAL, "knowledgeDate": "2026-02-06",
        }, recorded_at=ISSUED)
        journal_original = self.path.read_bytes()
        reopened = TaiwanHistory(self.path)
        independent_record = reopened.inspect(independent)
        original_records = {company: reopened.inspect(ref)["record"] for company, ref in originals.items()}

        detected = self.contain(originals["tsmc"])
        self.assertEqual(detected["affected"], sorted(originals.values()))
        self.assertEqual(set(detected["unaffected"]), {
            independent, prior_period, beyond_effective_window, publication_boundary,
        })
        self.assertEqual(reopened.inspect(independent), independent_record)
        self.assertEqual(reopened.inspect(prior_period)["state"], "active")
        self.assertEqual(reopened.inspect(beyond_effective_window)["state"], "active")
        self.assertIn(self.change["replacement"], reopened.inspect(publication_boundary)["record"]["dependencies"])

        for company, original_hash in originals.items():
            with self.subTest(company=company):
                original = original_records[company]
                self.assertIn(self.change["obsolete"], original["dependencies"])
                self.assertEqual(canonical(original["result"]), canonical(assess(company, WORKFLOW, ORIGINAL)))
                self.assertEqual(reopened.inspect(original_hash)["state"], "suspended")
                self.assertEqual(reopened.inspect(original_hash, as_of=ISSUED)["state"], "active")
                self.assertTrue(reopened.reproduce(original_hash))
                revised_hash = reopened.replay(INCIDENT, original_hash, knowledge_date="2026-12-11", recorded_at=REPLAYED)
                revised = reopened.inspect(revised_hash)
                self.assertEqual(revised["state"], "held-for-release-checks")
                self.assertIn(self.change["replacement"], revised["record"]["dependencies"])
                self.assertNotIn(self.change["obsolete"], revised["record"]["dependencies"])
                self.assertEqual(revised["record"]["actionDate"], original["actionDate"])
                self.assertEqual(reopened.inspect(original_hash)["record"], original)
                self.assertTrue(reopened.reproduce(revised_hash))
                findings = revised["record"]["result"]["alternatives"][0]["findings"]
                self.assertEqual(next(row for row in findings if row["ruleId"] == ELECTRONIC_FILING)["applicability"], "applicable")
                event = next(row for row in Journal.load(self.path.read_text()).events
                             if row["type"] == "assessment-replayed" and row["payload"]["assessmentHash"] == revised_hash)
                self.assertEqual(event["payload"]["originalHash"], original_hash)

        self.assertTrue(self.path.read_bytes().startswith(journal_original))
        self.assertEqual(reopened.inspect(independent), independent_record)
        before_restore = self.path.read_bytes()
        with self.assertRaisesRegex(ValueError, "passing checked artifacts"):
            reopened.restore(INCIDENT, release_checks={}, recorded_at=REPLAYED)
        self.assertEqual(self.path.read_bytes(), before_restore)

    def test_failed_premature_replay_retains_containment_and_rejects_unaffected(self):
        original = self.history.issue("umc", WORKFLOW, ORIGINAL, recorded_at=ISSUED)
        unrelated = self.history.issue("tsmc", "cross-border-operation", recorded_at=ISSUED)
        self.contain(original)
        before_failures = self.path.read_bytes()
        with self.assertRaisesRegex(ValueError, "knowledge predates"):
            self.history.replay(INCIDENT, original, knowledge_date="2026-02-05", recorded_at=REPLAYED)
        with self.assertRaisesRegex(ValueError, "affected original"):
            self.history.replay(INCIDENT, unrelated, knowledge_date="2026-12-11", recorded_at=REPLAYED)
        self.assertEqual(self.path.read_bytes(), before_failures)
        self.assertEqual(self.history.inspect(original)["state"], "suspended")

    def test_custom_source_change_requires_the_exact_bound_source_version(self):
        original = self.history.issue("tsmc", WORKFLOW, recorded_at=ISSUED)
        reference = next(ref for ref in self.history.inspect(original)["record"]["dependencies"]
                         if ref["kind"] == "source" and ref["id"] == "wse.src.tw.fsc.financial-reports.2025-03-19")
        source_change = {**self.change, "effectiveFrom": "2026-12-11",
                         "obsolete": {**reference, "version": "unbound-test-version"}}
        original_journal = self.path.read_bytes()
        with self.assertRaisesRegex(ValueError, "impacted assessment"):
            self.contain(original, source_change)
        self.assertEqual(self.path.read_bytes(), original_journal)
        detected = self.contain(original, {**source_change, "obsolete": reference})
        self.assertEqual(detected["affected"], [original])
        self.assertEqual(self.history.inspect(original)["state"], "suspended")


if __name__ == "__main__":
    unittest.main()
