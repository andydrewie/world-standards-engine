"""The CLI and both worksheet languages must preserve the actual source context."""

import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from wse.atlas import assess, catalog, dispatch
from wse.records import ROOT, canonical, digest, load


class EvidenceContext(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.order = Path(tmp.name) / "order.json"
        self.csv = Path(tmp.name) / "review.csv"
        self.catalog = catalog()
        sample = load(ROOT / "research/atlas/supplier.json")
        self.key = "iaf-certsearch-scope.site"
        self.base = {**sample, "records": [r for r in sample["records"] if r["lane"] == "scope"]}
        self.order.write_text(json.dumps(self.base), encoding="utf-8")
        self.north = next(r for r in sample["records"] if r["site"] == "North plant")
        self.values = dict(State="yes", Recorded=self.north["recorded"],
                           Reviewer=self.north["reviewer"], Reference=self.north["ref"])

    def cli(self, *args, lane="evidence"):
        v = self.values
        return dispatch(["record", str(self.order), "--key", self.key, "--lane", lane,
                         "--state", v["State"], "--recorded", v["Recorded"],
                         "--reviewer", v["Reviewer"], "--ref", v["Reference"], *args])

    def worksheet(self, lang):
        dispatch(["worksheet", str(self.order), "--output", str(self.csv), "--language", lang])
        with self.csv.open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))

    def ingest(self, rows):
        with self.csv.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
        return dispatch(["import-sheet", str(self.order), str(self.csv)])

    def test_cli_and_worksheet_keep_mismatches(self):
        for lang in ["en", "zh-Hant"]:
            rows = self.worksheet(lang)
            row = next(r for r in rows if r["Lane"] == "evidence" and r["Key"] == self.key)
            for field, value in [("site", "North plant"), ("entity", "example:Other"), ("period", "FY2031")]:
                with self.subTest(lang=lang, field=field):
                    row.update(self.values)
                    column = "Evidence" + field.title()
                    row[column] = value
                    result = self.ingest(rows)
                    self.assertEqual(result, self.cli("--evidence-" + field, value))
                    self.assertEqual(result["context"], self.base["context"])
                    self.assertEqual(result["records"][-1][field], value)
                    if field == "site":
                        self.assertEqual(result["records"][-1], self.north)
                    report = assess(result, self.catalog, "2026-12-14")
                    match = next(f for f in report["findings"] if f["ruleId"] == self.key)
                    self.assertEqual(match["evaluation"], "unresolved")
                    self.assertEqual(match["evidenceReview"]["fit"], "wrong-" + field)
                    row[column] = ""
            self.csv.unlink()

    def test_legacy_sheet_and_lost_context_columns(self):
        rows = self.worksheet("en")
        row = next(r for r in rows if r["Lane"] == "evidence" and r["Key"] == self.key)
        row.update(self.values, EvidenceSite="North plant")
        for r in rows:
            for column in ["EvidenceSite", "EvidencePeriod", "EvidenceEntity"]:
                del r[column]
        with self.assertRaisesRegex(ValueError, "fresh sheet"):
            self.ingest(rows)
        for r in rows:
            r["Packet"] = digest(canonical(self.base))
        row["Reference"] = self.values["Reference"] = "Simulated South plant supplement"
        self.assertEqual(self.ingest(rows), self.cli())

    def test_reject_invalid_context(self):
        with self.assertRaises(ValueError):
            self.cli("--evidence-entity", "unknown")
        with self.assertRaises(ValueError):
            self.cli("--evidence-site", "North", lane="scope")
        rows = self.worksheet("zh-Hant")
        rows[0].update(self.values, EvidenceSite="North")
        with self.assertRaisesRegex(ValueError, "evidence row"):
            self.ingest(rows)
