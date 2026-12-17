"""Follow-up regressions, separate from sealed tests. See research/commerce/record/safety.md."""
from copy import deepcopy
from unittest import TestCase

from wse.commerce import engine, examples, facility, facility_examples, library
from wse.commerce.profile import PAY
from wse.commerce.wire import sha


def filed(asset):
    return dict(id="A1",asset=asset,creditor="other-bank",facility="L-2",amountMinor=500000,
                state="active",source="A1-source",recordedOn="2026-11-18",effective="2026-11-18",verified=True)


def renew(bundle, *products):
    for k in products:
        q=bundle["packets"][k]
        examples.document(q, issue=q["asOf"])
    r=bundle["review"]
    r["subject"]=facility.common_basis(bundle["packets"],bundle["pool"],r)
    return facility.review(bundle)


class Recovery(TestCase):
    def test_unpaid_balance_then_haircut_then_priority(self):
        for v,pay,haircut,senior,ceiling in (
            (5000000,1400000,0,100001,3499999), (5000000,1400000,0,100000,3500000),
            (5000000,1400000,1500,0,3060000), (4100001,0,1500,0,3485000),
            (None,1400000,0,100001,3499999), (5000000,1400000,None,100001,3499999),
            (5000000,1400000,1500,None,3060000), (5000000,1400000,0,None,3600000),
            (5000000,5100000,0,1,0)):
            with self.subTest(values=(v,pay,haircut,senior)):
                q=library.case("factor")
                q["terms"].update(collateralMinor=v,paidMinor=pay,haircutBps=haircut,security="junior",seniorMinor=senior)
                r=engine.evaluate(examples.document(q,issue=q["asOf"]))
                wf=r["calculations"]["waterfall"]
                self.assertEqual(ceiling,wf["upperBoundMinor"])
                if ceiling<3500000:
                    self.assertIn("security-limit",r["blocking"])
                elif None in (v,pay,haircut,senior):
                    self.assertIn("security-limit",r["open"])
                else:
                    self.assertEqual("human-review",r["handoff"])
                self.assertFalse(any(r["permissions"].values()))

    def test_current_invoice_required_for_recovery(self):
        q=library.case("factor")
        q["terms"]["paidMinor"]=1
        r=engine.evaluate(q)
        self.assertIn("invoice",r["open"])
        self.assertIsNone(r["calculations"]["recoverableIfTermsHoldMinor"])
        self.assertIsNone(r["calculations"]["netIfRecoveredMinor"])

    def test_claim_on_payment_despite_other_security(self):
        for k in PAY:
            with self.subTest(k=k):
                q=library.case(k)
                q["terms"]["claims"]=[filed(q["proposal"]["invoice"])]
                r=engine.evaluate(examples.document(q,issue=q["asOf"]))
                self.assertEqual(r["handoff"],"hold-proposal")
                self.assertIn("beneficiary-right",r["blocking"])
                q["terms"]["claims"][0].update(state="released",verified=False)
                r=engine.evaluate(examples.document(q,issue=q["asOf"]))
                self.assertIn("beneficiary-right",r["open"])
                q["terms"]["claims"][0]["verified"]=True
                r=engine.evaluate(examples.document(q,issue=q["asOf"]))
                self.assertEqual("human-review",r["handoff"])
                # No displacement by a future adverse opinion.
                q["terms"]["claims"].append({**filed(q["proposal"]["invoice"]),"id":"A2","recordedOn":"2026-12-16"})
                self.assertEqual(r["checks"],engine.evaluate(q)["checks"])

    def test_actual_counterparty_and_instrument(self):
        for k,key,v,proof in (
            ("factor","buyer","reseller","assignment"),("factor","buyer","reseller","exposure"),
            ("acquire","contract","NewContract","control"),("reserve","asset","NewEscrow","reservation"),
            ("credit","financier","other-bank","presentation"),
            ("guarantee","bankRole","confirmer","presentation"),("guarantee","instrumentType","standby","presentation")):
            with self.subTest(k=k,key=key,proof=proof):
                q=library.case(k)
                p=q["proposal"]
                target=q["terms"] if key in q["terms"] else p["roles"] if key in p["roles"] else p
                target[key]=v
                self.assertIn(proof,engine.evaluate(q)["open"])

    def test_statement_of_dispute_does_not_resolve_itself(self):
        for k in ("export","inventory","advance","reserve","factor","po","acquire"):
            with self.subTest(k=k):
                q=library.case(k)
                q["terms"]["dispute"]=True
                examples.document(q,["contract"],issue=q["asOf"])
                self.assertIn("performance",engine.evaluate(q)["blocking"])
                q["terms"]["dispute"]=False
                self.assertIn("contract",engine.evaluate(q)["open"])

    def test_date_of_bank_evidence_and_response(self):
        for k in ("credit","guarantee"):
            with self.subTest(k=k):
                q=library.case(k)
                current=q["terms"]["presentedOn"]
                self.assertGreaterEqual(examples.observation(q,"presentation")["recordedOn"],current)
                examples.document(q,["presentation"],issue="2026-11-14")
                self.assertIn("presentation",engine.evaluate(q)["open"])
                q.update(asOf=current, actionDate="2026-12-18")
                q["terms"]["bankDeadline"]="2026-12-15"
                r=engine.evaluate(examples.document(q,["presentation"],issue=current))
                self.assertIn("presentation-match",r["open"])
                self.assertFalse(r["calculations"]["bank"]["deadlineReached"])
                self.assertIsNone(r["calculations"]["bank"]["honorDetermination"])


class FourDesks(TestCase):
    def test_rights_and_pool_matter_whichever_file_supplied_the_claim(self):
        for case in ("balanced","separate"):
            q=facility_examples.fixture(case)
            rights={q["review"][k] for k in ("warehouseRight","productionRight")}
            if q["pool"]:
                rights.add(q["pool"]["origin"])
            for key in sorted(rights):
                for desk in facility.ACTIONS:
                    with self.subTest(case=case,right=key,desk=desk):
                        x=deepcopy(q)
                        x["packets"][desk]["terms"]["claims"].append(filed(key))
                        r=renew(x,desk)
                        self.assertEqual("hold-proposal",r["proposedFundingHandoff"])
                        self.assertIsNone(r["allocation"]["maximum"])
                        self.assertEqual(r["independentInstrument"]["responseDeadline"],"2026-11-24")

    def test_sales_conditions_and_independent_bank(self):
        for state in ("suspended","cancelled"):
            with self.subTest(state=state):
                x=facility_examples.fixture("balanced")
                x["packets"]["credit"]["terms"]["performance"]=state
                r=renew(x,"credit")
                self.assertEqual("hold-proposal",r["proposedFundingHandoff"])
                self.assertEqual("human-review",r["independentInstrument"]["handoff"])
                self.assertIsNone(r["independentInstrument"]["honorDetermination"])

    def test_reserved_face_requires_an_independent_record(self):
        for negative in (True,False):
            with self.subTest(negative=negative):
                x=facility_examples.fixture("balanced")
                c=x["packets"]["credit"]
                opinion=examples.observation(c,"undertaking")
                if negative:
                    opinion["value"]=False
                else:
                    c["evidence"].remove(opinion)
                r=renew(x)
                self.assertEqual("hold-proposal" if negative else "seek-evidence",r["proposedFundingHandoff"])
                self.assertEqual("block" if negative else "open",r["tests"]["credit-reserve"])

    def test_no_splitting_an_order_to_avoid_authority(self):
        for limit in (2000000,3499999,3500000,3500001):
            with self.subTest(ceiling=limit):
                x=facility_examples.fixture("balanced")
                for k in facility.LINES:
                    x["packets"][k]["terms"]["limitMinor"]=limit
                r=renew(x,*facility.LINES)
                self.assertEqual("hold-proposal" if limit<3500000 else "human-review", r["proposedFundingHandoff"])
                self.assertEqual(min(3500000,limit),r["allocation"]["maximum"])
                self.assertFalse(any(r["permissions"].values()))

    def test_joint_opinion_cannot_cross_sign_or_report_before_events(self):
        for changes in ({"origin":"lawyer","front":"declarant"}, {"issued":"2026-11-17"}):
            q=facility_examples.fixture("balanced")
            q["review"].update(changes)
            self.assertIn(renew(q)["reviewState"],("uncorroborated","predates-file"))
