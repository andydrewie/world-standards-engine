"""The same source, date and amount can answer different questions."""
from copy import deepcopy
import unittest
from unittest.mock import patch

from research.chain.scenarios import CASE, baseline, change
from wse import chain
from wse.records import canonical, decode_json, load


class ImpactTests(unittest.TestCase):
    def test_source_dependencies_respect_selected_questions(self):
        start = chain.start(CASE, baseline())
        r = chain.review(start["packet"], change("glue"))["history"][-1]
        self.assertEqual(r["changes"], {"adhesive":{"before":"A1","proposed":"A2"}})
        deps = r["sourceDependencies"]
        self.assertEqual(deps["phone-rss"]["consent"], ["chemistry"])
        self.assertEqual(deps["phone-rss"]["processor"], ["footprint","material"])
        self.assertEqual(deps["phone-per"]["pack"], ["fiber"])
        self.assertNotIn("pack", deps["phone-rss"])
        self.assertFalse(any("returns" in affected for checks in deps.values() for affected in checks.values()))

    def test_receipt_substitution_suspends_replay(self):
        example = chain.start(CASE, baseline())["packet"]
        documents = deepcopy(load(chain.RESEARCH / "product.json"))
        next(r for r in documents if r["id"] == "phone-rss")["locator"] = "Different edition"
        with patch.object(chain, "load", side_effect=lambda p: documents if p.name == "product.json" else load(p)):
            with self.assertRaisesRegex(ValueError, "receipt changed"):
                chain.review(example)

    def test_archived_replay_order_is_canonical(self):
        prior = load(chain.RESEARCH / "regressions/replay.json")
        packet = prior["packet"]
        fixed = chain.start(packet["case"], packet["steps"][0]["input"])
        self.assertEqual(chain.review(decode_json(canonical(fixed["packet"]))), fixed)
        # A structure with extra editable conclusions cannot become a new source of truth.
        result = deepcopy(fixed)
        result["history"][0]["status"] = "ready-within-assessed-scope"
        self.assertEqual(chain.review(chain.unpack(result)), fixed)

    def test_transfer_action_list_matches_frozen_machine_trial(self):
        folder = chain.RESEARCH / "transfer"
        old = load(folder / "observed.json")
        empty = chain.submit(load(folder / "intake.json"))
        base = chain.review(empty["packet"], load(folder / "support-step.json"))
        variants = {k: chain.review(base["packet"], load(folder / (k + "-step.json")))
                    for k in ("processor", "air")}
        for name, result in dict(empty=empty, baseline=base, **variants).items():
            actions = result["actions"]
            self.assertEqual(actions["assessment"], old[name]["digest"])
            self.assertEqual(actions["status"], old[name]["status"])
            self.assertEqual(actions["reopened"], old[name]["reopened"])
            self.assertEqual([r["id"] for r in actions["tasks"]], old[name]["requests"])
            self.assertTrue(all(t["owner"] and t["ask"] and t["sources"] and t["affects"]
                                for t in actions["tasks"]))
            self.assertFalse(actions["publicationAuthorized"] or actions["executionAuthorized"]
                             or actions["replayable"])
            for row in result["ledger"]:
                self.assertNotIn(row["ref"].encode(), canonical(actions))
            with self.assertRaisesRegex(ValueError, "Task list"):
                chain.unpack(actions)
        self.assertEqual(old["air"]["changed"], ["lane", "arrival", "transport", "claim", "figures"])
        air = variants["air"]["actions"]
        self.assertEqual(air["freight"]["currency"], "USD")
        self.assertIn("footprint", air["outside"])
        self.assertIn("alternative", air["commitments"]["delivery"])
        self.assertEqual(air["commitments"]["material"]["evaluation"], "satisfied")
        self.assertEqual(variants["processor"]["actions"]["commitments"]["chemistry"]["triggeredBy"],
                         ["change.processor"])

    def test_optional_actions_and_untrusted_views(self):
        step = dict(baseline(), mode="custom", extra=["equipment"])
        original = chain.start(CASE, step)
        summary = original["actions"]
        self.assertNotEqual(summary["requiredStatus"], summary["status"])
        self.assertFalse(summary["commitments"]["equipment"]["required"])
        self.assertEqual([t["id"] for t in summary["tasks"]], ["tool"])
        copy = deepcopy(original)
        copy["actions"]["tasks"].clear()
        self.assertEqual(chain.review(chain.unpack(copy)), original)
        del copy["actions"]
        self.assertEqual(chain.review(chain.unpack(copy)), original)
