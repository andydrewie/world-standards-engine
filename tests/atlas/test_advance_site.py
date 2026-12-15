"""Prepared treasury reviews stay dated, replayable and read-only."""

import json
import os
from pathlib import Path
from shutil import which
import unittest
from unittest.mock import patch

from wse import advance_site, route
from wse.records import load

URL = "http://127.0.0.1/advance/"
DATES = ("2026-12-14", "2026-12-15", "2026-12-16")


class AdvanceWalkthrough(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = advance_site.page()
        book = cls.html.split('<script id="book" type="application/json">')[1].split("</script>")[0]
        cls.views = json.loads(book)["views"]

    def test_each_input_reproduces_the_entire_result_including_later_counts(self):
        self.assertEqual(len(self.views), 3)
        for i, view in enumerate(self.views):
            request, result = view["request"], view["result"]
            self.assertEqual(request["cutoff"], DATES[i])
            self.assertEqual(request.get("previous"), DATES[i - 1] if i else None)
            self.assertEqual(len(request["packet"]["context"]["advances"]), 3)
            self.assertEqual(result, route.evaluate(request))
            self.assertEqual(result["status"], ("human-review", "investigate", "hold")[i])
            self.assertEqual(result["handoff"], ("reassess", "reassess", "hold-proposal")[i])
            self.assertEqual(result["native"]["excludedLaterSnapshots"], 2 - i)
            self.assertEqual(result["native"]["excludedLater"], 0)
            self.assertEqual(result["permissions"], dict(approve=False, execute=False, publish=False))

    def test_substituted_example_or_stale_referral_stops_publication(self):
        def substituted(path):
            value = load(path)
            if path.name == "advance-affiliate.json":
                value["accountToken"] = "different-account"
            return value

        with patch("wse.advance_site.load", substituted), self.assertRaisesRegex(ValueError, "Unexpected"):
            advance_site.page()
        stale = dict(self.views[0]["result"], handoff="human-review", historicalOnly=False)
        with patch("wse.advance_site.route.evaluate", return_value=stale), self.assertRaisesRegex(ValueError, "Review"):
            advance_site.page()

    def test_navigation_and_downloads(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            fallback = None if Path(p.chromium.executable_path).exists() else which("chromium")
            browser = p.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN") or fallback)
            for width in (320, 375, 1280):
                with self.subTest(width=width):
                    page = browser.new_page(viewport={"width": width, "height": 800})
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    # Supply just the compiled document. No server or external access.
                    page.route(URL + "**", lambda r: r.fulfill(body=self.html, content_type="text/html; charset=utf-8"))
                    self.exercise(page)
                    self.assertFalse(errors)
                    page.close()
            browser.close()

    def exercise(self, page):
        def view(i, language="en"):
            result = self.views[i]["result"]
            self.assertEqual(page.locator("html").get_attribute("lang"), language)
            self.assertEqual(page.locator("nav [aria-current] time").get_attribute("datetime"), DATES[i])
            self.assertEqual(page.locator("#brief").get_attribute("data-status"), result["status"])
            self.assertEqual(page.locator("#history").is_visible(), i < 2)
            self.assertEqual(page.locator("#treasury").get_attribute("href"),
                             "../treasury/" + ("zh-Hant.html" if language == "zh-Hant" else "") + "#cap/summary")
            self.assertEqual(page.locator("#next").inner_text(), result["nextStep"][int(language == "zh-Hant")])
            self.assertEqual(json.loads(page.locator("#input pre").text_content()), self.views[i]["request"])
            self.assertEqual(json.loads(page.locator("#output pre").text_content()), result)
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))

        page.goto(URL)
        view(1)
        self.assertIn("1 newer snapshot", page.locator("#later").inner_text())
        self.assertEqual(page.locator("#groups > details > summary").all_text_contents(),
                         ["7 reopened", "5 retained support"])
        page.locator("#groups > details > summary").first.press("Enter")
        page.get_by_text("A10 · Account confirmation", exact=True).click()
        self.assertIn("Evidence · different terms", page.locator("#groups").inner_text())
        self.assertIn("wse-advance.account / evidence", page.locator("#groups").inner_text())
        page.locator("#metadata summary").click()
        self.assertIn("vault-01 → vault-02", page.locator("#metadata").inner_text())
        view(1)
        page.locator("nav a").first.press("Enter")
        view(0)
        self.assertIn("2 newer snapshots", page.locator("#later").inner_text())
        self.assertNotIn("affiliate", page.locator("h1").inner_text())
        page.locator("#lang").click()
        self.assertTrue(page.url.endswith("?date=2026-12-14&lang=zh-Hant"))
        page.reload()
        view(0, "zh-Hant")
        page.locator("#latest").click()
        view(2, "zh-Hant")
        self.assertEqual(page.locator("#gross").inner_text(), "110,000")
        self.assertIn("10,000", page.locator("#reason").inner_text())
        self.assertEqual(page.locator("#groups > details > summary").all_text_contents(),
                         ["2 項重審", "7 項仍待查", "3 項仍有佐證"])
        page.go_back()
        view(0, "zh-Hant")
        page.go_forward()
        view(2, "zh-Hant")
        page.locator("#metadata summary").click()
        page.locator("#input summary").click()
        page.locator("#output summary").click()
        view(2, "zh-Hant")
        self.assertIn("25,000 → 50,000", page.locator("#metadata").inner_text())
        for name, field in [("input", "request"), ("output", "result")]:
            with page.expect_download() as downloaded:
                page.locator("#" + name + " + a").click()
            self.assertIn(DATES[2], downloaded.value.suggested_filename)
            self.assertEqual(load(downloaded.value.path()), self.views[2][field])
