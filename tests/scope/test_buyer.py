from copy import deepcopy
from decimal import Decimal
import unittest

from research.decision.offer import add, generate, history, scenario, OUTPUT
from wse.buyer import economics
from wse.decision import assess
from wse.records import ROOT, digest, load

READY, REVIEW, BLOCK = "ready-within-assessed-scope", "review-required", "blocked-under-assessed-rules"


class BuyerTests(unittest.TestCase):
    def test_independent_bid_cases(self):
        path = ROOT/"research/decision/apple/pricing-checks.json"
        self.assertEqual(digest(path.read_bytes()),"8422be232a15a4e13746856bb3306453a4323b784490db7792585f62198b1b6a")
        cases = load(path)
        self.assertEqual(len(cases),16)
        for case in cases:
            with self.subTest(name=case["name"]):
                row = assess(dict(scenario(), bid=case["bid"]))
                self.assertEqual(row["status"],BLOCK)
                self.assertEqual(economics(case["bid"]).keys(),case["expected"].keys())
                for k,v in case["expected"].items():
                    n = row["bid"][k]
                    if v is None:
                        self.assertIsNone(n)
                    else:
                        self.assertEqual(Decimal(n),Decimal(v))

    def test_coverage_history(self):
        findings = [assess(d) for d in history()]
        self.assertEqual([r["status"] for r in findings],[BLOCK,REVIEW,READY,READY,READY,REVIEW])
        self.assertEqual(findings[0]["energy"]["gapKwh"],300000)
        self.assertEqual(findings[1]["checks"][2]["fit"],"wrong-scope")
        self.assertEqual(findings[-1]["checks"][2]["fit"],"withdrawn")
        self.assertEqual(findings[-1]["accountability"]["revisit"],["power"])
        self.assertEqual(findings[2]["checks"],findings[4]["checks"])
        self.assertEqual(findings[4]["bid"],findings[5]["bid"])
        self.assertEqual(findings[5]["bid"]["ifLost"],"-10000")
        for ans in findings:
            self.assertFalse(ans["executionAuthorized"])
            self.assertFalse(ans["accountability"]["publicReleaseAuthorized"])
            for k in ("reputationValue","buyerAcceptance","verifiedPricePremium"):
                self.assertIsNone(ans["accountability"][k])
        for name,value in generate().items():
            self.assertEqual(load(OUTPUT/name),value)

    def test_quantity_and_adverse_controls(self):
        current = list(history())[2]
        for q in (0,None):
            ans = assess(dict(current,energy=dict(current["energy"],coveredKwh=q)))
            self.assertEqual(ans["energy"]["fit"],"unknown")
            self.assertEqual(ans["status"], REVIEW)
        more = assess(dict(current,energy=dict(current["energy"],coveredKwh=1250000)))
        self.assertEqual(more["energy"]["gapKwh"],50000)
        self.assertEqual(more["checks"][1]["fit"],"wrong-scope")
        self.assertEqual(more["checks"][2]["state"],"yes")
        self.assertEqual(more["status"], BLOCK)
        self.assertEqual(assess(add(current,"power","no","Contrary finding"))["checks"][2]["fit"],"conflict")
        for bad in [dict(entity="Affiliate"),dict(site="Plant A"),dict(object="Another line")]:
            self.assertEqual(assess(dict(current,**bad))["status"],REVIEW)
        for bad in [dict(offerBps=10001),dict(reputationBonus=5000),dict(premium=0.1),
                    dict(price="1e4"),dict(premium="1.23456"),dict(units=0),dict(offerBps=False)]:
            with self.assertRaises(ValueError):
                assess(dict(current,bid=dict(current["bid"],**bad)))
        with self.assertRaises(ValueError):
            assess(dict(current,cutoff="2025-11-10"))
        dirty = deepcopy(current)
        dirty["records"][1]["quantity"]=42
        with self.assertRaises(ValueError):
            assess(dirty)

    def test_public_disclosure_boundaries(self):
        from wse.customers import profiles
        rows = profiles()
        self.assertEqual(len(rows),20)
        self.assertEqual(sum(len(row["separateExamples"]) for row in rows.values()),40)
        def names(source):
            return {k for k,r in rows.items() if any(c["source"]==source for c in r["commitments"])}
        self.assertEqual(names("apple-2022"),{"2317","2324","2330","2382","3231","3711","4938"})
        self.assertEqual(names("apple-gas-2025"),{"2303","2330"})
        for row in rows.values():
            self.assertTrue(all(row[k] is None for k in ("siteVerified","fulfillment","orderValue","premium")))
        self.assertEqual(sum(bool(r["supplierListing"]) for r in rows.values()),8)
        self.assertEqual(sum(r["relationship"]=="name-match" for r in rows.values()),9)
        self.assertEqual(rows["2308"]["commitments"],[])
        self.assertNotIn("Taiwan",rows["4938"]["supplierListing"]["locations"])
        self.assertIsNone(rows["2303"]["supplierListing"])
        self.assertEqual(rows["2882"]["relationship"],"unresolved")
