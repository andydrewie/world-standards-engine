"""Atlas records individual diligence judgments, separate from the bid and bond models."""

from hashlib import sha256
import unittest

from wse import atlas
from wse.records import ROOT, load


class DiligenceChecklist(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = atlas.catalog()

    def test_numbered_questions_match_local_policy_and_receipt(self):
        for task, count in (("acquisition", 14), ("high-yield", 12)):
            with self.subTest(task=task):
                source = self.sources["wse-" + task]
                receipt, = load(ROOT / f"research/atlas/{task}-receipts.json")["observations"]
                self.assertEqual(source["kind"], "policy")
                self.assertEqual(source["region"], "Illustrative")
                self.assertEqual(receipt["edition"], source["edition"])
                self.assertEqual(receipt["path"], f"docs/standards/{task}-policy.md")
                policy = (ROOT / receipt["path"]).read_bytes()
                self.assertEqual(receipt["sha256"], sha256(policy).hexdigest())
                self.assertEqual(receipt["bytes"], len(policy))
                sections = policy.decode().split('<a name="')[1:]
                self.assertEqual(len(sections), count)
                for i, (check, section) in enumerate(zip(source["checks"], sections, strict=True), 1):
                    self.assertTrue(section.startswith(f'{i:02d}"></a>'))
                    self.assertIn(source["id"] + "." + check["id"], section)
                    for line in [check["locator"], *check["question"], *check["need"]]:
                        self.assertIn(line, section)

    def test_contract_evidence_cannot_supply_waiver_or_price(self):
        packet = atlas.dispatch(["start", "--task", "acquisition", "--entity", "Island Logic",
                                 "--site", "Taiwan", "--proposal", "IL-SHARES-100-V1",
                                 "--period", "FY2025", "--action-date", "2026-12-21"])
        self.assertFalse(packet["records"])
        customer = "wse-acquisition.customer"
        valuation = "wse-acquisition.valuation"
        contract = "ifrs-15.contract"
        for key in (customer, valuation, contract):
            packet = atlas.record(packet, self.sources, key=key, lane="scope", state="yes",
                                  recorded=atlas.SNAPSHOT, reviewer="Deal team", ref="Scoping note 1")
        packet = atlas.record(packet, self.sources, key=contract, lane="evidence", state="yes",
                              recorded=atlas.SNAPSHOT, reviewer="Controller", ref="MSA-41 v3")
        for date, state, ref in (("2026-12-15", "no", "Customer A declines"),
                                 ("2026-12-17", "yes", "Signed waiver W-17")):
            packet = atlas.record(packet, self.sources, key=customer, lane="evidence", state=state,
                                  recorded=date, reviewer="Counsel", ref=ref)
        for cutoff, expected in ((atlas.SNAPSHOT, "unresolved"), ("2026-12-15", "condition-unmet"),
                                 ("2026-12-17", "satisfied")):
            with self.subTest(cutoff=cutoff):
                report = atlas.review(packet, self.sources, cutoff)
                findings = {row["ruleId"]: row for row in report["findings"]}
                self.assertEqual(findings[contract]["evaluation"], "satisfied")
                self.assertEqual(findings[customer]["evaluation"], expected)
                self.assertEqual(findings[valuation]["evaluation"], "unresolved")
                self.assertIn("ifrs-3", report["coverageGaps"])
                self.assertFalse(report["executionAuthorized"])
                if cutoff == atlas.SNAPSHOT:
                    self.assertEqual(findings[customer]["evidenceReview"]["fit"], "missing")
                    self.assertIn("signed waiver", findings[customer]["nextStep"][0])
                    self.assertIn("棄權書", findings[customer]["nextStep"][1])

    def test_funding_evidence_does_not_resolve_maturity_coverage(self):
        packet = atlas.dispatch(["start", "--task", "high-yield", "--entity", "Alder Forge",
                                 "--site", "Treasury", "--proposal", "2027 unsecured notes",
                                 "--period", "2026-12-14/2027-12-13", "--action-date", "2026-12-21"])
        key = "wse-high-yield.liquidity"
        for lane, date, state, ref in (("scope", atlas.SNAPSHOT, "yes", "Fund mandate"),
                                       ("evidence", "2026-12-17", "yes", "Bank confirmation"),
                                       ("evidence", "2026-12-18", "withdrawn", "Bank correction")):
            packet = atlas.record(packet, self.sources, key=key, lane=lane, state=state,
                                  recorded=date, reviewer="Credit analyst", ref=ref)
        report = atlas.assess(packet, self.sources, "2026-12-18", "2026-12-17")
        change, = report["comparison"]["changed"]
        self.assertEqual(change["key"], key)
        self.assertEqual(change["previous"]["evaluation"], "satisfied")
        self.assertEqual(change["current"]["evaluation"], "unresolved")
        self.assertEqual(change["current"]["evidenceReview"]["fit"], "withdrawn")
        findings = {row["ruleId"]: row for row in report["findings"]}
        for other in ("wse-high-yield.refinancing", "wse-high-yield.priority"):
            self.assertEqual(findings[other]["evaluation"], "unresolved")
        self.assertIn("sec-reg-g", {f["sourceId"] for f in findings.values()})
        self.assertIn("us-asc-470", report["coverageGaps"])
        self.assertFalse(report["executionAuthorized"])
