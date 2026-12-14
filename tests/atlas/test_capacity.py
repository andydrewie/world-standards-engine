"""Independent examples under the fictional board policy, through both Lean binaries."""

from copy import deepcopy
import json
import subprocess
import sys
from unittest import TestCase
from unittest.mock import patch

from wse.capacity import EXAMPLES, review, scope
from wse.records import canonical, digest, load
from wse.service import EngineUnavailable


INITIAL, SIGNED, REVISED, CHECKED, NEXT, LAST = (
    "2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17", "2026-12-18", "2026-12-21")


def append_claim(packet, key, state, **changes):
    row = dict(key=key, state=state, scope=scope(packet, key, NEXT), recorded=NEXT,
               validFrom=NEXT, validThrough=LAST, reviewer="Second reviewer", ref="New record")
    packet["records"].append({**row, **changes})


class CapacityReview(TestCase):
    def setUp(self):
        self.original = load(EXAMPLES / "reservation.json")
        self.revised = load(EXAMPLES / "reconsidered.json")

    def assess(self, packet, cutoff=NEXT):
        report = review(packet, cutoff)
        self.assertTrue(report["simulated"])
        self.assertFalse(report["executionAuthorized"] or any(report["permissions"].values()))
        for row in report["alternatives"]:
            if not row["eligibleForComparison"]:
                for field in ("preferenceScore", "parts", "exactScore"):
                    self.assertIsNone(row[field])
                for interval in report["comparison"]["capacityWeightSensitivity"]:
                    self.assertNotIn(row["id"], interval["highestPreference"])
        return report

    def test_baseline_reproduces_native_result(self):
        result = self.assess(self.original, INITIAL)
        self.assertEqual(result["visiblePacketSha256"], digest(canonical(self.original)))
        self.assertEqual((result["status"], result["handoff"]), ("hold", "hold-proposal"))
        self.assertEqual(result["blocking"], ["cash-reserve"])
        self.assertEqual(result["open"], ["minimum-order"])
        self.assertIn("NT$4m below", result["reasons"][0])
        self.assertIn("unsigned", result["reasons"][1])
        reserve, pilot, wait = result["alternatives"]
        self.assertEqual((reserve["balance"], reserve["room"], reserve["shortfall"]), (16, -4, 4))
        self.assertEqual(pilot["parts"], {"capacity": 25, "cash": 37.5})
        self.assertEqual((pilot["preferenceScore"], wait["preferenceScore"]), (62.5, 50))
        self.assertEqual(result["highestPreference"], ["pilot"])
        self.assertIn("NT$8m", next(f["next"] for f in result["findings"] if f["owner"] == "Treasury"))
        self.assertEqual(self.assess(self.original, INITIAL), result)
        expected = load(EXAMPLES / "reservation-result.json")
        # Keep build receipts, but do not require identical binary bytes on other hosts.
        for field in ("binarySha256", "evidenceBinarySha256"):
            self.assertRegex(result["engine"].pop(field), "^[0-9a-f]{64}$")
            self.assertRegex(expected["engine"].pop(field), "^[0-9a-f]{64}$")
        self.assertEqual(result, expected)

    def test_replay_preserves_historical_evidence_and_distinguishes_later_terms(self):
        before = self.assess(self.original, INITIAL)
        self.assertEqual(self.assess(self.revised, INITIAL),
                         dict(before, excludedLater=6, excludedLaterTerms=2, excludedLaterRecords=4,
                              handoff="reassess"))
        signed = self.assess(self.revised, SIGNED)
        self.assertEqual(signed["status"], "hold")
        self.assertEqual((signed["blocking"], signed["open"]), (["cash-reserve"], []))
        self.assertEqual(signed["comparison"]["capacityWeight"], 100)
        self.assertEqual(signed["excludedLater"], 4)
        self.assertNotIn("SIM-RESERVE-8", json.dumps(signed))
        revised = self.assess(self.revised, REVISED)
        self.assertEqual(revised["status"], "investigate")
        self.assertEqual(revised["open"], ["mandate", "restrictions"])
        self.assertEqual(revised["evidence"]["reserve-mandate"]["fit"], "wrong-scope")
        self.assertEqual(revised["evidence"]["pilot-mandate"], signed["evidence"]["pilot-mandate"])
        self.assertEqual(revised["excludedLater"], 2)
        self.assertEqual(revised["alternatives"][0]["room"], 0)

    def test_exact_boundary_tie_and_sensitivity_to_preferences(self):
        result = self.assess(self.revised, CHECKED)
        self.assertEqual((result["status"], result["handoff"]), ("human-review", "human-review"))
        self.assertEqual(result["comparison"]["status"], "tie")
        self.assertEqual(result["highestPreference"], ["reserve", "pilot"])
        self.assertEqual([o["preferenceScore"] for o in result["alternatives"]], [60, 60, 40])
        ranges = result["comparison"]["capacityWeightSensitivity"]
        self.assertEqual([(r["fromWeight"], r["through"], r["highestPreference"]) for r in ranges],
                         [(0, 33, ["wait"]), (34, 59, ["pilot"]), (60, 60, ["reserve", "pilot"]),
                          (61, 100, ["reserve"])])
        for weight, expected in ((0, "wait"), (59, "pilot"), (61, "reserve"), (100, "reserve")):
            self.revised["terms"][-1]["capacityWeight"] = weight
            weighted = self.assess(self.revised)
            self.assertEqual(weighted["highestPreference"], [expected])
            self.assertEqual(weighted["findings"], result["findings"])
            self.assertEqual(weighted["evidence"], result["evidence"])

    def test_customer_refusal_only_blocks_reservation(self):
        append_claim(self.revised, "minimum-order", "refused")
        result = self.assess(self.revised)
        self.assertEqual((result["status"], result["blocking"]), ("hold", ["minimum-order"]))
        self.assertIn("declined", result["reasons"][0])
        for action in ("pilot", "wait"):
            result = self.assess(dict(self.revised, requestedAction=action))
            self.assertEqual(result["status"], "human-review")
            order = next(f for f in result["findings"] if f["ruleId"] == "minimum-order")
            self.assertEqual(order["evaluation"], "not-applicable")
        self.assertEqual(result["highestPreference"], ["pilot"])

    def test_pilot_requires_a_real_cap_and_its_own_positive_reviews(self):
        for key in ("pilot-cap", "pilot-mandate", "pilot-restrictions"):
            for state, status in (("no", "hold"), ("withdrawn", "investigate")):
                with self.subTest(key=key, state=state):
                    packet = deepcopy(self.revised)
                    packet["requestedAction"] = "pilot"
                    append_claim(packet, key, state)
                    report = self.assess(packet)
                    self.assertEqual(report["status"], status)
                    self.assertEqual(report["highestPreference"], ["reserve"])
                    self.assertTrue(report["alternatives"][2]["eligibleForComparison"])

    def test_known_restriction_holds_even_without_cash_evidence_or_an_order(self):
        packet = self.revised
        packet["records"] = []
        result = self.assess(packet)
        self.assertEqual(result["status"], "investigate")
        self.assertIsNone(result["available"])
        self.assertEqual(result["comparison"]["status"], "no-eligible-options")
        self.assertEqual(result["highestPreference"], [])
        append_claim(packet, "reserve-restrictions", "no")
        result = self.assess(packet)
        self.assertEqual(result["status"], "hold")
        self.assertEqual(result["blocking"], ["restrictions"])
        self.assertEqual(result["open"], ["cash-reserve", "mandate", "minimum-order"])
        self.assertIsNone(result["alternatives"][0]["shortfall"])

    def test_mandate_change_and_restrictions_cannot_be_outweighed(self):
        for key in ("authorityRef", "trustRef", "successionRef"):
            packet = deepcopy(self.revised)
            packet["context"]["mandate"][key] += "-changed"
            result = self.assess(packet)
            self.assertEqual(result["open"], ["mandate", "restrictions"])
            self.assertEqual(result["highestPreference"], ["wait"])
            self.assertEqual(result["available"], 28)
        for key in ("reserve-mandate", "reserve-restrictions"):
            packet = deepcopy(self.revised)
            packet["terms"][-1]["capacityWeight"] = 100
            append_claim(packet, key, "no")
            result = self.assess(packet)
            self.assertEqual(result["status"], "hold")
            self.assertEqual(result["highestPreference"], ["pilot"])

    def test_net_cash_applies_to_all_options_and_zero_cushion_has_no_cash_score(self):
        for restricted, statuses in ((1, ["hold", "human-review", "human-review"]),
                                     (8, ["hold", "hold", "human-review"]),
                                     (9, ["hold", "hold", "hold"])):
            packet = deepcopy(self.revised)
            packet["terms"].append(dict(packet["terms"][-1], recordedOn=NEXT, restrictedCash=restricted))
            self.assertIsNone(self.assess(packet)["available"])
            append_claim(packet, "cash", "yes")
            result = self.assess(packet)
            self.assertEqual(result["available"], 28 - restricted)
            self.assertEqual([o["status"] for o in result["alternatives"]], statuses)
            if restricted == 8:
                self.assertEqual(result["comparison"]["status"], "insufficient-basis")
                self.assertEqual(result["highestPreference"], [])
                self.assertIsNone(result["alternatives"][2]["preferenceScore"])

    def test_incomplete_estimate_keeps_eligibility_but_cannot_pick_a_winner(self):
        term = self.revised["terms"][-1]
        term["pilotDays"] = None
        result = self.assess(self.revised)
        self.assertEqual(result["comparison"]["missingBasis"], ["pilot protected days"])
        self.assertEqual(result["highestPreference"], [])
        self.assertTrue(result["alternatives"][1]["eligibleForComparison"])
        term["capacityWeight"] = 0
        self.assertEqual(self.assess(self.revised)["highestPreference"], ["wait"])
        term["capacityWeight"] = 100
        append_claim(self.revised, "pilot-cap", "no")
        self.assertEqual(self.assess(self.revised)["highestPreference"], ["reserve"])

    def test_rounded_scores_do_not_manufacture_a_tie(self):
        packet = self.revised
        packet["terms"].append(dict(packet["terms"][-1], recordedOn=NEXT, cash=10**9, capacityWeight=0))
        append_claim(packet, "cash", "yes")
        result = self.assess(packet)
        self.assertEqual({round(o["preferenceScore"], 2) for o in result["alternatives"]}, {100})
        self.assertEqual(len({o["exactScore"] for o in result["alternatives"]}), 3)
        self.assertEqual(result["highestPreference"], ["wait"])

    def test_later_records_never_revive_old_support(self):
        for states, changes, fit in [
            (["signed", "refused"], {}, "conflict"),
            (["signed", "withdrawn"], {}, "withdrawn"),
            (["signed"], {"scope": "0" * 64}, "wrong-scope"),
            (["signed"], {"validThrough": "2026-12-20"}, "unknown"),
            (["signed"], {"validFrom": "2026-12-22", "validThrough": "2026-12-23"}, "unknown"),
        ]:
            with self.subTest(states=states, changes=changes):
                packet = deepcopy(self.revised)
                for state in states:
                    append_claim(packet, "minimum-order", state, **changes)
                result = self.assess(packet)
                self.assertEqual(result["evidence"]["minimum-order"]["fit"], fit)
                self.assertEqual((result["status"], result["open"]), ("investigate", ["minimum-order"]))
                old = self.assess(packet, CHECKED)
                self.assertEqual((old["status"], old["handoff"]), ("human-review", "reassess"))

    def test_reversion_and_backdating_do_not_restore_an_old_mandate(self):
        packet = self.revised
        terms = packet["terms"]
        terms.append(dict(terms[0], recordedOn=NEXT))
        self.assertEqual(self.assess(packet)["evidence"]["reserve-mandate"]["fit"], "wrong-scope")
        terms.append(dict(terms[2], recordedOn=LAST))
        append_claim(packet, "reserve-mandate", "yes", scope=scope(packet, "reserve-mandate", LAST))
        result = self.assess(packet, LAST)
        self.assertEqual(result["open"], ["mandate", "minimum-order", "restrictions"])
        self.assertEqual(result["evidence"]["reserve-mandate"]["fit"], "wrong-scope")
        self.assertEqual(result["evidence"]["cash"]["fit"], "matched")

    def test_no_waiver_foreign_units_date_drift_or_ambiguous_values(self):
        for section, edits in (
            (self.original, [{"requestedAction": "approve"}, {"records": {}}, {"waive": True}]),
            (self.original["context"], [{"unit": "USD millions"}, {"policy": "family-board/2"},
                                        {"reserveFloor": 0}, {"preparedOn": "2026-12-13"}]),
            (self.original["context"]["mandate"], [{"trustRef": "unknown"}, {"approval": True}]),
            (self.original["terms"][0], [{"cash": True}, {"deposit": 0}, {"deposit": 8.0},
                                          {"restrictedCash": 29}, {"capacityWeight": False},
                                          {"capacityWeight": 101}, {"pilotDays": 31}, {"reserveDays": -1},
                                          {"pilotRef": "SIM-RESERVE-12"}]),
            (self.original["records"][0], [{"scope": "bad"}, {"state": "signed"}, {"reviewer": "?"},
                                            {"recorded": "2026-12-13"}, {"validThrough": "2026-12-13"}]),
        ):
            for edit in edits:
                with self.subTest(edit=edit):
                    before = dict(section)
                    section.update(edit)
                    with self.assertRaises(ValueError):
                        review(self.original, INITIAL)
                    section.clear()
                    section.update(before)
        for bad in ("2026-12-13", "2026-12-22", "2026-02-30", "20261214", True):
            with self.assertRaises(ValueError):
                review(self.original, bad)
        self.revised["terms"][1]["recordedOn"] = REVISED
        with self.assertRaises(ValueError):
            review(self.revised, CHECKED)

    def test_snapshot_is_detached_and_lean_outages_never_return_a_score(self):
        result = review(self.original, INITIAL)
        result["policy"]["reserveFloor"] = 0
        result["evidence"]["cash"]["latest"][0]["state"] = "no"
        result["context"]["entity"] = "different"
        self.assertEqual(review(self.original, INITIAL)["blocking"], ["cash-reserve"])
        missing = EXAMPLES / "absent-executable"
        for outage in (patch("wse.board.BIN", missing),
                       patch("wse.service._lean_path", return_value=missing)):
            with outage, self.assertRaises(EngineUnavailable):
                review(self.original, INITIAL)

    def test_cli_scope_export_stdin_and_private_parse_failure(self):
        command = [sys.executable, "-m", "wse.capacity"]
        ids = json.loads(subprocess.check_output([*command, "reservation", "--scopes"]))
        self.assertEqual(ids, {r["key"]: r["scope"] for r in self.original["records"]})
        output = subprocess.check_output([*command, "-"], input=canonical(self.original))
        self.assertEqual(json.loads(output), review(self.original, INITIAL))
        invalid = subprocess.run([*command, "-"], input='{"敏感":0,"敏感":1}',
                                 text=True, capture_output=True)
        self.assertNotEqual(invalid.returncode, 0)
        self.assertEqual(invalid.stdout, "")
        self.assertNotIn("敏感", invalid.stderr)
