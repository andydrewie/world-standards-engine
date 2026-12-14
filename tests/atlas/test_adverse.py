"""Boundary tests using both Lean executables and synthetic reviewer assertions.

For an in-scope body corporate other than an LLP, UK Modern Slavery Act
s.54(6)(a) separates board approval from director signature. These controls
exercise that distinction without treating the statute as an automatic duty.
"""

from copy import deepcopy
import unittest

from wse import atlas
from wse.records import canonical, decode_json


SOURCE = "uk-modern-slavery"
APPROVAL = SOURCE + ".board-approval"
SIGNATURE = SOURCE + ".director-signature"
DAY = "2026-12-14"
LATER = "2026-12-15"


def findings(report):
    return {f["ruleId"]: f for f in report["findings"]}


class AtlasAdverse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = atlas.catalog()

    def setUp(self):
        self.context = dict(proposal="Issue statement v3", entity="example:GB-001",
                            site="Bristol", period="FY2026", actionDate="2027-01-20")
        self.packet = atlas.start(self.context, [SOURCE], self.directory)

    def put(self, packet, key=APPROVAL, lane="evidence", state="yes", day=DAY, ref=None):
        return atlas.record(packet, self.directory, key=key, lane=lane, state=state,
                            reviewer="Counsel" if lane == "scope" else "Company secretary",
                            recorded=day, ref=ref or f"Exercise/{key}/{lane}/{day}")

    def confirmed(self):
        packet = self.packet
        for key in (APPROVAL, SIGNATURE):
            packet = self.put(self.put(packet, key, "scope"), key)
        return packet

    def review(self, packet, cutoff=DAY):
        report = atlas.review(packet, self.directory, cutoff)
        self.assertIs(report["executionAuthorized"], False)
        return report

    def test_reference_only_never_creates_a_condition(self):
        packet = atlas.start(self.context, ["isa-200"], self.directory)
        report = self.review(packet)
        self.assertEqual(report["coverageGaps"], ["isa-200"])
        self.assertEqual(report["findings"], [])
        self.assertEqual(report["counts"], {})
        with self.assertRaises(ValueError):
            self.put(packet, key="isa-200.objective")

    def test_manual_gap_survives_two_positive_checks(self):
        self.packet = atlas.start(self.context, [SOURCE, "isa-200"], self.directory)
        report = self.review(self.confirmed())
        self.assertEqual(report["counts"], {"satisfied": 2})
        self.assertEqual(report["coverageGaps"], ["isa-200"])
        for f in report["findings"]:
            self.assertEqual(f["interpretationReview"], "research")
            self.assertEqual(f["locator"], "Section 54(6)(a)")
        for key in ("binarySha256", "evidenceBinarySha256"):
            self.assertRegex(report["execution"][key], "^[a-f0-9]{64}$")

    def test_evidence_does_not_decide_applicability(self):
        packet = self.put(self.packet)
        for state, expected, fit in (
            (None, "unresolved", "missing"),
            ("no", "not-applicable", "matched"),
            ("unknown", "unresolved", "unknown"),
            ("conflict", "unresolved", "conflict"),
            ("withdrawn", "unresolved", "withdrawn"),
        ):
            with self.subTest(scope=state):
                p = packet if state is None else self.put(packet, lane="scope", state=state)
                f = findings(self.review(p))[APPROVAL]
                self.assertEqual(f["scopeReview"]["fit"], fit)
                self.assertEqual(f["evidenceReview"]["state"], "yes")
                self.assertEqual(f["evaluation"], expected)
                self.assertEqual(f["nextStep"] is None, state == "no")

    def test_resolution_does_not_supply_signature(self):
        p = self.put(self.put(self.packet, lane="scope"))
        p = self.put(p, SIGNATURE, "scope")
        for value, expected in ((None, "unresolved"), ("no", "condition-unmet")):
            with self.subTest(signature=value):
                q = p if value is None else self.put(p, SIGNATURE, state=value)
                f = findings(self.review(q))
                self.assertEqual(f[APPROVAL]["evaluation"], "satisfied")
                self.assertEqual(f[SIGNATURE]["evaluation"], expected)
                self.assertTrue(f[SIGNATURE]["nextStep"])

    def test_context_drift_reopens_all_bound_assertions(self):
        for field, changed, fit in (
            ("entity", "example:GB-002", "wrong-entity"),
            ("site", "Leeds", "wrong-site"),
            ("period", "FY2025", "wrong-period"),
            ("proposal", "Issue statement v4", "wrong-scope"),
            ("actionDate", "2027-01-21", "wrong-scope"),
        ):
            with self.subTest(field=field):
                p = deepcopy(self.confirmed())
                p["context"][field] = changed
                for f in self.review(p)["findings"]:
                    self.assertEqual(f["evaluation"], "unresolved")
                    self.assertEqual(f["scopeReview"]["fit"], fit)
                    self.assertEqual(f["evidenceReview"]["fit"], fit)

    def test_scope_and_sibling_records_cannot_be_relabelled_as_evidence(self):
        p = self.put(self.put(self.packet, lane="scope"), SIGNATURE, "scope")
        for row in (p["records"][1], self.put(p)["records"][-1]):
            with self.subTest(lane=row["lane"]):
                q = deepcopy(p)
                q["records"].append(dict(row, lane="evidence", key=SIGNATURE))
                f = findings(self.review(q))[SIGNATURE]
                self.assertEqual(f["evaluation"], "unresolved")
                self.assertEqual(f["evidenceReview"]["fit"], "wrong-scope")

    def test_newer_misbound_record_does_not_revive_an_older_yes(self):
        p = self.put(self.confirmed(), day=LATER)
        p["records"][-1]["site"] = "Leeds"
        f = findings(self.review(p, LATER))
        self.assertEqual(f[APPROVAL]["evidenceReview"]["fit"], "wrong-site")
        self.assertEqual(f[APPROVAL]["evaluation"], "unresolved")
        self.assertEqual(f[SIGNATURE]["evaluation"], "satisfied")

    def test_same_day_opposition_is_order_independent_in_both_lanes(self):
        for lane in ("scope", "evidence"):
            p = self.put(self.confirmed(), lane=lane, state="no", ref="Exercise/contrary")
            for rows in (p["records"], list(reversed(p["records"]))):
                with self.subTest(lane=lane, first=rows[0]["state"]):
                    f = findings(self.review(dict(p, records=rows)))[APPROVAL]
                    self.assertEqual(f["evaluation"], "unresolved")
                    self.assertEqual(f[lane + "Review"]["fit"], "conflict")
                    self.assertEqual({r["state"] for r in f[lane + "Review"]["latest"]}, {"yes", "no"})

    def test_historical_replay_and_selective_withdrawal(self):
        p = self.confirmed()
        old = self.review(p)
        changed = self.put(p, state="withdrawn", day=LATER)
        changed = decode_json(canonical(changed))
        prior = self.review(changed)
        self.assertEqual(prior, dict(old, excludedLater=1))
        report = atlas.assess(changed, self.directory, LATER, DAY)
        diff = report["comparison"]
        self.assertEqual(diff["previousSha256"], old["visiblePacketSha256"])
        self.assertEqual(diff["unchanged"], 1)
        self.assertEqual(len(diff["changed"]), 1)
        delta, = diff["changed"]
        self.assertEqual((delta["key"], delta["changed"]), (APPROVAL, ["evidenceReview"]))
        self.assertEqual(delta["previous"]["evaluation"], "satisfied")
        self.assertEqual(delta["current"]["evaluation"], "unresolved")
        self.assertEqual(delta["current"]["evidenceReview"]["fit"], "withdrawn")
        self.assertEqual(findings(report)[SIGNATURE], findings(old)[SIGNATURE])

    def test_changed_edition_requires_fresh_review_even_if_repinned(self):
        original = self.confirmed()
        changed = {**self.directory, SOURCE: dict(self.directory[SOURCE], edition="Exercise revision")}
        with self.assertRaises(ValueError):
            atlas.review(original, changed, DAY)
        p = atlas.start(self.context, [SOURCE], changed)
        p["records"] = original["records"]
        report = atlas.review(p, changed, DAY)
        self.assertEqual(report["counts"], {"unresolved": 2})
        self.assertTrue(all(f["evidenceReview"]["fit"] == "wrong-scope" for f in report["findings"]))

    def test_same_edition_changed_prompt_or_locator_invalidates_pin(self):
        for field, value in (("locator", "another section"), ("question", ["Other?", "其他？"])):
            with self.subTest(field=field), self.assertRaises(ValueError):
                source = deepcopy(self.directory[SOURCE])
                source["checks"][0][field] = value
                atlas.review(self.confirmed(), {**self.directory, SOURCE: source}, DAY)

    def test_duplicate_inputs_rejected(self):
        p = self.put(self.packet)
        for key in ("sources", "records"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.review({**p, key: p[key] + [deepcopy(p[key][0])]})
        with self.assertRaises(ValueError):
            self.put(p)
        with self.assertRaises(ValueError):
            atlas.start(self.context, [SOURCE, SOURCE], self.directory)

    def test_malformed_or_unreviewed_input_rejected_before_evaluation(self):
        for patch in (
            {"reviewer": ""}, {"ref": " "}, {"scope": "unbound"}, {"state": True},
            {"state": "approved"}, {"key": "pcaob-as-1215.reviewer"}, {"lane": "approval"},
            {"recorded": "2026-02-29"}, {"recorded": "20261214"}, {"extra": "discard me"},
        ):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                p = self.put(self.packet)
                p["records"][0].update(patch)
                self.review(p)
        for patch in ({"edition": "other"}, {"sha256": "0" * 64}, {"extra": None}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                p = deepcopy(self.packet)
                p["sources"][0].update(patch)
                self.review(p)
        for cutoff in ("2026-12-13", "2026-12-32"):
            with self.subTest(cutoff=cutoff), self.assertRaises(ValueError):
                self.review(self.packet, cutoff)

    def test_placeholders_cannot_turn_into_supported_review(self):
        for field, value in (("entity", "UNKNOWN"), ("site", "待確認"), ("period", "N/A"),
                             ("proposal", "未提供")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                atlas.start({**self.context, field: value}, [SOURCE], self.directory)
        for field, value in (("reviewer", "TBD"), ("ref", "未知")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                p = self.confirmed()
                p["records"][-1][field] = value
                self.review(p)

    def test_later_edits_leave_earlier_packet_and_result_intact(self):
        self.context["site"] = "Moved"
        self.assertEqual(self.packet["context"]["site"], "Bristol")
        p = self.confirmed()
        prior = self.review(p)
        snapshot = canonical(prior)
        changed = self.put(p, state="withdrawn", day=LATER)
        changed["records"][0]["ref"] = "Revised"
        self.assertNotEqual(p["records"][0]["ref"], "Revised")
        p["records"][0]["state"] = "no"
        p["context"]["site"] = "Moved"
        self.assertEqual(canonical(prior), snapshot)

    def test_editing_the_returned_brief_cannot_change_the_catalog(self):
        directory = {SOURCE: deepcopy(self.directory[SOURCE])}
        report = atlas.review(self.packet, directory, DAY)
        report["sources"][0]["question"][0] = "Rewritten source question?"
        report["findings"][0]["question"][1] = "改寫問題？"
        self.assertEqual(directory[SOURCE], self.directory[SOURCE])

    def test_buyer_preference_cannot_clear_a_missing_permit(self):
        preference = "wse-buyer-trust.preference"
        permit = "wse-mandatory-conditions.permit"
        p = atlas.start(self.context, ["wse-buyer-trust", "wse-mandatory-conditions"], self.directory)
        for key in (preference, permit):
            p = self.put(p, key, "scope")
        p = self.put(p, preference)
        for state, expected in (("unknown", "unresolved"), ("no", "condition-unmet")):
            with self.subTest(state=state):
                f = findings(self.review(self.put(p, permit, state=state)))
                self.assertEqual(f[preference]["evaluation"], "satisfied")
                self.assertEqual(f[permit]["evaluation"], expected)
