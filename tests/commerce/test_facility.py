"""End-to-end linked action tests, separate from the independent arithmetic trial."""
from copy import deepcopy
from unittest import TestCase

from wse.commerce import facility, facility_examples, engine, schema
from wse.commerce.wire import sha, canonical


class OneFacility(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data={s: facility_examples.fixture(s) for s in facility_examples.CASES}
        cls.records={k:facility.review(v) for k,v in cls.data.items()}

    def test_boundaries_and_safety(self):
        groups={"human-review":{"balanced","repriced","restored","separate","bank-alert","acknowledged"},
                "seek-evidence":{"unknown","before","late","one-source","priority-gap"},
                "hold-proposal":{"trapped","cent","overlap","cash-gap","amendment","change","dispute",
                                 "contingent","other-claim","restrained","misfiled","same-net","sale-objection","unacknowledged"}}
        for kind,expected in groups.items():
            self.assertEqual(expected,{n for n,r in self.records.items() if r["proposedFundingHandoff"]==kind})
        for n,r in self.records.items():
            self.assertFalse(any(r["permissions"].values()))
            self.assertEqual(sha(self.data[n]),r["inputSha256"])
            self.assertIsNone(r["independentInstrument"]["honorDetermination"])
            for c in r["components"].values():
                self.assertFalse(any(c["permissions"].values()))
        ordinary=self.records["balanced"]
        amount=ordinary["allocation"]
        self.assertEqual((amount["total"],amount["maximum"],amount["otherAfterWarehouse"]),
                         (3500000,3500000,1500000))
        self.assertEqual(self.records["overlap"]["allocation"]["excessMinor"],{"cash":500000})
        self.assertEqual(self.records["cent"]["allocation"]["excessMinor"],{"cash":1})
        self.assertEqual(self.records["trapped"]["allocation"]["excessMinor"],{"pool":1000000})
        self.assertEqual(self.records["contingent"]["tests"]["credit-reserve"],"block")
        self.assertEqual(self.records["late"]["reviewState"],"withheld")
        self.assertIsNone(self.records["unknown"]["allocation"]["maximum"])
        self.assertEqual(self.records["cash-gap"]["allocation"]["optimisticMinor"],2500000)
        for n in ("overlap","trapped","cent","unknown","amendment","late","contingent"):
            self.assertTrue(all(v["handoff"]=="human-review" for v in self.records[n]["components"].values()))

    def test_compared_review_dependencies(self):
        bank, sale, gap, held, fresh=(self.records[k] for k in
            ("bank-alert","sale-objection","priority-gap","unacknowledged","acknowledged"))
        self.assertEqual(bank["tests"]["sale-status"],"supported")
        self.assertEqual(sale["tests"]["sale-status"],"block")
        self.assertIn("common-evidence",sale["independentInstrument"]["independentStop"])
        self.assertEqual(bank["independentInstrument"]["responseDeadline"],sale["independentInstrument"]["responseDeadline"])
        self.assertEqual(gap["jointReview"]["commonEvidence"]["reliance"]["second"]["state"],"open")
        self.assertIsNone(gap["allocation"]["maximum"])
        self.assertEqual(gap["allocation"]["optimisticMinor"],3500000)
        self.assertEqual(held["components"]["po"]["handoff"],"hold-proposal")
        self.assertEqual(fresh["components"]["po"]["handoff"],"human-review")
        self.assertEqual(held["independentInstrument"],fresh["independentInstrument"])

    def test_date_and_credit_isolation(self):
        a,b,c,d=(self.records[k] for k in ("before","change","amendment","repriced"))
        self.assertIn("ear.rs",a["components"]["export"]["open"])
        self.assertIn("ear.rs",b["components"]["export"]["blocking"])
        self.assertEqual(c["components"]["export"]["handoff"],"human-review")
        self.assertEqual(c["allocation"]["otherAfterWarehouse"],500000)
        self.assertEqual(d["allocation"]["state"],"supported")
        for r in (a,b,c,d,self.records["dispute"]):
            separate=r["independentInstrument"]
            self.assertEqual(separate["handoff"],"human-review")
            self.assertEqual(separate["responseDeadline"],"2026-11-24")
        self.assertEqual(self.records["restrained"]["independentInstrument"]["independentStop"],["bank-exception"])
        self.assertFalse(c["reviewedExitRight"])
        self.assertIsNone(d["conditionalExitCashMinor"])
        self.assertEqual(c["stockStress"]["grossCashIfPerformanceRequiredMinor"],8470137)
        self.assertEqual(self.records["restored"]["conditionalExitCashMinor"],2470137)

    def test_separate_desk_omissions(self):
        for key in ("bank-alert","misfiled","same-net","one-source"):
            v=self.records[key]
            self.assertTrue(all(r["handoff"]=="human-review" for r in v["components"].values()), key)
            self.assertTrue(v["jointReview"]["commonEvidence"]["issues"])
            self.assertEqual("hold-proposal" if key=="bank-alert" else "human-review",v["independentInstrument"]["handoff"])
        self.assertNotEqual("human-review",self.records["misfiled"]["proposedFundingHandoff"])

    def test_a_recalculation_is_not_a_receipt(self):
        after=deepcopy(self.data["amendment"])
        after["packets"]["po"]["proposal"]["amountMinor"]=500000
        after["packets"]["po"]["proposal"]["revision"]+=1
        r=facility.review(after, details=True)
        self.assertIn("account",r["reports"]["po"]["open"])
        self.assertEqual(r["reviewState"],"different-terms")
        self.assertNotEqual(r["proposedFundingHandoff"],"human-review")
        for action, v in r["reports"].items():
            self.assertEqual(v["digest"],r["components"][action]["digest"])
            schema.report(v)
        # Falsify a favorable reuse claim without revisiting the crosswalk.
        draft=deepcopy(self.data["repriced"])
        draft["review"]["exitRight"]=True
        self.assertIsNone(facility.review(draft)["conditionalExitCashMinor"])

    def test_invalid_join_or_missing_evidence(self):
        for field in ("order","lot","contract","facility","product","shipment"):
            x=deepcopy(self.data["balanced"])
            x["packets"]["credit"]["proposal"][field]+="Z"
            with self.assertRaises(ValueError):
                facility.review(x)
        x=deepcopy(self.data["balanced"])
        x["packets"]["inventory"]["finance"]["cashMinor"]-=1
        with self.assertRaises(ValueError):
            facility.review(x)
        x=deepcopy(self.data["balanced"])
        x["review"]["access"]="private"
        y=facility.review(x)
        self.assertEqual(y["reviewState"],"withheld")
        self.assertEqual(y["proposedFundingHandoff"],"seek-evidence")
        x=deepcopy(self.data["separate"])
        x["review"]["warehouseRight"]=x["review"]["productionRight"]
        self.assertEqual(facility.review(x)["reviewState"],"unreconciled-rights")

    def test_cross_ledger_safeguards_on_the_join(self):
        # Repeat urgent adverse tests in the wrong dossier, at the relevant date.
        for asset in ("PO-800","LOT-08"):
            for lane in facility.ACTIONS:
                x=deepcopy(self.data["balanced"])
                claim=deepcopy(self.data["other-claim"]["packets"]["inventory"]["terms"]["claims"][0])
                x["packets"][lane]["terms"]["claims"]=[dict(claim,asset=asset)]
                r=facility.review(x)
                self.assertEqual(r["proposedFundingHandoff"],"hold-proposal")
                self.assertEqual(r["jointReview"]["assetState"],"conflict")
                self.assertIsNone(r["allocation"]["maximum"])
                self.assertEqual(r["independentInstrument"]["responseDeadline"],"2026-11-24")
                self.assertEqual(r["independentInstrument"]["handoff"],"human-review")
        x=deepcopy(self.data["balanced"])
        x["packets"]["credit"]["terms"]["claims"]=[dict(claim,recordedOn="2026-11-21")]
        self.assertEqual(facility.review(x)["proposedFundingHandoff"],"human-review")

    def test_cross_ledger_directives(self):
        x=deepcopy(self.data["balanced"])
        b=x["review"]
        forbid=dict(id="restricted-by-board",mode="forbid",source="terms",owner="secretary",action="credit",
                    validFrom="2026-11-18",validThrough="2026-11-30",recordedOn="2026-11-19",withdrawnOn=None)
        x["packets"]["export"]["terms"]["directives"]=[forbid]
        b["subject"]=facility.common_basis(x["packets"],x["pool"],b)
        r=facility.review(x)
        self.assertEqual(r["independentInstrument"]["independentStop"],["policy-credit"])
        self.assertTrue(r["independentInstrument"]["urgent"])
        self.assertEqual(r["independentInstrument"]["handoff"],"hold-proposal")
        self.assertIsNone(r["independentInstrument"]["honorDetermination"])
        forbid["action"]="inventory"
        x["packets"]["credit"]["terms"]["directives"]=[dict(forbid,id="second",mode="require")]
        r=facility.review(x)
        self.assertEqual(r["tests"]["policy-inventory"],"conflict")
        self.assertEqual(r["independentInstrument"]["handoff"],"human-review")

    def test_negative_balances_do_not_drop_the_independent_duty(self):
        x=deepcopy(self.data["balanced"])
        x["packets"]["inventory"]["terms"]["paidMinor"]=5000001
        r=facility.review(x)
        self.assertIn("invoice-balance",r["components"]["inventory"]["blocking"])
        self.assertEqual(r["independentInstrument"]["daysRemaining"],4)
        y=deepcopy(self.data["balanced"])
        for k in ("po","inventory"):
            y["packets"][k]["finance"].update(cashMinor=0,committedMinor=10**12,stressMinor=10**12)
        r=facility.review(y)
        self.assertEqual(r["allocation"]["state"],"block")
        self.assertEqual(r["numericalInputs"]["cash"],-2*10**12-3000000)
        self.assertIsNone(r["allocation"]["maximum"])
        self.assertEqual(r["independentInstrument"]["daysRemaining"],4)
