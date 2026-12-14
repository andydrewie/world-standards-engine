"""Exercise the real menu and a credit analyst's return to an earlier funding date."""

import os
from pathlib import Path
from shutil import which
from unittest import TestCase
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from apps.scope import chooser
from wse import diligence_site


BASE = "https://example.test/wse/"


class ReviewLinks(TestCase):
    def test_language_date_and_entity_survive_navigation(self):
        files = chooser.assets(False, "main", reader=True)
        files["diligence/index.html"] = diligence_site.page().encode()

        def serve(route):
            path = urlsplit(route.request.url).path
            key = path.removeprefix("/wse/") + ("index.html" if path.endswith("/") else "")
            if key not in files:
                route.abort()
                return
            mime = "text/css" if path.endswith(".css") else "text/html"
            route.fulfill(body=files[key], content_type=mime + ";charset=utf-8")

        with sync_playwright() as pw:
            fallback = None if Path(pw.chromium.executable_path).exists() else which("chromium")
            browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN") or fallback)
            for lang, width in (("en", 1280), ("zh-Hant", 320)):
                zh = lang == "zh-Hant"
                suffix = "&lang=zh-Hant" if zh else ""
                page = browser.new_page(viewport={"width": width, "height": 768})
                page.route("**/*", serve)
                page.goto(BASE + "reviews/" + ("zh-Hant.html" if zh else ""))
                links = page.locator(".cases a").evaluate_all("els => els.map(a => a.href)")
                self.assertEqual(len(links), len(set(links)))
                for case in ("lot", "purpose", "pool"):
                    self.assertIn(BASE + "match/?case=" + case + suffix, links)
                order = BASE + "?example=refused" + suffix + "#executive"
                self.assertIn(order, links)
                self.assertEqual(page.locator("#supply a.example").evaluate("a => a.href"), order)
                self.assertEqual(page.locator(".start a").first.evaluate("a => a.href"),
                                 BASE + "trial/" + ("?lang=zh-Hant" if zh else ""))
                page.locator('.cases a[href*="case=bond"]').press("Enter")
                expect(page.locator("html")).to_have_attribute("lang", lang)
                cash = page.locator("#brief .math-note").first
                expect(cash).to_be_visible()
                self.assertRegex(cash.inner_text(), r"44.*14.*30")
                expect(page.locator("#brief .math-note").last).to_contain_text("2026-12-14")
                for i, state in enumerate(("investigate", "hold", "human-review", "investigate")):
                    if i:
                        page.locator("#steps button").nth(i).press("Enter")
                    expect(page.locator("#brief .board")).to_have_attribute("data-state", state)
                page.go_back()
                expect(page.locator("#brief .board")).to_have_attribute("data-state", "human-review")
                self.assertIn("date=2026-12-17", page.url)
                self.assertIn("date=2026-12-17", page.locator("#lang").get_attribute("href"))
                self.assertEqual(page.locator("#brief .bridge").evaluate("a => a.href"),
                                 BASE + "match/?case=pool" + suffix)
                page.go_forward()
                expect(page.locator("#brief .board")).to_have_attribute("data-state", "investigate")
                self.assertIn("date=2026-12-18", page.url)
                self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth - innerWidth"), 1)
                page.close()
            browser.close()
