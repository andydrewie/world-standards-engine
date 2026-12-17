"""Checks designed after intervention/1 had already been evaluated."""
from copy import deepcopy
from fractions import Fraction as F
from unittest import TestCase

from research.commerce.experiments.study import economics
from wse.commerce import ledger, scenarios
from wse.commerce.wire import sha, canonical


class JournalTest(TestCase):
    def test_pin_and_observation_scope_are_independent(self):
        baseline = scenarios.synthetic("receipt")
        original = sha(baseline)
        for field,value in (("id","new"),("revision",3),("lastChangeOn","2025-06-01"),
                            ("recoverableMinor",290000000)):
            x=deepcopy(baseline)
            x["case"][field]=value
            for pin in (original, sha(x)):
                with self.assertRaises(ValueError):
                    ledger.project(x,pin,"2025-06-04","exporter","D")
        x=deepcopy(baseline)
        x["entries"][0]["value"]="unrelated"
        with self.assertRaises(ValueError):
            ledger.project(x,original,"2025-06-04","exporter","D")
        # A custodian who forges an entire internally consistent file and a new
        # out-of-band receipt is outside the threat model. Reject a missing pin.
        with self.assertRaises(ValueError):
            ledger.project(baseline,"","2025-06-04","exporter","D")

    def test_backdated_grants_turn_a_future_fact_into_a_present_one_only_in_a_bad_control(self):
        x=scenarios.synthetic("receipt")
        report=ledger.run(x,sha(x),"2025-06-04","exporter","C")
        self.assertNotIn(b"OtherDepot",canonical(report))
        self.assertNotIn(b"adverse",canonical(report))
        f=ledger.run(x,sha(x),"2025-06-04","financier","C")
        self.assertIn("recipient",f["report"]["blocking"])
        self.assertNotIn(b"OtherDepot",canonical(ledger.run(x,sha(x),"2025-06-04","observer","D")))
        later=ledger.run(x,sha(x),"2025-06-07","exporter","C")
        g=next(g for g in later["admission"]["deliveries"] if g["id"]=="adverse")
        self.assertEqual((g["received"],g["firstUse"]),("2025-06-04","2025-06-07"))
        grant=next(g for g in x["entries"][-1]["grants"] if g["channel"]=="shared" and g["reader"]=="exporter")
        trusted=sha(x)
        grant["available"]="2025-06-04"
        with self.assertRaises(ValueError):
            ledger.project(x,trusted,"2025-06-04","exporter","C")
        # Negative control: trusting a freshly supplied digest defeats this guard.
        self.assertIn("recipient",ledger.run(x,sha(x),"2025-06-04","exporter","C")["report"]["blocking"])

    def test_last_access_is_not_the_day_an_opinion_was_issued(self):
        x=scenarios.synthetic("instruction")
        rec=next(e for e in x["entries"] if e["key"]=="permission")
        rec["grants"][0]["available"]="2025-04-10"
        result=ledger.run(x,sha(x),"2025-04-10","exporter","C")
        self.assertIn("permission",result["report"]["open"])
        self.assertTrue(next(e for e in result["admission"]["deliveries"]
                             if e["id"]==rec["id"])["staleBeforeChange"])
        rec["grants"][0]["purpose"]="publish"
        with self.assertRaises(ValueError):
            ledger.project(x,sha(x),"2025-04-10","exporter","C")

    def test_non_disclosure_and_retention(self):
        for name, d, forbidden, key in (("withdrawal","2025-06-07",b"OtherDepot","restriction"),
                                        ("clerical","2025-06-10",b"OtherDepot", None)):
            row=scenarios.experiment(name,d)["options"]["D"]
            self.assertNotIn(forbidden,canonical(row))
            self.assertEqual(row["report"]["blocking"],[key] if key else [])
        a=scenarios.experiment("clean")["options"]
        b=scenarios.experiment("unreported")["options"]
        self.assertEqual(a,b)
        self.assertEqual(a["D"]["report"]["handoff"],"human-review")
        self.assertIsNone(a["B"]["report"]["exposureMinor"])
        self.assertIsNone(scenarios.experiment("valuation")["options"]["D"]["report"]["exposureMinor"])

    def test_reversal_sensitivity_and_option(self):
        for scenario, date_, condition, expected in (("receipt","2025-06-04","D","hold-proposal"),
                                                     ("equal","2025-06-04","A","hold-proposal"),
                                                     ("receipt","2025-06-04","A","human-review"),
                                                     ("clerical","2025-06-10","D","human-review"),
                                                     ("tenant","2026-12-04","D","hold-proposal"),
                                                     ("tenant","2026-12-04","A","human-review"),
                                                     ("instruction","2025-04-08","A","human-review"),
                                                     ("instruction","2025-04-09","A","seek-evidence")):
            v=scenarios.experiment(scenario,date_)["options"][condition]
            self.assertEqual(v["report"]["handoff"],expected)
            self.assertEqual(v["worksheet"]["handoff"],expected)
        z=scenarios.experiment("instruction","2025-04-09")["options"]
        self.assertEqual(z["A"]["report"]["refreshFrom"],"2025-04-09")
        self.assertIsNone(z["B"]["report"]["refreshFrom"])
        self.assertEqual(z["A"]["report"]["daysToOption"],2)
        self.assertEqual(scenarios.experiment("instruction","2025-04-15")["options"]["B"]
                         ["report"]["refreshFrom"],"2025-04-15")

    def test_break_even_reproduced_from_first_principles(self):
        base=dict(fee=23000,downside=10000000,effectiveness_bps=5000,false_bps=100,
                  days=2,per_day=200000,preserved_bps=0,access_bps=8000)
        r=economics(**base)
        p=F(r["requiredPrevalence"])
        self.assertEqual(p*4000000,(1-p)*3200+23000)
        self.assertEqual(F(r["expectedChangeAtOnePctMinor"]),40000-3168-23000)
        for edit in (dict(access_bps=0),dict(preserved_bps=10000),dict(downside=0)):
            self.assertFalse(economics(**{**base,**edit})["canBePositive"])

    def test_no_same_day_inference_or_backdated_effective_review(self):
        for issued, basis, expected in (("2025-04-10","2025-04-08",True),
                                        ("2025-04-09","2025-04-09",True),
                                        ("2025-04-10","2025-04-10",False)):
            x=scenarios.synthetic("instruction")
            for e in x["entries"]:
                if e["key"] in ("permission", "restriction"):
                    e.update(issued=issued,effective=basis)
                    for g in e["grants"]:
                        g.update(arrived="2025-04-11",available="2025-04-11")
            r=ledger.run(x,sha(x),"2025-04-11","exporter","A")
            self.assertEqual(r["report"]["open"], ["permission","restriction"] if expected else [])
            self.assertEqual(r["report"]["handoff"], "seek-evidence" if expected else "human-review")
