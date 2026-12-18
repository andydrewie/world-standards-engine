"""Independent custody regressions and a closed synthetic EPCIS profile."""
from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys
import unittest
from unittest.mock import patch

from research.commerce.trace import admission, followup, probes
from research.commerce.trace.fixtures import IDS, NAMES, fixture
from wse.commerce import compare, evaluate
from wse.commerce.epcis import Delivery, EXAMPLES, SCHEMAS, demonstration, project
from wse.commerce.examples import example, observation
from wse.commerce.wire import canonical, decode, sha


ROOT = Path(__file__).resolve().parents[2]
TRACE = ROOT / "research/commerce/trace"
EXPECT = decode((TRACE / "expectations.json").read_bytes())


def changed(delivery, edit, index=0):
    doc = decode(delivery.raw)
    edit(doc["epcisBody"]["eventList"][index])
    return replace(delivery, raw=canonical(doc))


def one(out, check):
    return next(r for r in out["checks"] if r["id"] == check)


class StagingReview(unittest.TestCase):
    def setUp(self):
        self.packet = decode((ROOT / "cases/commerce/export.json").read_bytes())
        self.docs = demonstration()

    def reviewed(self, docs, packet=None):
        source = packet or self.packet
        before = deepcopy(source)
        projected = project(source, docs)
        self.assertEqual(before, source)
        current = projected["packet"]
        self.assertEqual(source["evidence"], current["evidence"])
        self.assertEqual(source["proposal"], current["proposal"])
        result = evaluate(current)
        self.assertEqual(projected["trace"]["requestSha256"], result["requestSha256"])
        self.assertEqual(result["permissions"], EXPECT["authority"])
        return result

    def test_full_evaluator_all_examples(self):
        self.assertEqual(set(EXAMPLES), EXPECT["expected"].keys())
        for name, expected in EXPECT["expected"].items():
            with self.subTest(name=name):
                result = self.reviewed(demonstration(name))
                self.assertEqual([result["handoff"], one(result, "custody")["state"],
                                  one(result, "custody-chain")["reason"]], expected)
        baseline = project(self.packet, self.docs)
        self.assertEqual(baseline["packet"], self.packet)
        self.assertEqual(evaluate(baseline["packet"]), evaluate(self.packet))
        self.assertEqual(baseline["trace"]["activeEventIDs"], sorted(IDS[:3]))
        self.assertIsNone(baseline["trace"]["publisherSchemaSha256"])

    def test_correction_uses_receipt_not_declaration_or_repository_time(self):
        batch = demonstration("corrected")
        prior = dict(self.packet, asOf="2026-12-13")
        later = dict(self.packet, asOf="2026-12-14")
        original, after = project(prior, batch), project(later, batch)
        self.assertEqual(original, project(prior, self.docs))
        self.assertEqual(original, project(prior, self.docs + [Delivery(b"?", "2026-12-14")]))
        self.assertEqual(after, project(later, list(reversed(batch))))
        self.assertEqual([r["status"] for r in after["trace"]["history"]],
                         ["reported-scan"] * 3 + ["corrected", "reported-scan"])
        last = after["packet"]["custody"]["events"][-1]
        self.assertEqual((last["observedOn"], last["recordedOn"]), ("2026-11-13", "2026-12-14"))
        self.assertEqual(after["trace"]["activeEventIDs"], sorted([IDS[0], IDS[1], IDS[3]]))
        delta = compare(original["packet"], after["packet"])
        self.assertEqual({c["id"] for c in delta["reconsidered"]}, {"custody", "custody-chain"})
        self.assertIn("license", delta["retainedSupport"])
        self.assertEqual(delta["current"]["handoff"], "hold-proposal")
        self.assertEqual(delta["previous"]["handoff"], "human-review")
        self.assertEqual(original, project(prior, batch))

    def test_even_a_corrected_good_seal_requires_fresh_attestation(self):
        batch = demonstration("corrected")
        amended = changed(batch[-1], lambda e: e.update({"ex:seal": "SEAL-8"}), 1)
        result = self.reviewed(self.docs + [amended])
        self.assertEqual(one(result, "custody-chain")["state"], "supported")
        self.assertEqual(one(result, "custody")["reason"], "changed-link")
        self.assertEqual(result["handoff"], "seek-evidence")

    def test_fixture_bytes_are_the_ones_checked_by_the_publisher_schema(self):
        receipts = decode((TRACE / "validation.json").read_bytes())["tests"]
        pins = {entry["schemaSha256"]: entry["release"] for entry in receipts}
        self.assertEqual(pins, SCHEMAS)
        for row in receipts:
            self.assertEqual(set(NAMES), row["positiveDocuments"].keys())
            for name, receipt in row["positiveDocuments"].items():
                self.assertEqual(sha256(fixture(name)).hexdigest(), receipt["sha256"])

    def test_non_material_order_changed_bytes_and_semantic_drift(self):
        receipt = self.docs[-1]
        other_order = changed(receipt, lambda e: e["epcList"].reverse())
        baseline = project(self.packet, self.docs)
        reordered = project(self.packet, self.docs[:-1] + [other_order])
        self.assertEqual(baseline["packet"], reordered["packet"])
        left, right = (p["trace"]["history"][-1] for p in (baseline, reordered))
        self.assertEqual(left["normalizedSha256"], right["normalizedSha256"])
        self.assertNotEqual(left["rawSha256"], right["rawSha256"])
        with self.assertRaisesRegex(ValueError, "byte reference"):
            project(self.packet, [replace(other_order, expected_sha256=sha256(receipt.raw).hexdigest())])
        for delta in (
            changed(receipt, lambda e: e.update(eventTime="2026-11-13T15:30:01Z")),
            changed(receipt, lambda e: e.update(eventTimeZoneOffset="-04:00")),
            changed(receipt, lambda e: e.update(recordTime="2026-11-13T15:45:01Z")),
            replace(receipt, received_on="2026-11-14"),
        ):
            result = self.reviewed(self.docs[:-1] + [delta])
            self.assertEqual(result["handoff"], "seek-evidence")
            self.assertEqual(one(result, "custody-chain")["state"], "supported")
            self.assertEqual(one(result, "custody")["reason"], "changed-link")

    def test_stock_continuity_beyond_min_max(self):
        missing = changed(self.docs[-1], lambda e: e["epcList"].pop(317))
        projection = project(self.packet, self.docs[:-1] + [missing])
        last = projection["packet"]["custody"]["events"][-1]
        self.assertEqual((last["serialFirst"], last["serialLast"], last["quantity"]), (30101, 30900, 799))
        self.assertEqual(projection["trace"]["history"][-1]["interiorGaps"], 1)
        wrong_range = changed(self.docs[-1], lambda e: e["epcList"].__setitem__(
            0, e["epcList"][0].replace("30101", "30901")))
        wrong_lot = changed(self.docs[-1], lambda e: e.update(
            epcList=[v.replace("LOT-08", "LOT-09") for v in e["epcList"]]))
        wrong_product = changed(self.docs[-1], lambda e: e.update(
            epcList=[v.replace("AC-8", "AC-9") for v in e["epcList"]]))
        for item, reason in ((missing, "wrong-goods"), (wrong_range, "wrong-serials"),
                             (wrong_lot, "wrong-goods"), (wrong_product, "wrong-goods")):
            out = self.reviewed(self.docs[:-1] + [item])
            self.assertEqual(out["handoff"], "hold-proposal")
            self.assertIn(reason, one(out, "custody-chain")["issues"])

    def test_existing_claims_and_authority_are_separate(self):
        for reason, changes in (
            ("dependent", {"origin": observation(self.packet, "custody", "claimant")["origin"]}),
            ("withdrawn", {"withdrawnOn": "2026-12-14"}), ("restricted", {"access": "private"}),
            ("wrong-method", {"method": "ledger"}), ("not-fact", {"kind": "declaration"}),
        ):
            with self.subTest(reason=reason):
                candidate = deepcopy(self.packet)
                observation(candidate, "custody").update(changes)
                result = self.reviewed(self.docs, candidate)
                self.assertEqual(result["handoff"], "seek-evidence")
                self.assertEqual(one(result, "custody")["reason"], reason)
        no_ledger = deepcopy(self.packet)
        no_ledger["evidence"] = [r for r in no_ledger["evidence"] if r["link"] != "custody"]
        self.assertEqual(self.reviewed(self.docs, no_ledger)["handoff"], "seek-evidence")
        self.assertEqual(self.reviewed([], self.packet)["handoff"], "seek-evidence")

    def test_no_silent_erasure_or_new_inventory(self):
        current = deepcopy(self.packet)
        current["custody"]["events"][1]["seal"] = "OTHER"
        with self.assertRaisesRegex(ValueError, "original stock"):
            project(current, self.docs)
        missing = dict(self.packet, custody=None)
        self.assertIsNone(project(missing, self.docs)["packet"]["custody"])
        self.assertEqual(self.reviewed(self.docs, missing)["handoff"], "seek-evidence")
        header = deepcopy(self.packet)
        header["custody"]["events"] = []
        self.assertEqual(project(header, self.docs)["packet"], self.packet)
        with self.assertRaises(ValueError):
            project(example("advance"), self.docs)

    def test_statement_and_private_do_not_silently_clear_or_close(self):
        # Supplement a complete file with an unreadable item. Its bytes are
        # deliberately invalid and must never be parsed or fingerprinted.
        hidden = Delivery(b"not a document", "2026-12-09", "private")
        for kind in ("export", "inventory", "po"):
            p = example(kind)
            report = project(p, self.docs + [hidden])
            self.assertEqual(report, project(p, self.docs + [replace(hidden, raw=b"other")]))
            expected = {"custody", "warehouse"} if kind == "inventory" else {"custody"}
            self.assertEqual(report["trace"]["suspendedLinks"].keys(), expected)
            self.assertEqual(report["packet"]["custody"], p["custody"])
            self.assertEqual(self.reviewed(self.docs + [hidden], p)["handoff"], "seek-evidence")
            observation(p, "custody")["value"] = False
            self.assertEqual(self.reviewed(self.docs + [hidden], p)["handoff"], "hold-proposal")
        report = admission.rerun()
        self.assertEqual(report["with"]["handoff"], report["without"]["handoff"])
        self.assertEqual(report["with"]["handoff"], "hold-proposal")
        self.assertEqual(report["with"]["reasons"]["custody-chain"], "other-custodian")
        inventory = self.reviewed(demonstration("corrected"), example("inventory"))
        self.assertEqual(inventory["handoff"], "hold-proposal")
        self.assertIn("security-limit", inventory["open"])

    def test_no_network_or_unreviewed_contexts(self):
        raw = self.docs[2].raw
        overrides = (
            raw.replace(b"ref.gs1.org", b"remote.example.net"),
            raw.replace(b"ex:seal", b"ex:other"),
            raw.replace(b'"action":', b'"action":"ADD","action":'),
            raw.replace(b'"ex:basis"', b'"@context":"https://other.example.org","ex:basis"'),
        )
        with patch("socket.socket", side_effect=AssertionError("unexpected network")):
            project(self.packet, self.docs)
            for value in overrides:
                with self.assertRaises(ValueError):
                    project(self.packet, [replace(self.docs[-1], raw=value)])
            with self.assertRaisesRegex(ValueError, "unrecognized GS1 schema"):
                project(self.packet, self.docs, schema_bytes=b'{"$ref":"https://other.example.org"}')

    def test_malformed_and_unsupported_profile(self):
        edits = {
            "wrong-type": lambda e: e.update(type="AggregationEvent"),
            "action": lambda e: e.update(action="ADD"),
            "wrong-basis": lambda e: e.update({"ex:basis": "predicted"}),
            "opaque-class": lambda e: e.update(quantityList=[]),
            "bad-holder": lambda e: e["destinationList"][0].update(destination=e["sourceList"][0]["source"]),
            "owning-party": lambda e: e["sourceList"][0].update(type="owning_party"),
            "extra-endpoint": lambda e: e["sourceList"].append(e["sourceList"][0]),
            "missing-endpoint": lambda e: e.pop("sourceList"),
            "date": lambda e: e.update(eventTime="2026-02-30T01:00:00Z"),
            "wrong-zone": lambda e: e.update(eventTimeZoneOffset="+14:01"),
            "unknown-zone": lambda e: e.update(eventTimeZoneOffset="-00:00"),
            "future-observation": lambda e: e.update(eventTime="2026-12-20T00:00:00Z"),
            "future-repository": lambda e: e.update(recordTime="2026-12-20T00:00:00Z"),
            "mixed-lot": lambda e: e["epcList"].__setitem__(40, e["epcList"][40].replace("08", "09", 1)),
            "duplicate": lambda e: e["epcList"].__setitem__(128, e["epcList"][129]),
            "leading-zero": lambda e: e["epcList"].__setitem__(0, e["epcList"][0].replace("30101", "030101")),
            "empty": lambda e: e.update(epcList=[]),
            "encoded": lambda e: e["epcList"].__setitem__(0, e["epcList"][0].replace("~", "%7E")),
            "fake-gs1": lambda e: e.update(epcList=["urn:epc:id:sgtin:0000001.012345.30101"]),
            "fake-id": lambda e: e.update(eventID="local-3"),
        }
        for name, edit in edits.items():
            with self.subTest(name=name), self.assertRaises(ValueError):
                project(self.packet, [changed(self.docs[-1], edit)])
        for batch in ([self.docs[0]] * 2, [replace(self.docs[-1], received_on="2026-11-12")],
                      [replace(self.docs[-1], access="unknown")], [self.docs[0]] * 65):
            with self.assertRaises(ValueError):
                project(self.packet, batch)
        with self.assertRaisesRegex(ValueError, "post-action"):
            project(dict(self.packet, asOf="2026-12-16"), self.docs + [Delivery(b"?", "2026-12-16")])

    def test_mismatched_corrections_and_duplicate_identity(self):
        correction = demonstration("corrected")[-1]
        cases = [
            changed(correction, lambda e: e.update({"ex:seal": "SEAL-2"})),
            changed(correction, lambda e: e["errorDeclaration"].update(correctiveEventIDs=[IDS[0]])),
            changed(correction, lambda e: e["errorDeclaration"].update(reason="did_not_occur")),
            changed(correction, lambda e: e["errorDeclaration"].update(declarationTime="2026-10-10T12:00:00Z")),
            changed(correction, lambda e: e["errorDeclaration"].update(declarationTime="2026-12-12T12:00:00Z")),
            changed(correction, lambda e: e.update({"ex:basis": "statement"}), 1),
            changed(correction, lambda e: e.update(eventID=IDS[2]), 1),
            changed(correction, lambda e: e.update(eventTime="2026-11-12T12:00:00Z"), 1),
            changed(demonstration("withdrawn")[-1],
                    lambda e: e["errorDeclaration"].update(correctiveEventIDs=[IDS[0]])),
        ]
        for index, item in enumerate(cases):
            with self.subTest(case=index), self.assertRaises(ValueError):
                project(self.packet, self.docs + [item])
        with self.assertRaises(ValueError):
            project(self.packet, [correction])
        with self.assertRaises(ValueError):
            project(self.packet, self.docs + [correction, correction])

    def test_seven_independent_regressions(self):
        before = decode((TRACE / "599a2b7.json").read_bytes())["results"]
        historic = decode((TRACE / "70a18e8.json").read_bytes())
        for name, finding in probes.replay()["results"].items():
            self.assertEqual(finding["inputSha256"], before[name]["inputSha256"])
            self.assertEqual(finding["handoff"], "seek-evidence", name)
            self.assertEqual(finding["permissions"], EXPECT["authority"])
        for name, finding in followup.rerun().items():
            self.assertEqual(finding["inputSha256"], historic[name]["inputSha256"])
            self.assertEqual(finding["handoff"], "hold-proposal", name)
            self.assertEqual(finding["permissions"], EXPECT["authority"])

    def test_offline_cli_direct_and_callable_agree(self):
        args = [sys.executable, "-m", "wse.commerce.epcis", "--example", "corrected"]
        output = subprocess.run(args, cwd=ROOT, check=True, capture_output=True)
        self.assertFalse(output.stderr)
        data = json.loads(output.stdout)
        prepared = project(self.packet, demonstration("corrected"))
        self.assertEqual(data["trace"]["requestSha256"], sha(prepared["packet"]))
        self.assertEqual(data["result"], evaluate(prepared["packet"]))


if __name__ == "__main__":
    unittest.main()
