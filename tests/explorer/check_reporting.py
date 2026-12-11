"""Exercise the new reporting scenario through the live desktop and mobile explorer."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from threading import Thread

from playwright.sync_api import expect, sync_playwright

from apps.explorer.server import ExplorerHandler, ThreadingHTTPServer
from tests.explorer.check import ROOT, finding, matches, no_overflow, request, screenshot, settled

CASE = "formosa-us-annual-reporting"
SEC = "us.sec.regsx.3-01.audited-balance-sheets"
EPA = "us.epa.ghgrp.ry2025.stationary-combustion-report"
INTERNAL = "internal.formosa.annual-reporting.facility-lineage"


def cli(*flags):
    command = [sys.executable, "-m", "wse", CASE, "--scoped-question", *flags]
    process = subprocess.run(command, cwd=ROOT, text=True, check=True, capture_output=True, timeout=120)
    return json.loads(process.stdout)


def change_scenario(page):
    expect(page.locator("#scenario")).to_be_enabled()
    settled(page, "review-required")
    full = request(page, lambda: page.locator("#scenario").select_option(CASE))
    matches(full["decisionId"], CASE, "Selected reporting scenario")
    settled(page, "review-required")
    narrow = request(page, lambda: page.locator("#question-scope").select_option("limited"))
    settled(page, "conditional")
    return narrow


def desktop(browser, url, images):
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url)
    baseline = change_scenario(page)
    matches(baseline, cli(), "Reporting HTTP matches CLI")
    matches(finding(baseline, SEC)["evaluation"], "condition-unmet", "Comparative sheet condition")
    matches(finding(baseline, EPA)["evaluation"], "satisfied", "Scoped emissions plan")
    matches(baseline["recommendation"]["alternativeId"], "complete", "Costed eligible alternative")
    page.locator("[data-alternative='approve-draft']").get_by_text("Open requirements (1)", exact=True).click()
    no_overflow(page, "Desktop reporting")
    screenshot(page, images, "explorer-reporting-desktop.png")

    option = page.locator("[data-alternative='approve-draft']")
    option.get_by_text("XBRL and native evidence", exact=True).click()
    option.get_by_text("Processor validation", exact=True).click()
    expect(option.get_by_text("sec-dei-fasb-us-gaap-2025-xbrl-json@1.0.0", exact=True)).to_be_visible()
    expect(option.get_by_text("Facility greenhouse-gas reporting", exact=True)).to_be_visible()
    expect(option.get_by_text("26700–27550 tCO2e", exact=True)).to_be_visible()
    if images is not None:
        option.get_by_text("Facility greenhouse-gas reporting", exact=True).locator("..").screenshot(
            path=images / "explorer-reporting-facility.png", animations="disabled"
        )

    def later_review():
        date = page.locator("#knowledge-date")
        date.fill("2026-04-02")

    hold = request(page, later_review)
    matches(hold, cli("--knowledge-date", "2026-04-02"), "Later review HTTP matches CLI")
    settled(page, "review-required")
    matches(finding(hold, SEC), finding(baseline, SEC), "SEC finding stable under internal review")
    matches(finding(hold, EPA), finding(baseline, EPA), "EPA finding stable under internal review")
    matches(finding(hold, INTERNAL)["reason"], "interpretation-unresolved", "Internal interpretation hold")
    expect(page.get_by_text("Review required", exact=True).first).to_be_visible()
    no_overflow(page, "Desktop review hold")
    screenshot(page, images, "explorer-reporting-review-hold.png")
    matches(errors, [], "Reporting desktop browser errors")
    page.close()


def mobile(browser, url, images):
    page = browser.new_page(
        viewport={"width": 390, "height": 844}, device_scale_factor=1, is_mobile=True, has_touch=True,
    )
    page.goto(url)
    toggle = page.locator("#toggle-inputs")
    expect(toggle).to_have_accessible_name("Edit inputs")
    toggle.tap()
    expect(toggle).to_have_accessible_name("Hide inputs")
    baseline = change_scenario(page)
    toggle.tap()
    expect(toggle).to_have_accessible_name("Edit inputs")
    no_overflow(page, "Mobile reporting")
    screenshot(page, images, "explorer-reporting-mobile.png")
    toggle.tap()
    expect(toggle).to_have_accessible_name("Hide inputs")
    result = request(page, lambda: page.locator("#include-report").tap())
    matches(result, cli("--without-report"), "Missing issued report HTTP matches CLI")
    settled(page, "review-required")
    matches(finding(result, SEC)["evaluation"], "unresolved", "Missing issued report")
    matches(finding(result, EPA), finding(baseline, EPA), "EPA finding stable without issued financial report")
    no_overflow(page, "Mobile reporting inputs")
    page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", help="Optional running explorer.")
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()
    server = None
    if not args.url:
        server = ThreadingHTTPServer(("127.0.0.1", 0), ExplorerHandler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
    url = args.url or f"http://127.0.0.1:{server.server_address[1]}/"
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
            desktop(browser, url, args.screenshots)
            mobile(browser, url, args.screenshots)
            print(f"Passed reporting desktop and mobile workflows in Chromium {browser.version}.")
            browser.close()
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    main()
