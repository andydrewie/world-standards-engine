import unittest

from operations.journal import Journal, digest


def reference(kind, identifier, version):
    return {"kind": kind, "id": identifier, "version": version}


OLD_SOURCE = reference("source", "synthetic-procurement-policy", "v1")
NEW_SOURCE = reference("source", "synthetic-procurement-policy", "v2")
OLD_INTERPRETATION = reference("interpretation", "supplier-exception", "v1")
NEW_INTERPRETATION = reference("interpretation", "supplier-exception", "v2")
OLD_RULE = reference("rule", "supplier-eligibility", "v1")
NEW_RULE = reference("rule", "supplier-eligibility", "v2")
OTHER_RULE = reference("rule", "product-label", "v1")
CHANGE = {
    "obsolete": OLD_SOURCE,
    "replacement": NEW_SOURCE,
    "effectiveFrom": "2027-01-01",
    "effectiveUntil": "2028-01-01",
    "knownOn": "2026-12-15",
    "dependencyEdges": [
        {"dependent": OLD_RULE, "dependsOn": OLD_INTERPRETATION},
        {"dependent": OLD_INTERPRETATION, "dependsOn": OLD_SOURCE},
        {"dependent": NEW_RULE, "dependsOn": NEW_INTERPRETATION},
        {"dependent": NEW_INTERPRETATION, "dependsOn": NEW_SOURCE},
    ],
}
RELEASE_CHECKS = {
    "reproducer-regression": {"status": "passed", "artifact": "test_detect_contain_correct_replay"},
    "independent-review": {"status": "passed", "artifact": "synthetic fixture expectations"},
    "replay-execution": {"status": "passed", "artifact": "synthetic evaluator execution"},
}


def assessment(decision_id, action_date, dependency, result="ready", knowledge_date="2026-12-01"):
    return {
        "schemaVersion": "1.0",
        "decisionId": decision_id,
        "actionDate": action_date,
        "knowledgeDate": knowledge_date,
        "dependencies": [dependency],
        "output": result,
    }


class IncidentJournalTest(unittest.TestCase):
    """Exercise the incident contract with an explicitly synthetic policy revision."""

    def setUp(self):
        self.journal = Journal()
        self.original = assessment("planned-shipment", "2027-01-01", OLD_RULE)
        self.inputs = {"supplierApproval": "pending"}
        issued_at = "2026-12-01T12:00:00Z"
        self.original_hash = self.journal.record_assessment(
            self.original, inputs=self.inputs, recorded_at=issued_at
        )
        self.historical_hash = self.journal.record_assessment(
            assessment("historical-shipment", "2026-12-31", OLD_RULE), recorded_at=issued_at
        )
        self.after_interval_hash = self.journal.record_assessment(
            assessment("later-shipment", "2028-01-01", OLD_RULE), recorded_at=issued_at
        )
        self.unrelated_hash = self.journal.record_assessment(
            assessment("unrelated-label", "2027-01-01", OTHER_RULE), recorded_at=issued_at
        )
        self.reproducer = {
            "assessmentHash": self.original_hash,
            "inputs": self.inputs,
            "trigger": "The new source version changes which supplier approvals are required.",
            "buildIdentity": "synthetic-evaluator-v1",
        }
        self.revised_inputs = {"supplierApproval": "pending", "ruleVersion": "v2"}

    def detect(self):
        return self.journal.detect(
            "incident-1", self.reproducer, CHANGE, recorded_at="2026-12-15T11:00:00Z"
        )

    def correct(self):
        self.journal.contain(
            "incident-1", reason="Suspend dependent approvals",
            recorded_at="2026-12-15T11:02:00Z",
        )
        self.journal.correct(
            "incident-1",
            correction={"reason": "Carry forward the source exception", "repairArtifact": "new-rule-v2"},
            recorded_at="2026-12-15T11:10:00Z",
        )

    def replay(self, evaluator=None):
        if evaluator is None:
            def evaluator(inputs):
                self.assertEqual(inputs, self.revised_inputs)
                return assessment(
                    "planned-shipment", "2027-01-01", NEW_RULE,
                    "blocked", knowledge_date="2026-12-15",
                )
        return self.journal.replay(
            "incident-1", self.original_hash, evaluator, self.revised_inputs,
            recorded_at="2026-12-15T11:20:00Z",
        )

    def test_detect_contain_correct_replay(self):
        impact = self.detect()
        self.assertEqual(impact["affected"], [self.original_hash])
        self.assertCountEqual(impact["unaffected"], [
            self.historical_hash, self.after_interval_hash, self.unrelated_hash,
        ])
        self.assertEqual(impact["reproducer"]["inputsHash"], digest(self.inputs))
        self.assertEqual(self.journal.current_state(self.original_hash), "review-required")
        self.correct()
        self.assertEqual(self.journal.current_state(self.original_hash), "suspended")
        revised_hash = self.replay()
        self.assertEqual(self.journal.assessment(revised_hash)["output"], "blocked")
        self.assertEqual(self.journal.current_state(revised_hash), "held-for-release-checks")
        self.journal.restore(
            "incident-1", release_checks=RELEASE_CHECKS, recorded_at="2026-12-15T11:22:00Z"
        )
        self.assertEqual(self.journal.current_state(revised_hash), "active")
        self.assertEqual(self.journal.current_state(self.original_hash), "superseded")
        self.assertEqual(self.journal.assessment(self.original_hash), self.original)
        self.assertEqual(self.journal.current_state(
            self.original_hash, as_of="2026-12-10T00:00:00Z"
        ), "active")
        for key in impact["unaffected"]:
            self.assertEqual(self.journal.current_state(key), "active")

    def test_prevent_release_without_replayed_assessments_and_checks(self):
        self.detect()
        self.correct()
        with self.assertRaisesRegex(ValueError, "must be replayed"):
            self.journal.restore(
                "incident-1", release_checks=RELEASE_CHECKS,
                recorded_at="2026-12-15T11:11:00Z",
            )
        self.replay()
        with self.assertRaisesRegex(ValueError, "passing checked artifacts"):
            self.journal.restore(
                "incident-1", release_checks={}, recorded_at="2026-12-15T11:22:00Z"
            )

    def test_prevent_obsolete_or_premature_replacement_from_being_issued(self):
        self.detect()
        self.correct()
        for dependency, error in [
            (OLD_RULE, "superseded"), (NEW_RULE, "awaits release checks"),
        ]:
            with self.subTest(dependency=dependency):
                with self.assertRaisesRegex(ValueError, error):
                    self.journal.record_assessment(
                        assessment("new-shipment", "2027-06-01", dependency),
                        recorded_at="2026-12-15T11:11:00Z",
                    )
        self.replay()
        self.journal.restore(
            "incident-1", release_checks=RELEASE_CHECKS, recorded_at="2026-12-15T11:22:00Z"
        )
        with self.assertRaisesRegex(ValueError, "superseded"):
            self.journal.record_assessment(
                assessment("new-shipment", "2027-06-01", OLD_RULE),
                recorded_at="2026-12-15T11:23:00Z",
            )

    def test_replay_rejects_stale_versions_or_knowledge(self):
        self.detect()
        self.correct()
        with self.assertRaisesRegex(ValueError, "superseded"):
            self.replay(lambda _: {
                **self.original, "knowledgeDate": "2026-12-15",
            })
        with self.assertRaisesRegex(ValueError, "predates"):
            self.replay(lambda _: {**self.original, "dependencies": [NEW_RULE]})
        with self.assertRaisesRegex(ValueError, "recorded replacement"):
            self.replay(lambda _: {
                **self.original, "knowledgeDate": "2026-12-15", "dependencies": [OTHER_RULE],
            })

    def test_reproducer_must_match_frozen_inputs(self):
        self.reproducer["inputs"] = {"supplierApproval": "approved"}
        with self.assertRaisesRegex(ValueError, "do not match"):
            self.detect()

    def test_one_replay_can_resolve_overlapping_changes_without_unholding_too_early(self):
        self.detect()
        self.correct()
        second_change = {
            **CHANGE, "obsolete": OLD_INTERPRETATION, "replacement": NEW_INTERPRETATION,
        }
        self.journal.detect(
            "incident-2", self.reproducer, second_change, recorded_at="2026-12-15T11:11:00Z"
        )
        self.journal.contain(
            "incident-2", reason="Contain the separately versioned interpretation",
            recorded_at="2026-12-15T11:12:00Z",
        )
        self.journal.correct(
            "incident-2",
            correction={"reason": "Add the missing interpretation edge", "repairArtifact": "interp-v2"},
            recorded_at="2026-12-15T11:13:00Z",
        )
        revised_hash = self.replay()
        self.journal.restore(
            "incident-1", release_checks=RELEASE_CHECKS, recorded_at="2026-12-15T11:21:00Z"
        )
        self.assertEqual(self.journal.current_state(revised_hash), "held-for-release-checks")
        linked_hash = self.journal.replay(
            "incident-2", self.original_hash,
            lambda _: self.journal.assessment(revised_hash), self.revised_inputs,
            recorded_at="2026-12-15T11:22:00Z",
        )
        self.assertEqual(linked_hash, revised_hash)
        self.journal.restore(
            "incident-2", release_checks=RELEASE_CHECKS, recorded_at="2026-12-15T11:23:00Z"
        )
        self.assertEqual(self.journal.current_state(revised_hash), "active")

    def test_journal_reopens_with_integrity_and_detached_records(self):
        self.detect()
        exported = self.journal.export()
        journal = Journal.load(exported, expected_head=self.journal.head)
        returned = journal.assessment(self.original_hash)
        returned["output"] = "tampered"
        self.assertEqual(journal.assessment(self.original_hash), self.original)
        self.assertEqual(journal.export(), exported)
        with self.assertRaisesRegex(ValueError, "integrity"):
            Journal.load(exported.replace('"output":"ready"', '"output":"fake"'))
        with self.assertRaisesRegex(ValueError, "expected head"):
            Journal.load(
                "\n".join(exported.splitlines()[:-1]), expected_head=self.journal.head
            )
