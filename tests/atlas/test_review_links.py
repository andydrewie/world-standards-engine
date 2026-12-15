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
            mime = {".css": "text/css", ".js": "text/javascript"}.get(Path(path).suffix, "text/html")
            route.fulfill(body=files[key], content_type=mime + ";charset=utf-8")

        with sync_playwright() as pw:
            fallback = None if Path(pw.chromium.executable_path).exists() else which("chromium")
            browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN") or fallback)
            for lang, width in (("en", 1280), ("zh-Hant", 320)):
                zh = lang == "zh-Hant"
                suffix = "&lang=zh-Hant" if zh else ""
                page = browser.new_page(viewport={"width": width, "height": 768})
                page.route("**/*", serve)
                page.add_init_script("""Object.defineProperty(navigator, 'clipboard', {
                    value: {writeText: async text => { window.copied = text; }}, configurable:true
                })""")
                page.goto(BASE + "reviews/" + ("zh-Hant.html" if zh else "") + "?ignore=PRIVATE#test")
                links = page.locator(".cases a").evaluate_all("els => els.map(a => a.href)")
                self.assertEqual(len(links), len(set(links)))
                locale = "zh-Hant.html" if zh else ""
                self.assertEqual(page.locator("#visual-atlas").evaluate("a => a.href"), BASE + "atlas/" + locale)
                self.assertIn(BASE + "treasury/" + locale, links)
                page.locator("#supplier-review button").press("Enter")
                copied = page.evaluate("window.copied")
                self.assertIn("收款人" if zh else "payee", copied)
                self.assertTrue(copied.endswith(chooser.BASE + "treasury/" + locale))
                self.assertNotIn("PRIVATE", copied)
                self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth - innerWidth"), 1)
                for name in ("advance", "receipt", "community", "trial"):
                    self.assertIn(BASE + name + "/" + ("?lang=zh-Hant" if zh else ""), links)
                for case in ("lot", "purpose", "pool"):
                    self.assertIn(BASE + "match/?case=" + case + suffix, links)
                order = BASE + "?example=refused" + suffix + "#executive"
                self.assertIn(order, links)
                choice = page.locator(".choice").filter(has=page.locator('a[href*="#executive"]'))
                choice.locator("button").press("Enter")
                copied = page.evaluate("window.copied")
                self.assertIn("RFQ 21", copied)
                self.assertIn("A2", copied)
                self.assertIn("模擬" if zh else "simulation", copied)
                self.assertTrue(copied.endswith(order.replace(BASE, chooser.BASE)))
                self.assertNotIn("PRIVATE", copied)
                page.evaluate("Object.defineProperty(navigator, 'clipboard', {value: undefined})")
                choice.locator("button").click()
                self.assertEqual(choice.locator("textarea").input_value(), copied)
                self.assertTrue(choice.locator("textarea").evaluate("x=>x.readOnly"))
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
