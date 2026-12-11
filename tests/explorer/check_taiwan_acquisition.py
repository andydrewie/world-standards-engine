"""Verify live related-party acquisition decisions in both interface languages."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from threading import Thread

from playwright.sync_api import expect, sync_playwright

from apps.explorer.server import ExplorerHandler, ThreadingHTTPServer
from tests.explorer.check import matches, no_overflow, screenshot
from tests.explorer.check_taiwan import _brief, _finding, _request, _select

WORKFLOW = "related-party-acquisition"
INITIAL_WORKFLOW = "regulatory-change"
ORDINARY_APPROVAL = "tw.acq.art15.ordinary-approval"
SHAREHOLDER_APPROVAL = "tw.acq.art15.shareholders"
DISCLOSURE = "tw.acq.art31.disclosure"
FIXED_APPROVAL_THRESHOLD = '[data-acquisition-row="tw.acquire.approval.fixed300m"]'
AUTHORITY = re.compile(r"^https://law\.fsc\.gov\.tw/.*FL021987")


def _group(page, group):
    return page.locator(f'[data-acquisition-group="{group}"]')


def _acquisition(result):
    matches(result["hypothetical"], True, "Hypothetical transaction status")
    matches(result["proposedAlternativeId"], "acquire-as-proposed", "Proposed plan")
    matches(
        sorted(option["id"] for option in result["alternatives"]),
        ["acquire-as-proposed", "defer-acquisition"],
        "Acquisition alternatives",
    )
    return result["evidence"]["acquisition"]


def _validate_rows(page, evidence, locale):
    for key in ("inputs", "thresholds", "timing"):
        group = _group(page, key)
        expect(group).to_be_visible()
        values = evidence[key]
        if not values:
            raise RuntimeError(f"The {key} group has no assessment evidence.")
        expect(group.locator("[data-acquisition-row]")).to_have_count(len(values))
        for row in values:
            element = group.locator(f'[data-acquisition-row="{row["id"]}"]')
            expect(element).to_have_attribute("data-acquisition-kind", row["kind"])
            expect(element.locator("dt")).to_have_text(row["label"][locale])
            expect(element.locator(".acquisition-value")).to_have_text(row["value"][locale])
            if "state" in row:
                expect(element).to_have_attribute("data-acquisition-state", row["state"])


def _trace(page, result, *, mobile=False):
    trace = page.locator("#tw-evaluator-trace")
    if mobile:
        trace.locator("summary").tap()
    else:
        trace.locator("summary").click()
    for key in ("inputSha256", "binarySha256"):
        expect(trace.get_by_text(result["evaluator"][key], exact=True)).to_be_visible()


def _cli_parity(result):
    completed = subprocess.run(
        [
            sys.executable, "-m", "wse",
            "--company", result["companyId"], "--workflow", WORKFLOW,
            "--variant", result["parameters"]["variant"],
            "--action-date", result["actionDate"], "--knowledge-date", result["knowledgeDate"],
        ],
        check=True, capture_output=True, text=True,
    )
    cli = json.loads(completed.stdout)
    for key in ("status", "evaluator"):
        matches(cli[key], result[key], f"CLI and live API {key}")
    matches(cli["evidence"]["acquisition"], result["evidence"]["acquisition"], "CLI and live API acquisition evidence")


def desktop(browser, url, images):
    page = browser.new_page(viewport={"width": 1440, "height": 1000}, accept_downloads=True)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    _request(page, lambda: page.goto(url), company="tsmc", workflow=INITIAL_WORKFLOW, variant="baseline")
    _select(page, "workflow", WORKFLOW, company="tsmc", workflow=WORKFLOW)
    below = _select(page, "variant", "equipment-below", company="tsmc", workflow=WORKFLOW, variant="equipment-below")
    below_evidence = _acquisition(below)
    matches(_finding(below, ORDINARY_APPROVAL)["applicability"], "not-applicable",
            "Equipment below the independent fixed-amount boundary")
    _validate_rows(page, below_evidence, "en")
    expect(page.locator(FIXED_APPROVAL_THRESHOLD)).to_have_attribute("data-acquisition-state", "no")
    expect(_group(page, "inputs").locator('[data-acquisition-kind="hypothetical"]').get_by_text(
        re.compile(r"(?<!\d)299,?999,?999(?!\d)"),
    ).first).to_be_visible()

    equal = _select(page, "variant", "equipment-equal", company="tsmc", workflow=WORKFLOW, variant="equipment-equal")
    equal_evidence = _acquisition(equal)
    matches(_finding(equal, ORDINARY_APPROVAL)["applicability"], "applicable",
            "Equality at the independent fixed-amount boundary")
    if equal["evaluator"]["inputSha256"] == below["evaluator"]["inputSha256"]:
        raise RuntimeError("Crossing the amount boundary reused the prior evaluator inputs.")
    matches(equal["evaluator"]["binarySha256"], below["evaluator"]["binarySha256"],
            "One authoritative evaluator across amount presets")
    _validate_rows(page, equal_evidence, "en")
    expect(page.locator(FIXED_APPROVAL_THRESHOLD)).to_have_attribute("data-acquisition-state", "yes")
    inputs = _group(page, "inputs")
    expect(inputs.locator('[data-acquisition-kind="hypothetical"]').get_by_text(
        re.compile(r"(?<!\d)300,?000,?000(?!\d)"),
    ).first).to_be_visible()
    for identifier in ("paidInCapital", "totalAssets"):
        denominator = inputs.locator(f'[data-acquisition-row="{identifier}"]')
        expect(denominator).to_have_attribute("data-acquisition-kind", "public-evidence")
        expect(denominator.locator("a")).to_be_visible()
    expect(page.get_by_text("Hypothetical transaction", exact=True)).to_be_visible()
    source_links = page.locator('[data-alternative="acquire-as-proposed"] .acquisition-citations a')
    expect(source_links.first).to_be_visible()
    if not any(AUTHORITY.search(link.get_attribute("href") or "") for link in source_links.all()):
        raise RuntimeError("The scoped finding does not link to the FSC source.")
    _trace(page, equal)
    no_overflow(page, "Acquisition threshold desktop")
    _group(page, "thresholds").locator(":scope > summary").scroll_into_view_if_needed()
    screenshot(page, images, "taiwan-acquisition-thresholds-desktop.png")
    _cli_parity(equal)

    umc = _select(page, "company", "umc", company="umc", workflow=WORKFLOW, variant="equipment-equal")
    matches(umc["evaluator"]["binarySha256"], equal["evaluator"]["binarySha256"], "One evaluator across issuers")
    expect(_group(page, "inputs").locator('[data-acquisition-kind="public-evidence"]').first).to_be_visible()
    tsmc_assets = next(row["value"]["en"] for row in equal_evidence["inputs"] if row["id"] == "totalAssets")
    umc_assets = next(row["value"]["en"] for row in _acquisition(umc)["inputs"] if row["id"] == "totalAssets")
    if tsmc_assets == umc_assets:
        raise RuntimeError("The issuer switch reused the other company's total assets.")
    baseline = _select(page, "variant", "baseline", company="umc", workflow=WORKFLOW)
    matches(_finding(baseline, SHAREHOLDER_APPROVAL)["applicability"], "applicable",
            "Separate UMC shareholder route in the hypothetical property preset")
    brief = _brief(page, "UMC")
    if not re.search("hypothetical", brief, re.IGNORECASE) or ORDINARY_APPROVAL not in brief:
        raise RuntimeError("The English brief omits the hypothetical qualifier or the scoped approval trace.")

    late = _select(page, "variant", "late-disclosure", company="umc", workflow=WORKFLOW, variant="late-disclosure")
    for option in late["alternatives"]:
        matches(option["status"], "conditional", f"Late disclosure leaves {option['id']} conditional")
    deferred = next(option for option in late["alternatives"] if option["id"] == "defer-acquisition")
    disclosure = next(finding for finding in deferred["findings"] if finding["ruleId"] == DISCLOSURE)
    matches(disclosure["applicability"], "applicable", "Deferral retains the past disclosure trigger")
    matches(disclosure["evaluation"], "condition-unmet", "Deferral retains the late disclosure condition")
    expect(page.locator('[data-alternative] > .badge[data-state="ready-within-assessed-scope"]')).to_have_count(0)
    deferral_card = page.locator('[data-alternative="defer-acquisition"]')
    expect(deferral_card.locator(":scope > .badge")).to_have_attribute("data-state", "conditional")
    deferral_card.locator("summary").click()
    expect(deferral_card.get_by_text(DISCLOSURE, exact=True)).to_be_visible()
    expect(deferral_card.get_by_text("Prerequisite unmet", exact=True)).to_be_visible()
    matches(errors, [], "Acquisition English desktop browser errors")
    page.close()


def mobile(browser, url, images):
    page = browser.new_page(
        viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True,
        device_scale_factor=1, accept_downloads=True,
    )
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    _request(page, lambda: page.goto(url), company="tsmc", workflow=INITIAL_WORKFLOW, variant="baseline")
    page.locator("#tw-language").select_option("zh-Hant")
    expect(page.locator("html")).to_have_attribute("lang", "zh-Hant")
    _select(page, "workflow", WORKFLOW, company="tsmc", workflow=WORKFLOW)
    uncertain = _select(page, "variant", "unresolved-party", company="tsmc",
                        workflow=WORKFLOW, variant="unresolved-party")
    matches(_finding(uncertain, ORDINARY_APPROVAL)["applicability"], "unresolved",
            "Unconfirmed counterparty relationship remains unresolved")
    _validate_rows(page, _acquisition(uncertain), "zh-Hant")
    expect(page.get_by_text("假設交易", exact=True)).to_be_visible()
    expect(page.locator('#tw-acquisition [data-acquisition-kind="missing"]').first).to_be_visible()
    history = _select(page, "variant", "unknown-history", company="tsmc",
                      workflow=WORKFLOW, variant="unknown-history")
    matches(_finding(history, ORDINARY_APPROVAL)["applicability"], "unresolved",
            "Incomplete qualifying lookback preserves the approval question")
    expect(page.locator(FIXED_APPROVAL_THRESHOLD)).to_have_attribute("data-acquisition-state", "unknown")
    timing = _group(page, "timing")
    expect(timing.locator("summary")).to_have_text("時序與證據")
    ordered = _select(page, "variant", "same-day-approval", company="tsmc",
                       workflow=WORKFLOW, variant="same-day-approval")
    matches(_finding(ordered, ORDINARY_APPROVAL)["evaluation"], "unresolved",
            "Same-day approval without established sequencing")
    _validate_rows(page, _acquisition(ordered), "zh-Hant")
    _trace(page, ordered, mobile=True)
    rerun = _request(page, lambda: page.locator("#tw-run").tap(), company="tsmc",
                     workflow=WORKFLOW, variant="same-day-approval")
    matches(rerun["evaluator"], ordered["evaluator"], "Exact touchscreen assessment replay")
    no_overflow(page, "Acquisition Traditional Chinese mobile")
    timing.locator("summary").scroll_into_view_if_needed()
    screenshot(page, images, "taiwan-acquisition-timing-mobile-zh-Hant.png")
    brief = _brief(page, re.escape(ordered["company"]["zh-Hant"]), mobile=True)
    if "假設" not in brief or "FL021987" not in brief:
        raise RuntimeError("The Chinese brief omits the hypothetical qualifier or the authority link.")
    matches(errors, [], "Acquisition Traditional Chinese mobile browser errors")
    page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", help="Base URL for an already running explorer.")
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()
    server = None
    if args.url is None:
        server = ThreadingHTTPServer(("127.0.0.1", 0), ExplorerHandler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
    base = args.url or f"http://127.0.0.1:{server.server_address[1]}"
    url = base.rstrip("/") if base.rstrip("/").endswith("/taiwan") else f"{base.rstrip('/')}/taiwan"
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
            desktop(browser, url, args.screenshots)
            mobile(browser, url, args.screenshots)
            print(f"Taiwan acquisition English desktop and Traditional Chinese mobile passed in Chromium {browser.version}.")
            browser.close()
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    main()
