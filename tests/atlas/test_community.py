"""A grant condition can change without conferring authority or ranking people."""

from copy import deepcopy
import json
import os
from pathlib import Path
from shutil import which
import unittest
from unittest.mock import patch

from playwright.sync_api import sync_playwright

from wse import atlas, community, community_site

FIRST, REFUSAL, CORRECTION = "2027-01-04", "2027-01-05", "2027-01-06"
OUTCOMES = ("unresolved", "condition-unmet", "satisfied")


class GrantExample(unittest.TestCase):
    def setUp(self):
        self.case = community.example()
        self.cart = self.case["projects"][1]["packet"]

    def test_dated_evidence_and_replay(self):
        prior = community.review(self.case, FIRST)
        for i, day in enumerate((FIRST, REFUSAL, CORRECTION)):
            room, cart = community.review(self.case, day)
            self.assertEqual(room["findings"], prior[0]["findings"])
            self.assertEqual([r["evaluation"] for r in room["findings"]], ["satisfied", "satisfied"])
            self.assertEqual([r["evaluation"] for r in cart["findings"]], ["satisfied", OUTCOMES[i]])
            venue = cart["findings"][1]["evidenceReview"]
            self.assertEqual(venue["state"], ("unknown", "no", "yes")[i])
            self.assertEqual([r["ref"] for r in venue["latest"]], ([], ["MARKET-05"], ["MARKET-06"])[i])
            self.assertEqual(cart["excludedLater"], 2 - i)
            for result in room, cart:
                self.assertIs(result["executionAuthorized"], False)
                self.assertIs(result["decisionBrief"]["authority"]["executionAuthorized"], False)
        self.assertEqual(community.review(self.case, FIRST), prior)
        # A different history or target is context for the committee only.
        self.case["projects"][1].update(targetFamilies=4000, previousAttendance={"families": 3999})
        self.assertEqual(community.review(self.case, FIRST), prior)

    def test_wrong_site_wrong_date_conflict_and_withdrawal(self):
        source = self.case["source"]
        directory = {source["id"]: source}
        for change, expected in ((dict(site="EAST-HALL"), "wrong-site"),
                                 (dict(period="2027-01-24"), "wrong-period"),
                                 (dict(state="withdrawn"), "withdrawn"),
                                 (dict(state="no"), "conflict")):
            with self.subTest(expected=expected):
                packet = deepcopy(self.cart)
                if expected == "conflict":
                    packet["records"].append(dict(packet["records"][-1], ref="SECOND-REPLY"))
                packet["records"][-1].update(change)
                free, venue = atlas.review(packet, directory, CORRECTION)["findings"]
                self.assertEqual(free["evaluation"], "satisfied")
                self.assertEqual(venue["evaluation"], "unresolved")
                self.assertEqual(venue["evidenceReview"]["fit"], expected)
        # A reply for the room cannot support the cart, even with the same date and site.
        self.cart["records"][-1]["scope"] = self.case["projects"][0]["packet"]["records"][-1]["scope"]
        venue = atlas.review(self.cart, directory, CORRECTION)["findings"][1]
        self.assertEqual(venue["evidenceReview"]["fit"], "wrong-scope")
        self.assertEqual(venue["evaluation"], "unresolved")

    def test_publication_requires_the_pinned_case_and_matching_results(self):
        result = community.review(self.case, FIRST)
        self.case["projects"][0]["name"][0] = "Substitution"
        with patch.object(community, "load", return_value=self.case), self.assertRaisesRegex(ValueError, "Unexpected"):
            community_site.page()
        for key in ("authority", "outcome", "record"):
            altered = deepcopy(result)
            if key == "authority":
                altered[0]["executionAuthorized"] = True
            elif key == "outcome":
                altered[1]["findings"][1]["evaluation"] = "condition-unmet"
            else:
                altered[0]["findings"][1]["evidenceReview"]["latest"] = []
            with patch.object(community, "review", return_value=altered), self.assertRaisesRegex(ValueError, "Review"):
                community_site.page()


class GrantReader(unittest.TestCase):
    def test_english_and_traditional_chinese_reader(self):
        html = community_site.page()
        data = html.split('<script id="book" type="application/json">')[1].split("</script>")[0]
        views = json.loads(data)["views"]
        url = "https://example.test/community/"
        errors = []

        def serve(route):
            if not route.request.url.startswith(url) or route.request.resource_type != "document":
                errors.append(route.request.url)
            route.fulfill(body=html, content_type="text/html; charset=utf-8")

        with sync_playwright() as pw:
            fallback = None if Path(pw.chromium.executable_path).exists() else which("chromium")
            browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN") or fallback)
            try:
                for width in (320, 1280):
                    page = browser.new_page(viewport=dict(width=width, height=720))
                    page.route("**/*", serve)
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    q = page.locator
                    for zh, lang in enumerate(("en", "zh-Hant")):
                        suffix = "?lang=zh-Hant" if zh else ""
                        page.goto(url + suffix)
                        for i, view in enumerate(views):
                            with self.subTest(width=width, language=lang, day=view["date"]):
                                q("#dates a").nth(i).press("Enter")
                                self.assertEqual(page.url, url + "?date=" + view["date"] + ("&lang=zh-Hant" if zh else ""))
                                page.reload()
                                self.assertEqual(q("html").get_attribute("lang"), lang)
                                self.assertEqual(q("#reply").get_attribute("data-state"), OUTCOMES[i])
                                self.assertEqual(q("#dates [aria-current] time").get_attribute("datetime"), view["date"])
                                self.assertIn("董事會" if zh else "board", q("#authority").inner_text())
                                self.assertIn("家長" if zh else "Parent", q("#discussion").inner_text())
                                self.assertIn("12 戶" if zh else "12 families", q("#ROOM").inner_text())
                                self.assertIn("未提供紀錄" if zh else "No count supplied", q("#CART").inner_text())
                                if i == 0:
                                    missing = "尚無市場管理處的回覆紀錄。" if zh else "No market reply is on file."
                                    for element in ("#headline", "#dates a:first-child > span", "#CART dd:last-child"):
                                        self.assertEqual(q(element).inner_text(), missing)
                                for key in ("ROOM", "CART", "trace"):
                                    q("#" + key + " summary").press("Enter")
                                letters = q("#CART details").inner_text()
                                self.assertEqual("MARKET-05" in letters, i >= 1)
                                self.assertEqual("MARKET-06" in letters, i == 2)
                                self.assertIn("HALL-04", q("#ROOM details").inner_text())
                                self.assertEqual(json.loads(q("#trace pre").inner_text()), view["results"])
                                self.assertFalse(page.evaluate("document.documentElement.scrollWidth > innerWidth"))
                        q("#lang").press("Enter")
                        self.assertEqual(q("html").get_attribute("lang"), "en" if zh else "zh-Hant")
                        self.assertEqual(q("#reply").get_attribute("data-state"), OUTCOMES[2])
                        page.go_back()
                        self.assertEqual(q("html").get_attribute("lang"), lang)
                        page.go_back()
                        self.assertEqual(q("#reply").get_attribute("data-state"), OUTCOMES[1])
                    for invalid in ("?date=2027-01-07", "?date=" + FIRST + "&date=" + CORRECTION):
                        page.goto(url + invalid)
                        self.assertTrue(q("#invalid").is_visible())
                        self.assertFalse(q("#reader").is_visible())
                    page.close()
            finally:
                browser.close()
        self.assertFalse(errors)
