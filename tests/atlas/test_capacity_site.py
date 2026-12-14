"""Check the displayed alternatives against route output and the URL a recipient gets."""
from pathlib import Path
from shutil import which
import json
import unittest

from playwright.sync_api import sync_playwright
from wse.capacity_site import page, DATES
from wse.records import canonical, digest


class CapacityReader(unittest.TestCase):
    def test_case(self):
        html = page()
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=None if Path(pw.chromium.executable_path).exists() else which("chromium"))
            try:
                for width in (320, 390, 1366):
                    for zh in (False, True):
                        with self.subTest(width=width, zh=zh):
                            self.check(browser, html, width, zh)
            finally:
                browser.close()

    def check(self, browser, html, width, zh):
        ctx = browser.new_context(viewport=dict(width=width, height=820))
        try:
            url = "https://example.test/capacity/"
            ctx.route("**/*", lambda route: route.fulfill(body=html, content_type="text/html"))
            errors = []
            p = ctx.new_page()
            p.on("pageerror", lambda e: errors.append(str(e)))
            p.goto(url)
            if zh:
                p.locator("#lang").press("Enter")
            p.locator("#proof summary").press("Enter")
            p.locator("#trade summary").press("Enter")
            for i, day in enumerate(DATES):
                p.locator(f"#day{i}").press("Enter")
                r = json.loads(p.locator("#result").text_content())
                inp = json.loads(p.locator("#packet").text_content())
                self.assertEqual((inp["cutoff"], r["cutoff"]), (day, day))
                self.assertEqual(r["requestSha256"], digest(canonical(inp)))
                self.assertIn(day, p.url)
                self.assertEqual(zh, "lang=zh-Hant" in p.url)
                self.assertEqual(p.locator("#rows .evidence").count(), 4)
                self.assertEqual(r["handoff"], "reassess" if i < 3 else "human-review")
                self.assertIn("未授權" if zh else "No authority", p.locator("#limit").inner_text())
                self.assertEqual(p.locator("#scores .evidence").count(), 3)
                self.assertTrue(p.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                p.locator("#weight").press("End")
                self.assertIn(("預訂整條產線" if zh else "Reserve the line") if i==3 else
                              ("限額試產" if zh else "Capped pilot"), p.locator("#sensitivity").inner_text())
                self.assertEqual(r, json.loads(p.locator("#result").text_content()))
            p.go_back()
            self.assertIn("2026-12-16", p.url)
            p.reload()
            self.assertEqual(p.locator('[aria-pressed="true"]').get_attribute("id"), "day2")
            self.assertEqual(p.locator("html").get_attribute("lang"), "zh-Hant" if zh else "en")
            self.assertEqual(errors, [])
        finally:
            ctx.close()
