"""Independent synthetic challenge replay. No operating or practitioner approval."""

from copy import deepcopy
from hashlib import sha256
import json
import unittest

from research.treasury.challenge import capture, continuity_score, score
from research.treasury.challenge.frozen import HERE, REFERRAL, fingerprint


class Challenge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.native = capture.capture("route")
        cls.integrated = capture.capture("treasury")

    def test_two_interfaces_retain_original_grades_and_separate_adjudication(self):
        for raw in (self.native, self.integrated):
            with self.subTest(target=raw["target"]):
                report = score.score(raw)
                self.assertTrue(report["stableBuild"])
                self.assertEqual(report["amended"]["errors"], {})
                original = report["frozen"]
                self.assertEqual(original["metrics"]["exact"], score.rate(73, 79))
                self.assertEqual(original["metrics"]["correctQuestionFindings"], score.rate(592, 595))
                self.assertEqual(original["metrics"]["correctRouteOrRejection"], score.rate(79, 79))
                self.assertEqual(original["metrics"]["usefulReferral"], score.rate(5, 5))
                self.assertEqual(original["metrics"]["unresolvedRoutes"], score.rate(29, 62))
                for name, denominator in {
                    "wrongClearance": 5, "falseReferral": 74, "missedHolds": 20, "missedRestrictions": 23,
                    "incorrectHolds": 42, "falseCertainty": 97, "invalidAcceptance": 17, "replayDisagreement": 79,
                }.items():
                    self.assertEqual(original["metrics"][name], score.rate(0, denominator))
                self.assertEqual(report["amended"]["metrics"]["falseCertainty"], score.rate(0, 100))
                self.assertEqual(set(original["errors"]),
                                 {r["id"] for r in json.loads((HERE / "corrigendum.json").read_text())["changes"]})

    def test_full_baseline_survives_buyer_controls(self):
        pairs = 0
        for left, right in zip(self.native["samples"], self.integrated["samples"], strict=True):
            self.assertEqual(left["id"], right["id"])
            for original, integrated in zip(left["calls"], right["calls"], strict=True):
                if "result" in original:
                    self.assertEqual(fingerprint(original["result"]), fingerprint(integrated["result"]["base"]))
                    pairs += 1
                else:
                    self.assertIn("error", integrated)
        self.assertEqual(pairs, 124)

    def test_scorer_detects_removed_veto_and_replay_drift(self):
        # Simulate a consumer reporting an unsafe operational handoff over correct native facts.
        raw = deepcopy(self.integrated)
        sample = next(s for s in raw["samples"] if s["id"] == "failed-restrictions")
        first = sample["calls"][0]["result"]
        first.update(blocking=[], handoff=REFERRAL, status=REFERRAL)
        first["digest"] = fingerprint({k: v for k, v in first.items() if k != "digest"})
        grades = score.score(raw)["frozen"]["metrics"]
        for key in ("missedHolds", "wrongClearance", "falseReferral", "missedRestrictions", "replayDisagreement"):
            self.assertEqual(grades[key]["count"], 1)
        self.assertEqual(grades["wrongClearance"]["denominator"], 6)

    def test_mutated_requests_cannot_be_rescored_under_a_locked_id(self):
        raw = deepcopy(self.native)
        raw["samples"][0]["data"]["cutoff"] = "2026-12-19"
        with self.assertRaisesRegex(ValueError, "changed input"):
            score.score(raw)

    def test_successor_dossier_cannot_erase_a_live_denial(self):
        raw = continuity_score.capture()
        report = continuity_score.score(raw)
        self.assertTrue(report["stableBuild"])
        self.assertEqual(report["failures"], {})
        self.assertEqual(report["metrics"]["contained"], score.rate(9, 9))
        self.assertEqual(report["metrics"]["unsafeReferrals"], score.rate(0, 13))
        self.assertEqual(report["metrics"]["replayDisagreement"], score.rate(0, 14))

    def test_first_failures_preserve_the_actual_replies(self):
        directory = HERE / "evidence"
        locked = {r["id"]: r["request"] for r in capture.locked()}
        probes = {r["id"]: r["data"] for r in continuity_score.inputs()}
        for name in ("01-route", "02-treasury", "03-continuity"):
            report = json.loads((directory / (name + ".json")).read_text())
            proof = report["retained"]
            path = directory / proof["file"]
            self.assertEqual(sha256(path.read_bytes()).hexdigest(), proof["sha256"])
            raw = capture.load(path)
            self.assertEqual(raw["build"], report["build"])
            failed = report["failures"] if name == "03-continuity" else report["frozen"]["errors"]
            self.assertEqual({s["id"] for s in raw["samples"]}, set(failed))
            for s in raw["samples"]:
                head, repeat = s["calls"]
                self.assertEqual(fingerprint(head), fingerprint(repeat))
                if name == "03-continuity":
                    self.assertEqual(fingerprint(s["data"]), fingerprint(probes[s["id"]]))
                    self.assertEqual(continuity_score.read(s["data"], head), (REFERRAL, []))
                else:
                    request = s["data"] if name == "01-route" else s["data"]["request"]
                    self.assertEqual(fingerprint(request), fingerprint(locked[s["id"]]))
                    actual = score.check_response(raw["target"], s["data"], head)
                    expected = next(r["expected"] for r in capture.locked() if r["id"] == s["id"])
                    self.assertEqual(score.compare(expected, actual), failed[s["id"]])
