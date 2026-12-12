"""Additional pre-release reproductions, separate from the sixteen fixed checks."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from wse.retrospective import incidents, power, replay


def proposal():
    return {
        "id": "hypothetical", "actor": "SYN", "scope": "SYN case", "cutoff": "2025-06-01",
        "domain": "environment", "title": ["Order", "訂單"], "company": "SYN",
        "questions": {"approval": ["Approved?", "核准？"]},
        "options": [{"id": "opt", "label": ["Submit", "提交"], "requires": ["approval"]}],
        "records": [],
    }


def signal():
    return {
        "id": "sig", "actor": "SYN", "scope": "SYN case", "key": "approval", "state": "yes",
        "event": "2025-06-01", "known": "2025-06-01", "kind": "signal", "source": "SYN",
        "note": ["Synthetic", "假資料"],
    }


class Reproductions(unittest.TestCase):
    def test_model_fields_belong_to_evaluator(self):
        p = proposal()
        original = replay(p, p["cutoff"])
        self.assertEqual(original["alternatives"][0]["status"], "review-required")
        for extra in ({"status": "ready-within-assessed-scope"}, {"findings": []}):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                changed = deepcopy(p)
                changed["options"][0].update(extra)
                replay(changed, changed["cutoff"])

    def test_input_edits_cannot_rewrite_an_earlier_result(self):
        p = proposal()
        p["records"].append(signal())
        old = replay(p, p["cutoff"])
        archived = deepcopy(old)
        p["options"][0]["label"][0] = "Altered"
        p["questions"]["approval"][0] = "Changed?"
        p["records"][0]["note"][0] = "Altered record"
        self.assertEqual(old, archived)
        self.assertNotEqual(replay(p, p["cutoff"]), archived)

    def test_question_cannot_alias_generated_applicability_flag(self):
        p = proposal()
        p["records"].append(signal())
        control = replay(p, p["cutoff"])
        self.assertEqual(control["alternatives"][0]["status"], "ready-within-assessed-scope")
        p["questions"]["use.approval"] = ["Second independent consent?", "第二項獨立同意？"]
        p["options"][0]["requires"].append("use.approval")
        with self.assertRaises(ValueError):
            replay(p, p["cutoff"])

    def test_zero_intensity_has_no_relative_cut(self):
        r = power(1000, 0, 1200, 0)
        self.assertEqual((r["before"], r["after"], r["flatFactor"]), ("0", "0", "0"))
        self.assertIsNone(r["change"])
        self.assertIsNone(r["requiredCut"])

    def test_unpublished_dispositions_have_snapshot_bounds(self):
        register = incidents()
        for key in ("env-steel", "env-ash-reversed", "env-ash-followup", "env-sampling"):
            item = register[key]
            self.assertIsNone(item["publication"])
            self.assertEqual(item["available"], "2026-12-12")
            self.assertEqual(item["available"], item["sources"][0]["retrieved"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
