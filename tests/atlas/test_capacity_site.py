"""Check the displayed alternatives against route output and the URL a recipient gets."""
from pathlib import Path
from shutil import which
import json
import unittest
from unittest.mock import patch

from playwright.sync_api import sync_playwright
from wse import route
from wse.capacity_site import page, DATES
from wse.records import canonical, digest


class CapacityReader(unittest.TestCase):
    def test_changed_refund_policy_stops_publication(self):
        evaluate = route.evaluate

        def changed(request):
            result = evaluate(request)
            result["native"]["policy"]["fullReservationDepositRefundable"] = True
            return result

        with patch.object(route, "evaluate", changed), self.assertRaisesRegex(ValueError, "capacity explanation"):
            page()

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
            # Exercise both copy paths without touching the operating system clipboard.
            ctx.add_init_script("""Object.defineProperty(navigator, 'clipboard', {value:{
              async writeText(note){if(window.denyCopy)throw Error("denied"); window.note=note;}
            }});""")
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
                original, revised = ("1,200萬元", "800萬元") if zh else ("NT$12m", "NT$8m")
                commitments = p.locator("#commitments").inner_text()
                self.assertIn(original if i < 2 else revised, commitments)
                self.assertIn("不能退" if zh else "nonrefundable", commitments)
                self.assertIn("200萬元" if zh else "up to NT$2m", commitments)
                self.assertIn("無須追加採購" if zh else "no further purchase obligation", commitments)
                self.assertIn("無法估算" if zh else "unknown", p.locator("#unknown").inner_text())
                self.assertTrue(p.locator("#questions").is_hidden())
                p.evaluate("window.denyCopy = " + ("true" if i % 2 else "false"))
                p.locator("#copy").press("Enter")
                if i % 2:
                    self.assertTrue(p.locator("#questions").is_visible())
                    note = p.locator("#questions").input_value()
                else:
                    note = p.evaluate("window.note")
                self.assertIn("模擬" if zh else "Simulation", note)
                self.assertIn(day, note)
                self.assertIn("2026-12-21", note)
                self.assertIn("SIM-RESERVE-12" if i < 2 else "SIM-RESERVE-8", note)
                self.assertIn(p.locator("#reason").inner_text(), note)
                self.assertIn(commitments, note)
                self.assertIn(p.locator("#ask").inner_text(), note)
                self.assertIn(p.locator("#limit").inner_text(), note)
                self.assertEqual(("歷史" if zh else "Historical") in note, i < 3)
                self.assertIn(("50%", "100%", "60%", "60%")[i], p.locator("#tradeTitle").inner_text())
                self.assertEqual(p.locator("#neighbors button").count(), 3 if i == 3 else 0)
                if i == 3:
                    self.check_tie(p, zh)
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

    def check_tie(self, p, zh):
        scores = p.locator("#scores").inner_text()
        self.assertIn("產能 60 + 現金 0 = 60" if zh else "Capacity 60 + cash 0 = 60", scores)
        self.assertIn("產能 30 + 現金 30 = 60" if zh else "Capacity 30 + cash 30 = 60", scores)
        for weight, en, tw in ((59, "Capped pilot", "限額試產"), (61, "Reserve the line", "預訂整條產線"),
                               (60, "Tie", "並列")):
            button = p.locator(f'#neighbors button[value="{weight}"]')
            button.press("Enter")
            self.assertEqual(button.get_attribute("aria-pressed"), "true")
            self.assertEqual(p.locator("#weight").input_value(), str(weight))
            self.assertIn(f"{100-weight}%", p.locator("#value").inner_text())
            self.assertIn(tw if zh else en, p.locator("#sensitivity").inner_text())
            self.assertEqual(p.locator("#scores").inner_text(), scores)
