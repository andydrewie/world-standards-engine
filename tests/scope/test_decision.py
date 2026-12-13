"""Regression checks on the executed evidence and decision binaries plus the commercial model."""
from copy import deepcopy
import unittest

from apps.scope.server import request
from research.decision.experiment.run import drafts
from research.decision.compare import result
from wse import decision as engine
from wse.records import ROOT, canonical, digest, load
from wse.rollout import compare

READY, REVIEW, BLOCK = "ready-within-assessed-scope", "review-required", "blocked-under-assessed-rules"


def with_event(d, k, state, date=None):
    body = dict(draft=d, key=k, state=state, recorded=date or d["cutoff"], ref=f"report {len(d['records'])}")
    return dict(d, records=d["records"]+[request("decision-record",body)["record"]])


def all_yes(d):
    for c in engine.select(d["profile"], d["cutoff"])["checks"]:
        d = with_event(d, c["id"], "yes")
    return d


def archive(*entries):
    data = dict(version=engine.POLICY["version"], example=True,
                history=[dict(draft=d, digest=engine.assess(d)["digest"]) for d in entries])
    return dict(**data, checksum=digest(canonical(data)))


class Checks(unittest.TestCase):
    def setUp(self):
        self.base = dict(drafts())["A"]

    def test_controls(self):
        for name, d in drafts():
            with self.subTest(name):
                p = engine.select(d["profile"], d["cutoff"])
                first = p["checks"][0]["id"]
                full = all_yes(d)
                self.assertEqual(engine.assess(d)["status"], REVIEW)
                self.assertEqual(request("decision", full)["status"], READY)
                self.assertFalse(engine.assess(full)["executionAuthorized"])
                self.assertEqual(engine.assess(with_event(d, first, "no"))["status"], BLOCK)
                both = with_event(full, first, "no")
                for events in (both["records"],list(reversed(both["records"]))):
                    answer = engine.assess(dict(both,records=events))
                    self.assertEqual(answer["checks"][0]["fit"], "conflict")
                    self.assertEqual(answer["status"], REVIEW)

    def test_binding_and_cutoff(self):
        full = all_yes(self.base)
        for key, new, fit in [("entity","B","wrong-entity"),("site","B","wrong-site"),
                              ("object","B","wrong-scope"),("date","2018-08-04","wrong-period")]:
            changed = engine.assess(dict(full,**{key:new}))
            self.assertEqual(changed["status"],REVIEW)
            self.assertEqual({c["fit"] for c in changed["checks"]}, {fit})
        late = with_event(full, "integrity", "withdrawn", full["date"])
        then = engine.assess(late)
        self.assertEqual(then["checks"],engine.assess(full)["checks"])
        self.assertEqual(then["excluded"][0]["recorded"],full["date"])
        self.assertIn("historical",then["available"][0])
        now = engine.assess(dict(late, cutoff=full["date"]))
        self.assertEqual(now["checks"][1]["fit"], "withdrawn")
        self.assertEqual(now["checks"][::2], then["checks"][::2])
        self.assertEqual(now["status"], REVIEW)
        with self.assertRaises(ValueError):
            with_event(full, "isolate", "yes", "2018-08-04")

    def test_editions(self):
        d = all_yes(dict(self.base, cutoff="2024-02-25",date="2024-02-26"))
        new = engine.assess(dict(d,cutoff=d["date"]))
        self.assertEqual({c["fit"] for c in new["checks"]},{"wrong-scope"})
        self.assertIn("ID.RA-09", new["standards"][1]["title"])
        self.assertIn("PR.DS-6", engine.assess(self.base)["standards"][1]["title"])
        with self.assertRaises(ValueError):
            engine.assess(dict(self.base,cutoff="2018-04-15"))

    def test_cost_boundaries(self):
        all_in = dict(self.base, exposure=100_000, cost=5000, delayDays=2, dailyCost=2500,
                      lowBps=500, highBps=1250)
        money = engine.assess(all_in)["money"]
        self.assertEqual([money[k] for k in ("total","breakEvenPct","netLow","netHigh")],
                         ["10000","10.000000","-5000","2500"])
        self.assertEqual(engine.assess(dict(all_in,delayDays=None))["money"]["netLow"],None)
        self.assertEqual(engine.assess(dict(all_in,delayDays=None,dailyCost=0))["money"]["total"],"5000")
        for loss in (0, 9999):
            self.assertEqual(engine.assess(dict(all_in,exposure=loss))["money"]["feasibility"], "impossible")
        self.assertIsNone(engine.assess(dict(all_in,exposure=0))["money"]["breakEvenPct"])
        self.assertIsNone(engine.assess(self.base)["money"]["attributedSavings"])
        for bad in (dict(cost=False),dict(cost=-1),dict(currency="EUR"),dict(highBps=10001),
                    dict(cost=1.5),dict(unknown=1),dict(lowBps=1251),dict(entity=" ")):
            with self.assertRaises(ValueError):
                engine.assess(dict(all_in, **bad))

    def test_cumulative(self):
        base = all_yes(self.base)
        adverse = with_event(base, "integrity", "no")
        saved = archive(base,adverse)
        self.assertEqual(engine.reopen(saved)["results"][-1]["status"], REVIEW)
        for broken in [dict(saved,checksum="x"),archive(base,adverse,base),archive(self.base,dict(drafts())["B"])]:
            with self.assertRaises(ValueError):
                engine.reopen(broken)
        dirty = deepcopy(base)
        dirty["records"][1]["ref"] = "another file"
        with self.assertRaises(ValueError):
            engine.assess(dirty)

    def test_observations(self):
        self.assertEqual(result(), load(ROOT/"research/decision/results.json"))
        ledger = load(ROOT/"research/decision/revision/ledger.json")
        original = compare(ledger)
        self.assertEqual(original["summary"], load(ROOT/"research/decision/revision/key.json"))
        ledger["events"].reverse()
        self.assertEqual(compare(ledger)["summary"], original["summary"])
        ledger["events"][0]["tool"] = "unregistered"
        with self.assertRaises(ValueError):
            compare(ledger)
