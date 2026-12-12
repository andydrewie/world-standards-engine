"""Independent historical replay challenges. Run from the repository root."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from wse.retrospective import cases, economics, incidents, power, replay

FROZEN = "cb85e07af5b36ab032a85e74f65990240865675b18255ee0cc40e387e4e0737e"


def exercise(case_id):
    return deepcopy(cases()[case_id])


def injected(case, key, known, **changes):
    """Synthetic evidence, independent of any historical record."""
    record = dict(id="synthetic", key=key, actor=case["actor"], scope=case["scope"],
                  event=known, known=known, kind="signal", state="yes",
                  note=["Hypothetical reviewer statement", "假設的審查聲明"],
                  source="SYN independent challenge")
    record.update(changes)
    case["records"].append(record)
    return record


class HistoricalReplay(unittest.TestCase):
    def test_H01_filing(self):
        # UMC's agreement is dated May 13. Its US disclosure is dated May 25.
        c = exercise("umc-rights")
        for date in ("2016-05-13", "2016-05-24"):
            r = replay(c, date)
            self.assertNotIn("project", [x["key"] for x in r["visible"]])
            self.assertEqual(r["claims"]["project"]["state"], "unknown")
        r = replay(c, "2016-05-25")
        self.assertIn("project", [x["key"] for x in r["visible"]])
        self.assertEqual(r["claims"]["project"]["state"], "yes")

    def test_H02_hindsight(self):
        c = exercise("umc-rights")
        early, later = "2016-07-31", "2020-10-28"
        original = replay(c, early)
        self.assertNotRegex(json.dumps(original), r"60,?000,?000|60 million|sentenced|pled guilty")
        # Learning later about a contemporaneous event does not make it an input.
        outcome = injected(c, "clearance", later, event="2016-06-01", state="no",
                           kind="outcome", note=["SYN loss 125012", "假設損失 125012"])
        self.assertEqual(replay(c, early), original)
        self.assertIn("125012", json.dumps(replay(c, later)["visible"]))
        outcome["note"] = ["SYN loss 999009", "假設損失 999009"]
        self.assertEqual(replay(c, early), original)
        self.assertIn("999009", json.dumps(replay(c, later)["visible"]))

    def test_H03_correction(self):
        c = exercise("umc-rights")
        first = replay(c, "2016-05-25")
        self.assertEqual(first["claims"]["project"]["state"], "yes")
        disputed = deepcopy(c)
        injected(disputed, "project", "2016-05-25", kind="correction", state="no")
        self.assertEqual(replay(disputed, "2016-05-25")["claims"]["project"]["state"], "conflict")
        injected(c, "project", "2016-05-26", kind="correction", state="withdrawn",
                 event="2016-05-13")
        updated = replay(c, "2016-05-26")
        self.assertEqual(updated["claims"]["project"]["fit"], "withdrawn")
        self.assertEqual(updated["claims"]["project"]["state"], "unknown")
        self.assertEqual(replay(c, "2016-05-25"), first)
        self.assertEqual(replay(deepcopy(c), "2016-05-26"), updated)

    def test_H04_unknown_availability(self):
        c = exercise("umc-rights")
        for record in c["records"]:
            if record["key"] == "project":
                record["known"] = None
        r = replay(c, "2016-07-31")
        self.assertNotIn("project", [x["key"] for x in r["visible"]])
        for key in ("project", "clearance"):
            self.assertEqual(r["claims"][key]["state"], "unknown")
        self.assertIsNone(incidents()["rights-umc"]["priorDecisionDate"])
        for case in cases().values():
            view = replay(case, case["cutoff"])
            self.assertIs(view["historicalPrediction"], False)
            self.assertIs(view["executionAuthorized"], False)

    def test_H05_actor_and_scope(self):
        c = exercise("fubon")
        self.assertEqual(c["actor"], "03750168")
        # Isolate one required assertion and vary only its actor or scope.
        option = replay(c, c["cutoff"])["alternatives"][0]
        key = option["requires"][0]
        c["records"] = []
        record = injected(c, key, c["cutoff"])
        self.assertEqual(replay(c, c["cutoff"])["claims"][key]["state"], "yes")
        for bad, fit in (({"actor": "03374805"}, "wrong-entity"),
                         ({"scope": c["scope"] + "-other"}, "wrong-scope")):
            mismatch = deepcopy(c)
            mismatch["records"] = [dict(record, **bad)]
            r = replay(mismatch, c["cutoff"])
            self.assertEqual(r["claims"][key]["state"], "unknown")
            self.assertEqual(r["claims"][key]["fit"], fit)

    def test_H06_plan_is_not_clearance(self):
        c = exercise("umc-rights")
        r = replay(c, "2016-07-31")
        self.assertEqual(r["claims"]["project"]["state"], "yes")
        self.assertEqual(r["claims"]["clearance"]["state"], "unknown")
        options = r["alternatives"]
        self.assertGreaterEqual(len({x["id"] for x in options}), 2)
        needs_rights = [x for x in options if "clearance" in x["requires"]]
        self.assertTrue(needs_rights)
        for x in needs_rights:
            self.assertTrue(x["label"] and x["findings"])
            self.assertEqual(x["status"], "review-required")
        # The agreement alone never clears a particular design input.
        injected(c, "clearance", "2016-07-31", state="no")
        barrier = replay(c, "2016-07-31")
        affected = {x["id"] for x in needs_rights}
        self.assertEqual({x["id"] for x in barrier["alternatives"]
                          if x["status"] == "blocked-under-assessed-rules"}, affected)
        self.assertIs(barrier["executionAuthorized"], False)

    def test_H07_disposition(self):
        item = incidents()["env-mailiao"]
        self.assertEqual(item["penalty"], {"amount": 300_000, "currency": "TWD"})
        self.assertEqual(item["penaltyDate"], "2025-04-08")
        self.assertEqual(item["publication"], "2025-06-23")
        self.assertIsNone(item["payment"])
        self.assertIsNone(item["wseSavings"])

    def test_H08_revocation(self):
        register = incidents()
        revoked = register["env-ash-reversed"]
        follow = register["env-ash-followup"]
        self.assertIs(revoked["revoked"], True)
        self.assertEqual(revoked["penalty"], {"amount": 600_000, "currency": "TWD"})
        self.assertEqual(revoked["reversal"], "原處分撤銷")
        self.assertEqual(revoked["related"], follow["id"])
        self.assertIs(follow["revoked"], False)
        self.assertEqual(follow["penalty"], {"amount": 1_200_000, "currency": "TWD"})
        for item in (revoked, follow):
            self.assertIsNone(item["wseSavings"])
            self.assertIsNone(item["demonstratedAvoidedLoss"])
            self.assertIsNone(item["payment"])

    def test_H09_currency_and_missing_inputs(self):
        register = incidents()
        umc = register["rights-umc"]
        self.assertEqual(umc["penalty"], {"amount": 60_000_000, "currency": "USD"})
        self.assertEqual(umc["entity"], "United Microelectronics Corporation")
        self.assertEqual(len(register), 17)
        for item in register.values():
            self.assertIsNone(item["wseSavings"])
        with self.assertRaises(ValueError):
            economics(60_000_000, "0.25", "0.75", 50, currency="USD/TWD")
        with self.assertRaises(ValueError):
            economics("USD 60000000", "0.25", "0.75", 50, currency="TWD")
        for i in range(4):
            args = [120, "0.25", "0.75", 50]
            args[i] = None
            value = economics(*args)
            self.assertIsNone(value["wseSavings"])
            self.assertTrue(value["netLow"] is None or value["netHigh"] is None)

    def test_H10_conditional_range(self):
        r = economics(120, "0.25", "0.75", 50)
        self.assertEqual((r["grossLow"], r["grossHigh"]), ("30", "90"))
        self.assertEqual((r["netLow"], r["netHigh"]), ("-20", "40"))
        self.assertIsNone(r["wseSavings"])
        for lo, hi in (("0.75", "0.25"), ("-0.01", "0.3"), (0, "1.01")):
            with self.assertRaises(ValueError):
                economics(120, lo, hi, 50)

    def test_H11_break_even(self):
        r = economics(120, "0.40", "0.45", 50)
        self.assertEqual(r["breakEven"], "5/12")
        self.assertEqual((r["netLow"], r["netHigh"]), ("-2", "4"))
        self.assertIsNone(economics(0, "0.40", "0.45", 50)["breakEven"])

    def test_H12_growth_boundary(self):
        r = power(1000, "0.55", 1100, "0.50")
        self.assertEqual((r["before"], r["after"]), ("550", "550"))
        self.assertEqual(r["requiredCut"], "1/11")
        self.assertEqual(r["change"], "0")

    def test_H13_lower_intensity_higher_total(self):
        r = power(1000, "0.55", 1100, "0.5225")
        self.assertEqual(r["change"], "9/200")
        self.assertEqual(r["after"], "2299/4")

    def test_H14_lower_intensity_lower_total(self):
        r = power(1000, "0.55", 1100, "0.44")
        self.assertEqual(r["change"], "-3/25")
        self.assertEqual(r["after"], "484")

    def test_H15_instruments(self):
        for contracted in (None, 0, 1100):
            r = power(1000, "0.55", 1100, "0.5225", contract_mwh=contracted)
            self.assertEqual(r["after"], "2299/4")
            self.assertEqual(r["change"], "9/200")
            self.assertIsNone(r["physicalAvoided"])
        instrument = power(None, None, None, None, contract_mwh=1100)
        self.assertIsNone(instrument["after"])
        self.assertIsNone(instrument["physicalAvoided"])

    def test_H16_missing_is_not_zero(self):
        for i, field in enumerate(("before", "before", "after", "after")):
            args = [1000, "0.55", 1100, "0.50"]
            args[i] = None
            r = power(*args)
            self.assertIsNone(r[field])
            self.assertIsNone(r["change"])
        zero = power(1000, "0.55", 1100, 0)
        self.assertEqual((zero["after"], zero["change"]), ("0", "-1"))
        for invalid in (-1, True, 0.55):
            with self.assertRaises(ValueError):
                power(1000, invalid, 1100, "0.50")


if __name__ == "__main__":
    if sha256((HERE / "challenges.md").read_bytes()).hexdigest() != FROZEN:
        sys.exit("Independent historical challenge definitions changed")
    names = unittest.defaultTestLoader.getTestCaseNames(HistoricalReplay)
    if [s.split("_")[1] for s in names] != [f"H{i:02}" for i in range(1, 17)]:
        sys.exit("Expected H01–H16 exactly once")
    unittest.main(verbosity=2)
