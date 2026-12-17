"""Run from this directory with Python -B. No network or original material required."""
from datetime import date
from io import BytesIO
import subprocess
import sys
import unittest
from unittest.mock import patch

import verify
import fleet_study


class EvidenceChecks(unittest.TestCase):
    def test_late_source_header_changes_do_not_move_underlying_event(self):
        _, rows, _, _ = verify.validated()
        boundaries = {"CT-037": "2025-01-30", "CT-X043": "2025-12-08",
                      "CT-039": "2026-03-12", "CT-015": "2026-08-14",
                      "CT-026": "2026-12-04", "CT-028": "2026-12-07",
                      "CT-030": "2026-12-08", "CT-034": "2026-12-09",
                      "CT-036": "2026-12-10", "CT-X018": "2026-12-17"}
        for key, known in boundaries.items():
            self.assertEqual(rows[key]["known"], known)
            d = date.fromisoformat(known)
            before = date.fromordinal(d.toordinal() - 1)
            for when, expected in ((before, False), (d, True)):
                with patch.object(sys, "argv", ["verify.py", "--as-of", when.isoformat()]):
                    self.assertEqual(key in verify.audit()["visible"], expected)
        self.assertEqual(verify.day_metrics(rows)["publicH20RequestToNotice"], 69)

    def test_pdf_page_slots_survive_empty_text(self):
        outcome = subprocess.CompletedProcess([], 0, stdout=b"first\f\f  page   three\f")
        with patch.object(subprocess, "run", return_value=outcome):
            self.assertEqual(verify.project(b"", "pdf-physical"), ["first", "", "page three"])

    def test_unrecognized_body_rejected_before_parser(self):
        receipt = {"id":"example", "bytes":3, "sha256":verify.digest(b"abc")}
        with patch.object(verify, "project") as decoder:
            with self.assertRaisesRegex(ValueError, "unrecognized body"):
                verify.replay(receipt, BytesIO(b"xyz"))
            decoder.assert_not_called()

    def test_edition_and_graph_reference_drift(self):
        read = verify.read
        for filename, field, changed in (("ecosystem", "en", "replacement"),
                                          ("timeline", "known", "2000-01-01"),
                                          ("sources", "sha256", "wrong")):
            def mutated(name):
                records = read(name)
                if name == filename:
                    records[0][field] = changed
                return records
            with patch.object(verify, "read", mutated):
                with self.assertRaises(ValueError):
                    verify.validated()

    def test_release_counters_are_not_substantive_content(self):
        obj = dict(id=1, url="url", html_url="link", tag_name="tag", name="name",
                   published_at="a", updated_at="b", draft=False, prerelease=True, body="body")
        first = verify.release_receipt(obj, 1, 1)
        self.assertEqual(first, verify.release_receipt({**obj, "downloads":999}, 1, 1))
        self.assertNotEqual(first, verify.release_receipt({**obj, "body":"revised"}, 1, 1))

    def test_product_search_does_not_equate_h200(self):
        self.assertEqual(verify.product_mentions(["H200 H2O", "h20 and H-20", "GH20"]),
                         [[2, 2]])

    def test_indistinguishable_and_unreliable(self):
        results = fleet_study.run()
        rows = results["comparisons"]
        self.assertEqual([rows[key]["counts"]["found"] for key in "ABCD"], [4, 0, 6, 7])
        self.assertTrue(all(row[2] == row[3] for table in rows.values() for row in table["rows"]))
        self.assertEqual(rows["C"]["rows"][-2][1], rows["C"]["rows"][-1][1])
        self.assertNotEqual(rows["D"]["rows"][-2][1], rows["D"]["rows"][-1][1])
        unreliable = results["trustedPremiseBroken"]
        self.assertEqual(unreliable["rows"][-2][2:], ["match", "match"])
        self.assertEqual(unreliable["counts"]["falseMatch"], 1)

    def test_granular_cost_and_no_response(self):
        costs = fleet_study.costs()
        self.assertEqual(costs["totalUSDPerRequest"]["D"] - costs["totalUSDPerRequest"]["C"], 60)
        t = {(r["responsePercent"],r["extraCostUSD"]):r["breakEvenPrevalenceBasisPoints"]
             for r in costs["sensitivity"]}
        self.assertIsNone(t[0,0])
        self.assertEqual((t[50,0], t[50,100]), (48, 128))


if __name__ == "__main__":
    unittest.main()
