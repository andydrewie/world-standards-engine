"""Targeted integration controls. Adverse observations remain visible."""
from copy import deepcopy
from unittest import TestCase

from wse.commerce import engine, examples, facility, facility_examples, library, operations, schema
from tests.commerce.test_second_review import renew


class FollowUps(TestCase):
    def test_zero_after_haircut_even_when_nominal_unknown(self):
        for k in ("factor","inventory","po","reserve"):
            with self.subTest(k=k):
                q=library.case(k)
                q["terms"].update(collateralMinor=None,haircutBps=10000)
                r=engine.evaluate(examples.document(q,issue=q["asOf"]))
                self.assertIn("security-limit",r["blocking"])
                self.assertEqual(0,r["calculations"]["upperBoundMinor"])
        x=facility_examples.fixture("balanced")
        x["pool"].update(valueMinor=None,haircutBps=10000)
        s=renew(x)
        self.assertEqual("hold-proposal",s["proposedFundingHandoff"])
        self.assertEqual(0,s["allocation"]["optimisticMinor"])

    def test_missing_combined_ceiling(self):
        q=facility_examples.fixture("separate")
        p=q["packets"]
        for k in facility.LINES:
            p[k]["finance"].update(cashMinor=None,outstandingMinor=None)
        p["inventory"]["terms"].update(faceMinor=None,checker=None,collateralMinor=None,limitMinor=None)
        s=renew(q,*facility.LINES)
        self.assertEqual("seek-evidence",s["proposedFundingHandoff"])
        self.assertIsNone(s["allocation"]["maximum"])
        self.assertEqual(4,s["independentInstrument"]["daysRemaining"])

    def test_same_line_burden_ambiguous(self):
        q=facility_examples.fixture("balanced")
        for k in facility.LINES:
            q["packets"][k]["terms"].update(security="junior",seniorMinor=1000000)
        s=renew(q,*facility.LINES)
        self.assertEqual("open",s["tests"]["shared-priority"])
        self.assertIsNone(s["allocation"]["maximum"])
        q["pool"]["seniorMinor"]=1000000
        self.assertEqual("hold-proposal",renew(q)["proposedFundingHandoff"])

    def test_unknown_reviewer_exceeds_all_current_roster_limits(self):
        q=library.case("advance")
        q["proposal"]["amountMinor"]=5000001
        q["terms"].update(faceMinor=8000000,limitMinor=8000000,checker=None)
        q["finance"].update(cashMinor=20000000,outstandingMinor=1000000)
        r=engine.evaluate(examples.document(q,issue=q["asOf"]))
        self.assertIn("commitment-limit",r["blocking"])
        self.assertEqual(r["calculations"]["upperBoundMinor"],5000000)

    def test_ambiguous_dates_do_not_cancel_a_prior_contradiction(self):
        for i,field in ((0,"site"),(1,"source"),(2,"source"),(3,"current")):
            with self.subTest(event=i):
                q=library.case("inventory")
                events=q["custody"]["events"]
                if i==3:
                    q["custody"]["current"]="backup"
                    events.append(dict(events[1],id="DUP"))
                else:
                    events[i][field]="backup"
                    events.append(dict(events[-1],id="E-5",step="dispatch",source="depot",recipient="reseller",
                                       observedOn="2026-12-01",recordedOn="2026-12-01"))
                    events.append(dict(events[-1],id="E-6",step="receive",site="CUSTOMER-2"))
                    q["custody"]["current"]="reseller"
                r=engine.evaluate(examples.document(q,issue=q["asOf"]))
                self.assertIn("custody-chain",r["blocking"])

    def test_omitted_ancestry_on_duplicate(self):
        for k,link in (("advance","account"),("factor","priority"),("reserve","reservation"),("inventory","warehouse")):
            with self.subTest(k=k):
                q=library.case(k)
                v=examples.observation(q,link)
                a=examples.observation(q,link,"claimant")
                clone=deepcopy(v)
                clone["id"]+="-copy"
                v["roots"]=[a["origin"]]
                q["evidence"].append(clone)
                for order in (q["evidence"],list(reversed(q["evidence"]))):
                    r=engine.evaluate({**q,"evidence":order})
                    self.assertIn(link,r["open"])
                    self.assertEqual("seek-evidence",r["handoff"])
                v["recordedOn"]="2026-12-16"
                self.assertEqual("human-review",engine.evaluate(q)["handoff"])

    def test_correlated_meter_is_never_corroboration(self):
        q=library.case("advance")
        q["operations"]=operations.example("tension")
        rows=q["operations"]["records"]
        extra=deepcopy(next(r for r in rows if r["family"]=="materials"))
        extra["id"]="OBS-MIXED"
        extra["review"]["id"]="REVIEW-MIXED"
        extra["roots"].append("RAW-ELECTRICITY")
        extra["review"]["covers"]=operations.statement_id(extra)
        rows.append(extra)
        r=schema.report(engine.evaluate(q))
        self.assertIn("resource-consistency",r["open"])
        self.assertEqual("seek-evidence",r["handoff"])

    def test_change_cannot_settle_adverse_records_by_deletion(self):
        for k in ("one-stack","meter","duplicate","opposed"):
            with self.subTest(case=k):
                x=library.case(k)
                after=deepcopy(x)
                if k=="one-stack":
                    after["components"]=None
                elif k=="meter":
                    after["operations"]=None
                elif k=="duplicate":
                    after["terms"]["claims"]=[]
                    examples.document(after,issue=after["asOf"])
                else:
                    examples.observation(after,"end-use")["id"]="new-check"
                    examples.observation(after,"end-use")["value"]=True
                v=schema.report(engine.compare(x,after),True)
                self.assertEqual(v["current"]["handoff"],"human-review")
                self.assertTrue(v["unresolvedHistory"])
                self.assertEqual(v["handoff"],"seek-evidence" if k=="meter" else "hold-proposal")

    def test_correction_must_not_edit_original_statement(self):
        q=library.case("opposed")
        alt=deepcopy(q)
        examples.observation(alt,"end-use")["value"]=True
        r=schema.report(engine.compare(q,alt),True)
        self.assertEqual("hold-proposal",r["handoff"])
        q=library.case("directives")
        alt=deepcopy(q)
        alt["terms"]["directives"]=[]
        r=schema.report(engine.compare(q,alt),True)
        self.assertIn("policy-conflict",r["unresolvedHistory"])
        self.assertEqual("hold-proposal",r["handoff"])

    def test_law_and_unchecked_custody(self):
        q=library.case("factor")
        q["terms"]["law"]="SG"
        r=engine.evaluate(q)
        self.assertTrue({"assignment","priority","competing-claims"}<=set(r["open"]))
        with self.assertRaises(ValueError):
            engine.evaluate({**q,"custody":library.case("seal")["custody"]})
