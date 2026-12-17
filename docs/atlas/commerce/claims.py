"""Replay the illustrated variants. This checks examples, not translation quality or legal conclusions."""
from copy import deepcopy
from datetime import date
from decimal import Decimal
from math import atan2, tau
import json
import unittest
from xml.etree import ElementTree as ET

from wse import freight
from wse.commerce import allocations, balance, borrowing, borrowing_examples, draw, draw_examples
from wse.commerce import economics, evidence, examples, obligations, operations, option, privacy, regulation, scenarios
from wse.commerce import lender, lender_examples, service, service_examples

from .catalog import CODES, Graph, HERE, PLATES, ROOT
from .sec import RECORDS


def states(rows):
    return {row["id"]: row["state"] for row in rows}


def record(path):
    return json.loads((ROOT / "research/commerce" / path).read_text("utf-8"))


def atlas_graphs(key):
    plate = next(plate for plate in PLATES if plate.key == key)
    return [Graph(plate, code) for code in CODES]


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

    def test_h20(self):
        precursor = next(x for x in record("nv-findings/ecosystem.json") if x["id"] == "FD-011")
        self.assertEqual((precursor["source"], precursor["known"]), ("PR-ALLEN", "2024-12-12"))
        links = {x["id"]: x for x in record("nv-controls/ecosystem.json")}
        events = {x["id"]: x for x in record("nvidia/timeline.json")["events"]}
        notice = events["h20-notice"]
        estimate, charge = events["h20-estimate"], events["fy26-q1-charge"]
        self.assertEqual(links["CT-037"]["source"], "CT-WALTZP")
        self.assertEqual(notice["publicOn"], estimate["publicOn"])
        days = list(map(date.fromisoformat, [links["CT-037"]["known"], notice["eventDate"],
                                            estimate["publicOn"], charge["publicOn"]]))
        self.assertEqual((days[0] - date.fromisoformat(precursor["known"])).days, 49)
        self.assertEqual([(d - days[0]).days for d in days], [0, 69, 75, 118])
        for e, key, value, precision in [(estimate, "h20Indication", "5500", "up-to-approximately"),
                                         (charge, "q1Charge", "4538", "reported")]:
            figure = next(f for f in e["figures"] if f["id"] == key)
            self.assertEqual((figure["value"], figure["precision"], figure["unit"]), (value, precision, "USDm"))
        for g in atlas_graphs("h20"):
            self.assertEqual(g.nodes["analyst"][0], "2024 年 12 月 12 日" if g.lang else "12 Dec 2024")
            self.assertEqual(g.nodes["window"][0], "69")
            self.assertIn("prompt --> window", g.edges)
            self.assertIn("window --> notice", g.edges)
            self.assertEqual(g.nodes["lag"][0], "6 天" if g.lang else "6 days")
            for k, d in zip(("prompt", "notice", "filing", "charge"), days, strict=True):
                label = f"{d.month} 月 {d.day} 日" if g.lang else f"{d.day} " + {1:"Jan", 4:"Apr", 5:"May"}[d.month]
                if k == "prompt":
                    label = f"{d.year} 年 {label}" if g.lang else f"{label} {d.year}"
                self.assertEqual(g.nodes[k][0], label)
            self.assertEqual(g.nodes["filing"][-1], "55 億美元" if g.lang else "$5.5bn")
            self.assertEqual(g.nodes["charge"][-1], "45.38 億美元" if g.lang else "$4,538m")
        self.visit("h20", 2024, 2025, "CSIS", "H20", 69, 6, "NVIDIA")

    def test_compute(self):
        technical = next(x for x in record("nv-controls/ecosystem.json") if x["id"] == "CT-015")
        self.assertEqual((technical["known"], technical["source"]), ("2026-08-14", "CT-NPROD"))
        for g in atlas_graphs("compute"):
            self.assertIn("hopper & blackwell & rubin --> service", g.edges)
            self.assertIn("blackwell & rubin --> attest", g.edges)
        tenant = scenarios.synthetic("tenant")
        party = tenant["case"]["proposal"]
        observed = {r["id"]: r for r in tenant["entries"]}
        self.assertEqual(observed["device"]["value"], party["serial"])
        self.assertNotEqual(observed["access"]["value"], party["user"])
        self.assertNotEqual(party["user"], party["beneficiary"])
        self.visit("compute", "NVIDIA Fleet Intelligence", 2026, 14, "Hopper", "Blackwell", "Vera Rubin")

    def test_receipt(self):
        daily = record("experiments/observations.json")["daily"]
        self.assertEqual(daily["matchedCells"], 4152)
        model = scenarios.synthetic("receipt")
        self.assertEqual(model["case"]["optionThrough"], "2025-06-08")
        adverse = next(x for x in model["entries"] if x["id"] == "adverse")
        self.assertEqual({r["channel"]: (r["arrived"], r["available"])
                          for r in adverse["grants"] if r["reader"] == "exporter"}, {
            "network": ("2025-06-04", "2025-06-04"), "shared": ("2025-06-04", "2025-06-07"),
            "local": ("2025-06-09", "2025-06-09")})
        rows = option.summary("receipt", model["case"]["optionThrough"], baseline="C", candidate="D")
        self.assertEqual([(r["reviewDays"], r["baselineTimely"], r["candidateTimely"])
                          for r in rows["matchedLagSensitivity"]], [(d, d <= 1, d <= 4) for d in range(6)])
        receipt = daily["scenes"]["receipt"]["exporter"]
        equal = daily["scenes"]["equal"]["exporter"]
        for condition, day in (("D",4), ("C",7), ("A",9)):
            self.assertEqual(receipt[condition]["first"]["hold-proposal"], f"2025-06-{day:02d}")
            self.assertEqual(receipt[condition]["daysBeforeExpiry"], 8-day)
            self.assertEqual(equal[condition]["first"]["hold-proposal"], "2025-06-04")
        self.assertEqual(receipt["B"]["decision"], "seek-evidence")
        for g in atlas_graphs("receipt"):
            self.assertEqual(g.nodes["arrived"][1], g.nodes["network"][-2])
            for key, day in (("network",4), ("shared",7), ("deadline",8), ("local",9)):
                self.assertIn(f"6 月 {day} 日" if g.lang else f"{day} Jun", g.nodes[key])
            bands = [("0 至 1 天", "C 與 D"), ("2 至 4 天", "僅 D"), ("5 天", "都來不及")] if g.lang else [
                ("0–1 days", "C and D"), ("2–4 days", "D only"), ("5 days", "Neither")]
            for key, pair in zip(("quick", "middle", "slow"), bands, strict=True):
                self.assertEqual(tuple(g.nodes[key]), pair)
            for suffix in ("", "-small"):
                svg = ET.parse(HERE / f"{g.slug}{suffix}.svg")
                labels = [t.text for t in svg.findall(".//{http://www.w3.org/2000/svg}text")]
                for period, result in bands:
                    self.assertEqual(labels[labels.index(period)+1], result)
        self.visit("receipt", 2025, "WSE", 4, 7, 8, 9)

    def test_edgar(self):
        data = record("edgar-clock/sources.json")["source"]
        for key, url, *_ in RECORDS["edgar"]:
            self.assertEqual(url, data[key]["url"])
        releases = {r["id"]: r for r in record("edgar-clock/clock.json")["records"]}
        published = "2026-01-13"
        self.assertTrue(data["idx13"]["url"].endswith("master.20260113.idx"))
        for key, name, filed, elapsed in [("staff", "comment", "2025-07-22", 175),
                                           ("c192", "response", "2025-07-31", 166),
                                           ("close", "completion", "2025-09-10", 125)]:
            row = data[key]
            self.assertEqual((row["filingDate"], row["accepted"][:10], row["archivePublicDay"]),
                             (filed, filed, published))
            self.assertEqual((releases[name]["eventOrPeriodEnd"], releases[name]["publicBy"]),
                             (filed, published))
            self.assertIn("idx13", releases[name]["sources"])
            self.assertEqual((date.fromisoformat(published)-date.fromisoformat(filed)).days, elapsed)
        quarter, public = data["q2"]["reportDate"], data["q2"]["filingDate"]
        self.assertEqual((quarter, public), ("2025-07-27", "2025-08-27"))
        days = list(map(date.fromisoformat, (quarter, data["c192"]["filingDate"], public, published)))
        self.assertEqual([(d-days[0]).days for d in days], [0, 4, 31, 170])
        self.assertEqual((days[3]-days[2]).days, 139)
        issuer = {x["id"]: x for x in record("nvidia/sources.json")["sources"]}
        for source, alias in (("q2", "Q226"), ("cfo2", "C226")):
            self.assertEqual(issuer[alias]["sha256"], data[source]["sha256"])
            self.assertEqual(issuer[alias]["publicOn"], public)
        timeline = {x["id"]: x for x in record("nvidia/timeline.json")["events"]}
        for event, key, value, precision in (("fy26-q2-sale", "outsideH20", "650", "approximate"),
                                               ("fy26-h1-net", "q2Release", "-180", "reported")):
            row = timeline[event]
            self.assertEqual((row["periodEnd"], row["publicOn"]), (quarter, public))
            measure = next(x for x in row["figures"] if x["id"] == key)
            self.assertEqual((measure["unit"], measure["value"], measure["precision"]),
                             ("USDm", value, precision))
        for g in atlas_graphs("edgar"):
            labels = [g.nodes[k][0] for k in ("question", "period", "reply", "results", "letters")]
            self.assertEqual(labels, ["2025 年 7 月 22 日", "7 月 27 日", "7 月 31 日",
                                      "2025 年 8 月 27 日", "2026 年 1 月 13 日"] if g.lang else
                             ["22 Jul 2025", "27 Jul", "31 Jul", "27 Aug 2025", "13 Jan 2026"])
            self.assertEqual((g.nodes["period"][2], g.nodes["period"][6]),
                             ("約 6.5 億美元", "1.8 億美元") if g.lang else ("≈US$650m", "US$180m"))
            if not g.lang:
                self.assertEqual(g.join(g.nodes["reply"][2:4]), "“there is not a market outside of China for H20.”")
            self.assertIn("period -.-> results", g.edges)
            self.assertIn("reply -.-> letters", g.edges)
        self.visit("edgar", "EDGAR", "NVIDIA", "H20", 2025, 2026, 4, 139, 166)

    def test_proxy(self):
        review = record("option-falsification/index.json")
        sources, formula = review["sources"], review["formulaCheck"]
        source = sources["PROXY2026"]
        notice = record("edgar-clock/sources.json")["source"]["k0"]
        for key, url, *_ in RECORDS["proxy"]:
            self.assertEqual(url, (notice if key == "k0" else sources[key])["url"])
        self.assertEqual(source["sha256"], "d08eefa39b12dc2388f76b4a7418b90a3fc752284fda7c049b86644153534e4f")
        self.assertEqual(source["EDGARfeed"], "MA20260512:113")
        self.assertEqual(source["filed"], sources["MA20260512"]["indexDate"])
        self.assertEqual((source["NewYork"][:10], source["Taipei"][:10]), ("2026-05-12", "2026-05-13"))
        self.assertEqual((notice["reportDate"], notice["filingDate"], source["filed"]),
                         ("2025-04-09", "2025-04-15", "2026-05-12"))
        # P. 44 notes 1 and 4 cap each rate above its stretch goal. Hold p. 45 results fixed.
        income = formula["USD_million"]["SYmetricNonGAAPOI"]
        self.assertEqual(sum(income["bridge"]), income["reported"])
        cash, shares = formula["variableCashUSD"], formula["SYperformanceUnits"]
        self.assertEqual(cash["capPercent"], 200)
        self.assertEqual(shares["capPercent"], [150, 200, 200, 200, 200])
        for outcome in (cash, shares):
            self.assertEqual(outcome["incrementalFromChangingGoalAtReportedMetric"], 0)
        for g in atlas_graphs("proxy"):
            dates = [g.nodes[k][0] for k in ("plan", "trigger", "disclosure")]
            self.assertEqual(dates, ["2025 年 3 月", "2025 年 4 月 9 日", "2026 年 5 月 12 日"] if g.lang else
                             ["Mar 2025", "9 Apr 2025", "12 May 2026"])
            for metric, row, result in (("revenue", formula["USD_million"]["cashMetricRevenue"], "reportedRounded"),
                                        ("income", income, "reported")):
                labels = g.nodes[metric]
                self.assertEqual(labels[2], "十億美元" if g.lang else "US$ billions")
                amounts = [Decimal(s.rsplit(" ", 1)[-1])*1000 for s in labels[3:]]
                self.assertEqual(amounts, [row["original"], row["reset"], row[result]])
                original, adjusted, actual = amounts
                self.assertTrue(actual > original > adjusted)
            self.assertEqual(g.nodes["cash"][1], "200%")
            self.assertEqual([s.rsplit(" ", 1)[-1] for s in g.nodes["shares"][1:]], ["150%", "200%"])
        self.visit("proxy", "H20", 2025, 2026, 190, 160, "215.9", 120, 96, "137.3", "150%", "200%")

    def test_balance(self):
        data = allocations.example("shared")
        line, book = data["line"], data["schedule"]
        self.assertEqual((line["product"], line["unit"], line["currency"]), ("AC-8", "device", "USD"))
        self.assertEqual(book["asOf"], "2026-12-15")
        self.assertEqual([r["proposal"]["order"] for r in data["orders"]], ["PO-800", "PO-801"])
        self.assertEqual(data["orders"][0]["proposal"], self.case("export")["proposal"])
        cap, = book["limits"]
        shipped, = book["entries"]
        a, b = book["batch"]
        self.assertEqual((shipped["kind"], shipped["day"], shipped["proof"]),
                         ("ship", "2026-12-02", "independent"))
        self.assertEqual(len({r["move"] for r in (shipped, a, b)}), 3)
        self.assertEqual([(r["units"], r["cents"]) for r in (cap, shipped, a, b)],
                         [(1200, 600_000_000), (400, 200_000_000), (800, 400_000_000), (1, 500_000)])
        # The opening split is identical on both dimensions. Count the shipped movement once.
        for dim in ("units", "cents"):
            self.assertEqual(3*shipped[dim], cap[dim])
        for batch, remaining in (([a], (0, 0)), ([b], (799, 399_500_000)),
                                  ([a, b], (-1, -500_000)), ([b, a], (-1, -500_000))):
            result = balance.check(book | {"batch": batch})
            self.assertTrue(all(item["fitsBoth"] for item in result["individually"]))
            self.assertEqual(result["handoff"], "hold-proposal" if len(batch) == 2 else "human-review")
            self.assertFalse(result["recordedReservation"] or any(result["permissions"].values()))
            for dim, left in zip(("units", "cents"), remaining, strict=True):
                total = shipped[dim] + sum(r[dim] for r in batch)
                self.assertEqual(cap[dim]-total, left)
                self.assertEqual(result["limits"][0][dim], dict(
                    limit=cap[dim], before=cap[dim]-shipped[dim], after=left, over=max(0, -left)))
        for g in atlas_graphs("balance"):
            self.assertIn("balance --> a & b", g.edges)
            self.assertIn("a & b --> total", g.edges)
            for key, units, usd in (("limit", 1200, 6_000_000), ("shipped", 400, 2_000_000),
                                    ("balance", 800, 4_000_000), ("a", 800, 4_000_000),
                                    ("b", 1, 5_000), ("total", 1201, 6_005_000)):
                unit = "台" if g.lang else ("unit" if units == 1 else "units")
                start = 2 if key == "limit" else 1
                self.assertEqual(g.nodes[key][start:start+2], [f"{units:,} {unit}", f"US${usd:,}"])
            self.assertEqual(g.nodes["excess"], ["超出 1 台", "超出 US$5,000"] if g.lang else
                             ["1 unit over", "US$5,000 over"])
        self.visit("balance", "AC-8", "1,200", "1,201", 400, 800, "US$6,000,000", "US$2,000,000",
                   "US$4,000,000", "US$5,000", "US$6,005,000")

    def rendered(self, g):
        """Check all editable labels on both canvases, including ones split differently on mobile."""
        def compact(s):
            return "".join(s.upper().split())

        drawings = []
        for suffix in ("", "-small"):
            path = HERE / f"{g.slug}{suffix}.svg"
            svg = ET.parse(path)
            labels = compact("".join(t.text for t in svg.findall(".//{*}text")))
            for values in [*g.nodes.values(), *g.meta.values()]:
                for value in values:
                    self.assertIn(compact(value), labels, path.name)
            drawings.append(svg)
        return drawings

    def loan(self, key, name):
        source = next(x for x in record("nv-downstream/sources.json")["sourceRecords"] if x["id"] == "DN-CW40")
        self.assertEqual((source["filing"]["periodEndOrEvent"], source["known"]), ("2026-03-30", "2026-03-31"))
        self.assertEqual(source["sha256"], "7b73c88b731fde26b159cdbf41ef823df0c90351f403a2d26fe025632c5c583b")
        self.assertEqual(source["url"], draw.CONTRACT)
        self.assertEqual(RECORDS[key][0][:2], (source["id"], source["url"]))
        for g in atlas_graphs(key):
            self.rendered(g)
        data = borrowing_examples.example(name)
        self.assertEqual(data["draw"], draw_examples.example(name))
        checked = borrowing.review(data)
        self.assertEqual(checked["screen"], draw.review(data["draw"]))
        self.assertFalse(any(checked["permissions"].values()))
        return checked

    def test_postdraw(self):
        packet = self.loan("postdraw", "missing")
        self.assertIs(packet["original"]["specificAgreement"], True)
        review = packet["screen"]
        self.assertTrue(review["terms"]["drawn"])
        self.assertEqual(review["terms"]["route"], "accepted")
        self.assertEqual((review["reviewDay"], review["asOf"]), ("2026-06-04", "2026-07-07"))
        self.assertEqual(states(review["original"]["checks"])["testing-certificate"], "supported")
        items = {r["id"]: r for r in review["filings"]}
        self.assertEqual(states(review["filings"]), {"report": "overdue", "completion": "timely", "rack": "pending"})
        day, cutoff = map(date.fromisoformat, (review["reviewDay"], review["asOf"]))
        for key, clause, days, due in [("report", "5.29(1)", 30, "2026-07-06"),
                                       ("completion", "5.29(2)", 30, "2026-07-06"),
                                       ("rack", "5.22(a)", 60, "2026-08-03")]:
            item = items[key]
            self.assertEqual((item["clause"], item["dueOn"]), (clause, due))
            nominal = date.fromisoformat(item["nominalOn"])
            self.assertEqual(((nominal-day).days, nominal.weekday()), (days, 5 if days == 30 else 0))
        self.assertEqual((date.fromisoformat(items["rack"]["dueOn"])-cutoff).days, 27)
        self.assertIsNone(items["report"]["deliveredOn"])
        self.assertEqual(items["completion"]["deliveredOn"], "2026-07-02")
        # Same July 7 file, even when evidence of timely delivery reaches the desk the next day.
        other = draw_examples.example("confirmed")
        self.assertEqual(draw.review(other | {"asOf": review["asOf"]}), review)
        after = draw.review(other | {"asOf": "2026-07-08"})
        report = next(r for r in after["filings"] if r["id"] == "report")
        self.assertEqual((report["deliveredOn"], report["knownOn"], report["state"]),
                         ("2026-07-06", "2026-07-08", "timely"))
        self.assertEqual(draw.review(other | {"drawn": False})["filings"], [])
        for g in atlas_graphs("postdraw"):
            self.assertIn("early --> report & completion", g.edges)
            self.assertIn("later --> rack", g.edges)
            dates = [g.nodes[k][i] for k, i in [("loan", 1), ("early", 1), ("completion", 2), ("later", 1)]]
            self.assertEqual(dates, ["6 月 4 日", "7 月 6 日到期", "7 月 2 日已送達", "8 月 3 日到期"]
                             if g.lang else ["4 Jun", "Due 6 Jul", "Delivered 2 Jul", "Due 3 Aug"])
            self.assertEqual(g.nodes["report"][1], "尚未確認送達" if g.lang else "Delivery unverified")
        self.visit("postdraw", "2026", "§1.01", "§5.29", "§5.22(a)", "30", "60", "27")

    def test_overlap(self):
        study = record("net-benefit/results.json")
        a, population = study["assumptions"], study["population"]
        M, K, all_requests = a["adverse"], a["protected"], a["requests"]
        E, rem = divmod(a["timelyAdverse"] * a["effectiveness_bps"], 10000)
        self.assertEqual((M, K, E, rem, all_requests), (1000, 250, 400, 0, 100_000))
        timely = all_requests * a["access_bps"] // 10000
        errors, rem = divmod((timely-a["timelyAdverse"]) * a["false_bps"], 10000)
        self.assertEqual((timely, errors, rem), (80000, 792, 0))
        delay, rem = divmod(errors * a["days"] * a["per_day"], all_requests)
        self.assertEqual((delay, rem, a["fee"], a["downside"]), (3168, 0, 23000, 10_000_000))
        # First row only. No extra restriction on the pool or credit for displaced costs.
        cost = delay + a["fee"]
        self.assertEqual((a["downside"], cost), (100 * all_requests, 26168))
        outcomes = {}
        for both in range(max(0, E+K-M), min(E, K)+1):
            extra, desk_only = E-both, K-both
            self.assertGreaterEqual(M - (both+extra+desk_only), 0)
            outcomes[both] = 100*extra - cost
        self.assertEqual((len(outcomes), max(i for i, x in outcomes.items() if x > 0)), (251, 138))
        self.assertEqual((outcomes[138], outcomes[139]), (32, -68))
        self.assertEqual(population["sensitivity"]["strictMinimumNewRescues"], E-138)
        result = population["separate"]["protected250"]
        self.assertEqual(result["newRescues"], [E-K, E])
        self.assertEqual(result["netMinor"], [min(outcomes.values()), max(outcomes.values())])
        for both, w in zip((K, 0), result["witnesses"], strict=True):
            self.assertEqual((w["both"], w["enhancedOnly"], w["deskOnly"], w["neitherInside"], w["outside"]),
                             (both, E-both, K-both, M-E-K+both, 0))
        for g in atlas_graphs("overlap"):
            self.assertEqual([g.nodes[k][0] for k in ("team", "second", "loss", "gain")],
                             [str(K), str(E), "−$111.68", "+$138.32"])
            for svg in self.rendered(g):
                full = svg.find(".//{*}g[@id='distinct-cases']/{*}rect")
                split = svg.findall(".//{*}g[@id='shared-cases']/{*}rect")
                self.assertEqual([int(r.attrib["width"])*E for r in split],
                                 [int(full.attrib["width"])*n for n in (K, E-K)])
        self.visit("overlap", "1,000", "$100,000", "250", "400", "150", "$230", "$31.68", "$261.68", "262")

    def test_minimum(self):
        packet = self.loan("minimum", "partial")
        prior, now = packet["screen"]["original"], packet["original"]
        self.assertEqual([(r["id"], r["priceMinor"], r["included"]) for r in prior["purchases"]],
                         [("A", 100_000_000, True), ("B", 60_000_000, False)])
        self.assertEqual([now["checks"][k]["value"] for k in ("remaining", "headroom", "lesser")],
                         [200_000_000, 200_000_000, False])
        cap = prior["confirmedPurchasesMinor"] * 9 // 10
        self.assertEqual((now["supportedUpperMinor"], now["possibleUpperMinor"], now["requestedMinor"]),
                         (cap, cap, 90_000_000))
        self.assertEqual((now["minimumMinor"], now["floorGapMinor"]), (100_000_000, 100_000_000-cap))
        self.assertEqual((prior["handoff"], now["handoff"], now["blocking"]),
                         ("human-review", "hold-proposal", ["minimum"]))
        self.assertIs(now["ordinaryPossible"], False)
        # The exact sum has separate evidence. Even a cent left behind defeats the full-remainder test.
        for name, possible, agreement, handoff in [("consent", False, True, "human-review"),
                                                   ("remainder", True, None, "human-review"),
                                                   ("cent", False, False, "hold-proposal")]:
            result = borrowing.review(borrowing_examples.example(name))
            r = result["original"]
            self.assertEqual((r["ordinaryPossible"], r["specificAgreement"], r["handoff"]),
                             (possible, agreement, handoff))
            self.assertFalse(any(result["permissions"].values()))
            if name != "consent":
                self.assertEqual(r["minimumMinor"] - r["requestedMinor"], int(name == "cent"))
        for g in atlas_graphs("minimum"):
            self.assertIn("ceiling & minimum --> gap", g.edges)
            self.assertIn("exceptions -.-> minimum", g.edges)
            self.assertEqual((g.nodes["ceiling"][-1], g.nodes["minimum"][-1]), ("$900,000", "$1,000,000"))
        self.visit("minimum", "90%", "§1.01", "§4.02(j)", "§2.03(b)", "$600,000", "$1,000,000",
                   "$2,000,000", "$900,000", "$100,000")

    def test_wiretime(self):
        source = next(x for x in record("nv-downstream/sources.json")["sourceRecords"] if x["id"] == "DN-CW40")
        passages = record("wire-test/passages.json")
        self.assertEqual((passages["id"], passages["url"]), RECORDS["wiretime"][0][:2])
        self.assertEqual((passages["url"], passages["rawSHA256"], passages["normalizedSHA256"]),
                         (source["url"], source["sha256"], source["normalizedSha256"]))
        self.assertEqual((lender.POLICY["url"], lender.POLICY["publicFrom"]), (source["url"], passages["filed"]))
        self.assertLessEqual({"2.04", "4.02 opening", "4.02(s)-(w), end paragraphs", "8.04 reliance by Agents", "9.01"},
                             {p["locator"] for p in passages["anchors"]})

        def minute(hhmm):
            h, m = map(int, hhmm.split(":"))
            return 60*h + m

        # Compare a noon wire, one at the deadline and no report. Only the report can distinguish them.
        for at in ("12:00", "12:01", "13:00", "13:09", "13:10"):
            file = lender_examples.example("minute-after", at)
            desk = lender.review(file)
            later = lender.review(file | {"settlement": file["settlement"] | {"wire": "13:00"}})
            silent = lender.review(file | {"settlement": None})
            self.assertEqual((desk["date"], desk["timeZone"], desk["toAgentBy"]),
                             ("2026-06-04", "America/New_York", "13:00"))
            self.assertEqual(desk["minutesToDeadline"], minute("13:00") - minute(at))
            self.assertEqual(desk["blocking"], ["insurance-conflict"] if at >= "12:01" else [])
            self.assertEqual(desk["handoff"], "hold-proposal" if at >= "12:01" else "human-review")
            self.assertFalse(any(desk["permissions"].values()))
            self.assertEqual(desk["borrowerCredit"], "unverified")
            if at < "13:10":
                self.assertEqual(desk, later)
                self.assertEqual(desk, silent)
                self.assertEqual((desk["settlementKnown"], desk["settlement"], desk["wireTiming"]),
                                 (False, None, "unverified"))
            else:
                self.assertEqual(desk["settlement"], {"wire": "12:00", "reported": "13:10", "access": "review"})
                self.assertEqual((desk["settlementKnown"], desk["wireTiming"]), (True, "by-deadline"))
                self.assertEqual(later["settlement"]["wire"], "13:00")
                self.assertIsNone(silent["settlement"])
        objection = next(r["minute"] for r in desk["receipts"] if r["id"] == "OBJECTION")
        sent = minute(desk["settlement"]["wire"])
        left, late = minute(desk["toAgentBy"]) - minute(objection), minute(objection) - sent
        self.assertEqual((objection, left, late), ("12:01", 59, 1))
        before = lender.review(lender_examples.example("minute-before", "11:59"))
        self.assertEqual((before["blocking"], before["settlement"]), (["insurance-conflict"], None))
        self.assertEqual(lender.review(lender_examples.example("minute-after", "11:59"))["blocking"], [])

        # Separate stress test on the six exact alerts. The two early alerts become ties at one minute.
        early = set()
        for lag in (0, 1):
            row = next(r for r in record("wire-test/lag.json")
                       if r["earlierGateByMinutes"] == 0 and r["assumedLagMinutes"] == lag)
            outcomes = dict(row["byHistory"])
            exact = {k: v for k, v in outcomes.items() if v in ("earlier", "same-minute", "later")}
            self.assertEqual(len(exact), 6)
            strict = sum(w + delta + lag < w for w in (sent, sent+60) for delta in (-1, 0, 1))
            self.assertEqual(row["strictExact"], strict)
            if lag == 0:
                early = {k for k, v in exact.items() if v == "earlier"}
                self.assertEqual(len(early), 2)
            else:
                self.assertEqual({k for k, v in exact.items() if v == "same-minute"}, early)
                self.assertNotIn("earlier", exact.values())

        for g in atlas_graphs("wiretime"):
            self.assertEqual([g.nodes[k][0] for k in ("desk", "report", "due")],
                             ["12:01", "13:10", "13:00 · §2.04"])
            self.assertIn("12:00", g.nodes["sent"][0])
            self.assertEqual([g.nodes[k][-2] for k in ("left", "late")], [str(left), str(late)])
            for svg in self.rendered(g):
                for key, start, span in [("left", late, left), ("late", 0, late)]:
                    group = svg.find(f".//{{*}}g[@id='{key}-interval']")
                    face = group.find("./{*}circle")
                    cx, cy = (float(face.get(k)) for k in ("cx", "cy"))
                    band, major, minor = [p.get("d") for p in group.findall("./{*}path")]
                    self.assertEqual((major.count("M"), minor.count("M")), (12, 48))
                    origin, arc = band[1:].split("A", 1)
                    outer = arc.split("L", 1)[0].split()
                    self.assertEqual(outer[3:5], [str(int(span > 30)), "1"])
                    for coordinates, expected in [(origin.split(), start), (outer[-2:], start + span)]:
                        x, y = map(float, coordinates)
                        angle = atan2(x - cx, cy - y)
                        self.assertAlmostEqual(angle * 60 / tau, expected % 60, places=3)
        self.visit("wiretime", 2026, "12:00", "12:01", "13:00", "13:10", "§2.04", left)

    def test_userights(self):
        # The reviewer’s rights opinion is the only change between the two files.
        firm, idle = (service_examples.example(name) for name in ("permitted", "idle-right"))

        def omit(file, topic, role=None):
            keep = [r for r in file["attestations"]
                    if r["topic"] != topic or (role is not None and r["role"] != role)]
            return file | {"attestations": keep}

        self.assertEqual(omit(firm, "rights", "reviewer"), omit(idle, "rights", "reviewer"))
        shared = omit(idle, "rights")
        self.assertEqual(shared, service_examples.example("use-only"))
        a, b, missing = map(service.review, (firm, idle, shared))
        days = [f"2026-12-{i:02}" for i in range(1, 9)]
        for file, state, route in [(a, "supported", "human-review"), (b, "block", "hold-proposal"),
                                   (missing, "open", "seek-evidence")]:
            m, checks = file["mandate"], file["topics"]
            self.assertEqual((m["pool"], m["start"], m["end"]), ("SLICE-8", days[0], days[-1]))
            self.assertTrue(file["aligned"])
            self.assertEqual((file["asOf"], file["actionDate"]), ("2026-12-14", "2026-12-15"))
            self.assertEqual(file["prior"]["handoff"], "human-review")
            self.assertEqual((checks["rights"]["state"], file["handoff"]), (state, route))
            self.assertEqual(checks["service"], a["topics"]["service"])
            self.assertEqual(checks["service"]["state"], "supported")
            self.assertFalse(any(file["permissions"].values()))
            self.assertIsNone(file["lossEstimateMinor"])
        for key, pair in [("service", ("delivery", "assurance")), ("rights", ("grant", "counterpart"))]:
            supports = a["topics"][key]["supportingPairs"]
            self.assertEqual([(p["day"], p["operator"], p["reviewer"]) for p in supports],
                             [(day, *pair) for day in days])
        rights = b["topics"]["rights"]
        self.assertEqual((b["blocking"], rights["owner"], rights["missingDays"]),
                         (["rights"], "Contract owner", days))
        self.assertEqual(rights["exceptions"], [
            {"id": "unused", "from": days[1], "through": days[4], "contradicted": False}])
        # Device activity alone resolves neither question. Also check the converse of the illustration.
        device = service.review(omit(shared, "service"))
        self.assertEqual((set(device["open"]), device["handoff"]), ({"service", "rights"}, "seek-evidence"))
        outside = service.review(service_examples.example("off-contract"))
        self.assertEqual((outside["topics"]["rights"], outside["blocking"], outside["handoff"]),
                         (a["topics"]["rights"], ["service"], "hold-proposal"))

        for g in atlas_graphs("userights"):
            self.assertIn("use --> only & extra", g.edges)
            self.assertIn("allDays --> refer", g.edges)
            self.assertIn("uncertain --> hold", g.edges)
            self.assertEqual(g.nodes["scope"][1], "2026 年 12 月 1 至 8 日" if g.lang else "1–8 Dec 2026")
            self.assertEqual(g.nodes["uncertain"], ["12 月 2 至 5 日間", "確切日期不明"] if g.lang
                             else ["2–5 Dec", "Exact day unknown"])
            self.assertEqual([g.nodes[k][0] for k in ("refer", "hold")],
                             ["轉交人工覆核", "暫緩追加訂單"] if g.lang
                             else ["Refer for human review", "Pause the repeat order"])
            for drawing in self.rendered(g):
                for name, first, last in [("paired-coverage", 1, 8), ("exception-window", 2, 5)]:
                    group = drawing.find(f".//{{*}}g[@id='{name}']")
                    labels = group.findall("./{*}text")
                    self.assertEqual([t.text for t in labels[:8]], [str(i) for i in range(1, 9)])
                    centres = [t.get("x") for t in labels[:8]]
                    bracket = group.findall("./{*}path")[-1]
                    self.assertTrue(bracket.get("d").startswith(f"M{centres[first-1]} "))
                    self.assertIn(f"H{centres[last-1]}V", bracket.get("d"))
                    unknown = name == "exception-window"
                    self.assertEqual(bool(bracket.get("stroke-dasharray")), unknown)
                    self.assertEqual([t.text for t in labels[8:]], ["?"] if unknown else [])


if __name__ == "__main__":
    unittest.main()
