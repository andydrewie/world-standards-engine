"""Synthetic witnesses for buyer-capital/1, independent of the native gross cap."""

from copy import deepcopy
import unittest

from wse.records import ROOT, canonical, decode_json, load
from wse.treasury_capital import controls, example, findings


DATA = ROOT / "research/atlas"
NOW, LATER, ACTION = "2026-12-14", "2026-12-15", "2026-12-18"


class CapitalTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = load(DATA / "advance.json")
        self.data = example(self.snapshot)

    def rows(self, cutoff=NOW, action=ACTION):
        return {r["id"].removeprefix("capital-"): r
                for r in findings(self.snapshot, self.data, cutoff, action)}

    def exceptions(self, **dates):
        return {k: r["state"] for k, r in self.rows(**dates).items() if r["state"] != "supported"}

    def test_three_originals_keep_standing_terms_and_all_seven_checks(self):
        main = load(DATA / "advance-reviewed.json")["context"]["advances"][0]
        for snapshot in (main, load(DATA / "advance-affiliate.json"), load(DATA / "advance-increase.json")):
            data = example(snapshot)
            self.assertEqual(data, self.data)
            before = canonical([snapshot, data])
            rows = findings(snapshot, data, snapshot["recordedOn"], ACTION)
            self.assertEqual(len(rows), 7)
            self.assertEqual({r["state"] for r in rows}, {"supported"})
            self.assertEqual(len({r["id"] for r in rows}), 7)
            for i, row in enumerate(rows, 1):
                self.assertEqual(set(row), {"id", "state", "title", "reason", "owner", "nextStep", "refs", "clause"})
                self.assertEqual(row["clause"], f"buyer-capital/1 C{i}")
                self.assertRegex(row["id"], "^capital-[a-z]+$")
                self.assertTrue(row["refs"])
                for field in ("title", "reason", "owner", "nextStep"):
                    en, zh = row[field]
                    self.assertTrue(en)
                    self.assertRegex(zh, "[一-鿿]")
            self.assertEqual(before, canonical([snapshot, data]))
            self.assertEqual(rows, findings(*decode_json(before), snapshot["recordedOn"], ACTION))
        self.assertIn("USD 35,000.00", rows[2]["reason"][0])

    def test_native_exposure_and_guarantee_are_separate(self):
        before = self.rows()
        self.snapshot["exposure"].update(limitMinor=0, existingMinor=None,
                                         claimedGuaranteeMinor=0, guaranteeRef=None)
        self.assertEqual(self.rows(), before)
        self.snapshot["exposure"]["currency"] = "TWD"
        self.assertEqual(self.exceptions(), dict(liquidity="open", stress="open", delegation="open"))

    def test_cents_around_both_floors_and_ceiling(self):
        for delta in (-1, 0, 1):
            self.data["cash"]["availableMinor"] = 5_500_000 + delta
            # Immediate balance = USD 55,000 less 25,000. Scheduled spending still fails.
            expected = {"stress": "block"}
            if delta < 0:
                expected["liquidity"] = "block"
            self.assertEqual(self.exceptions(), expected)
            self.data["cash"]["availableMinor"] = 12_000_000 + delta
            self.assertEqual(self.exceptions(), {"stress": "block"} if delta < 0 else {})
            self.data["cash"]["availableMinor"] = 15_000_000
            self.snapshot["exposure"]["advanceMinor"] = 5_000_000 + delta
            self.assertEqual(self.exceptions(), {"delegation": "block"} if delta > 0 else {})
            self.snapshot["exposure"]["advanceMinor"] = 2_500_000

    def test_unknown_outflow_cannot_offset_known_shortfall(self):
        self.data["operating"]["stressMinor"] = None
        self.data["cash"]["availableMinor"] = 9_500_000
        self.assertEqual(self.exceptions(), {"stress": "open"})
        self.data["cash"]["availableMinor"] -= 1
        self.assertEqual(self.exceptions(), {"stress": "block"})
        self.assertIn("At most USD 29,999.99", self.rows()["stress"]["reason"][0])
        self.data["operating"].update(committedMinor=None, stressMinor=4_000_000)
        self.assertEqual(self.exceptions(), {"stress": "block"})
        self.data["cash"]["availableMinor"] = None
        self.assertEqual(self.exceptions(), {"liquidity": "open", "stress": "open"})

    def test_mandate_excludes_a_discount_alone_and_limits_bind_independently(self):
        self.data["intent"].update(purpose="discount", owner=None)
        self.assertEqual(self.exceptions(), {"intent": "block"})
        self.data["intent"].update(purpose=None, owner="sales-director")
        self.assertEqual(self.exceptions(), {"intent": "block"})
        self.data["intent"].update(purpose="line-7", owner=None)
        self.assertEqual(self.exceptions(), {"intent": "open"})
        self.data["intent"].update(owner="operations-director", appetite="guarded")
        self.assertEqual(self.exceptions(), {"concentration": "block", "recovery": "block"})
        self.data["supply"].update(shareBps=4500, stockDays=9)
        self.assertEqual(self.exceptions(), {})
        self.data["operating"]["stressMinor"] += 1
        self.assertEqual(self.exceptions(), {"stress": "block"})

    def test_delegation_and_separation_are_independent(self):
        roster = self.data["delegation"]
        roster["checker"] = "controller-1"
        self.assertEqual(self.exceptions(), {"independence": "block"})
        roster.update(checker="manager-3", maker=None)
        self.assertEqual(self.exceptions(), {"independence": "open", "delegation": "block"})
        roster.update(checker=None)
        self.assertEqual(self.exceptions(), {"independence": "open", "delegation": "open"})

    def test_basis_points_and_recovery_days_are_inclusive(self):
        self.data["supply"]["shareBps"] = 6000
        self.assertEqual(self.exceptions(), {})
        self.data["supply"]["shareBps"] += 1
        self.assertEqual(self.exceptions(), {"concentration": "block"})
        self.data["recovery"]["restoreDays"] += 1
        self.assertEqual(self.exceptions(), {"concentration": "block", "recovery": "block"})
        self.data["supply"].update(shareBps=None, stockDays=12)
        self.assertEqual(self.exceptions(), {"concentration": "open"})
        self.assertIn("Gap 0 days", self.rows()["recovery"]["reason"][0])

    def test_nominal_backup_and_unknown_drill(self):
        for key, value in [("site", "fab-07"), ("supplierId", "vendor-17"), ("qualified", False), ("tested", False)]:
            with self.subTest(key=key):
                self.data = example(self.snapshot)
                self.data["recovery"][key] = None
                self.assertEqual(self.exceptions(), {"recovery": "open"})
                self.data["recovery"][key] = value
                self.data["intent"]["appetite"] = None
                self.assertEqual(self.exceptions(), dict(intent="open", liquidity="open", stress="open",
                                                          concentration="open", recovery="block"))

    def test_wrong_site_and_contract_reopen_only_affected_checks(self):
        self.snapshot["operationsRef"] = "sites-v2"
        self.assertEqual(self.exceptions(), {"recovery": "open", "concentration": "open"})
        self.snapshot.update(operationsRef="sites-v1", contractRef="replacement")
        self.assertEqual(self.exceptions(), dict(intent="open", liquidity="open", stress="open",
                                                  concentration="open", recovery="open"))

    def test_known_at_cutoff_and_valid_for_both_dates(self):
        self.data["cash"].update(recordedOn=LATER, validThrough=ACTION, availableMinor=0)
        self.assertEqual(self.exceptions(), {"liquidity": "open", "stress": "open"})
        self.assertNotIn(self.data["cash"]["ref"], self.rows()["liquidity"]["refs"])
        self.assertEqual(self.exceptions(cutoff=LATER), {"liquidity": "block", "stress": "block"})
        self.assertEqual(self.exceptions(cutoff="2026-12-19"), {"liquidity": "open", "stress": "open"})
        self.assertEqual(self.exceptions(cutoff=LATER, action="2026-12-19"), {"liquidity": "open", "stress": "open"})
        self.assertEqual(len(self.exceptions(action="2027-01-01")), 7)

    def test_future_effective_and_future_knowledge_are_independent(self):
        self.data["delegation"].update(validFrom=LATER, checker="manager-3")
        self.assertEqual(self.exceptions(), {"independence": "open", "delegation": "open"})
        self.assertEqual(self.exceptions(cutoff=LATER), {"delegation": "block"})
        self.assertEqual(self.exceptions(cutoff=LATER, action=NOW),
                         {"independence": "open", "delegation": "open"})
        self.data["delegation"].update(recordedOn=ACTION, validFrom=NOW)
        self.assertEqual(self.exceptions(cutoff=LATER), {"independence": "open", "delegation": "open"})
        self.assertEqual(self.exceptions(cutoff=ACTION), {"delegation": "block"})

    def test_missing_stock_record_cannot_cure_a_failed_drill(self):
        self.data["supply"]["state"] = "conflict"
        self.data["recovery"]["tested"] = False
        self.assertEqual(self.exceptions(), {"concentration": "open", "recovery": "block"})
        self.data["recovery"]["recordedOn"] = LATER
        self.assertEqual(self.exceptions(), {"concentration": "open", "recovery": "open"})
        self.assertNotIn(self.data["recovery"]["ref"], self.rows()["recovery"]["refs"])

    def test_unreliable_record_never_defeats_separate_block(self):
        self.data["supply"]["shareBps"] = 9999
        self.data["delegation"]["checker"] = "manager-3"
        for state in ("missing", "conflict", "withdrawn"):
            self.data["supply"]["state"] = state
            self.assertEqual(self.exceptions(), {"concentration": "open", "recovery": "open", "delegation": "block"})
            self.assertIn(state, self.rows()["concentration"]["reason"][0])

    def test_invalid_records_dates_and_snapshots_fail_without_echo(self):
        for group, field, bad in [
            ("cash", "availableMinor", True), ("operating", "stressMinor", 1.0),
            ("operating", "committedMinor", -1), ("cash", "availableMinor", 2**53),
            ("recovery", "tested", 1), ("recovery", "site", "unknown"), ("supply", "shareBps", 10_001),
            ("supply", "stockDays", "8"), ("intent", "appetite", "private-test"),
            ("intent", "ref", "private-test<"), ("cash", "ref", self.data["intent"]["ref"]),
            ("intent", "validThrough", "2026-12-10"), ("intent", "recordedOn", "private-test"),
            ("delegation", "checker", []), ("delegation", "execute", True),
        ]:
            with self.subTest(group=group, field=field):
                data = deepcopy(self.data)
                data[group][field] = bad
                for fn, args in ((controls, (data,)), (findings, (self.snapshot, data, NOW, ACTION))):
                    with self.assertRaises(ValueError) as err:
                        fn(*args)
                    self.assertNotIn("private-test", str(err.exception))
        for key in ("policy", "recovery"):
            with self.assertRaises(ValueError):
                controls({k: v for k, v in self.data.items() if k != key})
        with self.assertRaises(ValueError):
            controls(dict(self.data, policy="buyer-capital/2"))
        with self.assertRaises(ValueError):
            self.rows(action="2026-02-29")
        self.snapshot["exposure"]["advanceMinor"] = False
        with self.assertRaises(ValueError):
            self.rows()

    def test_all_control_options_roundtrip_including_custom_integer(self):
        self.data["cash"]["availableMinor"] = 11_999_999
        options = controls(self.data)
        self.assertEqual(len({tuple(o["path"]) for o in options}), 7)
        for edit in options:
            group, key = edit["path"]
            self.assertIn(self.data[group][key], [v for v, _, _ in edit["options"]])
            for value, en, zh in edit["options"]:
                self.assertTrue(en and zh)
                copy = decode_json(canonical(self.data))
                copy[group][key] = value
                rows = findings(self.snapshot, copy, NOW, ACTION)
                if value is None:
                    self.assertIn("open", {r["state"] for r in rows})
                self.assertEqual([o["path"] for o in options], [o["path"] for o in controls(copy)])
