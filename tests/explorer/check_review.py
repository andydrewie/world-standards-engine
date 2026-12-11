"""Verify that the explorer shows the selected interpretation review and its cutoff."""

import argparse
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

from apps.explorer.server import ExplorerHandler, ThreadingHTTPServer
from operations.review_drill import frozen_fixture, proposed_finding, review_catalog
from tests.explorer.check import matches, no_overflow, request, settled


def _check(browser, url, fixture, *, width, height, mobile, screenshots):
    page = browser.new_page(
        viewport={"width": width, "height": height}, is_mobile=mobile, has_touch=mobile,
    )
    request(page, lambda: page.goto(url))
    if mobile:
        page.get_by_role("button", name="Edit inputs").tap()
    selector = page.locator("#scenario")
    if selector.input_value() != fixture["scenarioId"]:
        request(page, lambda: selector.select_option(fixture["scenarioId"]))
    original = request(page, lambda: page.locator("#question-scope").select_option("limited"))
    settled(page, fixture["expected"]["baselineStatus"])

    revised = request(page, lambda: page.locator("#knowledge-date").fill(fixture["revised"]["knowledgeDate"]))
    settled(page, fixture["expected"]["revisedStatus"])
    interpretation = revised["provenance"]["interpretations"][fixture["interpretationId"]]
    details = page.locator(".finding").filter(has_text=interpretation["title"])
    details.locator(":scope > summary").click()
    expect(details.get_by_text("An open interpretation prevents a determination.", exact=True)).to_be_visible()
    expect(details.get_by_text("Evaluation deferred until review is resolved", exact=True)).to_be_visible()
    expect(details.get_by_text("Review version", exact=True)).to_be_visible()
    expect(details.get_by_text(fixture["reviewRevision"]["version"], exact=True)).to_be_visible()
    expect(details.get_by_text(fixture["reviewRevision"]["recordedAt"], exact=True)).to_be_visible()
    expect(details.get_by_text(fixture["reviewRevision"]["reason"], exact=True)).to_be_visible()
    matches(proposed_finding(revised, fixture["ruleId"])["interpretationReview"], "unresolved",
            "Interpretation review from the revised evaluator response")
    independent = fixture["unrelatedRuleId"]
    matches(proposed_finding(revised, independent), proposed_finding(original, independent),
            "Independent CRA finding across review change")
    no_overflow(page, "Interpretation review detail")
    if screenshots is not None and not mobile:
        screenshots.mkdir(parents=True, exist_ok=True)
        details.screenshot(path=screenshots / "explorer-interpretation-review.png", animations="disabled")
    page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()
    fixture = frozen_fixture()
    with review_catalog(fixture), ThreadingHTTPServer(("127.0.0.1", 0), ExplorerHandler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_address[1]}/"
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
                _check(browser, url, fixture, width=1440, height=1000, mobile=False, screenshots=args.screenshots)
                _check(browser, url, fixture, width=390, height=844, mobile=True, screenshots=args.screenshots)
                print(f"Interpretation review presentation passed at desktop and mobile widths in Chromium {browser.version}.")
                browser.close()
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
