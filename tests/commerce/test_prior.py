"""Restoring an older book cannot reverse later adverse evidence."""
from copy import deepcopy
from unittest import TestCase

from wse.commerce import engine, examples, library, schema


class PriorBook(TestCase):
    def check(self, a, b):
        comparison = engine.compare(a, b)
        return schema.report(comparison, True)

    def test_payment_history_and_real_reduction(self):
        for action in ("advance", "reserve", "po", "inventory", "factor", "credit", "guarantee"):
            with self.subTest(action=action):
                a = library.case(action)
                a["terms"]["paidMinor"] = 1_500_001
                examples.document(a, issue=a["asOf"])
                b = library.case(action)
                key = "presentation-match" if action in ("credit","guarantee") else "invoice-balance"
                rollback = self.check(a, b)
                self.assertIn(key, rollback["previous"]["blocking"])
                self.assertEqual(rollback["current"]["handoff"],"human-review")
                self.assertIn(key, rollback["unresolvedHistory"])
                self.assertEqual(rollback["handoff"], "hold-proposal")
                # Same adverse records, genuine reduction, matching amount-specific evidence
                c = deepcopy(a)
                c["proposal"]["revision"] += 1
                c["proposal"]["amountMinor"] = 2_500_000
                examples.document(c, issue=a["asOf"])
                change = self.check(a, c)
                self.assertEqual(change["unresolvedHistory"], [])
                self.assertEqual(change["handoff"], "human-review")

    def test_older_book_cannot_increase_a_limit(self):
        for name, part, field, val, key in (
            ("advance","finance","outstandingMinor",6_500_001,"capital-cap"),
            ("advance","finance","committedMinor",4_000_001,"capital-stress"),
            ("advance","finance","restoreDays",11,"capital-recovery"),
            ("advance","finance","shareBps",10000,"capital-concentration"),
            ("advance","terms","limitMinor",3_499_999,"commitment-limit"),
            ("factor","terms","seniorMinor",1_000_000,"security-limit"),
            ("acquire","terms","integrateMinor",6_000_000,"capital-stress"),
            ("credit","terms","documents","discrepant","presentation-match"),
        ):
            with self.subTest(field=field):
                a = library.case(name)
                a[part][field] = val
                examples.document(a, issue=a["asOf"])
                b = library.case(name)
                rollback = self.check(a,b)
                self.assertIn(key,rollback["previous"]["blocking"])
                self.assertIn(key,rollback["unresolvedHistory"])
                self.assertEqual(rollback["handoff"], "hold-proposal")
                # The same day cannot prove sequence at daily resolution.
                examples.document(b, issue=b["asOf"])
                self.assertIn(key,self.check(a,b)["unresolvedHistory"])
                b["proposal"]["revision"] += 1
                b["asOf"] = b["actionDate"] = "2026-12-16"
                examples.document(b, issue=b["asOf"])
                self.assertNotIn(key,self.check(a,b)["unresolvedHistory"])

    def test_undo_a_denial(self):
        a = library.case("denied")
        b = library.case("export")
        b["proposal"]["revision"] = a["proposal"]["revision"] + 1
        examples.document(a, issue=a["asOf"])
        history = self.check(a,b)
        self.assertIn("ear.permission", history["unresolvedHistory"])
        self.assertEqual("hold-proposal", history["handoff"])

    def test_review_basis_records_the_reviewer_but_never_a_later_withdrawal(self):
        from wse.commerce import operations
        a = library.case("advance")
        a["operations"] = operations.example()
        for delta in (dict(by="NEW-PRACTICE"),dict(known="2026-12-11"),dict(withdrawn="2026-12-20")):
            b=deepcopy(a)
            b["operations"]["records"][0]["review"].update(**delta)
            report = self.check(a,b)
            self.assertEqual("resource-consistency" in report["unchanged"],"withdrawn" in delta)
            self.assertEqual(report["previous"]["operations"], report["current"]["operations"])
