"""Fictional buyer policy, including adverse histories through both Lean executables."""

import csv
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from wse import atlas
from wse.atlas_advance import replay_example, revise
from wse.atlas_sheet import apply_sheet, worksheet
from wse.records import ROOT, load

DATA = ROOT / "research/atlas"
TODAY, NEXT, LATER = "2026-12-14", "2026-12-15", "2026-12-16"


class SupplierAdvance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = atlas.catalog()

    def setUp(self):
        self.initial = load(DATA / "advance-reviewed.json")
        self.affiliate = load(DATA / "advance-affiliate.json")

    def assess(self, p, day=NEXT):
        report = atlas.review(p, self.sources, day)
        self.assertFalse(report["executionAuthorized"])
        self.assertFalse(report["advanceReview"]["executionAuthorized"])
        return report

    def add(self, p, key, state, lane="evidence", day=NEXT, **kwargs):
        return atlas.record(p, self.sources, key="wse-advance." + key, lane=lane, state=state,
                            recorded=day, reviewer="Independent reviewer", ref="Follow-up " + key,
                            **kwargs)

    def test_public_example_replays_without_downloading_or_granting_anything(self):
        views = replay_example()
        self.assertEqual(views, load(DATA / "advance-example.json"))
        self.assertEqual([v["status"] for v in views], ["human-review", "investigate", "hold"])
        self.assertEqual([v["exposure"]["currency"] for v in views], ["USD"] * 3)
        self.assertFalse(any(v["executionAuthorized"] for v in views))

    def test_payee_substitution_reopens_exact_dependencies_and_keeps_prior_view(self):
        before = self.assess(self.initial, TODAY)
        self.assertEqual(before["advanceReview"]["status"], "human-review")
        after = revise(self.initial, self.sources, self.affiliate)
        more = revise(after, self.sources, load(DATA / "advance-increase.json"))
        self.assertEqual(before["excludedLaterSnapshots"], 0)
        # Only the exclusion count changes. The visible packet, Lean inputs,
        # findings and historical disposition must replay exactly.
        self.assertEqual(self.assess(more, TODAY), dict(before, excludedLaterSnapshots=2))
        r = atlas.assess(more, self.sources, NEXT, TODAY)
        self.assertEqual((r["excludedLater"], r["excludedLaterSnapshots"]), (0, 1))
        self.assertEqual(r["comparison"]["previousExcludedLaterSnapshots"], 2)
        self.assertEqual(r["comparison"]["previousExcludedLater"], 0)
        self.assertEqual(r["comparison"]["previousSha256"], before["visiblePacketSha256"])
        self.assertEqual(r["comparison"]["unchanged"], 5)
        self.assertEqual(r["comparison"]["previousAdvanceReview"], before["advanceReview"])
        self.assertEqual(r["advanceReview"]["status"], "investigate")
        self.assertTrue(r["advanceReview"]["thirdPartyPayee"])
        self.assertEqual({c["key"] for c in r["comparison"]["changed"]},
                         {"wse-advance." + k for k in ("account", "authority", "conduct", "discharge",
                                                       "provider", "recourse", "restrictions")})
        self.assertEqual(r["advanceReview"]["changedFields"],
                         ["beneficiaryId", "accountToken", "instructionRef"])
        latest = self.assess(more, LATER)
        self.assertEqual((latest["excludedLater"], latest["excludedLaterSnapshots"]), (0, 0))
        review = latest["advanceReview"]
        self.assertEqual(review["status"], "hold")
        self.assertEqual(review["blocking"], ["gross-limit"])
        self.assertEqual(review["exposure"]["minimumExcessMinor"], 1000000)
        self.assertEqual(review["exposure"]["guaranteeCreditedMinor"], 0)
        self.assertEqual(len(self.initial["context"]["advances"]), 1)

    def test_later_assertion_and_snapshot_counts_are_independent(self):
        changed = revise(self.initial, self.sources, self.affiliate)
        denied = self.add(changed, "discharge", "no", day=LATER)
        self.assertEqual(self.assess(denied, TODAY),
                         dict(self.assess(self.initial, TODAY), excludedLater=1, excludedLaterSnapshots=1))
        self.assertEqual(self.assess(denied, NEXT),
                         dict(self.assess(changed, NEXT), excludedLater=1))
        latest = atlas.assess(denied, self.sources, LATER, NEXT)
        comparison = latest["comparison"]
        self.assertEqual((comparison["previousExcludedLater"], comparison["previousExcludedLaterSnapshots"]),
                         (1, 0))
        self.assertEqual((latest["excludedLater"], latest["excludedLaterSnapshots"]), (0, 0))
        self.assertEqual(comparison["previousAdvanceReview"]["status"], "investigate")
        self.assertEqual(latest["advanceReview"]["status"], "hold")
        self.assertEqual(latest["advanceReview"]["blocking"], ["wse-advance.discharge"])

    def test_same_payee_new_account_and_reversion_never_revive_prior_confirmation(self):
        old = self.initial["context"]["advances"][0]
        changed = revise(self.initial, self.sources, dict(old, accountToken="new-token", recordedOn=NEXT))
        back = revise(changed, self.sources, dict(old, recordedOn=LATER))
        for p, day in [(changed, NEXT), (back, LATER)]:
            report = self.assess(p, day)
            self.assertIn("wse-advance.account", report["advanceReview"]["open"])
            self.assertNotIn("wse-advance.identity", report["advanceReview"]["open"])
            self.assertFalse(report["advanceReview"]["thirdPartyPayee"])

    def test_each_major_change_needs_fresh_evidence(self):
        for field, key in (("supplierId", "identity"), ("marketsRef", "restrictions"),
                           ("contractRef", "discharge"), ("ownershipRef", "ownership"),
                           ("providerId", "provider"), ("operationsRef", "operations"),
                           ("instructionRef", "account")):
            replacement = dict(self.initial["context"]["advances"][0], recordedOn=NEXT, **{field: "rev-two"})
            r = self.assess(revise(self.initial, self.sources, replacement))["advanceReview"]
            self.assertIn("wse-advance." + key, r["open"])
        d = deepcopy(self.initial["context"]["advances"][0])
        d["recordedOn"] = NEXT
        d["exposure"]["guaranteeRef"] = "new-paper"
        review = self.assess(revise(self.initial, self.sources, d))["advanceReview"]
        self.assertIn("wse-advance.recourse", review["open"])
        self.assertEqual(review["exposure"]["guaranteeCreditedMinor"], 0)

    def test_unknown_limit_is_never_clear_even_with_affirmative_reviews(self):
        for field in ("existingMinor", "limitMinor"):
            context = deepcopy(self.initial["context"])
            context["advances"][0]["exposure"][field] = None
            p = atlas.start(context, [], self.sources)
            for row in self.initial["records"]:
                p = atlas.record(p, self.sources, key=row["key"], lane=row["lane"], state="yes",
                                 recorded=TODAY, reviewer="Example", ref=row["ref"],
                                 valid_through=row.get("validThrough"))
            result = self.assess(p)
            self.assertEqual(result["counts"], {"satisfied": 12})
            self.assertEqual(result["advanceReview"]["open"], ["gross-limit"])
            self.assertEqual(result["advanceReview"]["status"], "investigate")

    def test_scope_exclusion_conflict_and_unknown_never_clear_a_mandatory_question(self):
        for lane, state in (("scope", "no"), ("scope", "unknown"), ("evidence", "withdrawn"),
                            ("evidence", "conflict")):
            r = self.assess(self.add(self.initial, "ownership", state, lane))
            self.assertEqual(r["advanceReview"]["status"], "investigate")
            self.assertEqual(r["advanceReview"]["open"], ["wse-advance.ownership"])
        denied = self.add(self.initial, "discharge", "no")
        self.assertEqual(self.assess(denied)["advanceReview"]["status"], "hold")
        both = self.add(denied, "discharge", "yes", valid_through="2026-12-31")
        self.assertEqual(self.assess(both)["advanceReview"]["status"], "hold")
        for overlap in (self.add(denied, "discharge", "no", "scope"),
                        self.add(denied, "discharge", "yes", valid_through=NEXT)):
            r = self.assess(overlap)
            self.assertEqual(r["advanceReview"]["status"], "hold")
            self.assertEqual(r["advanceReview"]["blocking"], ["wse-advance.discharge"])

    def test_future_payment_cannot_be_verified_before_it_exists(self):
        r = revise(self.initial, self.sources, self.affiliate)
        for lane in ("scope", "evidence"):
            extra = {"valid_through": "2026-12-31"} if lane == "evidence" else {}
            forged = self.add(r, "account", "yes", lane=lane, **extra)
            forged["records"][-1]["recorded"] = TODAY
            with self.assertRaisesRegex(ValueError, "dated advance"):
                self.assess(forged)

    def test_expiry_does_not_hide_a_changed_account_or_withdrawal(self):
        def account(packet, day):
            report = self.assess(packet, day)
            self.assertIn("wse-advance.account", report["advanceReview"]["open"])
            return next(f for f in report["findings"] if f["ruleId"] == "wse-advance.account")

        # Valid only through 17 December, one day short of the payment date.
        old = self.add(self.initial, "account", "yes", valid_through="2026-12-17")
        self.assertIn("Renew evidence", account(old, NEXT)["nextStep"][0])
        changed = revise(old, self.sources, dict(self.affiliate, recordedOn=LATER))
        scoped = self.add(changed, "account", "yes", "scope", day=LATER)
        withdrawn = self.add(old, "account", "withdrawn")
        for packet, day, fit in ((scoped, LATER, "wrong-scope"), (withdrawn, NEXT, "withdrawn")):
            with self.subTest(fit=fit):
                finding = account(packet, day)
                self.assertEqual(finding["evidenceReview"]["fit"], fit)
                self.assertEqual(finding["evidenceReview"]["expired"], ["Follow-up account"])
                self.assertIn("verify the exact instruction", finding["nextStep"][0])
                self.assertIn("確認本次指示", finding["nextStep"][1])

    def test_no_reliance_on_expired_later_or_wrong_entity_records(self):
        for kw in (dict(valid_through=NEXT),
                   dict(valid_through="2026-12-31", evidence_entity="Parent Company")):
            p = self.add(self.initial, "authority", "yes", **kw)
            r = self.assess(p)
            self.assertEqual(r["counts"], {"satisfied": 11, "unresolved": 1})
            self.assertEqual(r["advanceReview"]["open"], ["wse-advance.authority"])
            self.assertEqual(self.assess(p, TODAY)["advanceReview"]["status"], "human-review")
        with self.assertRaises(ValueError):
            self.add(self.initial, "authority", "yes")
        p = self.add(self.initial, "authority", "yes", valid_through="2026-12-18")
        self.assertEqual(self.assess(p)["advanceReview"]["status"], "human-review")
        late = self.assess(p, "2026-12-19")["advanceReview"]
        self.assertEqual(late["status"], "investigate")
        self.assertIn("past-action-date", late["open"])

    def test_invalid_history_missing_policy_and_manual_gap(self):
        with self.assertRaises(ValueError):
            revise(self.initial, self.sources, dict(self.affiliate, recordedOn=TODAY))
        revised = revise(self.initial, self.sources, self.affiliate)
        with self.assertRaises(ValueError):
            self.add(revised, "identity", "no", day=TODAY)
        for edit in ({"accountToken": "unknown"}, {"recordedOn": "2027-01-13"}, {"unexpected": True}):
            with self.assertRaises(ValueError):
                revise(self.initial, self.sources, dict(self.affiliate, **edit))
        p = deepcopy(self.initial)
        p["sources"].append(atlas.pin(self.sources["isa-200"]))
        r = self.assess(p)["advanceReview"]
        self.assertEqual(r["manualSources"], ["isa-200"])
        self.assertEqual(r["status"], "investigate")
        p["sources"] = p["sources"][1:]
        p["records"] = []
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            self.assess(p)

    def test_sheet_pins_snapshot_and_expiry_in_both_languages(self):
        for lang in ("en", "zh-Hant"):
            with TemporaryDirectory() as td:
                file = Path(td) / "review.csv"
                worksheet(self.initial, self.sources, lang, file)
                with file.open(encoding="utf-8-sig") as stream:
                    rows = list(csv.DictReader(stream))
                row = next(r for r in rows if r["Key"] == "wse-advance.account" and r["Lane"] == "evidence")
                self.assertIn("vault-01", row["AdvanceSnapshot"])
                row.update(State="yes", Reviewer="Example", Recorded=NEXT,
                           Reference="Account check", ValidThrough=NEXT)
                with file.open("w", newline="", encoding="utf-8") as stream:
                    out = csv.DictWriter(stream, fieldnames=rows[0])
                    out.writeheader()
                    out.writerows(rows)
                report = self.assess(apply_sheet(self.initial, self.sources, file))
                self.assertEqual(report["advanceReview"]["open"], ["wse-advance.account"])
                with self.assertRaises(ValueError):
                    apply_sheet(revise(self.initial, self.sources, self.affiliate), self.sources, file)
