"""Replay the illustrated variants. This checks examples, not translation quality or legal conclusions."""
from copy import deepcopy
import json
import unittest
from xml.etree import ElementTree as ET

from wse import freight
from wse.commerce import economics, evidence, examples, obligations, operations, privacy, regulation

from .catalog import CODES, Graph, HERE, PLATES, ROOT


def states(rows):
    return {row["id"]: row["state"] for row in rows}


class CommercePlates(unittest.TestCase):
    def visit(self, key, *anchors):
        """Check the displayed facts in both formats and both languages."""
        p = next(plate for plate in PLATES if plate.key == key)
        for code in CODES:
            graph = Graph(p, code)
            for suffix in ("", "-small"):
                path = HERE / f"{key}-{code}{suffix}.svg"
                labels = [
                    t.text for t in ET.parse(path).findall(".//{http://www.w3.org/2000/svg}text")]
                for anchor in anchors:
                    self.assertIn(str(anchor), graph.source, graph.slug)
                    self.assertIn(str(anchor), " ".join(labels), path.name)

    def case(self, action):
        packet = examples.example(action)
        self.assertEqual(packet, json.loads((ROOT/"cases/commerce"/f"{action}.json").read_text("utf-8")))
        return packet

    def test_roles(self):
        r = self.case("export")
        roles = r["proposal"]["roles"]
        self.assertEqual({roles[k] for k in ("buyer", "payer", "consignee")}, {"reseller"})
        keys = ("owner", "seller", "operator", "endUser", "controller")
        self.assertEqual([roles[k] for k in keys], ["maker", "maker", "operator", "customer", "owner"])
        self.assertEqual(r["custody"]["current"], "depot")
        country = {e["id"]: e["country"] for e in r["entities"]}
        self.assertEqual((country["depot"], country["reseller"]), ("US", "SG"))
        checks = states(evidence.assess(r)[0])
        self.assertEqual((checks["ownership"], checks["end-user"]), ("supported", "supported"))
        entities = {e["id"]: e["label"] for e in r["entities"]}
        self.visit("roles", *(entities[k] for k in ["reseller", "maker", "customer", "operator", "owner", "depot"]),
                   *(r["proposal"][key] for key in ("lot", "product", "quantity")))

    def test_flows(self):
        r = examples.example("inventory")
        self.assertEqual(r["proposal"]["roles"]["financier"], "bank")
        c = r["custody"]
        self.assertEqual((c["serialFirst"], c["serialLast"]), (30101, 30900))
        self.assertEqual([(e["step"], e["observedOn"], e["seal"]) for e in c["events"][-2:]],
                         [("dispatch", "2026-11-11", "SEAL-8"), ("receive", "2026-11-13", "SEAL-8")])
        self.assertEqual(states(evidence.custody(r))["custody-chain"], "supported")
        self.assertEqual(examples.observation(r, "custody")["disclose"], "none")
        self.visit("flows", r["proposal"]["lot"], 2026, 11, 13,
                   *(e["label"] for e in r["entities"] if e["id"] in ("bank", "maker", "depot")))

    def test_counterparty(self):
        r = self.case("advance")
        self.assertEqual(r["terms"]["collectionBasis"], "direct")
        self.assertEqual(set(states(evidence.assess(r)[0]).values()), {"supported"})
        entities = {e["id"]: e for e in r["entities"]}
        self.assertEqual(entities["maker"]["group"], entities["affiliate"]["group"])
        r["proposal"]["roles"]["beneficiary"] = "affiliate"
        checks = evidence.assess(r)[0]
        self.assertEqual(states(checks)["invoice"], "supported")
        changed = {c["id"]: c["owner"] for c in checks if c["state"] == "open"}
        self.assertEqual(changed, {"identity": "Compliance", "ownership": "Compliance", "screening": "Compliance",
                                  "mandate": "Board secretary", "collection": "Legal", "account": "Treasury",
                                  "exposure": "Credit"})
        self.assertEqual(states(obligations.assess(r, checks, economics.projection(r)[1])[0])["beneficiary-right"],
                         "open")
        for code in CODES:
            graph = Graph(next(p for p in PLATES if p.key == "counterparty"), code)
            self.assertEqual(set(graph.nodes)-{"invoice", "affiliate", "seller", "action"}, set(changed))
        self.visit("counterparty", entities["maker"]["label"], entities["affiliate"]["label"])

    def test_regulation(self):
        f = regulation.example() | dict(licenseMatches=False, licenseFrom=None, licenseThrough=None)
        self.assertEqual([f[k] for k in ("origin", "destination", "eccn", "leg")], ["US", "SG", "3A090.a", "export"])
        self.assertEqual({f[k] for k in ("userHQ", "parentHQ", "consigneeHQ", "consigneeParentHQ")}, {"SG"})
        self.assertFalse(any(f[k] for k in ("exceptionClaimed", "dataCenter", "savingsClaimed", "reportPlan")))
        for action, known, result in [(18, 18, "open"), (19, 18, "open"), (19, 19, "block")]:
            r = regulation.screen(f"2026-11-{action}", f"2026-11-{known}", f)
            self.assertEqual(r["status"], result)
            self.assertEqual(next(item for item in r["findings"] if item["id"] == "ear.rs")["status"], result)
        self.visit("regulation", f["eccn"], 18, 19, 2026)

    def test_evidence(self):
        r = self.case("advance")
        v = examples.observation(r, "invoice")
        self.assertEqual(states(evidence.assess(r)[0])["invoice"], "supported")
        v["value"] = False
        self.assertEqual(states(evidence.assess(r)[0])["invoice"], "conflict")
        v["value"] = True
        v["origin"] = examples.observation(r, "invoice", "claimant")["origin"]
        self.assertEqual(states(evidence.assess(r)[0])["invoice"], "open")
        self.visit("evidence", r["proposal"]["invoice"], r["proposal"]["order"])

    def test_carbon(self):
        r = deepcopy(freight.EXAMPLE)
        r["proposal"] = deepcopy(r["current"])
        r["proposal"]["legs"] = [dict(mode="road", km="2200", intensity="100")]
        self.assertEqual(r["massKg"], "1000")
        self.assertEqual([int(e["km"])*int(e["intensity"]) for e in r["current"]["legs"]], [15000, 200000, 5000])
        c = freight.compare(r)
        self.assertEqual([c[k] for k in ("currentKg", "proposalKg", "deltaKg")], ["220", "220", "0"])
        self.visit("carbon", "150", "10,000", "50", "2,200", "220", "100", "20", "CO₂e")

    def test_disclosure(self):
        ledger = privacy.QueryLedger
        self.assertEqual(ledger.MENU, frozenset(range(10, 18)))
        self.assertEqual({q for q in ledger.MENU if q >= 14 and not q >= 15}, {14})
        for q in range(14, 18):
            session = ledger(q, ledger.MENU, history_complete=True)
            self.assertIs(session.ask("buyer", 14), True)
            self.assertIsNone(session.ask("lender", 15))
            self.assertEqual(session.remaining, 4)
            self.assertIs(session.ask("lender", 16), q >= 16)
            self.assertEqual(session.remaining, 2)
        self.visit("disclosure", *range(10, 18))

    def test_exposure(self):
        r = self.case("advance")
        f, p = r["finance"], r["proposal"]
        self.assertEqual((p["amountMinor"], p["currency"], f["restoreDays"], f["stockDays"]), (3500000, "USD", 10, 8))
        amounts = [f[k+"Minor"] for k in ("outstanding", "cash", "committed", "stress")]
        self.assertEqual(amounts, [6000000, 15000000, 4000000, 4500000])
        for request, days, blocked in [(4000000, 10, "capital-stress"), (3500000, 10, None),
                                       (3500001, 10, "capital-stress"), (3500000, 11, "capital-recovery")]:
            p["amountMinor"], f["restoreDays"] = request, days
            checks, cash = economics.projection(r)
            self.assertEqual(cash["grossMinor"], 6000000 + request)
            self.assertEqual(cash["grossCapMinor"], 10000000)
            self.assertEqual(cash["reserveCeilingMinor"], 3500000)
            self.assertEqual(cash["floorMinor"], 3000000)
            self.assertEqual(cash["uncoveredDays"], days - 8)
            self.assertEqual(cash["allowedDays"], 2)
            self.assertEqual({k: v for k, v in states(checks).items() if v != "supported"},
                             {blocked: "block"} if blocked else {})
        self.visit("exposure", *(f"${v//100:,}" for v in amounts), "$35,000.01", "$5,000", "$100,000", "$30,000")

    def test_reconsider(self):
        r = operations.example("corrected")
        observations = [rec for rec in r["records"] if rec["family"] == "electricity"]
        self.assertEqual([e["values"]["meter"] for e in observations], [[11820000, 11988000], [12020000, 12080000]])
        self.assertEqual(observations[0]["withdrawn"], observations[1]["review"]["known"])
        before, after = [operations.evaluate(r, subject=operations.SUBJECT, effective="2026-12-15",
                                             known=f"2026-12-{day}") for day in (13, 14)]
        self.assertEqual(before["signals"]["freight"], after["signals"]["freight"])
        for report, state, interval, cap in [(before, "conflict", [985, 999], [788, 799]),
                                             (after, "supported", [1001, 1006], [800, 800])]:
            self.assertEqual(report["status"], state)
            self.assertEqual(report["signals"]["electricity"]["interval"], interval)
            self.assertEqual(report["localGoodCeiling"], cap)
            self.assertEqual(min(1000, interval[1])*80//100, cap[1])
            self.assertFalse(any(report["permissions"].values()))
        self.visit("reconsider", "11,820–11,988", "12,020–12,080", "1,000", 999, 799, 800, "80%", "FAB-1")


if __name__ == "__main__":
    unittest.main()
