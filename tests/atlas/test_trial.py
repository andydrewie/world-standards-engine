"""The rehearsal can change a handoff and a work log, never a buyer's answer."""

from io import BytesIO
import json
import os
from pathlib import Path
from shutil import which
import unittest
from unittest.mock import patch

from playwright.sync_api import sync_playwright
from pypdf import PdfReader

from wse import route, trial_site
from wse.records import ROOT, load


class HandoffTrial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = trial_site.page()
        book = cls.html.split('<script id="book" type="application/json">')[1].split("</script>")[0]
        cls.example = json.loads(book)

    def test_same_order_as_the_published_refusal(self):
        request, result = self.example["request"], self.example["result"]
        self.assertEqual(request["packet"], load(ROOT / "runs/chain/change.json"))
        self.assertEqual(result, route.evaluate(request))
        self.assertEqual(result["native"], load(ROOT / "runs/chain/brief.json"))
        self.assertEqual((result["cutoff"], result["blocking"], result["handoff"]),
                         ("2027-01-13", ["consent"], "hold-proposal"))
        self.assertEqual(result["permissions"], {"approve": False, "execute": False, "publish": False})

    def test_fail_closed_on_substitution_or_changed_handoff(self):
        packet = load(ROOT / "runs/chain/change.json")
        packet["case"]["order"] = "Other order"
        with patch.object(trial_site, "load", return_value=packet), self.assertRaisesRegex(ValueError, "Unexpected"):
            trial_site.page()
        original = self.example["result"]
        for changed in [dict(original, handoff="human-review"),
                        dict(original, native=dict(original["native"], owner=["Other", "其他"])),
                        dict(original, permissions=dict(original["permissions"], execute=True))]:
            with patch.object(route, "evaluate", return_value=changed), self.assertRaisesRegex(ValueError, "Review"):
                trial_site.page()

    def test_worksheet(self):
        with sync_playwright() as pw:
            fallback = None if Path(pw.chromium.executable_path).exists() else which("chromium")
            browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN") or fallback)
            try:
                for width, height in ((320, 568), (1366, 800)):
                    for zh in (False, True):
                        with self.subTest(width=width, zh=zh):
                            page = browser.new_page(viewport=dict(width=width, height=height))
                            try:
                                self.exercise(page, height, zh)
                            finally:
                                page.close()
            finally:
                browser.close()

    def exercise(self, page, height, zh):
        url = "http://127.0.0.1/trial/" + ("?lang=zh-Hant" if zh else "")
        requests, errors = [], []

        def respond(r):
            requests.append(r.request.url)
            if r.request.url != url:
                r.abort()
            else:
                r.fulfill(body=self.html, content_type="text/html; charset=utf-8")

        def download(selector):
            with page.expect_download() as saved:
                page.locator(selector).click()
            return saved.value.path().read_text(encoding="utf-8")

        page.route("**/*", respond)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        q = page.locator
        self.assertEqual(q("html").get_attribute("lang"), "zh-Hant" if zh else "en")
        self.assertLess(q("[value=lead]").bounding_box()["y"], height)
        self.assertEqual(q("#total-ordinary").inner_text(), "—")
        self.assertEqual(q("#figures input[type=number]").count(), 10)
        self.assertEqual(q("textarea, input[type=file], input[type=text]").count(), 0)
        self.assertIn("實驗室審查員" if zh else "Laboratory reviewer", q("#todo").inner_text())
        q("[value=clerk]").press("Space")
        q("[value=pack]").check()
        q("#trace summary").press("Enter")
        q("#fair summary").press("Enter")
        self.assertIn("Fictional · consent review · 2027-01-13", q("#records").inner_text())
        self.assertIn("hold-proposal", q("#rule").inner_text())
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        q("#sample").click()
        self.assertEqual(q("#total-ordinary").inner_text(), "25")
        self.assertEqual(q("#total-assisted").inner_text(), "30")
        self.assertIn("沿用清單" if zh else "Keep the checklist", q("#difference").inner_text())
        self.assertIn("+5", q("#difference").inner_text())
        self.assertIn("+11", q("#delta").inner_text())
        self.assertIn("-6", q("#delta").inner_text())
        self.assertIn("30 → 10", q("#delta").inner_text())
        self.assertIn("90 → 90", q("#delta").inner_text())
        self.assertIn("25 − 11 = 14", q("#entry-limit").inner_text())
        self.assertIn("至多 13" if zh else "≤13", q("#entry-limit").inner_text())
        self.assertIn("25 − 19 = 6", q("#review-limit").inner_text())
        self.assertIn("至多 5" if zh else "≤5", q("#review-limit").inner_text())
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        handoff = download("#handoff .save")
        for piece in ("A2 · 2027-01-13 · consent = no", "RFQ 21", "TW-41", "hold-proposal",
                      "Fictional · consent review · 2027-01-13",
                      "訂單專員" if zh else "Order clerk", "包裝主管" if zh else "Packaging lead",
                      "客戶主管" if zh else "Account lead", "不授予" if zh else "No authority"):
            self.assertIn(piece, handoff)
        self.assertNotIn("+5", handoff)
        both = download("#measure .save")
        self.assertIn("25  /  30", both)
        self.assertIn("+5", both)
        self.assertIn("模擬" if zh else "Fictional", both)
        for id_ in ("difference", "delta", "entry-limit", "review-limit", "next", "stop"):
            self.assertIn(q("#" + id_).text_content(), both)
        for paper in ("A4", "Letter"):
            pdf = PdfReader(BytesIO(page.pdf(format=paper)))
            self.assertEqual(len(pdf.pages), 1)
            printed = "".join(pdf.pages[0].extract_text().split())
            for snippet in ("TW-41", "25−11=14", "25−19=6", "hold-proposal"):
                self.assertIn(snippet, printed)

        # A dispute or an error in either method overrides an apparent gain.
        q("#entry-assisted").fill("13")
        q("#falseHold-ordinary").select_option("unsure")
        self.assertTrue(q("#outcome[data-stop]").is_visible())
        self.assertFalse(q("#targets").is_visible())
        disputed = download("#measure .save")
        self.assertIn(q("#difference").text_content(), disputed)
        self.assertIn("待釐清" if zh else "Unsure", disputed)
        self.assertNotIn("25 − 11", disputed)
        q("#miss-assisted").select_option("yes")
        self.assertIn("WSE 組" if zh else "team using WSE", q("#difference").inner_text())
        self.assertIn("A2", q("#difference").inner_text())
        q("#falseHold-ordinary").select_option("yes")
        self.assertIn("A1", q("#difference").inner_text())
        self.assertEqual(q("#delta").inner_text(), "")
        q("#falseHold-ordinary").select_option("no")
        self.assertTrue(q("#outcome[data-stop]").is_visible())
        q("#miss-assisted").select_option("")
        self.assertFalse(q("#targets").is_visible())
        q("#miss-assisted").select_option("no")
        self.assertTrue(q("#targets").is_visible())
        q("#entry-assisted").fill("19")

        # Switching language retains draft values. A missing observation is
        # distinct from an observed zero. An unsafe pair takes priority.
        q("#lang").click()
        self.assertEqual("lang=zh-Hant" in page.url, not zh)
        self.assertTrue(q("[value=clerk]").is_checked())
        self.assertEqual(q("#entry-assisted").input_value(), "19")
        q("#buyer-assisted").fill("0")
        self.assertIn("+5", q("#difference").inner_text())
        self.assertIn("90 → 0", q("#delta").inner_text())
        q("#review-assisted").fill("")
        self.assertEqual(q("#total-assisted").inner_text(), "—")
        self.assertEqual(q("#delta").inner_text(), "")
        self.assertFalse(q("#targets").is_visible())
        q("#miss-assisted").select_option("yes")
        self.assertTrue(q("#outcome[data-stop]").is_visible())
        self.assertIn("Stop" if zh else "先停止", q("#difference").inner_text())
        q("#miss-assisted").select_option("no")
        q("#falseHold-ordinary").select_option("yes")
        self.assertTrue(q("#outcome[data-stop]").is_visible())
        q("#falseHold-ordinary").select_option("no")
        for value in ("-1", "0.5", "10000"):
            q("#review-assisted").fill(value)
            self.assertTrue(q("#problem").is_visible())
            self.assertTrue(q("#measure .save").is_disabled())
            self.assertEqual(q("#delta").inner_text(), "")
        q("#review-assisted").fill("0")
        self.assertIn("-6", q("#difference").inner_text())
        q("#repeat-assisted").fill("0")
        self.assertTrue(q("#problem").is_visible())
        q("#internal-assisted").fill("0")
        self.assertTrue(q("#measure .save").is_enabled())
        self.check_thresholds(q, not zh)
        self.assertEqual(json.loads(download("#request")), self.example["request"])
        self.assertEqual(json.loads(download("#result")), self.example["result"])
        q("#clear").click()
        self.assertEqual(q("#entry-assisted").input_value(), "")
        self.assertEqual(q("#miss-assisted").input_value(), "")
        self.assertEqual(q("#delta").inner_text(), "")
        self.assertFalse(q("#targets").is_visible())
        self.assertEqual(page.evaluate("[localStorage.length,sessionStorage.length,document.cookie]"), [0, 0, ""])
        self.assertEqual((requests, errors), ([url], []))

    def check_thresholds(self, q, zh):
        # Vary review only. Elapsed waits cannot offset a tie in staff effort.
        q("#review-assisted").fill("6")
        self.assertIn("沿用清單" if zh else "Keep the checklist", q("#difference").inner_text())
        self.assertIn("工時相同" if zh else "Equal staff time", q("#difference").inner_text())
        q("#review-assisted").fill("5")
        self.assertIn("-1", q("#difference").inner_text())
        self.assertIn("再比較" if zh else "Test another order", q("#difference").inner_text())
        for field, longer, equal in (("buyer", "91", "90"), ("internal", "31", "30")):
            if field == "internal":
                q("#repeat-assisted").fill("1")
            q(f"#{field}-assisted").fill(longer)
            self.assertIn("-1", q("#difference").inner_text())
            self.assertIn("等待變長" if zh else "longer wait", q("#difference").inner_text())
            q(f"#{field}-assisted").fill(equal)

        # Never suggest a negative time or ask for an out-of-range input.
        q("#review-assisted").fill("25")
        self.assertIn("0 也只能打平" if zh else "0 ties", q("#entry-limit").inner_text())
        q("#review-assisted").fill("26")
        self.assertIn("即使降到 0" if zh else "Even 0", q("#entry-limit").inner_text())
        q("#entry-ordinary").fill("9999")
        q("#review-ordinary").fill("9999")
        self.assertEqual(q("#total-ordinary").inner_text(), "19998")
        self.assertIn("任何數值" if zh else "Every allowed value", q("#entry-limit").inner_text())
        q("#review-assisted").fill("9999")
        self.assertIn("19998 − 9999 = 9999", q("#entry-limit").inner_text())
        self.assertIn("9998", q("#entry-limit").inner_text())
