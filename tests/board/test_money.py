"""Preference and context checks from an independently fixed set of finance oracles."""
from copy import deepcopy
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from adapters.company_ixbrl import read_snapshot
from wse.board import assess, evidence, example, reopen, step
from wse.board_brief import brief
from wse.board_money import compare_money
from wse.records import ROOT, canonical, decode_json, digest


EXPECTATIONS = Path(__file__).with_name("money_expectations.json")
PIN = "9caaa13993e8408a9780d5af40bcc351228a1da14b57651a20119805d28857bc"


def screen(plans, issuer, *, cap=1, cutoff="2026-12-12", objective="speed"):
    return dict(entity=issuer, cutoff=cutoff, capBps=cap, priceDate=cutoff, currency="TWD",
                preference=objective, options=deepcopy(plans))


def staffing(plans):
    # Only plan timings and amounts come from the comparison fixture.
    p = screen(plans, "22099131")
    p.update(id="DAWN-1", family="labor", site="TW · pilot production line", jurisdiction="TW",
             action="Staff a Taiwan manufacturing pilot", date="2027-02-01", priceDate="2026-12-06",
             objectives="Keep one-time spending and lead times down", owner="Controller",
             route="Operations review and separate funding authority", records=[])
    for item in p["options"]:
        name = item["id"]
        item.update(label="Crew " + name, inputs=dict(day=750 if name == "outside" else 630,
                    month=2400, cycle=None, staff=80, flex=False, union=True, filed=None, ordinary=True))
        for key in ("roster", "unionConsent", "announcement"):
            p["records"].append(evidence(p, name, key, "yes", "SIM/" + name + "/" + key))
    return p


class Money(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lock = EXPECTATIONS.read_bytes()
        if digest(cls.lock) != PIN:
            raise ValueError("Money comparison expectations changed")
        cls.expected = decode_json(cls.lock)
        cls.plans = cls.expected["plans"]

    def test_filing_date_whole_currency_and_one_dollar_boundaries(self):
        for issuer in self.expected["issuerCases"]:
            with self.subTest(issuer=issuer["name"]):
                amount = issuer["oneBp"]
                plans = [
                    dict(id="exact", days=5, low=amount, high=amount),
                    dict(id="above", days=1, low=amount+1, high=amount+1),
                    dict(id="spans", days=1, low=amount, high=amount+1),
                    dict(id="zero", days=6, low=0, high=0),
                ]
                ids = [p["id"] for p in plans]
                p = screen(plans, issuer["actor"], cutoff=issuer["prior"])
                choice, cash = compare_money(p, ids)
                self.assertEqual(choice["status"], "budget-unknown")
                self.assertIsNone(cash["assets"])
                self.assertIsNone(cash["capTWD"])
                choice, cash = compare_money(dict(p, cutoff=issuer["filed"]), ids)
                self.assertEqual(cash["capTWD"], amount)
                self.assertEqual(choice["withinBudget"], ["exact", "zero"])
                self.assertEqual(choice["alternativeId"], "exact")
                self.assertEqual([r["capFit"] for r in cash["estimates"]], ["within", "over", "crosses", "within"])
                self.assertEqual([r["minimumBps"] for r in cash["estimates"]], [1, 2, 2, 0])
                fact = cash["assets"]
                self.assertEqual(fact["value"], str(issuer["normalizedTwd"]))
                self.assertEqual(fact["scale"], issuer["scale"])
                self.assertEqual(fact["decimals"], issuer["decimals"])
                self.assertEqual(fact["entity"]["identifier"], issuer["cik"])
                self.assertEqual(fact["contextId"], issuer["context"])
                self.assertEqual(fact["provenance"]["sourceFactId"], issuer["fact"])
                self.assertEqual(fact["provenance"]["accession"], issuer["accession"])

    def test_context_defense_even_after_snapshot_gate(self):
        # Inject a mutated extract after the frozen byte-level check to test
        # the distinct failure boundary of the business mapping itself.
        for issuer in self.expected["issuerCases"]:
            report = read_snapshot(issuer["name"])
            fact_id = issuer["fact"]
            for mutation in self.expected["reject"]:
                with self.subTest(issuer=issuer["name"], mutation=mutation):
                    p = screen(self.plans, issuer["actor"])
                    tampered = deepcopy(report)
                    f, = (x for x in tampered["assertions"] if x["factId"] == fact_id)
                    d, v = tampered["document"], tampered["validation"]
                    if mutation == "duplicate":
                        tampered["assertions"].append(deepcopy(f))
                    elif mutation == "missing":
                        tampered["assertions"].remove(f)
                    elif mutation == "actor":
                        p["entity"] = "22099131" if issuer["actor"] == "47217677" else "47217677"
                    else:
                        field, key, bad = {
                            "issuer": (d, "companyId", "other"),
                            "cik": (d, "cik", "0000000001"),
                            "accession": (d, "accession", "other"),
                            "fiscalYear": (d, "fiscalYearEnd", "2024-12-31"),
                            "factId": (f, "factId", "other"),
                            "sourceFact": (f["provenance"], "sourceFactId", "other"),
                            "sourceAccession": (f["provenance"], "accession", "other"),
                            "sourceHash": (f["provenance"], "documentSha256", "a"*64),
                            "context": (f, "contextId", "other"),
                            "period": (f, "period", "2025-01-01T00:00:00"),
                            "dimensions": (f, "dimensions", [{"segment": "plant"}]),
                            "scale": (f, "scale", "0"),
                            "decimals": (f, "decimals", "0"),
                            "currency": (f["unit"], "localName", "USD"),
                            "unitNamespace": (f["unit"], "namespace", "urn:example"),
                            "concept": (f["concept"], "localName", "Liabilities"),
                            "taxonomyVersion": (f["concept"], "namespace", "urn:former-edition"),
                            "valueState": (f, "valueState", "estimate"),
                            "nonNumeric": (f, "value", "unknown"),
                            "failedValidation": (v, "valid", False),
                            "failedIdentity": (v, "identityVerified", False),
                        }[mutation]
                        field[key] = bad
                    with patch("wse.board_money.read_snapshot", return_value=tampered), self.assertRaises(ValueError):
                        compare_money(p, ["rapid", "slow"])

    def test_budget_preferences_unknowns_and_sensitivity(self):
        for case in self.expected["decisions"]:
            with self.subTest(case=case["case"]):
                p = screen(self.plans, case.get("actor", "22099131"),
                           cap=case.get("capBps"), objective=case["objective"])
                p["options"][1].update(case.get("rapid", {}))
                eligible = case.get("eligible", ["rapid", "slow"])
                recommendation, finance = compare_money(p, eligible)
                self.assertEqual(recommendation["eligibleIds"], eligible)
                self.assertEqual(recommendation["status"], case["status"])
                self.assertEqual(recommendation["alternativeId"], case["winner"])
                self.assertNotIn("outside", recommendation["withinBudget"])
                if case["case"] in ("two-fast", "two-cheap", "unranked"):
                    self.assertEqual(recommendation["sensitivity"], self.expected["sensitivity"])
                if case["case"] == "unsupported-issuer":
                    self.assertIsNone(finance["assets"])
                    self.assertEqual(recommendation["uncertainBudget"], eligible)
                if case["case"] == "umc-crossing":
                    self.assertEqual(finance["estimates"][1]["capFit"], "crosses")
                for key in ("statutoryExposure", "remediation", "forecastLoss", "avoidedLoss"):
                    self.assertIsNone(finance[key])

    def test_revised_preference_replay_and_both_cli_briefs(self):
        p = staffing(self.plans)
        initial = step(None, dict(type="create", proposal=p))
        doc = step(initial, dict(type="revise", proposal=dict(p, preference="cost"), reason="Protect funding"))
        previous, current = doc["versions"]
        a = current["assessment"]
        self.assertEqual(previous["assessment"]["recommendation"]["alternativeId"], "rapid")
        self.assertEqual(a["recommendation"]["alternativeId"], "slow")
        self.assertEqual(current["changes"], [])
        self.assertEqual(current["changedInputs"], ["preference"])
        self.assertEqual(a["alternatives"][0]["status"], "blocked-under-assessed-rules")
        self.assertEqual(a["recommendation"]["sensitivity"], self.expected["sensitivity"])
        self.assertFalse(a["executionAuthorized"])
        self.assertEqual(reopen(decode_json(canonical(doc))), doc)
        with TemporaryDirectory() as tmp:
            saved = Path(tmp) / "record.json"
            saved.write_bytes(canonical(doc))
            for language, uncertainty in [("en", "unpriced"), ("zh-Hant", "未估值")]:
                out = Path(tmp) / (language + ".txt")
                run = subprocess.run([sys.executable, "-m", "wse.board", "--resume", str(saved),
                                      "--brief", str(out), "--language", language],
                                     cwd=ROOT, capture_output=True, check=True, timeout=60)
                self.assertEqual(decode_json(run.stdout), a)
                text = out.read_text(encoding="utf-8")
                self.assertEqual(brief(doc, language), text)
                for item in ("DAWN-1", "v2", doc["head"], a["decisionId"], "2026-12-06", "2026-12-12",
                             "TWD", "793,284,250", "0001628280-26-025362", "f-132", "48,000,000",
                             "80,000,000", "/ slow", "Protect funding", uncertainty):
                    self.assertIn(item, text)

    def test_speed_does_not_reward_an_impossible_environmental_duration(self):
        # On 02eff91 the speed comparison picked split even though one day
        # could not reach the plan's 22 February completion from 15 January.
        # Board-a05ad46813f69fc96f08c407f6bcb212be55e94f6fca61bb6d6808cda287d66b
        p = example("environment")
        p["preference"] = "speed"
        baseline = assess(p)
        self.assertEqual(baseline["recommendation"]["alternativeId"], "parallel")
        p["options"][1]["days"] = 1
        doc = step(None, dict(type="create", proposal=p))
        changed = doc["versions"][0]["assessment"]
        self.assertTrue(changed["finance"]["estimates"][1]["inconsistentDays"])
        self.assertIsNone(changed["finance"]["estimates"][1]["days"])
        self.assertIn("Review the 1-day estimate. It ends before the 2027-02-22 milestone.", brief(doc))
        self.assertIn("原估工期 1 天", brief(doc, "zh-Hant"))
        self.assertEqual(changed["alternatives"], baseline["alternatives"])
        self.assertEqual(changed["recommendation"]["status"], "missing-estimate")
        self.assertIsNone(changed["recommendation"]["alternativeId"])
        self.assertNotIn("days", changed["recommendation"]["sensitivity"])
        self.assertEqual(assess(dict(p, preference="cost"))["recommendation"]["alternativeId"], "split")

    def test_out_of_scope_and_invalid_estimates(self):
        p = staffing(self.plans)
        foreign = assess(dict(p, jurisdiction="unmodeled"))
        self.assertEqual(foreign["recommendation"]["eligibleIds"], [])
        self.assertIsNone(foreign["recommendation"]["alternativeId"])
        for changes in [dict(currency="USD"), dict(capBps=-1), dict(capBps=True), dict(priceDate="2026-12-13")]:
            with self.subTest(change=changes), self.assertRaises(ValueError):
                assess({**p, **changes})
        for low, high in ((0, None), (2, 1), (-1, 0), (0, 0.5)):
            invalid = deepcopy(p)
            invalid["options"][0].update(low=low, high=high)
            with self.subTest(low=low, high=high), self.assertRaises(ValueError):
                assess(invalid)
