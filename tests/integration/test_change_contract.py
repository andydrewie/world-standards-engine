"""Check the ECO-17 public record independently of the decision oracle."""

from copy import deepcopy
from io import BytesIO
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from jsonschema import Draft202012Validator, FormatChecker

from adapters import xbrl
from wse import change, change_inputs
from wse.change_export import brief, xbrl_zip
from wse.records import ROOT, canonical, decode_json, digest, index_unique, load


class ChangeContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        contract = load(ROOT / "schemas/change-assessment-v1.json")
        Draft202012Validator.check_schema(contract)
        cls.validator = Draft202012Validator(contract, format_checker=FormatChecker())
        cls.pins = load(ROOT / "cases/change/pins.json")
        cls.intake = change.assess({})
        cls.later = change.assess({"company": "tsmc", "knowledge": "2026-12-18"})

    def test_exported_contract_preserves_coverage_and_missing_evidence(self):
        site = change.assess({"knowledge": "2026-12-15", "scope": "site"})
        tie = change.assess({"knowledge": "2026-12-15", "premium": 60000})
        missing = change.assess({"approval": "missing", "firmware": "missing"})
        for result in (self.intake, self.later, site, tie, missing):
            self.validator.validate(decode_json(canonical(result)))
        for result, path, value in (
            (site, ("coverageGaps",), []),
            (tie, ("recommendation", "alternativeId"), "switch"),
            (missing, ("options", "switch", "evidence", 0, "sha256"), "0" * 64),
            (self.later, ("options", "backup", "facts", "digest"), "verified"),
            (self.intake, ("alternatives", 0, "id"), self.intake["alternatives"][1]["id"]),
            (self.intake, ("provenance", "execution", "inputSha256"), "unavailable"),
        ):
            with self.subTest(field=path):
                broken = deepcopy(result)
                parent = broken
                for field in path[:-1]:
                    parent = parent[field]
                parent[path[-1]] = value
                self.assertFalse(self.validator.is_valid(broken))

    def test_finding_to_interpretation_and_pinned_public_or_synthetic_source(self):
        records = [load(ROOT / f"research/enterprise/{name}.json") for name in ("safety", "buyers")]
        terms = load(ROOT / "cases/change/terms.json")
        trace = self.later["provenance"]
        sources, readings = trace["sources"], trace["interpretations"]
        public = index_unique((src for doc in records for src in doc["sources"]), "public source")
        self.assertEqual(set(sources), {*public, terms["id"]})
        for key, original in public.items():
            self.assertEqual(sources[key], {**original, "content": {"sha256": original["sha256"]}})
            if "companyRecord" in original:
                issuer = index_unique(load(ROOT / original["companyRecord"])["sources"], "issuer")
                self.assertEqual(issuer[key]["content"]["sha256"], original["sha256"])
                self.assertEqual(issuer[key]["url"], original["url"])
            else:
                for article in original["provisions"]:
                    self.assertEqual(digest(article["text"].encode()), article["sha256"])
        self.assertEqual(sources[terms["id"]], terms)
        for item in terms["provisions"]:
            reading = readings["trial." + item["article"]]
            self.assertEqual(reading["sourceIds"], [terms["id"]])
            self.assertEqual(reading["review"]["status"], "hypothetical")
            self.assertEqual((reading["proposition"], reading["propositionZh"]), (item["text"], item["textZh"]))
        for doc in records:
            for original in doc["interpretations"]:
                if original.get("kind") != "context-only":
                    reading = readings[original["id"]]
                    self.assertEqual({k: reading[k] for k in original}, original)
        for reading in readings.values():
            self.assertEqual(reading["sourceRefs"], [
                {"sourceId": k, "sourceVersion": sources[k]["version"]} for k in reading["sourceIds"]
            ])
        for result in (self.intake, self.later):
            for plan in result["alternatives"]:
                facts = result["options"][plan["id"]]["facts"]
                self.assertCountEqual((f["ruleId"] for f in plan["findings"]), trace["rules"].keys())
                for finding in plan["findings"]:
                    rule = trace["rules"][finding["ruleId"]]
                    self.assertEqual(finding["interpretationId"], readings[rule["interpretationId"]]["id"])
                    self.assertTrue(set(rule["factKeys"]) <= facts.keys())

    def test_reconstruct_snapshot_and_replay_exact_lean_input(self):
        # Recover array order from the pinned source packages, even after JSON object keys are sorted.
        with patch.object(change, "evaluate", wraps=change.evaluate) as evaluate:
            result = decode_json(canonical(change.assess({"knowledge": "2026-12-15", "scope": "site"})))
        trace = result["provenance"]
        docs = [load(ROOT / f"research/enterprise/{name}.json") for name in ("safety", "buyers")]
        terms = load(ROOT / "cases/change/terms.json")
        source_ids = [s["id"] for doc in docs for s in doc["sources"]] + [terms["id"]]
        reading_ids = [r["id"] for doc in docs for r in doc["interpretations"] if r.get("kind") != "context-only"]
        reading_ids.extend("trial." + t["article"] for t in terms["provisions"])
        rule_ids = [r["id"] for r in load(ROOT / "cases/change/rules.json")]
        basis = {k: result[k] for k in (
            "request", "options", "omissions", "assumptions", "mappingVersion", "facility", "assumptionsZh", "omissionsZh"
        )}
        basis["package"] = {
            "sources": [trace["sources"][k] for k in source_ids],
            "interpretations": [trace["interpretations"][k] for k in reading_ids],
            "rules": [trace["rules"][k] for k in rule_ids],
        }
        self.assertEqual(digest(canonical(basis)), trace["snapshotSha256"])
        self.assertEqual(result["decisionId"], "ECO-17-" + trace["snapshotSha256"])
        evaluate.assert_called_once()
        payload = evaluate.call_args.args[0]
        self.assertEqual(payload["decisionId"], result["decisionId"])
        self.assertEqual(payload["rules"], basis["package"]["rules"])
        for plan in payload["alternatives"]:
            option = result["options"][plan["id"]]
            self.assertEqual(plan, {k: option[k] for k in ("id", "label", "facts", "costs")})
        wire = canonical(payload)
        executable = Path(os.environ.get("WSE_LEAN_BIN", ROOT / ".lake/build/bin/wse-eval")).resolve()
        execution = trace["execution"]
        self.assertEqual(digest(wire), execution["inputSha256"])
        self.assertEqual(digest(executable.read_bytes()), execution["binarySha256"])
        raw = subprocess.run([executable], input=wire, capture_output=True, check=True, timeout=15)
        replay = decode_json(raw.stdout)
        self.assertEqual({k: result[k] for k in replay}, replay)

    def test_bilingual_briefs_keep_outcomes_evidence_and_replay_keys(self):
        for result, en, zh in ((self.intake, "Review required", "待複核"), (self.later, "Blocked", "受阻")):
            trace = result["provenance"]
            for lang, expected, text in (("en", en, "proposition"), ("zh-Hant", zh, "propositionZh")):
                document = brief(decode_json(canonical(result)), lang)
                self.assertIn(expected, document.splitlines()[2])
                self.assertIn(canonical(result["request"]).decode(), document)
                self.assertIn(result["decisionId"], document)
                for key in ("inputSha256", "binarySha256"):
                    self.assertIn(trace["execution"][key], document)
                for reading in trace["interpretations"].values():
                    self.assertIn(reading[text], document)
                    for ref in reading["sourceRefs"]:
                        self.assertIn(trace["sources"][ref["sourceId"]]["url"], document)
                for option in result["options"].values():
                    self.assertIn(f"NT${option['costTwd']:,}", document)
                    for evidence in option["evidence"]:
                        self.assertIn(evidence["sha256"], document)
                        self.assertEqual(evidence["sha256"], self.pins["bytes"][evidence["path"]])

    def test_same_status_different_snapshot_is_a_different_xbrl_report(self):
        # A changed R2 quote can leave status and the rule count unchanged.
        other = change.assess({"premium": 1})
        self.assertEqual(other["status"], self.intake["status"])
        self.assertNotEqual(other["decisionId"], self.intake["decisionId"])
        for result in (self.intake, other):
            archive = xbrl_zip(result)
            self.assertEqual(archive, xbrl_zip(change.assess(result["request"])))
            with ZipFile(BytesIO(archive)) as package, TemporaryDirectory() as directory:
                self.assertCountEqual(package.namelist(), ["assessment.json", "validation.json", *xbrl.TAXONOMY_FILES])
                receipt = decode_json(package.read("validation.json"))
                for name in xbrl.TAXONOMY_FILES:
                    self.assertEqual(digest(package.read(name)), self.pins["bytes"]["adapters/xbrl/taxonomy/" + name])
                report = Path(directory) / "assessment.json"
                report.write_bytes(package.read("assessment.json"))
                replay = xbrl.read_report(report)
            self.assertEqual(receipt, replay["validation"])
            self.assertEqual(receipt["reportDigest"], replay["reportDigest"])
            self.assertEqual({f["factId"]: f["value"] for f in replay["assertions"]},
                             {"assessmentStatus": result["status"], "assessedRuleCount": "12"})
            for fact in replay["assertions"]:
                self.assertEqual(fact["entity"], result["reportingEntity"])
                self.assertEqual(fact["period"], result["actionDate"] + "T00:00:00")
                self.assertEqual(fact["lexicalDimensions"]["wse:DecisionAxis"], result["decisionId"])

    def test_damaged_unselected_option_stops_ranking_before_lean(self):
        # Preserve relative paths so undamaged reports continue to use the original pins.
        with TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = shutil.copytree(change_inputs.DIRECTORY, root / "cases/change/evidence")
            report = fixture / "estimate-backup.json"
            with (patch.multiple(change_inputs, ROOT=root, DIRECTORY=fixture),
                  patch.object(change, "evaluate", side_effect=AssertionError("Partial data reached Lean"))):
                report.unlink()
                with self.assertRaisesRegex(ValueError, "incomplete"):
                    change.assess({})
                report.write_bytes(b'{"facts":')
                with self.assertRaises(xbrl.XbrlValidationError):
                    change.assess({})
                # A locally consistent replacement report and sidecar still lack the reviewed digest.
                original = load(ROOT / "cases/change/evidence/estimate-backup.json")
                original["facts"]["umc-B1"]["value"] = "1"
                report.write_bytes(canonical(original))
                sidecar = fixture / "estimate-scope.json"
                scope = load(sidecar)
                scope["options"]["backup"]["reportSha256"] = digest(report.read_bytes())
                sidecar.write_bytes(canonical(scope))
                with self.assertRaisesRegex(ValueError, "Suspended ECO-17 evidence"):
                    change.assess({})
