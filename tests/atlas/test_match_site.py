"""The evidence viewer must reopen a specific cutoff without losing its limits."""

import json
import os
from pathlib import Path
from shutil import which
import unittest
from unittest.mock import patch

from playwright.sync_api import sync_playwright
from wse import match_site, route
from wse.records import canonical, digest, load

URL = "https://example.test/match/"
STATES = ("investigate", "hold", "human-review", "investigate", "human-review")
CASES = {
    "lot": (("L-42", "L-41"), ("L-42", "L-41")),
    "purpose": (("AI training", "Customer support"), ("訓練模型", "客戶服務")),
    "pool": (("Subsidiary", "Group"), ("子公司", "集團")),
}


class MatchReader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = match_site.page()
        data = cls.html.split('<script id="book" type="application/json">')[1].split("</script>")[0]
        cls.book = json.loads(data)

    def test_publication_rejects_a_substitution_or_changed_finding(self):
        packet = dict(self.book["lot"]["base"]["packet"], records=[])
        with patch.object(match_site, "load", return_value=packet), self.assertRaisesRegex(ValueError, "Unexpected"):
            match_site.page()
        altered = json.loads(json.dumps(self.book["lot"]["views"][0]["result"]))
        altered["native"]["findings"][1]["reason"] = "rejected"
        with patch.object(route, "evaluate", return_value=altered), self.assertRaisesRegex(ValueError, "Review"):
            match_site.page()

    def test_recipient_view_and_downloads(self):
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
        context = browser.new_context(viewport=dict(width=width, height=800))
        # Only the compiled document is available. No installation or public URL is required.
        def static_document(request):
            if not request.request.url.startswith(URL) or request.request.resource_type != "document":
                errors.append("Unexpected request " + request.request.url)
            request.fulfill(body=self.html, content_type="text/html; charset=utf-8")

        context.route("**/*", static_document)
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(URL)
        self.assertEqual(page.locator("#expected").inner_text(), "L-42")
        page.locator("#inspect").press("Enter")
        self.assertEqual(page.locator("#row-coa[open] .diff td").all_text_contents(), ["L-42", "L-41"])
        self.assertIn("QA-01", page.locator("#row-coa").inner_text())
        page.locator("#next").press("Enter")
        self.assertIn("refused", page.locator("#headline").inner_text())
        page.locator("#latest").press("Enter")
        self.assertIn("No action is authorized", page.locator("#handoff").inner_text())
        page.go_back()
        self.assertEqual(page.locator("#brief").get_attribute("data-status"), "hold")
        page.go_forward()
        self.assertEqual(page.locator("#handoff").get_attribute("data-handoff"), "human-review")

        # Keep clipboard tests local, including when the browser denies write access.
        page.evaluate("Object.defineProperty(navigator, 'clipboard', {value: {writeText: url => window.copied=url}})")
        page.locator("#copy").click()
        self.assertEqual(page.evaluate("window.copied"), page.url)
        page.evaluate("() => { navigator.clipboard.writeText = () => Promise.reject(new Error('denied')); }")
        page.locator("#lang").press("Enter")
        page.locator("#copy").click()
        self.assertEqual(page.locator("#address").input_value(), page.url)
        page.locator('[data-case="purpose"]').press("Enter")
        self.assertFalse(page.locator("#address").is_visible())
        self.assertEqual(page.locator("#actual").inner_text(), '客戶服務')

        for key, values in CASES.items():
            for locale, language in enumerate(("en", "zh-Hant")):
                page.goto(URL + "?case=" + key)
                if locale:
                    page.locator("#lang").press("Enter")
                for i, view in enumerate(self.book[key]["views"]):
                    with self.subTest(width=width, case=key, day=i, language=language):
                        day = "2026-12-" + str(14 + i)
                        page.locator("#dates a").nth(i).press("Enter")
                        self.assertEqual(page.url, URL + "?case=" + key + "&date=" + day + ("&lang=zh-Hant" if locale else ""))
                        # The recipient opens a fresh document without any previous UI state.
                        page.reload()
                        result = view["result"]
                        observed = page.evaluate("""() => {
                            document.querySelectorAll("details").forEach(d => d.open = true);
                            const pick = selector => document.querySelector(selector);
                            return {
                              lang: document.documentElement.lang,
                              question: pick("#question").innerText,
                              date: pick("#dates [aria-current] time").dateTime,
                              example: pick("#cases [aria-current]").dataset.case,
                              status: pick("#brief").dataset.status,
                              handoff: pick("#handoff").dataset.handoff,
                              newest: !pick("#latest").hidden,
                              tasks: pick("#requests").innerText,
                              handoffNote: pick("#worksheet").innerText,
                              gap: pick("#gap").innerText,
                              pair: [...document.querySelectorAll("#pair dd")].map(d => d.innerText),
                              output: pick("#output pre").textContent,
                              input: pick("#input pre").textContent,
                              overflow: document.documentElement.scrollWidth > innerWidth,
                              rows: Object.fromEntries([...document.querySelectorAll(".row")].map(row =>
                                [row.id, {evidence: row.innerText, state: row.dataset.state}]))
                            };
                        }""")
                        native = result["native"]
                        self.assertEqual(observed["lang"], language)
                        self.assertEqual(observed["question"], native["question"][locale])
                        self.assertEqual((observed["example"], observed["date"]), (key, day))
                        self.assertEqual(observed["status"], STATES[i])
                        self.assertEqual(observed["handoff"], result["handoff"])
                        self.assertEqual(observed["newest"], i < 4)
                        self.assertIn(native["owner"][locale], observed["tasks"])
                        self.assertIn(native["nextStep"][locale], observed["tasks"])
                        note = observed["handoffNote"]
                        self.assertIn(("No action authorized", "未授權行動")[locale], note)
                        self.assertEqual(note.count("___"), 7)
                        self.assertIn({
                            "lot": ("lot on label", "批號"), "purpose": ("permitted uses", "允許用途"),
                            "pool": ("restricted amount", "受限金額")
                        }[key][locale], note)
                        if key == "purpose":
                            self.assertIn("DPA-7.2", observed["gap"])
                            self.assertIn("ZONE-B", observed["gap"])
                        for sample in ("SIM-", "L-42", "ZONE-B", "DPA-7.2", day):
                            self.assertNotIn(sample, note)
                        self.assertEqual(json.loads(observed["output"]), result)
                        request = json.loads(observed["input"])
                        self.assertEqual(request["cutoff"], day)
                        self.assertEqual(digest(canonical(request)), result["requestSha256"])
                        if i == 0:
                            self.assertEqual(tuple(observed["pair"]), values[locale])
                        self.assertFalse(observed["overflow"])
                        for finding in native["findings"]:
                            row = observed["rows"]["row-" + finding["id"]]
                            self.assertEqual(row["state"], finding["evaluation"])
                            for record in finding["records"]:
                                self.assertIn(record["ref"], row["evidence"])
                                self.assertIn(record["recorded"], row["evidence"])
                            if finding["id"] in result["open"] + result["blocking"]:
                                self.assertIn(finding["nextStep"][locale], observed["tasks"])

        page.locator("#dates a").nth(1).press("Enter")
        self.assertIn("200 萬元", page.locator("#headline").inner_text())
        self.assertIn("晚了一天", page.locator("#why").inner_text())
        self.assertEqual(page.locator("#requests p").count(), 2)
        downloads = {}
        for key in ("input", "output"):
            with page.expect_download() as event:
                page.locator("#" + key + " + a").click()
            self.assertIn("match-pool-2026-12-15", event.value.suggested_filename)
            downloads[key] = load(event.value.path())
        self.assertEqual(downloads["output"], route.evaluate(downloads["input"]))

        page.goto(URL + "?case=pool&date=2026-12-16&date=2026-12-18")
        self.assertFalse(page.locator("#reader").is_visible())
        page.goto(URL + "?case=__proto__")
        self.assertTrue(page.locator("#invalid").is_visible())
        self.assertFalse(errors)
        context.close()
