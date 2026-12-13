"""Check the four executive views against the original assessments and saved reviews."""
from base64 import b64encode
import unittest

from apps.scope.server import request
from research.decision.experiment.run import drafts
from research.decision.offer import scenario
from tests.scope.test_decision import all_yes, with_event
from wse import brief, decision
from wse.records import ROOT, canonical, digest, load


def inspect(draft, previous=None):
    response = request("decision", dict(draft=draft, previous=previous, example=True))
    return response["brief"]


class DecisionViewTests(unittest.TestCase):
    def test_three_operations_keep_assessed_scope_and_exact_roles(self):
        expected = {
            "equipment": ("integrity", "Security lead", "recovery"),
            "design": ("rights", "IP counsel", "release"),
            "milestone": ("trial", "Permitting lead", "backstop"),
        }
        for _, draft in drafts():
            key = draft["profile"]
            failed, owner, precaution = expected[key]
            with self.subTest(key):
                adverse = with_event(draft, failed, "no")
                assessed = decision.assess(adverse)
                old = canonical(assessed)
                view = brief.summarize("decision", dict(draft=adverse, result=assessed))
                self.assertEqual(canonical(assessed), old)
                self.assertEqual(view["assessment"], assessed["digest"])
                self.assertEqual(view["workflow"], "decision." + key)
                self.assertEqual(view["primary"], failed)  # Earlier missing check cannot hide the negative.
                self.assertEqual(view["owner"][0], owner)
                self.assertEqual(view["answer"], "no")
                self.assertEqual(view["support"], dict(reviewed=0, calculated=0, supported=0, total=3))
                self.assertEqual(view["support"], view["requiredSupport"])
                self.assertEqual(view["permissions"], dict(execute=False, publish=False))
                self.assertIsNone(view["economics"]["money"]["total"])
                self.assertIn("unknown", view["consequence"][0])
                for field in ("question", "headline", "reason", "nextStep", "fallback", "watch", "consequence"):
                    self.assertTrue(view[field][0])
                    self.assertRegex(view[field][1], r"[一-鿿]")
                tasks = {t["id"]: t for t in view["tasks"]}
                self.assertEqual(tasks[failed]["refs"], [adverse["records"][0]["id"]])
                self.assertEqual(tasks[failed]["affects"], [failed])
                self.assertEqual(tasks[precaution]["sources"], [f"decision.{key}.{precaution}.v1"])
                self.assertEqual(tasks[failed]["sources"], [assessed["standards"][-1]["url"]])
                self.assertEqual(inspect(all_yes(draft))["answer"], "yes")

    def test_edition_and_visible_record_ids_survive_conflicts_and_rewind(self):
        draft = dict(dict(drafts())["A"], cutoff="2023-05-01", date="2024-03-10")
        full = all_yes(draft)
        revised = dict(full, cutoff="2023-05-03")
        for state in ("yes", "no"):
            # Identical locator text on opposite findings must retain both distinct IDs.
            event = decision.record(dict(draft=revised, key="integrity", recorded=revised["cutoff"],
                                         ref="Restricted locator 144", state=state))["record"]
            revised = dict(revised, records=revised["records"] + [event])
        conflict = inspect(revised, full)
        item, = conflict["tasks"]
        self.assertEqual((conflict["answer"], item["state"], item["fit"]), ("open", "conflict", "conflict"))
        self.assertEqual(item["refs"], [e["id"] for e in revised["records"][-2:]])
        self.assertNotIn(b"Restricted locator", canonical(conflict))
        self.assertEqual(item["sources"], ["https://doi.org/10.6028/NIST.SP.800-53r5"])
        old = inspect(dict(revised, cutoff=full["cutoff"]), revised)
        self.assertTrue(old["historicalOnly"])
        self.assertEqual(old["excludedCount"], 2)
        self.assertEqual(old["answer"], "yes")
        self.assertEqual(old["changes"]["closed"], [])
        self.assertEqual(old["changes"]["removed"], ["integrity"])
        self.assertEqual(old["evidence"][1]["refs"], [full["records"][1]["id"]])
        later = inspect(dict(revised, cutoff="2024-02-26"), revised)
        self.assertNotEqual(conflict["policyHash"], later["policyHash"])
        self.assertEqual({t["fit"] for t in later["tasks"]}, {"wrong-scope"})
        self.assertEqual(later["tasks"][1]["sources"], ["https://doi.org/10.6028/NIST.CSWP.29"])

    def test_buyer_file_matches_live_request_and_preserves_withdrawal(self):
        packet = load(ROOT / "runs/decision/offer.json")
        replayed = request("decision-open", {"data": b64encode(canonical(packet)).decode()})
        self.assertEqual(replayed["packet"], packet)
        views = [r["brief"] for r in replayed["results"]]
        self.assertEqual([v["answer"] for v in views], ["no", "open", "yes", "yes", "yes", "open"])
        self.assertEqual([v["assessment"] for v in views], [d["digest"] for d in packet["history"]])
        self.assertEqual(views[0]["primary"], "balance")
        self.assertIn("300,000 kWh", views[0]["nextStep"][0])
        self.assertEqual(views[0]["support"], dict(supported=4, total=5, reviewed=4, calculated=0))
        self.assertEqual(views[1]["tasks"][0]["fit"], "wrong-scope")
        self.assertEqual(views[3]["economics"]["bid"]["incrementalNet"], "0")
        self.assertIn("USD 0", views[3]["consequence"][0])
        latest = views[-1]
        self.assertTrue(latest["subject"]["example"])
        self.assertEqual(latest["support"], dict(supported=4, total=5, reviewed=3, calculated=1))
        self.assertEqual(latest["primary"], "power")
        self.assertEqual(latest["tasks"][0]["fit"], "withdrawn")
        self.assertEqual(latest["economics"]["energy"]["gapKwh"], 0)
        self.assertIn("USD 2,000", latest["consequence"][0])
        self.assertIn("USD -18,000", latest["consequence"][0])
        self.assertNotIn(b"Supplier notice", canonical(latest))
        self.assertNotIn("basis", latest["economics"]["inputs"])
        previous, current = (r["draft"] for r in packet["history"][-2:])
        self.assertEqual(inspect(current, previous), latest)
        self.assertEqual(brief.evaluate("decision", packet), latest)
        with self.assertRaises(ValueError):
            brief.evaluate("decision", latest)

    def test_changed_quantities_revise_open_tasks_without_inventing_a_price(self):
        initial = scenario()
        revised = dict(initial, energy=dict(initial["energy"], qualifiedKwh=950000),
                       bid=dict(initial["bid"], premium=None))
        current = inspect(revised, initial)
        self.assertCountEqual(current["changes"]["revised"], ["power", "balance"])
        self.assertIn("250,000 kWh", current["nextStep"][0])
        self.assertIsNone(current["economics"]["bid"]["incrementalNet"])
        self.assertIn("unknown", current["consequence"][0])
        self.assertIn("USD -18,000", current["consequence"][0])
        self.assertEqual(current["answer"], "no")

    def test_conditional_costs_keep_zero_and_precision(self):
        draft = dict(dict(drafts())["A"], cost=1, delayDays=0, exposure=3)
        estimate = inspect(draft)
        self.assertIn("33.333334 percentage points", estimate["consequence"][0])
        impossible = inspect(dict(draft, exposure=0))
        self.assertEqual(impossible["economics"]["money"]["feasibility"], "impossible")
        zero = inspect(dict(draft, cost=0))
        self.assertIn("TWD 0", zero["consequence"][0])
        huge = inspect(dict(draft, delayDays=9_007_199_254_740_991, dailyCost=10))
        self.assertIn("90,071,992,547,409,911", huge["consequence"][0])
        self.assertEqual({v["answer"] for v in (estimate, impossible, zero, huge)}, {"open"})
        self.assertEqual(huge["policyHash"], digest(canonical(decision.select("equipment", draft["cutoff"]))))
