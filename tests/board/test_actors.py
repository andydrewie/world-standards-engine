"""Join each executable actor to the retained public evidence for its business activity."""
from hashlib import sha256
import json
from pathlib import Path
import unittest

from wse.board_rules import ACTORS, BANKS


# Pre-run hypothesis at 49a191f: all 14 actor/model pairs have a public activity
# anchor. No holding company, branch ID, pending EIA or license example supplies
# authority for a specific proposal. These joins test scope, not private approvals.
ROOT = Path(__file__).resolve().parents[2]


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def board(name):
    return read(f"research/board/{name}.json")


class ActorEvidence(unittest.TestCase):
    issuers = {i["code"]: i for i in board("entities")}
    factories = board("factories")["byBusinessId"]

    def issuer(self, code):
        row = self.issuers[code]
        source = read(f"cases/tw20/public/{code}.json")["native"]["t187ap03_L"]
        fields = source["fields"]
        self.assertEqual((code, row["businessId"], row["nameZh"], row["rowSha256"]),
                         (fields["公司代號"], fields["營利事業統一編號"], fields["公司名稱"], source["rowSha256"]))
        return row

    def test_labor_sites(self):
        self.assertEqual(set(ACTORS), {"labor", "environment", "rights", "bank", "treasury"})
        sites = board("labor-sites")
        expected = {"3231": "04001153", "2303": "94A00004", "2330": "94F00001"}
        self.assertEqual(ACTORS["labor"], {self.issuer(c)["businessId"]: c for c in expected})
        for code, reg in expected.items():
            issuer = self.issuer(code)
            site, = [s for s in sites["sites"] if s["code"] == code]
            self.assertEqual((site["entity"], site["businessId"], site["registration"]),
                             (issuer["nameZh"], issuer["businessId"], reg))
            self.assertEqual(site["identitySha256"], sha256((ROOT / issuer["source"]).read_bytes()).hexdigest())
            self.assertIn(dict(row=site["registryDataRow"], registration=reg, name=site["name"], status="生產中"),
                          self.factories[issuer["businessId"]])

    def test_eia_developers(self):
        datasets = board("env-sources")["datasets"]

        def record(dataset, row):
            entry, = [e for e in datasets[dataset]["selected"] if e["row"] == row]
            return entry["fields"]

        self.assertEqual(ACTORS["environment"], {self.issuer(c)["businessId"]: c for c in ("6505", "1101", "2330")})
        for code, dataset, row, doc, supervisor in (
            ("6505", "EIA_P_10", 543, "1060811A", "A23000000I"),
            ("1101", "EIA_P_13", 368, "1090013P", "376550000A"),
            ("2330", "EIA_P_10", 448, "1080051F", "376450000A"),
        ):
            project = record(dataset, row)
            suffix = "等15家公司" if code == "6505" else ""
            self.assertEqual((project["docno"], project["supervisoryauthoritycode"], project["developer"]),
                             (doc, supervisor, self.issuer(code)["nameZh"] + suffix))
            self.assertIn(project["examprogress"], ("通過環境影響評估審查", "審核修正通過"))
        self.assertEqual(record("EIA_P_03", 9)["examconc"], "審查中")
        branch = record("MOEA_6569", 95274)
        self.assertEqual((branch["統一編號"], branch["工廠登記編號"]), ("70749465", "99666610"))
        self.assertNotIn(branch["統一編號"], ACTORS["environment"])
        # A shared developer does not make a prior agency competent for every amendment.
        self.assertEqual(record("EIA_P_14", 111)["developer"], self.issuer("2330")["nameZh"])
        self.assertNotEqual(record("EIA_P_10", 448)["adminorg"], record("EIA_P_14", 111)["adminorg"])

    def test_banks_and_offshore_units(self):
        source = board("bank-sources")
        expected = {"03750168": ("2881", "0125608", "fbunit.html"),
                    "04231910": ("2882", "0130338", "caunit.html"),
                    "03077208": ("2891", "8220244", "ctunit.html")}
        for family in ("bank", "treasury"):
            self.assertEqual(ACTORS[family], {ban: x[0] for ban, x in expected.items()})
        for ban, (code, obu, page) in expected.items():
            parent = self.issuer(code)
            child, = parent["subsidiaries"]
            self.assertNotEqual(parent["businessId"], ban)
            self.assertEqual((child["businessId"], child["obuCode"]), (ban, obu))
            self.assertEqual(BANKS[ban], (code, child["name"], child["nameZh"].removesuffix("股份有限公司"), obu))
            group, bank = child["groupCode"], child["bankCode"]
            self.assertEqual([e["fields"] for e in source["bankRows"][code]], [
                [group, "", parent["nameZh"]], [group, child["affiliateCode"], child["nameZh"]],
                [bank, "", child["nameZh"]], [bank, obu, BANKS[ban][2] + "國際金融業務分行"]])
            self.assertIn("bank_no=" + obu, source["sources"][page]["url"])
            self.assertIn("受處分人 " + ban, source["sources"][child["fscReferences"][0] + ".html"]["locator"])

    def test_licensing_activity(self):
        grant, = [a for a in board("authorities/rights") if a["id"] == "tw-tsa7"]
        self.assertEqual(ACTORS["rights"], {self.issuer(c)["businessId"]: c for c in ("2330", "2303")})
        for code, key, cik in (("2330", "tsmc", "0001046179"), ("2303", "umc", "0001033767")):
            filing = read(f"adapters/company_ixbrl/snapshots/{key}.json")
            self.assertEqual(filing["document"]["entity"]["identifier"], cik)
            ref, = [r for r in grant["companyEvidence"] if r["url"] == filing["document"]["entryPoint"]]
            self.assertEqual((ref["code"], ref["businessId"], ref["nameZh"], ref["sha256"]),
                             (code, self.issuer(code)["businessId"], self.issuer(code)["nameZh"], filing["reportDigest"]))
