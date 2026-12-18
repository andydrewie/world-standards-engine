"""Independent controls for the optional AC-8 consistency profile."""
from copy import deepcopy
from decimal import localcontext
import json
import unittest

from research.commerce.operations import meters, study
from wse.commerce import operations as op, wire


def selected(packet, family="electricity"):
    return next(row for row in packet["records"] if row["family"] == family)


def reissue(row):
    # The fixture generator owns the mock opinion. This does not authenticate anything.
    row["review"]["covers"] = op.statement_id(row)


class OperationsTests(unittest.TestCase):
    def test_meter_errors_and_counterexamples(self):
        results = meters.experiment()
        self.assertEqual(results, json.loads((study.HERE / "meters.json").read_text()))
        self.assertEqual(results["correctBounds"], {"open": 8, "conflict": 1, "supported": 1})
        bad = [s for s in results["scenarios"] if "afterQualityWithdrawal" in s]
        self.assertEqual({(s["reference"], s["evaluated"]) for s in bad},
                         {("supported", "conflict"), ("conflict", "supported")})
        self.assertEqual(results["scope2Kg"]["locationBased"], [4200, 4200])

    def test_method_and_evidence_links(self):
        source = json.loads((study.HERE / "sources.json").read_text())
        index = {r["id"]: r for r in source["records"]}
        self.assertEqual(len(index), len(source["records"]))
        self.assertEqual(study.BOOK, index["U2"]["sha256"])
        repo = study.HERE.parents[2]
        prior = json.loads((repo / "research/chain/freight-sources.json").read_text())
        opinions = repo / "cases/investigations/assurance-ethics-tw-evidence-fit/bundle.json"
        receipts = {r["url"]: r["sha256"] for r in prior}
        receipts.update({r["url"]: r["content"]["sha256"] for r in json.loads(opinions.read_text())["sources"]
                         if "2025-ghg-" in r["id"]})
        for key in ("F4", "F9", "U2", "V3", "V4"):
            self.assertEqual(receipts[index[key]["url"]], index[key]["sha256"])

    def test_frozen_cases_and_replay(self):
        score = study.named()
        self.assertEqual(score, {"cases": 31, "matched": 31,
                                 "byStatus": {"supported": 2, "open": 17, "conflict": 12}})
        packet = op.example()
        self.assertEqual(packet, wire.decode((study.HERE / "aligned.json").read_bytes()))
        before = deepcopy(packet)
        r = study.run(packet)
        self.assertEqual(before, packet)
        packet["records"].reverse()
        self.assertEqual(r, study.run(packet))
        self.assertEqual(r["localGoodCeiling"], [800, 800])
        self.assertFalse(any(r["permissions"].values()))
        self.assertTrue(r["advisoryOnly"])
        self.assertTrue(set(r).isdisjoint({"origin", "location", "shipment", "route", "identity", "fraud"}))
        self.assertEqual(r, wire.decode(wire.canonical(r)))

    def test_reference_grid_and_counterexamples(self):
        with localcontext() as ctx:
            ctx.prec = 2
            actual = study.results()
        expected = json.loads((study.HERE / "results.json").read_text())
        # The --check command additionally withholds records and re-evaluates all 11,016 views.
        expected["grid"]["rawRemovals"] = 0
        self.assertEqual(expected, actual)
        self.assertEqual(actual["grid"]["families"]["yield"]["alone"], 0)
        self.assertEqual(actual["grid"]["families"]["yield"]["lostWithout"], 15)
        self.assertEqual(actual["freight"]["collision"]["currentKg"], "220")
        self.assertEqual(actual["freight"]["publishedFactors"]["proposalKg"], "197.46395")
        with self.assertRaisesRegex(AssertionError, "fingerprint"):
            study.check_workbook(b"not the full set")

    def test_scope_is_exact_including_action_date(self):
        packet = op.example()
        for key, value in dict(order="PO-801", lot="LOT-07", product="AC-9", site="FAB-2", quantity=801).items():
            with self.subTest(key=key):
                changed = dict(study.SUBJECT, **{key: value})
                r = op.evaluate(packet, subject=changed, effective=study.DAY, known=study.DAY)
                self.assertEqual((r["status"], r["evidence"]), ("outside", []))
                self.assertFalse(any(r["permissions"].values()))
        self.assertEqual(op.evaluate(packet, subject=study.SUBJECT, effective="2026-12-16",
                                     known=study.DAY)["status"], "outside")

    def test_rejected_reuse_after_changing_the_declaration(self):
        for key in ("id", "issuer", "control"):
            for variant in ("copied", "aligned"):
                with self.subTest(key=key, variant=variant):
                    d = op.example(variant)
                    d[key] = "ANOTHER"
                    r = study.run(d)
                    self.assertEqual((r["status"], r["evidence"]), ("open", []))
        d = op.example()
        row = selected(d)
        row["values"]["meter"][0] += 1
        self.assertIn("stale-review", study.run(d)["signals"]["electricity"]["excluded"])

    def test_no_access_means_no_numeric_contribution(self):
        packet = op.example("no-authority")
        masked = study.run(packet)
        row = selected(packet)
        self.assertNotIn(row["id"], masked["evidence"])
        self.assertNotIn(row["review"]["id"], masked["evidence"])
        row["values"]["meter"] = [0, 0]
        self.assertEqual(study.run(packet), masked)
        row["access"] = "buyer-internal"
        self.assertEqual(study.run(packet)["status"], "open")  # opinion does not cover edited amount
        reissue(row)
        self.assertEqual(study.run(packet)["localGoodCeiling"], [0, 0])

    def test_evidence_fit_and_control(self):
        for key, val in (("through", "2026-12-14"), ("quality", "estimated"), ("boundary", "allocated-group"),
                         ("lineage", "unknown"), ("roots", []), ("roots", ["OBS-MATERIALS"]),
                         ("roots", ["OP-OBS-CAPACITY"]), ("unit", "MWh"), ("method", "market-based"),
                         ("start", "2026-09-01"), ("issuer", "ASSEMBLY-A"), ("known", "2026-12-16")):
            with self.subTest(key=key, val=val):
                p = op.example("tension")
                row = selected(p)
                row[key] = val
                reissue(row)
                self.assertEqual(study.run(p)["status"], "open")
        for key, val in (("level", "limited"), ("opinion", "qualified"), ("independent", False),
                         ("control", "GROUP-A"), ("control", "OWNER-ELECTRICITY"),
                         ("by", "REPORTER-ELECTRICITY"), ("withdrawn", study.DAY)):
            with self.subTest(key=key):
                p = op.example("tension")
                selected(p)["review"][key] = val
                self.assertEqual(study.run(p)["status"], "open")

    def test_approval_received_and_then_withdrawn(self):
        p = op.example("later")
        review = selected(p)["review"]
        review["withdrawn"] = "2026-12-17"
        states = [op.evaluate(p, subject=study.SUBJECT, effective=study.DAY,
                              known=f"2026-12-{i}")["status"] for i in (15, 16, 17, 16)]
        self.assertEqual(states, ["open", "supported", "open", "supported"])
        p = op.example("corrected")
        before = op.evaluate(p, subject=study.SUBJECT, effective=study.DAY, known="2026-12-13")
        after = study.run(p)
        self.assertEqual((before["status"], after["status"]), ("conflict", "supported"))
        self.assertNotIn("OBS-CORRECTED", before["evidence"])
        self.assertNotIn("OBS-ELECTRICITY", after["evidence"])

    def test_correlated_reports_do_not_make_an_independent_meter(self):
        d = op.example()
        for name in ("OBS-ELECTRICITY", "OP-OBS-ELECTRICITY", "RAW-ELECTRICITY", "SOURCE-ELECTRICITY",
                     "RAW-OBS-ELECTRICITY", "RAW-OP-OBS-ELECTRICITY", "RAW-SOURCE-ELECTRICITY",
                     "RAW-", "RAW-UNKNOWN", "RAW-NONE", "RAW-ASSEMBLY-A", "RAW-DECL-08",
                     "RAW-RAW-ELECTRICITY", "RAW-OBS-PRODUCT"):
            with self.subTest(name=name):
                row = selected(d, "product")
                row["roots"] = [name]
                reissue(row)
                r = study.run(d)
                self.assertEqual(r["status"], "open")
                self.assertEqual(r["signals"]["product"]["evidence"], [])
                self.assertEqual(r["signals"]["electricity"]["interval"], [1000, 1016])
        r = study.run(op.example("contradicted"))
        self.assertEqual(r["signals"]["electricity"]["why"], "inconsistent-observations")
        self.assertIsNone(r["signals"]["electricity"]["interval"])

    def test_overlapping_repeat_cannot_hide_more_precise_limit_or_create_support(self):
        for variant, key, pair, expected in (
            ("tension", "electricity", [11_800_000, 12_001_000], "conflict"),
            ("product-gap", "product", [7500, 8000], "conflict"),
            ("yield-limit", "yield", [7900, 8100], "conflict"),
            ("meter-error", "electricity", [12_000_000, 12_020_000], "open"),
            ("near-touch", "product", [7600, 7650], "open"),
        ):
            with self.subTest(variant=variant):
                packet = op.example(variant)
                repeat = deepcopy(selected(packet, key))
                repeat["id"], repeat["review"]["id"] = "OBS-2", "OP-2"
                repeat["values"][next(iter(repeat["values"]))] = pair
                reissue(repeat)
                packet["records"].append(repeat)
                self.assertEqual(study.run(packet)["status"], expected)
                packet["records"].reverse()
                self.assertEqual(study.run(packet)["status"], expected)

    def test_physical_interactions_and_alternatives(self):
        for name in ("stock", "outsourced"):
            r = study.run(op.example(name))
            self.assertEqual(r["status"], "conflict")
            self.assertEqual(r["alternativeSupply"]["minimumElsewhere"], 1)
            self.assertEqual(r["alternativeSupply"]["residualGap"], 0)
            self.assertEqual(r["ablations"]["without"]["yield"]["status"], "open")
            self.assertEqual(r["ablations"]["without"]["electricity"]["status"], "open")
            self.assertEqual(r["ablations"]["without"]["product"]["status"], "conflict")
        # An absent yield record permits at most one unit per start.
        d = op.example()
        d["records"] = [r for r in d["records"] if r["family"] == "electricity"]
        row = selected(d)
        for ceiling, expected in ((9_600_000, "open"), (9_599_999, "conflict")):
            row["values"]["meter"] = [ceiling, ceiling]
            reissue(row)
            self.assertEqual(study.run(d)["status"], expected)

    def test_gross_mass_balance_and_integer_boundaries(self):
        d = op.example()
        item = selected(d, "materials")
        item["values"].update(receipts=[999_999, 1_000_100], other=[50_000, 50_100])
        reissue(item)
        r = study.run(d)
        self.assertEqual(r["signals"]["materials"]["interval"], [999, 1000])
        self.assertEqual(r["status"], "open")
        item["values"]["closing"] = [2_000_000, 2_000_000]
        reissue(item)
        self.assertEqual(study.run(d)["signals"]["materials"]["why"], "negative-material-balance")
        d = op.example()
        d["records"] = [selected(d, "yield")]
        d["records"][0]["values"]["goodBps"] = [0, 0]
        reissue(d["records"][0])
        self.assertEqual(study.run(d)["status"], "conflict")

    def test_bad_shape_rejected_as_invalid_input(self):
        for key, val in (("meter", [True, 100]), ("meter", ["0", "1"]), ("meter", [1, 0]),
                         ("meter", [-1, 0]), ("meter", [1.5, 2]), ("meter", [0, 10**12+1]),
                         ("meter", []), ("meter", None), ("start", "2026-02-29"),
                         ("known", "2026-01-01"), ("known", "20261212"), ("roots", ["A", "A"]),
                         ("family", "fee"), ("issuer", "UNKNOWN"), ("review", {}), ("id", "OBS-YIELD")):
            with self.subTest(key=key, val=val):
                d = op.example()
                row = selected(d)
                (row["values"] if key == "meter" else row)[key] = val
                with self.assertRaises(ValueError):
                    study.run(d)
        d = op.example()
        d["records"].append(deepcopy(d["records"][0]))
        with self.assertRaises(ValueError):
            study.run(d)
        for bad in (None, {}, op.example() | {"authority": True}, op.example() | {"version": "operations/2"}):
            with self.assertRaises(ValueError):
                study.run(bad)
        with self.assertRaises(ValueError):
            wire.decode('{"version":"operations/1","version":"operations/1"}')
