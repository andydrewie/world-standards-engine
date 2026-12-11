"""Verify live evaluator interactions and responsive layout in Chromium."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from threading import Thread

from playwright.sync_api import expect, sync_playwright

from apps.explorer.server import ExplorerHandler, ThreadingHTTPServer


ROOT = Path(__file__).resolve().parents[2]
CASE = "formosa-inspection-release"
API = "/api/assess"
CRA = "eu.cra.article13.4.risk-assessment"
CONTRACT = "contract.customer.release-evidence"


def cli(*options):
    process = subprocess.run(
        [sys.executable, "-m", "wse", CASE, *options],
        cwd=ROOT, text=True, check=True, capture_output=True, timeout=30,
    )
    return json.loads(process.stdout)


def matches(actual, expected, label):
    if actual != expected:
        raise RuntimeError(f"{label}: observed {actual!r}, expected {expected!r}")


def finding(result, identifier):
    proposed = next(
        item for item in result["alternatives"] if item["id"] == result["proposedAlternativeId"]
    )
    return next(item for item in proposed["findings"] if item["ruleId"] == identifier)


def settled(page, status):
    assessment = page.locator("#assessment")
    expect(assessment).to_have_attribute("data-status", status)
    expect(assessment).to_have_attribute("aria-busy", "false")
    expect(page.locator("#failure")).to_be_hidden()


def request(page, action):
    with page.expect_response(lambda response: response.url.endswith(API), timeout=30000) as received:
        action()
    response = received.value
    matches(response.status, 200, "Assessment HTTP status")
    return response.json()


def screenshot(page, directory, name):
    if directory is not None:
        directory.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=directory / name, animations="disabled")


def no_overflow(page, label):
    overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    matches(overflow, 0, f"{label} horizontal overflow")


def check_desktop(browser, url, screenshot_dir):
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    initial = request(page, lambda: page.goto(url))
    matches(initial, cli(), "CLI and HTTP initial assessment")
    settled(page, "review-required")
    expect(page.get_by_role("heading", level=1)).to_have_text(initial["question"])
    expect(page.get_by_label("Question scope")).to_be_visible()
    expect(page.locator("#scenario option:checked")).to_have_text("Inspection device release")
    expect(page.locator("#configuration option:checked")).to_have_text("Revision B")
    no_overflow(page, "Desktop")
    screenshot(page, screenshot_dir, "explorer-desktop.png")

    proposed = page.locator("[data-alternative='substitute']")
    proposed.get_by_text("XBRL and native evidence", exact=True).click()
    approved = proposed.get_by_text("Supporting supplier approval record", exact=True)
    approved.click()
    expect(proposed.get_by_text("fictitious:jade-electronics", exact=True)).to_be_visible()
    expect(proposed.get_by_text("Corroborating fictional sidecar only.", exact=False)).to_be_visible()
    validator = proposed.get_by_text("Processor validation", exact=True)
    validator.click()
    expect(proposed.get_by_text("Arelle 2.48.1", exact=True)).to_be_visible()
    expect(proposed.get_by_text("Passed", exact=True)).to_be_visible()
    no_overflow(page, "Desktop evidence details")
    if screenshot_dir is not None:
        proposed.locator(".evidence-block").first.screenshot(
            path=screenshot_dir / "explorer-evidence.png", animations="disabled",
        )

    limited = request(page, lambda: page.locator("#question-scope").select_option("limited"))
    matches(limited, cli("--scoped-question"), "CLI and HTTP limited assessment")
    settled(page, "conditional")
    expect(page.locator("#scope-note")).to_be_visible()
    matches(finding(limited, CONTRACT)["evaluation"], "satisfied", "Evidence-backed contract finding")

    checkbox = page.locator("#include-bom")
    checkbox.focus()
    changed = request(page, lambda: checkbox.press("Space"))
    matches(changed, cli("--scoped-question", "--without-bom"), "CLI and HTTP after keyboard edit")
    settled(page, "review-required")
    matches(finding(changed, CONTRACT)["evidence"], "missing", "Missing native evidence")
    matches(finding(changed, CRA)["evaluation"], finding(limited, CRA)["evaluation"], "Unchanged CRA requirement")
    if limited["evaluator"]["inputSha256"] == changed["evaluator"]["inputSha256"]:
        raise RuntimeError("A material evidence edit reused the old evaluator inputs")

    def fail_assessment(route):
        route.fulfill(status=503, json={"error": "Injected evaluator outage"})

    page.route("**" + API, fail_assessment)
    page.locator("#run-assessment").click()
    expect(page.locator("#failure")).to_have_text("Injected evaluator outage")
    expect(page.locator("#assessment")).not_to_have_attribute("data-status", "review-required")
    expect(page.locator("#assessment")).to_be_empty()
    page.unroute("**" + API, fail_assessment)
    recovered = request(page, lambda: page.locator("#run-assessment").click())
    matches(recovered, changed, "Frozen-input retry after outage")
    settled(page, "review-required")
    matches(errors, [], "Desktop browser errors")
    page.close()


def check_mobile(browser, url, screenshot_dir):
    page = browser.new_page(
        viewport={"width": 390, "height": 844}, device_scale_factor=1, is_mobile=True, has_touch=True,
    )
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    request(page, lambda: page.goto(url))
    settled(page, "review-required")
    no_overflow(page, "Mobile assessment")
    screenshot(page, screenshot_dir, "explorer-mobile.png")
    toggle = page.get_by_role("button", name="Edit inputs")
    expect(toggle).to_have_attribute("aria-expanded", "false")
    toggle.tap()
    expect(page.locator("#toggle-inputs")).to_have_attribute("aria-expanded", "true")
    expect(page.get_by_label("Jurisdiction profile")).to_be_visible()
    blocked = request(page, lambda: page.locator("#profile").select_option("US"))
    matches(blocked, cli("--profile", "US"), "CLI and mobile HTTP after jurisdiction edit")
    settled(page, "blocked-under-assessed-rules")
    no_overflow(page, "Mobile expanded inputs")
    matches(errors, [], "Mobile browser errors")
    page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=None, help="Optional running World Standards Engine explorer.")
    parser.add_argument("--screenshots", type=Path, help="Directory for observed desktop/mobile screenshots.")
    args = parser.parse_args()
    server = None
    if args.url is None:
        server = ThreadingHTTPServer(("127.0.0.1", 0), ExplorerHandler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
    try:
        url = args.url or f"http://127.0.0.1:{server.server_address[1]}/"
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
            check_desktop(browser, url, args.screenshots)
            check_mobile(browser, url, args.screenshots)
            print(f"Passed desktop (1440×1000) and mobile (390×844) checks in Chromium {browser.version}.")
            browser.close()
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    main()
