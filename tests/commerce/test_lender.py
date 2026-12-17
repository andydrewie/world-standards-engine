import copy
import json
from pathlib import Path
import unittest

from wse.commerce import (borrowing, borrowing_examples, interface, lender, lender_examples,
                          principal, principal_examples, server, wire)

HR, SEEK, HOLD = "human-review", "seek-evidence", "hold-proposal"
LIB = Path(__file__).resolve().parents[2] / "research/commerce"


class ContractTests(unittest.TestCase):
    def check(self, operation, packet, result):
        self.assertFalse(any(result["permissions"].values()))
        self.assertEqual(wire.sha({k:v for k,v in result.items() if k!="digest"}), result["digest"])
        request = dict(op=operation+"-review",args=dict(packet=wire.canonical(packet).decode()))
        self.assertEqual(result, wire.decode(server.request(wire.canonical(request))))

    def test_confirmed_nonacceptance_and_absent_record_have_different_frontiers(self):
        for name, upper, possible in [("partial", 90_000_000, False), ("unconfirmed", 144_000_000, True)]:
            with self.subTest(name):
                view = borrowing.review(borrowing_examples.example(name))["original"]
                self.assertEqual((view["handoff"], view["blocking"]), (HOLD, ["minimum"]))
                self.assertEqual(view["supportedUpperMinor"], 90_000_000)
                self.assertEqual(view["possibleUpperMinor"], upper)
                self.assertIs(view["ordinaryPossible"], possible)
                self.assertIs(view["ordinarySupported"], False)

    def test_request_versions(self):
        for name in borrowing_examples.CASES:
            with self.subTest(name):
                p=borrowing_examples.example(name)
                x=borrowing.review(p)
                self.check("borrowing",p,x)
                p["statements"].reverse()
                self.assertEqual(x,borrowing.review(p))
                self.assertEqual(x,interface.run("borrowing", name=name))
        for n,h in [("consent",HR),("remainder",HR),("cent",HOLD),("clock",HOLD),("exact",HR),
                    ("partial",HOLD),("complete",HR),("contrary",HOLD)]:
            self.assertEqual(borrowing.review(borrowing_examples.example(n))["original"]["handoff"],h)
        r=borrowing.review(borrowing_examples.example("not-yet"))
        self.assertEqual(r["original"]["handoff"], SEEK)
        self.assertIn("lesser",r["changed"])
        self.assertEqual(r["reconstructed"]["handoff"], HR)

    def test_independent_challenge_changed(self):
        changed={}
        for line in (LIB/"minimum-test/cases.jsonl").read_text().splitlines():
            case=json.loads(line)
            if case["id"].startswith("M") and 1 <= int(case["id"][1:]) <= 61:
                result=borrowing.review(wire.decode(case["request"]))
                if result["original"]["handoff"]!=result["reconstructed"]["handoff"]:
                    self.assertTrue(result["handoffChanged"])
                    self.assertIn("handoff",result["changed"])
                    self.assertTrue(set(result["changed"])-{"blocking","open","handoff","priceHandoff"})
                    changed[case["id"]]=result["changed"]
        self.assertEqual(9,len(changed))
        self.assertIn("coverageObjections", changed["M47"])

    def test_indirect_purchaser_and_later_reading(self):
        for n, expected in dict(missing=SEEK,cleared=HR,half=SEEK,purchase=HOLD,primary=HOLD,restricted=SEEK,
                                tomorrow=HR,received=HOLD,recurring=SEEK,unknown=SEEK).items():
            p=principal_examples.example(n)
            x=principal.review(p)
            self.assertEqual((x["handoff"],x["roleHandoff"]),(expected,HR))
            self.check("principal",p,x)
            self.assertEqual(x,interface.run("principal",name=n))
            p["opinions"].reverse()
            self.assertEqual(x,principal.review(p))
        p=principal_examples.example("tomorrow")
        x=principal.review(p)
        p["opinions"]=[r for r in p["opinions"] if r["known"]<=x["asOf"]]
        self.assertEqual(principal.review(p),x)

    def test_lender_examples(self):
        for name in lender_examples.CASES:
            p=lender_examples.example(name)
            x=lender.review(p)
            self.check("wire",p,x)
            self.assertEqual(x,interface.run("wire",name=name,at=p["at"]))
            p["receipts"].reverse()
            self.assertEqual(x,lender.review(p))
        for n,h in [("same",HOLD),("late",HR),("early",HOLD),("lesser",HR),("whole",HR),
                    ("invalid",HOLD),("gap",HOLD),("register",HOLD),("private",HR)]:
            self.assertEqual(lender.review(lender_examples.example(n))["handoff"],h)

    def test_no_silent_prior_knowledge(self):
        for when in ("00:00","09:30","11:00","11:30","12:14"):
            self.assertEqual(lender.review(lender_examples.example("whole",when)),
                             lender.review(lender_examples.example("early",when)))
        for when,known in (("12:15",False),("12:59",False),("13:00",False),("13:09",False),("13:10",True)):
            p=lender_examples.example("early",when)
            x=lender.review(p)
            self.assertEqual(x["minutesToDeadline"],780-lender.minute(when))
            self.assertEqual(x["settlementKnown"],known)
            p["settlement"]=None
            if known:
                self.assertNotEqual(x,lender.review(p))
            else:
                self.assertEqual(x,lender.review(p))
        p=lender_examples.example("private","17:00")
        x=lender.review(p)
        self.assertEqual(x,lender.review(lender_examples.example("undated","17:00")))
        p["settlement"]["access"]="private"
        self.assertEqual(lender.review(p),lender.review(lender_examples.example("unseen","17:00")))
        self.assertNotIn("OBJECTION",wire.canonical(x).decode())

    def test_independent_balance(self):
        p=lender_examples.example("gap")
        p["request"]["statements"][0]["access"]="private"
        self.assertEqual(lender.review(p)["blocking"],["register.excess"])
        p["register"]["minute"]=None
        self.assertEqual(lender.review(p)["handoff"],SEEK)
        p["register"]["cutMinor"]=99
        self.assertEqual(lender.review(p)["handoff"],SEEK)
        p["register"]["minute"]="12:10"
        self.assertEqual(lender.review(p)["blocking"],["reduction.amount"])
        self.assertIsNone(lender.review(p)["remainingByRegisterMinor"])

    def test_combined_receipt_limit(self):
        file=lender_examples.example("whole")
        draw_rows=file["request"]["draw"]["evidence"]
        terms=file["request"]["statements"]
        for rows,n,prefix in [(draw_rows,160,"X"),(terms,40,"T")]:
            for i in range(len(rows),n):
                key=prefix+str(i)
                rows.append(dict(rows[0],id=key))
                file["receipts"].append(dict(id=key,minute="11:30"))
        out=lender.review(file)
        self.assertEqual(len(out["receipts"]),200)
        self.assertEqual(out["handoff"],HR)
        self.check("wire",file,out)
        file["receipts"].append(dict(id="OVER",minute="11:30"))
        self.assertRaises(ValueError,lender.review,file)

    def test_malformed_times_and_register(self):
        first=lender_examples.example("whole")
        for adjust in (lambda p:p.update(at="13:60"),lambda p:p["settlement"].update(reported="11:00"),
                       lambda p:p["receipts"].pop(),lambda p:p["receipts"].append(p["receipts"][0]),
                       lambda p:p["register"].update(openingMinor=True),
                       lambda p:p["register"].update(effective="2026-05-32"),
                       lambda p:p["request"]["draw"].update(drawn=True)):
            p=copy.deepcopy(first)
            adjust(p)
            with self.assertRaises(ValueError):
                lender.review(p)
