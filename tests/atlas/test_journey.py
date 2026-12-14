"""Cross-domain exercise through the shipped CLI and the original Lean programs."""

import csv
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from wse.atlas import SNAPSHOT, catalog, dispatch, review_checks
from wse.records import ROOT, load


class Journey(unittest.TestCase):
    def test_retained_packet(self):
        fixture = "research/atlas/line-7.json"
        rows = load(ROOT / fixture)
        result = dispatch(["assess", str(ROOT / fixture), "--cutoff", "2026-12-15",
                           "--compare-from", SNAPSHOT])
        self.assertEqual(result["counts"], {"satisfied": 5, "condition-unmet": 2, "unresolved": 34})
        self.assertEqual(result["coverageGaps"], ["eu-esrs-e3"])
        self.assertFalse(result["executionAuthorized"])
        delta = result["comparison"]
        self.assertEqual(delta["unchanged"], 40)
        change, = delta["changed"]
        self.assertEqual(change["key"], "wse-buyer-consent.revision")
        self.assertEqual(change["changed"], ["evidenceReview"])
        self.assertEqual(change["previous"]["evaluation"], "satisfied")
        self.assertEqual(change["current"]["evidenceReview"]["fit"], "withdrawn")
        answers = {f["ruleId"]: f["evaluation"] for f in result["findings"]}
        self.assertEqual(answers["wse-buyer-consent.site"], "satisfied")
        self.assertEqual(answers["wse-buyer-trust.preference"], "satisfied")
        self.assertEqual(answers["ifrs-s1.reporting-entity"], "condition-unmet")
        self.assertEqual(answers["gri-2.entities"], "satisfied")
        self.assertEqual(answers["eu-gdpr.processing-instructions"], "condition-unmet")
        self.assertEqual(answers["ias-16.cost"], "satisfied")
        self.assertEqual(answers["ifrs-s2.physical"], "satisfied")
        self.assertEqual(rows["records"][-1]["state"], "withdrawn")

    def test_search_is_separate_from_registry(self):
        self.assertIn("eu-gdpr", {r["id"] for r in dispatch(["find", "GDPR", "--kind", "law", "--checkable"])})
        self.assertIn("eu.gdpr.article28.3.processor-instrument",
                      {r["id"] for r in dispatch(["rules", "gdpr"])})
        self.assertEqual(dispatch(["find", "no-such-publication-name"]), [])

    def test_review_in_both_languages(self):
        for lang in ("zh-Hant", "en"):
            with self.subTest(lang=lang), TemporaryDirectory() as directory:
                pkt = Path(directory) / "packet.json"
                table = Path(directory) / "sheet.csv"
                params = ["--proposal", "=sum(1,2)", "--entity", "test:entity1", "--site", "A",
                          "--period", "FY2027", "--action-date", "2027-01-31"]
                review = dispatch(["start", "--source", "ias-16", "--source", "eu-esrs-e3", *params])
                self.assertFalse(review["records"])
                pkt.write_text(json.dumps(review))
                emit = ["worksheet", str(pkt), "--output", str(table), "--language", lang]
                self.assertEqual(dispatch(emit)["manual"], ["eu-esrs-e3"])
                with self.assertRaises(FileExistsError):
                    dispatch(emit)
                data = list(csv.DictReader(StringIO(table.read_text(encoding="utf-8-sig"))))
                self.assertEqual(len(data), 6)
                self.assertTrue(data[0]["Proposal"].startswith("'="))
                self.assertIn("此項問題" if lang == "zh-Hant" else "Does this question", data[0]["Question"])

                def apply(rows):
                    with table.open("w", encoding="utf-8", newline="") as out:
                        writer = csv.DictWriter(out, fieldnames=data[0])
                        writer.writeheader()
                        writer.writerows(rows)
                    return dispatch(["import-sheet", str(pkt), str(table)])

                for r in data:
                    if r["Key"] == "ias-16.cost":
                        r.update(State="yes", Recorded=SNAPSHOT, Reviewer="Finance",
                                 Reference="Policy §3" if r["Lane"] == "scope" else "Invoice 4")
                changed = apply(list(reversed(data)))
                self.assertEqual(len(changed["records"]), 2)
                for bad in (data[:-1], data + [data[0]], [{**data[0], "Question": "changed?"}, *data[1:]],
                            [{**data[0], "State": "yes", "Reference": ""}, *data[1:]]):
                    with self.assertRaises(ValueError):
                        apply(bad)
                pkt.write_text(json.dumps(changed))
                with self.assertRaises(ValueError):
                    apply(data)
                outcome = dispatch(["assess", str(pkt), "--cutoff", SNAPSHOT])
                self.assertEqual(outcome["counts"], {"satisfied": 1, "unresolved": 2})
                self.assertEqual(outcome["coverageGaps"], ["eu-esrs-e3"])

    def test_whole_inventory_requires_review(self):
        sources = catalog()
        with TemporaryDirectory() as directory:
            path = Path(directory) / "screening.json"
            packet = dispatch(["start", "--all", "--proposal", "Change", "--entity", "test:company",
                               "--site", "Plant 9", "--period", "FY27", "--action-date", "2027-01-05"])
            path.write_text(json.dumps(packet))
            blank = dispatch(["assess", str(path), "--cutoff", SNAPSHOT])
            self.assertEqual(blank["counts"], {"unresolved": len(review_checks(sources))})
            self.assertEqual(set(blank["coverageGaps"]), {k for k, s in sources.items() if not s.get("checks")})
            self.assertEqual({s["domain"] for s in blank["sources"]},
                             {d["id"] for d in load(ROOT / "catalog/domains.json")["domains"]})
            with self.assertRaises(ValueError):
                dispatch(["assess", str(path), "--cutoff", "2026-12-13"])
