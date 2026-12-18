"""Additional integration challenges. These are owner tests, outside the sealed trial."""
from copy import deepcopy
import unittest

from wse.commerce import interface, valuation, wire
from wse.commerce.terminal import brief


def inspect(request):
    return valuation.review(request, valuation.receipt(request))


class ValuationTests(unittest.TestCase):
    def test_conditional_agreements_and_denials(self):
        for name in valuation.SAMPLES:
            with self.subTest(name=name):
                packet=interface.run("values-example",name=name)
                record=interface.run("values-register",name=name)
                v=interface.run("value-review",packet=wire.canonical(packet).decode(),
                                register=wire.canonical(record).decode())
                self.assertEqual(v,interface.run("values",name=name))
                self.assertEqual(v["handoff"],{
                    "matched":"human-review","timed":"human-review","plan":"human-review",
                    "copied":"seek-evidence","unverified":"seek-evidence","missing":"seek-evidence"
                }.get(name,"hold-proposal"))
                self.assertFalse(any(v["permissions"].values()) or v["filingPermission"] or v["executionAuthority"])
                self.assertIsNone(v["legalConclusion"])
                self.assertEqual(v["finalDraw"] is not None, v["handoff"]=="human-review")
                self.assertIn(v["handoff"]," ".join(brief("values",v,"en")))
                self.assertIn(v["handoff"]," ".join(brief("values",v,"zh")))
                self.assertEqual(v["digest"],wire.sha({k:x for k,x in v.items() if k!="digest"}))

    def test_same_dollar_total_opposite_outcomes(self):
        miss=inspect(valuation.sample("offset"))
        ok=inspect(valuation.sample("matched"))
        self.assertEqual(ok["booking"],miss["booking"])
        self.assertEqual(miss["booking"]["handoff"],"human-review")
        self.assertEqual(ok["comparison"]["amounts"],miss["comparison"]["amounts"])
        self.assertEqual(miss["handoff"],"hold-proposal")
        self.assertEqual(ok["handoff"],"human-review")
        self.assertEqual([m["sourceCents"]-m["ledgerCents"] for m in miss["matches"]],[100,-100])

    def test_line_and_source_joins(self):
        for change in ("wrong-invoice","wrong-subject","wrong-booking","reprice","stale-scope","duplicate-invoice"):
            with self.subTest(change=change):
                p=valuation.sample("matched")
                refs=valuation.receipt(p)
                a,b=p["inspection"]["lines"]
                if change=="wrong-invoice":
                    a["invoice"]=b["invoice"]
                if change=="wrong-subject":
                    a["boundTo"]=b["boundTo"]
                if change=="wrong-booking":
                    a["ref"]="Wrong"
                if change=="reprice":
                    a["amount"]+=1
                    b["amount"]-=1
                if change=="stale-scope":
                    p["inspection"]["scope"]="0"*64
                if change=="duplicate-invoice":
                    p["orders"]["orders"][1]["proposal"]["invoice"]=a["invoice"]
                # Different files with original digest, then authoritative but contradictory records.
                with self.assertRaises(ValueError):
                    valuation.review(p,refs)
                self.assertEqual(inspect(p)["handoff"],"hold-proposal")

    def test_no_future_source_in_this_snapshot(self):
        p=valuation.sample("timed")
        for key in ("group","receipt","clock"):
            r=deepcopy(p)
            v=r["inspection"]
            if key=="clock":
                v["entryMinutes"]["Extra-1"]="2026-12-15T14:21Z"
            elif key=="group":
                v["groups"][0]["known"]="2026-12-15T14:21Z"
            else:
                v["groups"][0]["receipt"]["known"]="2026-12-15T14:21Z"
            with self.assertRaisesRegex(ValueError,"only the available"):
                inspect(r)

    def test_precedence_across_different_assessments(self):
        records=valuation.sample("copied")
        records["orders"]["schedule"]["limits"][0]["units"]=99
        records["inspection"]["scope"]=wire.sha(records["orders"])
        r=inspect(records)
        self.assertTrue(r["open"] and r["blocking"])
        self.assertEqual(r["handoff"],"hold-proposal")
        self.assertIsNone(r["finalDraw"])

    def test_dated_public_names_are_separate(self):
        api=interface.run
        early=api("mentions",date="2022-05-22",party="ASUS")
        late=api("mentions",date="2022-05-23",party="ASUS")
        self.assertNotIn("DN-017",[r["member"] for r in early["lists"]])
        self.assertIn("DN-017",[r["member"] for r in late["lists"]])
        self.assertTrue(all(r["available"]<=late["asOf"] and not r["maySatisfyTransaction"]
                            for r in late["lists"]))
        end=api("mentions",date="2026-12-17",party=None)
        self.assertEqual(end["counts"],dict(groups=71,mentions=280,publications=23))
        self.assertFalse(any(end["permissions"].values()))
        # Do not join differently-spelled parties automatically.
        other=api("mentions",date="2021-12-31",party="Wistron")
        self.assertFalse(any("Wistron" not in r["names"] for r in other["lists"]))
        found=api("mentions",date="2021-12-31",party="Wistron Corporation")
        self.assertTrue(any(r["member"]=="UP-002" for r in found["lists"]))
        unseen=api("mentions",date="2021-12-31",party="wistron corporation")
        self.assertEqual(unseen["lists"],[])
        with self.assertRaises(ValueError):
            api("mentions",date="2030-01-01",party="ASUS")

    def test_conditional_values_have_no_observed_benefit(self):
        for item in interface.catalog()["scenes"]:
            v=interface.run("option", name=item["id"], baseline="C")
            for lang in ("zh","en"):
                self.assertIn("US$", " ".join(brief("option",v,lang)))
            self.assertIsNone(v["comparison"]["actualBenefitMinor"])
