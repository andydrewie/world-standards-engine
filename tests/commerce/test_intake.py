"""Human intent is a proposal input. No source excerpt grants permission."""
import copy
import unittest

from wse.commerce import intake, library, compare
from wse.commerce.wire import sha


class Intake(unittest.TestCase):
    def setUp(self):
        self.case = library.case("ordinary")
        self.records = intake.text_sources(["Supplier advance USD 40,000 Payee Affiliate Draft for review",
                                            "pay fourteen thousand dollars to the affiliate", "ACCOUNT-9"])
        self.draft = intake.draft(self.case,self.records)
        self.choice = dict(digest=self.draft["digest"],checked=intake.CONFIRM,
                           reason="Checked both originals. Model the written request.",
                           terms={"amountMinor":4000000,"beneficiary":"affiliate","account":"ACCOUNT-9"})

    def test_true_conflict(self):
        d=self.draft
        self.assertEqual(d["disagreements"],["amountMinor"])
        self.assertEqual(d["options"]["amountMinor"],[4000000,1400000])
        self.assertFalse(d["confirmed"])
        for record in d["observed"]:
            text=d["sources"][record["source"]]["passages"][record["passage"]]["text"]
            self.assertEqual(text[record["start"]:record["end"]],record["excerpt"])
            self.assertFalse(record["verified"])
        result=intake.confirm(self.case,d,self.choice)
        self.assertFalse(any(result["permissions"].values()))
        self.assertEqual(result["evidenceAdded"],0)
        self.assertEqual(result["request"]["evidence"],self.case["evidence"])
        v=compare(self.case,result["request"])["current"]
        self.assertEqual(v["handoff"],"seek-evidence")
        self.assertTrue({"account","collection","beneficiary-right"}<=set(v["open"]))
        self.assertEqual(v["calculations"]["grossMinor"],10000000)
        self.assertEqual(self.case["proposal"]["revision"],1)

    def test_chinese_and_boundary(self):
        x=intake.draft(self.case,intake.text_sources(["請改付給關係企業 40,000.01 美元，帳號 ACCOUNT-9。"]))
        self.assertEqual(x["options"]["amountMinor"],[4000001])
        self.choice["terms"]["amountMinor"]=4000001
        self.choice["digest"]=x["digest"]
        r=intake.confirm(self.case,x,self.choice)
        self.assertIn("capital-cap",compare(self.case,r["request"])["current"]["blocking"])

    def test_no_guessing_or_default_confirmation(self):
        for edits in ({"checked":True},{"checked":"yes"},{"digest":"replaced"},{"reason":"go"},
                      {"terms":{}},{"terms":{**self.choice["terms"],"beneficiary":"other"}}):
            with self.assertRaises(ValueError):
                intake.confirm(self.case,self.draft,{**self.choice,**edits})
        for t in ("do not pay USD 40,000","pay one forty thousand dollars to affiliate",
                  "don't pay to affiliate", "USD 4,000.014", "TWD 4,000", "C$40,000 pay to affiliate",
                  "勿付 40,000 美元", "USD 0", "please use a different address"):
            r=intake.draft(self.case,intake.text_sources([t]))
            self.assertEqual(r["state"],"manual-restatement",t)
            with self.assertRaises(ValueError):
                intake.confirm(self.case,r,{**self.choice,"digest":r["digest"]})

    def test_no_mutation_or_replay_against_other_terms(self):
        old=copy.deepcopy(self.case)
        old["finance"]["outstandingMinor"]+=1
        with self.assertRaises(ValueError):
            intake.confirm(old,self.draft,self.choice)
        new=copy.deepcopy(self.draft)
        new["sources"][0]["passages"][0]["text"]="Pay to seller"
        with self.assertRaises(ValueError):
            intake.confirm(self.case,new,self.choice)
        with self.assertRaises(ValueError):
            intake.draft(library.case("export"),self.records)

    def test_false_agreement_does_not_confirm(self):
        actual=intake.draft(self.case,intake.text_sources(["USD 40,000","pay forty thousand dollars to the affiliate"]))
        self.assertEqual(actual["disagreements"],[])
        self.assertTrue(actual["requiresOriginalReview"])
        self.assertIsNone(actual["decision"])
        self.assertFalse(any(actual["permissions"].values()))
        with self.assertRaises(ValueError):
            intake.confirm(self.case,actual,{"digest":actual["digest"]})
