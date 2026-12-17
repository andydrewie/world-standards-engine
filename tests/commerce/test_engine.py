"""Cross-domain tests of live policy, trace, discontinuities and wire integrity."""
from copy import deepcopy
from pathlib import Path
from unittest import TestCase

from wse.commerce import compare, evaluate, replay, schema, requirements, components
from wse.commerce.examples import document, observation
from wse.commerce.library import CATALOG, case, sample_pair
from wse.commerce.wire import ACTIONS, canonical, decode, sha

ROOT = Path(__file__).resolve().parents[2]


def finding(report, key):
    return next(row for row in report["checks"] if row["id"] == key)


class CommerceTest(TestCase):
    def test_current_examples_and_permission_boundaries(self):
        directory = ROOT / "cases" / "commerce"
        for scenario in ("export", "advance"):
            p = decode((directory / (scenario + ".json")).read_bytes())
            self.assertEqual(p, case(scenario))
            with self.assertRaises(ValueError):
                evaluate(decode((directory / "v1" / (scenario + ".json")).read_bytes()))
        self.assertEqual(set(ACTIONS), {s["action"] for s in CATALOG.values()})
        registry = requirements.registry()
        registered = {x["id"] for x in registry["requirements"]}
        exercised = set()
        for name, info in CATALOG.items():
            with self.subTest(name=name):
                p = case(name)
                saved = deepcopy(p)
                result = schema.report(evaluate(p))
                self.assertEqual(p, saved)
                self.assertEqual(result["requestSha256"], sha(p))
                self.assertFalse(any(result["permissions"].values()))
                self.assertEqual(result["disclosure"]["default"], "withhold")
                self.assertEqual(decode(canonical(result)), result)
                self.assertEqual(result["digest"], evaluate(saved)["digest"])
                graph = result["model"]
                nodes = [row["id"] for row in graph["nodes"]]
                self.assertEqual(len(nodes),len(set(nodes)))
                for edge in graph["edges"]:
                    self.assertIn(edge["from"], nodes)
                    self.assertIn(edge["to"], nodes)
                    self.assertEqual(edge["disclosure"], "none")
                    self.assertEqual(set(edge["checkedBy"]), set(edge["states"]))
                    self.assertTrue(all(finding(result,k)["state"] == v for k,v in edge["states"].items()))
                    self.assertTrue(all(x in {row["id"] for row in result["observations"]}
                                        for x in edge["observations"]))
                for c in result["checks"]:
                    exercised.add(c["rule"])
                    self.assertTrue(c["zh"] and c["question"] and c["owner"])
                    self.assertEqual(c["requirement"]["review"], "pending-independent-specialist")
                    self.assertTrue(set(c["requirement"]["referenceIds"]) <= registry["sources"].keys())
                self.assertEqual(set(result["open"] + result["blocking"]),
                                 {v for t in result["worklist"] for v in
                                  [t["condition"]] + t["alsoRecheck"] if v})
                self.assertEqual([i["id"] for i in result["questions"]], list(schema.QUESTION_KEYS))
                if name in ACTIONS:
                    self.assertEqual(result["handoff"], "human-review")
        self.assertEqual(exercised, registered)

    def test_priority_eligibility_pairs_and_deadline(self):
        pairs = [
            ("changed-user","end-user"), ("new-use","end-use"), ("new-destination","consignee"),
            ("payee","account"), ("denied","ear.permission"), ("rule-after","ear.rs"),
            ("insolvency","continuity"), ("delay","capital-recovery"), ("duplicate","competing-claims"),
            ("late-demand","presentation-match"), ("stake-50","ofac.ownership"),
            ("meter-correction","resource-consistency"), ("trough","capital-stress"),
            ("integration","capital-stress"), ("drawn","presentation-match"),
            ("deadline","presentation-match"), ("one-stack","component-stack"),
        ]
        for name, change in pairs:
            with self.subTest(name=name):
                a,b = sample_pair(name)
                data = schema.report(compare(a,b), True)
                self.assertIn(change, {c["id"] for c in data["reconsidered"]})
                self.assertNotIn(change, data["retainedSupport"])
                self.assertEqual(data["previous"], evaluate(a))
                self.assertEqual(data["current"], evaluate(b))
                self.assertIn("contract", data["retainedSupport"])
                self.assertFalse(any(data["permissions"].values()))
        self.assertEqual(evaluate(case("dispute"))["handoff"], "human-review")
        self.assertIn("bank-exception", evaluate(case("injunction"))["blocking"])
        self.assertEqual(evaluate(case("deadline"))["handoff"], "seek-evidence")
        self.assertEqual(evaluate(case("drawn"))["calculations"]["bank"]["remainingMinor"],3499999)
        self.assertIn("presentation-match", evaluate(case("drawn"))["blocking"])
        rec = evaluate(case("late-correction"))
        self.assertEqual(rec["historical"]["handoff"],"human-review")
        self.assertEqual(rec["handoff"],"hold-proposal")
        with self.assertRaises(ValueError):
            compare(*reversed(sample_pair("late-correction")))

    def test_date_change_must_reopen_directionally(self):
        prior = evaluate(case("rule-before"))
        later = evaluate(case("rule-after"))
        self.assertEqual((prior["handoff"], later["handoff"]), ("seek-evidence", "hold-proposal"))
        self.assertEqual(finding(later,"ear.rs")["conditionalState"],"block")
        data = compare(*sample_pair("expired"))
        self.assertIn("classification", data["retainedSupport"])
        self.assertIn("license", data["current"]["open"])
        self.assertIn("license", finding(data["current"],"ear.rs")["unresolvedPremises"])
        self.assertNotIn("classification", data["current"]["open"])
        self.assertIn("ear.rs", next(t for t in data["current"]["worklist"]
                                       if t["condition"]=="license")["alsoRecheck"])
        # A missing observation and an independently uncertain legal conclusion remain two tasks.
        self.assertIn("ear.rs", {i["condition"] for i in data["current"]["worklist"]})
        p = case("export")
        p["actionDate"] = "2027-01-01"
        r = schema.report(evaluate(p))
        self.assertIn("scope.date",r["open"])
        self.assertIn("policy-date",r["open"])

    def test_conditional_arithmetic_preserves_unmet_conditions(self):
        for name, expected, ceiling in [
            ("ordinary", [], 5500000), ("stress", ["capital-stress"],3500000),
            ("advance", [],3500000), ("cent",["capital-stress"],3500000),
            ("delay",["capital-recovery"],3500000), ("trough",["capital-stress"],3250000),
        ]:
            r = evaluate(case(name))
            self.assertEqual(r["blocking"], expected)
            self.assertEqual(r["calculations"]["reserveCeilingMinor"],ceiling)
            self.assertEqual(r["calculations"]["maximumMinor"],min(ceiling,4000000))
        x = case("advance")
        x["proposal"]["amountMinor"] -= 1
        r = evaluate(x)
        self.assertIn("account", r["open"])
        self.assertIn("collection",r["open"])
        self.assertEqual(r["blocking"],[])
        self.assertEqual(r["calculations"]["uncoveredDays"],2)
        self.assertEqual(r["calculations"]["sensitivity"]["workingCapitalMinor"],4000000)
        s = evaluate(case("advance"))["calculations"]["sensitivity"]
        self.assertEqual([s[k] for k in ("eadMinor","expectedLossMinor","incrementalLossMinor",
                                          "spreadBps","afterIllustrativeLossMinor")],
                         [10000000,165000,57750,220,82250])
        x["finance"]["metrics"]["creditBasis"]="unavailable"
        self.assertIsNone(evaluate(x)["calculations"]["sensitivity"]["expectedLossMinor"])
        a=case("delay")
        a["finance"]["metrics"].update(projectBps=50000, alternativeBps=-10000)
        self.assertEqual(evaluate(a)["handoff"],"hold-proposal")
        self.assertEqual(evaluate(case("factor"))["calculations"]["netIfRecoveredMinor"],6000000)
        self.assertIsNone(evaluate(case("duplicate"))["calculations"]["netIfRecoveredMinor"])

    def test_active_bar_with_incomplete_data_is_still_a_hold(self):
        for name in ("factor","po","reserve","inventory"):
            q = case(name)
            q["terms"].update(security="none",seniorMinor=None)
            self.assertEqual(finding(evaluate(document(q)),"competing-claims")["state"],"block")
        q=case("shortfall")
        self.assertEqual(evaluate(q)["calculations"]["waterfall"]["upperBoundMinor"],3499999)
        self.assertIn("security-limit",evaluate(q)["blocking"])
        q["terms"]["seniorMinor"]-=1
        self.assertIn("security-limit",evaluate(document(q))["open"])
        q["terms"]["haircutBps"]=0
        self.assertEqual(evaluate(document(q))["handoff"],"human-review")
        q=case("directives")
        self.assertIn("policy-conflict",evaluate(q)["blocking"])
        q["terms"].update(restriction="barred",faceMinor=None)
        self.assertIn("legal-direction",evaluate(q)["blocking"])

    def test_replay_and_reference_errors(self):
        p=case("export")
        q=case("new-use")
        r=evaluate(p)
        self.assertTrue(replay(p,r,expected_digest=r["digest"])["externalReference"])
        with self.assertRaises(ValueError):
            replay(p,r,expected_digest="9"*64)
        with self.assertRaises(ValueError):
            replay(q,r)
        q["proposal"]["revision"]=1
        with self.assertRaises(ValueError):
            compare(p,q)
        r["permissions"]["execute"]=True
        r["digest"]=sha({k:v for k,v in r.items() if k!="digest"})
        with self.assertRaises(ValueError):
            schema.report(r)
        with self.assertRaises(ValueError):
            replay(p,r)

    def test_wire_rejections(self):
        for raw in (b'{"x":0,"x":0}',b'{"constructor":{}}',b'{"x":1.3}',b'NaN',
                    b'{}\0',b'{"x":"\\ud800"}',b'{"x":9007199254740992}', b'[]'*1100000):
            with self.assertRaises(ValueError):
                decode(raw)
        for mutate in (lambda p:p.update(version="other/2"),
                       lambda p:p["proposal"].update(amountMinor=True),
                       lambda p:p["entities"].append(p["entities"][0]),
                       lambda p:p.update(asOf="2026-02-29"),
                       lambda p:p["evidence"][0].update(supersedes=["imaginary"])):
            p=case("advance")
            mutate(p)
            with self.assertRaises(ValueError):
                evaluate(p)

    def test_components_are_neither_custody_nor_a_waiver(self):
        for variant, result in {"aligned":"supported","short":"block","common":"open","alias":"open",
                                "reused":"open","opposed":"conflict","withdrawn":"open"}.items():
            q=case("materials")
            q["components"]=components.sample(variant)
            r=evaluate(q)
            self.assertEqual(finding(r,"component-stack")["state"],result)
            self.assertEqual(finding(r,"custody-chain")["state"],"supported")
        q=case("other-site")
        r=evaluate(q)
        cert=next(e for e in r["model"]["edges"] if e["from"]=="certificate:CERT-STACK")
        self.assertEqual(cert["to"],"site:other-site")
        q=case("materials")
        count=q["components"]["lots"][0]["count"]
        count["roots"]=["DECL-DIE"]
        self.assertIn("component-die",evaluate(q)["open"])
        count["access"]="private"
        r=evaluate(q)
        self.assertNotIn("COUNT-DIE", canonical(r["components"]).decode())
        self.assertIn("component-die",r["open"])
        q=case("one-stack")
        self.assertEqual(evaluate(q)["components"]["balances"]["STACK"]["shortage"],1)

    def test_grant_dates_and_future_observations(self):
        p=case("meter")
        original=evaluate(p)
        # All late-arriving internal rows can be removed without affecting the as-known result.
        q=deepcopy(p)
        q["operations"]["records"]=[v for v in q["operations"]["records"] if v["known"]<=q["asOf"]]
        for obs in q["operations"]["records"]:
            if obs["review"] and obs["review"]["known"]>q["asOf"]:
                obs["review"]=None
        new=evaluate(q)
        self.assertEqual(original["operations"],new["operations"])
        self.assertEqual(original["checks"],new["checks"])
        p=case("directives")
        previous=evaluate(p)
        p["terms"]["directives"][0]["withdrawnOn"]="2026-12-30"
        self.assertEqual(previous["checks"],evaluate(p)["checks"])
        p=case("export")
        e=observation(p,"end-user")
        e["access"]="private"
        e["source"]="secret-source"
        result=evaluate(p)
        self.assertNotIn("secret-source", canonical(result).decode())
        self.assertIn("end-user",result["open"])
        e["access"]="review"
        e["roots"]=["common"]
        observation(p,"end-user","claimant")["roots"]=["common"]
        self.assertEqual(finding(evaluate(p),"end-user")["reason"],"dependent")
