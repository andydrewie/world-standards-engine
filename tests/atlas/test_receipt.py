"""The record of receipt is distinct from the times printed on the correction."""

from copy import deepcopy
import json
import os
from pathlib import Path
from shutil import which
import subprocess
import sys
import unittest
from unittest.mock import patch

from playwright.sync_api import sync_playwright
from wse import receipt, receipt_site
from wse.records import ROOT, canonical, digest, load

EXPECTED = {
    "late": ("missing", "after"),
    "early": ("before", "before"),
    "at": ("missing", "at"),
    "unknown": ("missing", "unknown"),
    "delayed": ("missing", "before"),
    "conflict": ("before", "conflict"),
}
URL = "https://example.test/receipt/"


class ReceiptCheck(unittest.TestCase):
    def setUp(self):
        self.packet = load(receipt.EXAMPLE)
        self.row = self.packet["records"][-1]

    def test_wrong_version_and_recipient_do_not_establish_receipt(self):
        result = receipt.check(self.packet)
        self.assertEqual(result["packetSha256"], digest(canonical(self.packet)))
        self.assertEqual(result["beforeCutoff"]["state"], "missing")
        self.assertEqual(result["allRecords"], dict(state="after", refs=["LOG-16"], receivedAtUtc="2027-02-03T02:07:00Z"))
        self.assertEqual([r["differences"] for r in result["records"]], [["revision"], ["recipient"], []])
        self.assertEqual(result["permissions"], dict(approve=False, execute=False, publish=False))
        self.row["document"] = "Q-319"
        self.assertEqual(receipt.check(self.packet)["allRecords"]["state"], "missing")
        self.packet["records"] = []
        self.assertEqual(receipt.check(self.packet)["allRecords"]["state"], "missing")

    def test_same_instant_and_adjacent_microseconds_across_dates(self):
        for time, expected in (("17:59:59.999999", "before"), ("18:00:00", "at"), ("18:00:00.000001", "after")):
            with self.subTest(time=time):
                self.row["recordedAt"] = self.row["receivedAt"] = f"2027-02-02T{time}-08:00"
                result = receipt.check(self.packet)
                self.assertEqual(result["allRecords"]["state"], expected)
                self.assertEqual(result["beforeCutoff"]["state"], "before" if expected == "before" else "missing")

    def test_later_and_undated_logs_cannot_change_the_earlier_view(self):
        self.row["receivedAt"] = "2027-02-03T01:57:00Z"
        for instant in ("2027-02-03T10:00:00+08:00", "2027-02-03T02:07:00Z", None):
            self.row["recordedAt"] = instant
            result = receipt.check(self.packet)
            self.assertEqual(result["beforeCutoff"]["state"], "missing")
            self.assertEqual(result["allRecords"]["state"], "before")
        self.row["receivedAt"] = None
        self.row["recordedAt"] = "2027-02-03T01:59:00Z"
        self.assertEqual(receipt.check(self.packet)["beforeCutoff"]["state"], "unknown")

    def test_later_dispute_preserves_the_meeting_record_even_out_of_order(self):
        early = "2027-02-03T01:57:00Z"
        self.row.update(recordedAt=early, receivedAt=early)
        start = receipt.check(self.packet)
        self.packet["records"].append(dict(self.row, ref="L-2", receivedAt="2027-02-03T09:57:00+08:00",
                                           recordedAt="2027-02-03T02:07:00Z"))
        self.assertEqual(receipt.check(self.packet)["allRecords"]["state"], "before")
        self.packet["records"].append(dict(self.row, ref="L-3", receivedAt=None))
        self.assertEqual(receipt.check(self.packet)["allRecords"]["state"], "before")
        self.packet["records"].pop()
        self.packet["records"][-1]["receivedAt"] = "2027-02-03T02:07:00Z"
        self.packet["records"].reverse()
        result = receipt.check(self.packet)
        self.assertEqual(result["beforeCutoff"], start["beforeCutoff"])
        self.assertEqual(result["allRecords"]["state"], "conflict")
        self.assertIsNone(result["allRecords"]["receivedAtUtc"])
        self.assertNotEqual(result["packetSha256"], start["packetSha256"])

    def test_unknown_arrival_can_bound_but_never_supply_a_first_receipt(self):
        row = dict(self.row, ref="LOG-17", receivedAt=None, recordedAt="2027-02-03T01:53:00Z")
        self.packet["records"].append(row)
        result = receipt.check(self.packet)
        self.assertEqual(result["beforeCutoff"]["state"], "unknown")
        self.assertEqual(result["allRecords"]["reason"], "receipt-log-before-first-receipt")
        self.assertIsNone(result["allRecords"]["receivedAtUtc"])
        row["recordedAt"] = self.row["receivedAt"]
        self.assertEqual(receipt.check(self.packet)["allRecords"]["state"], "after")
        self.packet["records"] = [row]
        row["recordedAt"] = "2027-02-03T01:41:59Z"
        self.assertEqual(receipt.check(self.packet)["beforeCutoff"]["reason"], "receipt-log-before-issue")
        row["recipient"] = "ANOTHER-INBOX"
        self.assertEqual(receipt.check(self.packet)["beforeCutoff"]["state"], "missing")

    def test_missing_value_marker_cannot_establish_a_recipient(self):
        self.packet["meeting"]["recipient"] = self.row["recipient"] = "NaN"
        with self.assertRaisesRegex(ValueError, "Specify recipient"):
            receipt.check(self.packet)

    def test_effective_time_never_establishes_receipt(self):
        self.packet["document"].update(issuedAt=None, effectiveAt="2027-02-04T00:00:00Z")
        self.row["receivedAt"] = self.row["recordedAt"] = "2027-02-03T01:56:00Z"
        result = receipt.check(self.packet)
        self.assertEqual((result["issueTiming"], result["effectiveTiming"]), ("unknown", "after"))
        self.assertEqual(result["beforeCutoff"]["state"], "before")
        self.packet["document"]["issuedAt"] = "2027-02-03T01:57:00Z"
        self.assertEqual(receipt.check(self.packet)["allRecords"]["reason"], "receipt-before-issue")

    def test_malformed_instants_and_impossible_logging(self):
        for value in (None, False, 123, "2027-02-03", "2027-02-03T10:00:00", "2027-02-03T10:00Z",
                      "2027-02-30T10:00:00Z", "2027-02-03 10:00:00Z", "2027-02-03T10:00:00-00:00",
                      "2027-02-03T10:00:00+07:60", "2027-02-03T10:00:00+14:01", "0001-01-01T00:00:00+08:00",
                      "2027-02-03T10:00:00.0000001Z", "2027-02-03T10:00:60Z"):
            packet = deepcopy(self.packet)
            packet["meeting"]["cutoff"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                receipt.check(packet)
        self.row["recordedAt"] = "2027-02-03T02:06:59Z"
        with self.assertRaisesRegex(ValueError, "before arrival"):
            receipt.check(self.packet)
        self.packet["records"][0]["receivedAt"] = "2027-02-03"
        with self.assertRaisesRegex(ValueError, "receivedAt"):
            receipt.check(self.packet)

    def test_ambiguous_identities_and_malformed_fields(self):
        for key, value in (("recipient", "unknown"), ("recipient", " SEC-4"), ("revision", "UNDEFINED"),
                           ("revision", "*"), ("ref", "log-14"), ("ref", ""), ("document", None),
                           ("document", "TBD"), ("memberReadIt", True)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                packet = deepcopy(self.packet)
                packet["records"][-1][key] = value
                receipt.check(packet)
        self.packet["document"]["correctsRevision"] = "B"
        with self.assertRaises(ValueError):
            receipt.check(self.packet)

    def test_cli_and_duplicate_json_keys(self):
        cmd = [sys.executable, "-m", "wse.receipt", "-"]
        run = subprocess.run(cmd, cwd=ROOT, input=canonical(self.packet), capture_output=True, check=True)
        self.assertEqual(json.loads(run.stdout), receipt.check(self.packet))
        repeated = b'{"meeting":{},' + canonical(self.packet)[1:]
        bad = subprocess.run(cmd, cwd=ROOT, input=repeated, capture_output=True)
        self.assertEqual((bad.returncode, bad.stdout), (2, b""))
        self.assertIn(b"Duplicate", bad.stderr)


class ReceiptReader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = receipt_site.page()
        cls.book = json.loads(cls.html.split('<script id="book" type="application/json">')[1].split("</script>")[0])

    def test_prepared_examples_and_publication_boundary(self):
        self.assertEqual(self.book.keys(), EXPECTED.keys())
        self.assertEqual(self.book["late"]["packet"], load(receipt.EXAMPLE))
        for key, (before, all_records) in EXPECTED.items():
            item = self.book[key]
            result = item["result"]
            self.assertEqual(receipt.check(item["packet"]), result)
            self.assertEqual((result["beforeCutoff"]["state"], result["allRecords"]["state"]), (before, all_records))
        with patch.object(receipt_site, "load", return_value={}), self.assertRaisesRegex(ValueError, "Unexpected"):
            receipt_site.page()
        with patch.object(receipt, "check", return_value={}), self.assertRaisesRegex(ValueError, "Review"):
            receipt_site.page()

    def test_mobile_and_desktop(self):
        with sync_playwright() as pw:
            fallback = None if Path(pw.chromium.executable_path).exists() else which("chromium")
            browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN") or fallback)
            try:
                for width in (320, 1280):
                    with self.subTest(width=width):
                        self.exercise(browser, width)
            finally:
                browser.close()

    def exercise(self, browser, width):
        errors = []
        page = browser.new_page(viewport=dict(width=width, height=780), timezone_id="America/Los_Angeles")

        def serve(route):
            if route.request.resource_type != "document" or not route.request.url.startswith(URL):
                errors.append(route.request.url)
            route.fulfill(body=self.html, content_type="text/html; charset=utf-8")

        page.route("**/*", serve)
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.goto(URL)
        loc = page.locator
        self.assertEqual(loc("#allRecords span").inner_text(), "10:07")
        self.assertEqual(loc("input,textarea,form").count(), 0)
        for language in ("en", "zh-Hant"):
            suffix = "&lang=zh-Hant" if language == "zh-Hant" else ""
            if suffix:
                loc("#lang").press("Enter")
                page.wait_for_url(URL + "?case=conflict" + suffix)
            for key, pair in EXPECTED.items():
                with self.subTest(width=width, lang=language, case=key):
                    address = "?case=" + key + suffix
                    loc('#cases a[href="' + address + '"]').press("Enter")
                    page.wait_for_url(URL + address)
                    self.assertEqual(loc("html").get_attribute("lang"), language)
                    self.assertEqual(loc("[aria-current]").get_attribute("href"), address)
                    self.assertIn("10:00", loc("#question").inner_text())
                    self.assertIn("權限" if suffix else "authority", loc("#limits").inner_text())
                    for field, expected in zip(("beforeCutoff", "allRecords"), pair, strict=True):
                        self.assertEqual(loc("#" + field).get_attribute("data-state"), expected)
                    self.assertEqual(loc("#records .match").count(), 2 if key == "conflict" else 1)
                    for row in self.book[key]["packet"]["records"]:
                        self.assertIn(row["ref"], loc("#records").inner_text())
                    loc("#replay").press("Enter")
                    for field in ("packet", "result"):
                        self.assertEqual(json.loads(loc("#" + field).inner_text()), self.book[key][field])
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        files = {}
        for field in ("packet", "result"):
            with page.expect_download() as save:
                loc("#" + field + "File").click()
            files[field] = load(save.value.path())
        self.assertEqual(files["result"], receipt.check(files["packet"]))
        page.goto(URL + "?case=early&case=late")
        self.assertTrue(loc("#invalid").is_visible())
        page.goto(URL + "?case=__proto__")
        self.assertFalse(loc("#reader").is_visible())
        self.assertEqual(errors, [])
        page.close()
