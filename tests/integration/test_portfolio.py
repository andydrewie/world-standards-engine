"""Preserve exact evidence, historical identity and execution across the Taiwan 20 interface."""
from copy import deepcopy
from decimal import Decimal
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from wse import portfolio
from wse.portfolio_brief import brief
from wse.records import ROOT, canonical, decode_json, digest, index_unique

EXAMPLE = "2330-tool-review"
BINDING = {"entity": "22099131", "scope": EXAMPLE, "period": "2027-01-15", "unit": "truth"}


def record(state="yes", recorded="2026-12-12", **overrides):
    return {**BINDING, "recorded": recorded, "state": state, **overrides}


def stream(*records, knowledge="2026-12-12", **params):
    return portfolio.assess({"id": EXAMPLE, "knowledge": knowledge, "records": list(records), **params})


class PortfolioIntakeTests(unittest.TestCase):
    def test_exact_comparisons_at_and_around_a_scaled_limit(self):
        # 799, 800 and 801 at 1% straddle an exact 8-unit benchmark.
        truth = {"lt": ("yes", "no", "no"), "le": ("yes", "yes", "no"), "eq": ("no", "yes", "no"),
                 "ge": ("no", "yes", "yes"), "gt": ("no", "no", "yes")}
        obs = {"scope": "group", "period": "2025", "unit": "TWD", "asOf": "2026-12-12"}
        issuer = {"businessId": BINDING["entity"]}
        for op, states in truth.items():
            for n, state in enumerate(states):
                with self.subTest(op=op, value=799+n):
                    screen = {"threshold": "8", "scale": "0.01", "op": op}
                    request = {"knowledge": "2026-12-12", "challenge": "none"}
                    result = portfolio.public_test(screen, {**obs, "value": str(799+n)}, issuer, request)
                    self.assertEqual(result["state"], state)
                    self.assertEqual(Decimal(result["scaled"]), Decimal(("7.99", "8", "8.01")[n]))
        for bad in (1, 1.0, True, "1.2e4", "-Inf", "NaN", "8,000", "0" * 37):
            with self.subTest(value=bad), self.assertRaises(ValueError):
                portfolio.number(bad)

    def test_record_order_cutoff_withdrawal_and_reinstatement(self):
        earlier = record("yes")
        disputed = record("conflict", "2026-12-15")
        withdrawn = record("withdrawn", "2026-12-16")
        replacement = record("no", "2026-12-20")
        events = [replacement, disputed, earlier, withdrawn]
        head = stream(*events)
        self.assertEqual(head, stream(earlier))
        self.assertEqual(head["request"]["records"], [earlier])
        self.assertEqual(head["control"]["state"], "yes")
        self.assertEqual(stream(*events, knowledge="2026-12-15")["control"]["state"], "conflict")
        for day in ("2026-12-16", "2026-12-19"):
            result = stream(*events, knowledge=day)
            self.assertEqual(result["control"]["state"], "unknown")
            self.assertEqual(result["control"]["fit"], "withdrawn")
            self.assertNotIn("proposal", result["recommendation"]["eligibleIds"])
        self.assertEqual(stream(*events, knowledge="2026-12-20")["control"]["state"], "no")
        self.assertEqual(stream(*reversed(events)), head)

    def test_wrong_scope_replacement_never_resurrects_a_prior_positive(self):
        empty = stream()
        self.assertEqual(empty["control"]["fit"], "missing")
        self.assertNotIn("proposal", empty["recommendation"]["eligibleIds"])
        for field, wrong in (("scope", "2330-spares"), ("entity", "00000001"),
                             ("period", "2027-01-14"), ("unit", "TWD")):
            with self.subTest(field=field):
                later = record(recorded="2026-12-13", **{field: wrong})
                result = stream(record(), later, knowledge="2026-12-13")
                self.assertEqual(result["control"]["fit"], "wrong-" + field)
                self.assertEqual(result["control"]["state"], "unknown")
                self.assertNotIn("proposal", result["recommendation"]["eligibleIds"])
                self.assertEqual(result["control"]["presented"], later)

    def test_malformed_streams_stop_before_execution(self):
        missing = [{k: v for k, v in record().items() if k != dropped} for dropped in record()]
        invalid = [[r] for r in (*missing, record(state="signed"), record(scope=""), record(extra="ignored"),
                                  record(period="2026-02-29"), record(recorded="December"), record(entity=123))]
        invalid.extend([[record(), record("no")], [record()] * 61])
        with patch.object(portfolio, "evaluate", side_effect=AssertionError("Invalid evidence reached Lean")):
            for events in invalid:
                with self.subTest(events=events), self.assertRaises(ValueError):
                    stream(*events)
            with self.assertRaises(ValueError):
                stream(record(), challenge="yes")
            for request in ({}, {"id": "../2330"}, {"id": EXAMPLE, "status": "ready"},
                            {"id": EXAMPLE, "records": None}, {"id": EXAMPLE, "knowledge": "20261215"}):
                with self.subTest(request=request), self.assertRaises(ValueError):
                    portfolio.assess(request)

    def test_drift_in_public_or_decision_package_is_contained_and_recoverable(self):
        wanted = portfolio.assess({"id": EXAMPLE})
        with TemporaryDirectory() as directory:
            base = Path(directory)
            for relative in ("public/2330.json", "issuers/2330.json", "pins.json"):
                (base / relative).parent.mkdir(exist_ok=True)
                shutil.copyfile(portfolio.BASE / relative, base / relative)
            for relative in ("public/2330.json", "issuers/2330.json"):
                path = base / relative
                original = path.read_bytes()
                modified = decode_json(original)
                if relative.startswith("public"):
                    modified["businessId"] = "00000001"
                else:
                    modified["packages"] = [d for d in modified["packages"] if d["id"] != EXAMPLE]
                path.write_bytes(canonical(modified))
                with patch.object(portfolio, "evaluate", side_effect=AssertionError("Stale input reached Lean")):
                    with self.assertRaisesRegex(ValueError, "suspended"):
                        portfolio.assess({"id": EXAMPLE}, base)
                path.write_bytes(original)
                self.assertEqual(portfolio.assess({"id": EXAMPLE}, base), wanted)

    def test_future_publication_is_unavailable_even_on_a_valid_current_record(self):
        screen = {"threshold": "1", "op": "ge"}
        metric = {"value": "10", "asOf": "2026-12-14", "period": "2025", "scope": "group", "unit": "TWD"}
        issuer = {"businessId": "22099131"}
        req = {"knowledge": "2026-12-13", "challenge": "none"}
        earlier = portfolio.public_test(screen, metric, issuer, req)
        self.assertEqual((earlier["fit"], earlier["state"], earlier["scaled"]), ("not-yet-known", "unknown", None))
        later = portfolio.public_test(screen, metric, issuer, {**req, "knowledge": "2026-12-14"})
        self.assertEqual((later["fit"], later["state"], later["scaled"]), ("matched", "yes", "10"))

    def test_exact_serialized_lean_input_and_status_across_both_languages(self):
        with patch.object(portfolio, "evaluate", wraps=portfolio.evaluate) as sent:
            result = decode_json(canonical(stream(record("conflict"))))
        sent.assert_called_once()
        basis = {k: result[k] for k in ("mapping", "case", "request", "tests", "control")}
        self.assertEqual("TW-" + digest(canonical(basis)), result["decisionId"])
        payload = sent.call_args.args[0]
        self.assertEqual(portfolio.wire(deepcopy(basis)), payload)
        self.assertEqual(payload["decisionId"], result["decisionId"])
        plans = index_unique(payload["alternatives"], "alternative")
        self.assertEqual(plans["proposal"]["facts"]["control"], "conflict")
        self.assertEqual(plans["fallback"]["facts"]["commit"], "no")
        self.assertEqual(payload["coverageGaps"], [])
        raw = canonical(payload)
        self.assertEqual(digest(raw), result["execution"]["inputSha256"])
        binary = Path(os.environ.get("WSE_LEAN_BIN", ROOT / ".lake/build/bin/wse-eval")).resolve()
        self.assertEqual(digest(binary.read_bytes()), result["execution"]["binarySha256"])
        replay = subprocess.run([binary], input=raw, capture_output=True, timeout=15, check=True)
        decoded = decode_json(replay.stdout)
        self.assertEqual({k: result[k] for k in decoded}, decoded)
        self.assertEqual(decoded["status"], "review-required")
        for i, (language, label) in enumerate((("en", "Review required"), ("zh-Hant", "待複核"))):
            doc = brief(result, language)
            self.assertIn(label, doc.splitlines()[2])
            self.assertIn(result["decisionId"], doc)
            self.assertIn(result["execution"]["inputSha256"], doc)
            for key in ("title", "proposal", "fallback", "control", "assumptions", "limit"):
                self.assertIn(result["case"]["decision"][key][i], doc)
            for source in result["case"]["observations"]:
                self.assertIn(source["url"], doc)
                self.assertIn(source["sha256"], doc)

    def test_failed_execution_cannot_vanish_from_the_benchmark(self):
        from tests.benchmark.portfolio import checked_lock, run_package, reject

        locked = checked_lock()
        package = locked["packages"][0]

        def unavailable(request):
            raise TimeoutError("Synthetic evaluator outage")

        rows = run_package(unavailable, package, locked["controls"])
        self.assertEqual(len(rows), 20)
        self.assertEqual(len({row["id"] for row in rows}), 20)
        self.assertTrue(all(row["errors"] and not row["exactReplay"] for row in rows))
        self.assertTrue(reject(unavailable, package, locked["invalid"][0])["errors"])

    def test_changing_the_expected_status_or_population_breaks_the_lock(self):
        from tests.benchmark import portfolio as benchmark

        with TemporaryDirectory() as directory:
            stage = Path(directory)
            for name in ("benchmark-design-v1.json", "benchmark-v1.json", "contract.md"):
                shutil.copyfile(benchmark.RESEARCH / name, stage / name)
            target = stage / "benchmark-v1.json"
            with patch.object(benchmark, "RESEARCH", stage):
                frozen = benchmark.checked_lock()
                for change in ("claim", "package", "challenge", "severity"):
                    edited = deepcopy(frozen)
                    if change == "claim":
                        edited["packages"][0]["results"]["initial"]["status"] = "unsupported"
                    elif change == "package":
                        edited["packages"].pop()
                    elif change == "challenge":
                        edited["controls"].pop()
                    else:
                        edited["severity"] = "minor"
                    target.write_bytes(canonical(edited))
                    with self.subTest(change=change), self.assertRaisesRegex(ValueError, "frozen"):
                        benchmark.checked_lock()
