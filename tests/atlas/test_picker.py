"""Test the self-contained task picker independently of evaluation and the checked-in HTML."""

import json
from pathlib import Path
from shutil import which
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from wse.atlas import catalog
from wse.atlas_browser import TASKS, render_browser, write_browser


class Picker(unittest.TestCase):
    def test_task_sources(self):
        data = json.loads(render_browser().split('<script id="catalog" type="application/json">')[1]
                          .split("</script>")[0])
        sources = catalog()
        self.assertEqual(data["sources"], list(sources.values()))
        self.assertEqual(data["tasks"], TASKS)
        for task in data["tasks"].values():
            self.assertGreater(len({sources[k]["domain"] for k in task["ids"]}), 1)
        self.assertIn("iaf-certsearch-scope", TASKS["certificate"]["ids"])
        self.assertIn("uk-procurement-73", TASKS["tender"]["ids"])
        self.assertIn("eu-minerals-thresholds", TASKS["minerals"]["ids"])
        self.assertIn("ifrs-s1", TASKS["reporting"]["ids"])
        self.assertTrue({"digital-nist-csf", "digital-ntia-sbom", "digital-slsa-provenance"}
                        <= set(TASKS["software"]["ids"]))

    def test_rejects_unknown_and_duplicate_sources(self):
        for ids in (["missing-source"], ["gri-2", "gri-2"]):
            with patch.dict(TASKS["reporting"], ids=ids), self.assertRaisesRegex(ValueError, "reporting"):
                render_browser()

    def test_filtering_and_manual_selection(self):
        from playwright.sync_api import sync_playwright

        with TemporaryDirectory() as directory, sync_playwright() as p:
            html = write_browser(Path(directory) / "WSE.html").read_text(encoding="utf-8")
            system = None if Path(p.chromium.executable_path).exists() else which("chromium")
            browser = p.chromium.launch(executable_path=system)
            for width, height in [(390, 844), (1280, 800)]:
                with self.subTest(width=width):
                    page = browser.new_page(viewport={"width": width, "height": height})
                    self.exercise(page, html)
                    page.close()
            browser.close()

    def exercise(self, page, html):
        sources = catalog()
        requests, errors = [], []
        page.on("request", lambda r: requests.append(r.url))
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_content(html)
        task = page.locator("#task")
        rows = page.locator("article")
        self.assertEqual(task.input_value(), "")
        self.assertTrue(page.locator("#more").is_visible())
        for lang in (0, 1):
            if lang:
                page.locator("#language").click()
                self.assertEqual(task.input_value(), next(reversed(TASKS)))
            for key, group in TASKS.items():
                task.select_option(key)
                self.assertEqual(page.locator("#task-question").text_content(), group["question"][lang])
                self.assertEqual(page.locator("#invoice-guide").is_visible(),
                                 key in ("payments", "counterparty", "trade"))
                self.assertEqual(page.locator("#intent-guide").is_visible(),
                                 key in ("intent", "dependencies", "hardware"))
                expected = [sources[k]["name"] for k in group["ids"]]
                self.assertEqual(rows.locator(".tags strong").all_text_contents(), expected)
                self.assertTrue(page.locator("#selected").is_disabled())
                self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))

        # A manually selected reference remains in the packet across tasks and resets.
        task.select_option("software")
        page.locator("#coverage").select_option("manual")
        page.locator("#query").fill("CycloneDX")
        self.assertEqual(rows.count(), 1)
        rows.locator("button").press("Enter")
        task.select_option("tender")
        self.assertTrue(page.locator("#empty").is_visible())
        page.locator("#reset").click()
        self.assertEqual(task.input_value(), "")
        self.assertEqual(page.locator("#task-question").text_content(), "")
        self.assertTrue(page.locator("#more").is_visible())
        task.select_option("tender")
        page.locator("#query").fill("uk-procurement-73")
        rows.locator("button").click()
        page.locator("#language").click()
        page.locator("#selected").click()
        flags = page.locator("#command").input_value().split(" --proposal")[0]
        self.assertEqual(flags, "./scripts/review --atlas start --source digital-cyclonedx"
                                " --source uk-procurement-73")
        self.assertIn("Reference only", page.locator("#choices").inner_text())
        toggle = page.locator("#mandate")
        toggle.check()
        self.assertTrue(page.locator("#command").input_value().endswith(" --intent intent.json"))
        toggle.uncheck()
        self.assertNotIn("--intent", page.locator("#command").input_value())
        page.locator("#advance").check()
        self.assertTrue(page.locator("#command").input_value().endswith(" --advance advance.json"))
        page.locator("#close").click()
        page.locator("#reset").click()
        task.select_option("counterparty")
        page.locator("#query").fill("GLEIF")
        page.locator('#risk-links [data-path="advance"]').click()
        self.assertEqual(task.input_value(), "advance")
        self.assertEqual(page.locator("#query").input_value(), "")
        self.assertEqual(rows.count(), len(TASKS["advance"]["ids"]))
        self.assertIn("WSE supplier advance policy", rows.first.inner_text())
        for i, status in enumerate(["human-review", "investigate", "hold"]):
            page.locator("#advance-steps button").nth(i).click()
            self.assertEqual(page.locator("#advance-result").get_attribute("data-status"), status)
            if i == 1:
                page.locator("#advance-open summary").click()
                self.assertEqual(page.locator("#advance-open li").count(), 7)
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.assertIn("$10,000", page.locator("#advance-notes").inner_text())
        page.locator("#language").click()
        self.assertIn("暫緩", page.locator("#advance-state").inner_text())
        page.locator('#risk-links [data-path="credit"]').click()
        page.locator('#risk-links [data-path="payments"]').click()
        self.assertEqual(task.input_value(), "payments")
        self.assertFalse(page.locator("#selected").is_disabled())
        self.assertFalse(requests)
        self.assertFalse(errors)
