"""Public simulation only. Each assessment and replay uses both Lean programs."""
from copy import deepcopy
import unittest
from unittest.mock import patch

from wse.board import assess, evidence, example, reopen, step
from wse.board_brief import brief
from wse.records import canonical, decode_json


def vote(option, state="approved", tasks=()):
    return dict(type="decision", option=option, state=state, owner="Chair",
                rationale="Use the staged plan within the tested scope", tasks=list(tasks))


def revise(proposal):
    return dict(type="revise", proposal=proposal, reason="Review updated evidence")


def task(phase="before"):
    return dict(id="A", phase=phase, owner="Secretary", due="2027-01-13", text="Confirm capacity")


def comment(target="phased/roster"):
    return dict(type="comment", kind="dissent", author="Director", target=target,
                text="人力是否足夠？")


class History(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = example("labor")
        cls.start = step(None, dict(type="create", proposal=cls.p))

    def test_withdrawal_reopens_only_affected_finding(self):
        previous = step(step(self.start, comment()), vote("phased"))
        snapshot = canonical(previous)
        self.assertFalse(previous["needsReview"])
        p = deepcopy(self.p)
        p["cutoff"] = "2026-12-13"
        p["records"].append(evidence(p, "phased", "roster", "withdrawn", "withdrawal letter"))
        doc = step(previous, revise(p))
        self.assertEqual(snapshot, canonical(previous))
        self.assertEqual(doc["events"][-1]["previous"], previous["head"])
        before, after = doc["versions"]
        self.assertEqual(before["assessment"]["decisionId"], doc["comments"][0]["decisionId"])
        self.assertEqual(doc["comments"][0]["version"], 1)
        self.assertEqual(doc["comments"][0]["text"], comment()["text"])
        self.assertEqual(doc["decision"], previous["decision"])
        self.assertNotEqual(doc["decision"]["decisionId"], after["assessment"]["decisionId"])
        self.assertTrue(doc["needsReview"])
        self.assertFalse(doc["executionAuthorized"])
        self.assertEqual(after["changedInputs"], ["cutoff", "records"])
        self.assertEqual(len(after["changes"]), 1)
        change, = after["changes"]
        self.assertEqual((change["option"], change["ruleId"], change["before"], change["after"]),
                         ("phased", "roster", "satisfied", "unresolved"))
        self.assertIn("support", change["fields"])
        count = sum(len(a["findings"]) for a in before["assessment"]["alternatives"])
        self.assertEqual(after["unchangedFindings"], count - 1)
        self.assertEqual(doc, reopen(decode_json(canonical(doc)), expected_head=doc["head"]))
        with self.assertRaises(ValueError):
            step(doc, vote("phased"))

    def test_record_and_task_cannot_overrule_a_finding(self):
        for name in ("rush", "relay", "absent"):
            with self.subTest(option=name), self.assertRaises(ValueError):
                step(self.start, vote(name))
        pending = step(self.start, vote("relay", "conditional", [task()]))
        completed = step(pending, dict(type="task", id="A", state="done", ref="minutes"))
        self.assertTrue(completed["needsReview"])
        self.assertFalse(completed["executionAuthorized"])
        self.assertEqual(completed["versions"], self.start["versions"])
        with self.assertRaises(ValueError):
            step(completed, vote("relay"))
        with self.assertRaises(ValueError):
            step(self.start, vote("relay", "conditional", [task("after")]))

    def test_record_exposes_a_departure_from_the_budget_preference(self):
        p = dict(self.p, capBps=0)
        start = step(None, dict(type="create", proposal=p))
        doc = step(start, vote("phased"))
        self.assertEqual(doc["decision"]["knowledgeDate"], p["cutoff"])
        self.assertEqual(doc["decision"]["budgetFit"], "over")
        self.assertEqual(doc["decision"]["recommendationStatus"], "outside-budget")
        self.assertIsNone(doc["decision"]["recommendedOption"])
        self.assertTrue(doc["decision"]["simulated"])
        self.assertFalse(doc["decision"]["executionAuthorized"])
        later = step(doc, revise(dict(p, cutoff="2026-12-13", capBps=1, preference="cost")))
        self.assertTrue(later["needsReview"])
        self.assertIn("Decision evidence through · 2026-12-12 · phased", brief(later))
        self.assertIn("Model at decision · Fewest days · No option fully within limit · —", brief(later))
        self.assertIn("決議當時的模型建議 · 天數最少 · 無方案完全符合預算上限 · —", brief(later, "zh-Hant"))
        self.assertIn("超額", brief(later, "zh-Hant"))
        self.assertIn("估計上限最低 / 唯一符合篩選條件的方案 / phased", brief(later, "zh-Hant"))

    def test_inconsistent_minutes_cannot_reuse_a_favorable_roster(self):
        # On 02eff91 the synthetic assertion overrode an impossible 1-minute
        # peak for a month of 2,000 overtime minutes. The sole-fit result was
        # Board-d356944884f45474e125bd1da1902f8a50d6fd84fea87735c6d4926c2ad6635f.
        p = deepcopy(self.p)
        p["options"][2]["inputs"].update(day=1, month=2000)
        p["records"] = [r for r in p["records"] if (r["option"], r["key"]) != ("phased", "roster")]
        p["records"].append(evidence(p, "phased", "roster", "yes", "synthetic inconsistent schedule"))
        doc = step(None, {"type": "create", "proposal": p})
        result = doc["versions"][0]["assessment"]
        phased = result["alternatives"][2]
        roster, = (f for f in phased["findings"] if f["ruleId"] == "roster")
        self.assertEqual(roster["evaluation"], "unresolved")
        self.assertEqual(phased["status"], "review-required")
        self.assertIsNone(result["recommendation"]["alternativeId"])
        with self.assertRaises(ValueError):
            step(doc, vote("phased"))

    def test_task_receipts_and_reopening_a_precondition(self):
        pending = step(self.start, vote("phased", "conditional", [task()]))
        self.assertIn("待辦", brief(pending, "zh-Hant"))
        for event in [vote("phased"), vote("phased", "conditional", [task()]),
                      dict(type="task", id="A", state="done", ref=" ")]:
            with self.subTest(event=event), self.assertRaises(ValueError):
                step(pending, event)
        completed = step(pending, dict(type="task", id="A", state="done", ref="minutes"))
        decision = step(completed, vote("phased", tasks=[dict(task("after"), id="B")]))
        self.assertFalse(decision["needsReview"])
        self.assertFalse(decision["executionAuthorized"])
        again = step(decision, dict(type="task", id="A", state="open", ref="minutes withdrawn"))
        self.assertTrue(again["needsReview"])
        self.assertEqual(again["tasks"][1]["phase"], "after")
        self.assertEqual(again["events"][2]["event"]["ref"], "minutes")
        self.assertEqual(again, reopen(again))

    def test_new_reference_and_new_inputs_are_distinct_from_a_verdict_change(self):
        p = deepcopy(self.p)
        p["records"].append(evidence(p, "rush", "roster", "yes", "second copy"))
        p["options"][2]["inputs"]["day"] = 640
        updated = step(self.start, revise(p))["versions"][-1]
        self.assertIn("options.phased.inputs.day", updated["changedInputs"])
        changed = {(d["option"], d["ruleId"]): d for d in updated["changes"]}
        self.assertEqual(changed["rush", "roster"]["kind"], "evidence")
        self.assertIn("observed", changed["phased", "day"]["fields"])
        self.assertEqual(changed["phased", "roster"]["kind"], "evaluation")
        self.assertEqual(changed["phased", "roster"]["after"], "unresolved")

    def test_preference_and_option_set_delta(self):
        p = dict(self.p, preference="cost")
        doc = step(self.start, revise(p))
        self.assertEqual(doc["versions"][-1]["changes"], [])
        self.assertEqual(doc["versions"][-1]["changedInputs"], ["preference"])
        subset = dict(p, options=p["options"][:2])
        doc = step(doc, revise(subset))
        removal = doc["versions"][-1]
        self.assertTrue(removal["changes"])
        self.assertEqual({(x["option"], x["kind"]) for x in removal["changes"]}, {("phased", "removed")})
        self.assertEqual(removal["proposal"]["records"], p["records"])
        with self.assertRaises(ValueError):
            step(doc, comment())
        doc = step(doc, revise(p))
        self.assertEqual({x["kind"] for x in doc["versions"][-1]["changes"]}, {"added"})
        self.assertEqual(doc, reopen(doc))

    def test_no_rewrite_or_rollback(self):
        altered = deepcopy(self.p)
        altered["records"][0]["state"] = "no"
        for p in [altered, dict(self.p, id="another"), dict(self.p, records=[]),
                  dict(self.p, cutoff="2026-12-11", priceDate="2026-12-11")]:
            with self.subTest(cutoff=p["cutoff"]), self.assertRaises(ValueError):
                step(self.start, revise(p))
        commented = step(self.start, comment())
        with self.assertRaises(ValueError):
            reopen(self.start, expected_head=commented["head"])
        for mutator in (lambda d: d["versions"][0]["assessment"].update(status="conditional"),
                        lambda d: d["events"][1]["event"].update(text="approved"),
                        lambda d: d["events"][0]["builds"].update(binarySha256="a"*64),
                        lambda d: d.update(executionAuthorized=True),
                        lambda d: d.update(comments=[])):
            altered = deepcopy(commented)
            mutator(altered)
            with self.assertRaises(ValueError):
                reopen(altered)

    def test_boundary_brief_survives_canonical_save_order(self):
        # Unresolved scope displays several original inputs. JSON object
        # insertion order must have no effect on the exported review text.
        for family in ("bank", "rights"):
            p = example(family)
            p["jurisdiction"] = "XX"
            for opt in p["options"]:
                opt["inputs"] = dict(sorted(opt["inputs"].items(), reverse=True))
            doc = step(None, dict(type="create", proposal=p))
            saved = reopen(decode_json(canonical(doc)))
            self.assertEqual(doc, saved)
            for lang in ("en", "zh-Hant"):
                with self.subTest(family=family, language=lang):
                    self.assertEqual(brief(doc, lang), brief(saved, lang))

    def test_cross_host_replay_retains_receipt_and_checks_meaning(self):
        def other_host(*args, **kwargs):
            result = assess(*args, **kwargs)
            result["execution"].update(binarySha256="b"*64, evidenceBinarySha256="e"*64)
            return result

        with patch("wse.board.assess", side_effect=other_host):
            self.assertEqual(reopen(self.start), self.start)
            updated = step(self.start, revise(dict(self.p, preference="open")))
            self.assertEqual(updated["events"][-1]["builds"]["binarySha256"], "b"*64)
        self.assertEqual(updated, reopen(updated))
        with patch("wse.board.assess", return_value=dict(assess(self.p), review="drift")):
            with self.assertRaises(ValueError):
                reopen(self.start)
