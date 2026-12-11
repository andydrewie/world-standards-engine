"""Exercise registry navigation and scoped Taiwan workflow inputs on the live explorer."""

import argparse
import os
from pathlib import Path
from threading import Thread
from urllib.parse import urljoin

from playwright.sync_api import expect, sync_playwright

from apps.explorer.server import ExplorerHandler, ThreadingHTTPServer
from tests.explorer.check import matches, no_overflow, screenshot
from tests.explorer.check_taiwan import ASSESSMENT, _brief, _finding, _request, _select


ACQUISITION = "related-party-acquisition"
ASSURANCE = "assurance-evidence-fit"
FACILITY = "facility-change-of-use"
OPERATIONS = "cross-border-operation"
REPORTING = "regulatory-change"
REUSE = "fact-reuse"
FINAL_APPROVAL = "tw.fac.use.final-approval"
ASSURANCE_PERIOD = "tw.assurance.period"
ASSURANCE_CRITERIA = "tw.assurance.criteria"
UMC_OPINION = "wse.src.tw.assurance.umc-2025-ghg-protocol-statement"
BLOCKED = "blocked-under-assessed-rules"
READY = "ready-within-assessed-scope"


def _check_navigation(page):
    for group, workflows in (
        ("Reporting and evidence", [REPORTING, REUSE, ASSURANCE]),
        ("Operations and facilities", [OPERATIONS, FACILITY]),
        ("Transactions", [ACQUISITION]),
    ):
        for workflow in workflows:
            expect(page.locator(f'#tw-workflow optgroup[label="{group}"] option[value="{workflow}"]')).to_have_count(1)
            expect(page.locator(f'#tw-workflow option[value="{workflow}"]')).to_have_count(1)


def _related(page, workflow, *, company, mobile=False):
    link = page.locator(f'button[data-workflow-link="{workflow}"]')
    activate = link.tap if mobile else link.click
    return _request(page, activate, company=company, workflow=workflow, variant="baseline")


def _scope_edit(page, field, choice, *, company, workflow, variant="baseline"):
    changed = _request(
        page, lambda: page.locator(f"#tw-scope-{field}").select_option(choice),
        company=company, workflow=workflow, variant=variant,
    )
    matches(changed["parameters"]["inputs"], {field: choice} if choice else {}, "Assessed scoped input")
    return changed


def _check_changed_input(before, after):
    matches(after["evaluator"]["binarySha256"], before["evaluator"]["binarySha256"], "One Lean evaluator")
    if after["evaluator"]["inputSha256"] == before["evaluator"]["inputSha256"]:
        raise RuntimeError("A changed evidence input left the Lean input hash unchanged.")


def _check_rule_trace(page, result, rule_id):
    finding = _finding(result, rule_id)
    reading = result["provenance"]["interpretations"][finding["interpretationId"]]
    source = result["provenance"]["sources"][reading["sourceRefs"][0]["sourceId"]]
    proposed = page.locator(f'[data-alternative="{result["proposedAlternativeId"]}"]')
    rule_label = proposed.get_by_text(rule_id, exact=True)
    expect(rule_label).to_be_visible()
    citations = rule_label.locator("xpath=following-sibling::ul[1]")
    expect(citations.get_by_role("link").first).to_have_attribute("href", source["url"])


def _trace_and_brief(page, result, company, language, *, group_id=None, row_id=None, mobile=False):
    evidence = result["evidence"]["workspace"]
    panel = page.locator("#tw-workspace-evidence")
    expect(panel.get_by_role("heading", name=evidence["title"][language])).to_be_visible()
    if row_id:
        section = next(section for section in evidence["sections"] if section["id"] == group_id)
        row = next(item for item in section["rows"] if item["id"] == row_id)
    else:
        group_id, row = next(
            (section["id"], item) for section in evidence["sections"] for item in section["rows"]
            if item.get("sourceId") in result["provenance"]["sources"]
        )
    group = panel.locator(f'[data-workspace-group="{group_id}"]')
    evidence_row = group.locator(f'[data-workspace-row="{row["id"]}"]')
    if group.get_attribute("open") is None:
        group.locator("summary").click()
    expect(evidence_row.get_by_text(row["value"][language], exact=True)).to_be_visible()
    brief_items = [evidence["title"][language], row["value"][language]]
    if row.get("sourceId"):
        source = result["provenance"]["sources"][row["sourceId"]]
        expect(evidence_row.get_by_role("link")).to_have_attribute("href", source["url"])
        brief_items.append(source["url"])
    trace = panel.locator("#tw-workspace-trace")
    trace.locator("summary").click()
    hashes = [result["evaluator"][key] for key in ("inputSha256", "binarySha256")]
    for value in hashes:
        expect(trace.get_by_text(value, exact=True)).to_be_visible()
    output = _brief(page, company, mobile=mobile)
    for value in [*brief_items, *hashes]:
        if value not in output:
            raise RuntimeError(f"The exported brief omits workspace evidence {value!r}.")


def desktop(browser, url, images):
    page = browser.new_page(viewport={"width": 1440, "height": 1000}, accept_downloads=True)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    _request(page, lambda: page.goto(url), company="tsmc", workflow=REPORTING, variant="baseline")
    _check_navigation(page)
    _select(page, "company", "umc", company="umc", workflow=REPORTING)
    _select(page, "workflow", ACQUISITION, company="umc", workflow=ACQUISITION)
    date = page.locator("#tw-action-date")
    knowledge = page.locator("#tw-knowledge-date").input_value()
    _request(page, lambda: date.fill("2026-12-12"), company="umc", workflow=ACQUISITION, variant="baseline")
    dated = _related(page, FACILITY, company="umc")
    matches(dated["actionDate"], "2026-12-12", "Cross-link retained the selected action date")
    matches(dated["knowledgeDate"], knowledge, "Cross-link retained the knowledge date")
    matches(dated["status"], "review-required", "Outside the reviewed facilities editions")
    expect(page.get_by_text("The selected action or knowledge date is outside the reviewed building-use editions.")).to_be_visible()
    expect(page.locator("#tw-company")).to_have_value("umc")
    expect(page.locator("#tw-language")).to_have_value("en")
    expect(page.locator("#tw-scope-permitRecord")).to_have_value("")
    expect(page.locator('button[data-workflow-link="cross-border-operation"]')).to_be_visible()
    baseline = _request(page, lambda: date.fill("2026-12-11"), company="umc", workflow=FACILITY, variant="baseline")
    matches(baseline["status"], "review-required", "Missing site permit record retains uncertainty")
    matches(_finding(baseline, FINAL_APPROVAL)["evaluation"], "unresolved", "Unverified final approval")

    ready = _scope_edit(page, "permitRecord", "issued", company="umc", workflow=FACILITY)
    matches(ready["status"], READY, "Matching modeled approval and permit support")
    matches(_finding(ready, FINAL_APPROVAL)["evaluation"], "satisfied", "Scoped final approval")
    _check_changed_input(baseline, ready)
    adverse = _scope_edit(page, "permitRecord", "construction-consent", company="umc", workflow=FACILITY)
    matches(adverse["status"], BLOCKED, "Construction consent alone cannot establish lawful use")
    matches(_finding(adverse, FINAL_APPROVAL)["evaluation"], "blocked", "Construction consent is not the final approval")
    _check_rule_trace(page, adverse, FINAL_APPROVAL)
    _check_changed_input(ready, adverse)
    page.locator("#tw-result .hero").scroll_into_view_if_needed()
    no_overflow(page, "Taiwan facility workspace desktop")
    screenshot(page, images, "taiwan-facility-workspace-desktop.png")
    _trace_and_brief(page, adverse, "UMC", "en")

    page.locator("#tw-knowledge-date").fill("")
    expect(page.locator("#tw-result")).to_be_empty()
    expect(page.locator("#tw-result")).not_to_have_attribute("data-status", BLOCKED)
    expect(page.locator("#tw-result")).to_have_attribute("aria-busy", "false")
    expect(page.locator("#tw-download")).to_be_disabled()
    expect(page.get_by_role("status")).to_have_text("Enter both the action date and the knowledge date.")
    restored = _request(page, lambda: page.locator("#tw-knowledge-date").fill(knowledge), company="umc",
                        workflow=FACILITY, variant="baseline")
    matches(restored, adverse, "Exact replay after restoring the knowledge date")

    _related(page, ACQUISITION, company="umc")
    expect(page.locator("#tw-scope-inputs")).to_be_hidden()
    _related(page, FACILITY, company="umc")
    expect(page.locator("#tw-scope-permitRecord")).to_have_value("")
    expect(date).to_have_value("2026-12-11")
    rejected = page.request.post(urljoin(url, ASSESSMENT), data={
        "companyId": "umc", "workflowId": FACILITY, "variant": "baseline",
        "overrides": {"inputs": {"permitRecord": "unsigned-letter"}},
    })
    matches(rejected.status, 400, "The API rejects an unsupported scoped input choice")
    if "permitRecord" not in rejected.json()["error"]:
        raise RuntimeError("The input validation error does not identify the bad field.")

    _select(page, "workflow", ASSURANCE, company="umc", workflow=ASSURANCE)
    opinion = _select(page, "variant", "underlying", company="umc", workflow=ASSURANCE, variant="underlying")
    matches(opinion["status"], BLOCKED, "UMC's public opinion uses GHG Protocol inventory criteria")
    matches(_finding(opinion, ASSURANCE_CRITERIA)["evaluation"], "blocked", "Exact inventory-criteria mismatch")
    matches(_finding(opinion, "tw.assurance.boundary")["evaluation"], "unresolved", "Exact site coverage remains open")
    _trace_and_brief(page, opinion, "UMC", "en", group_id="statement", row_id="engagement-criteria")
    expect(page.get_by_text("Terms for use and reliance", exact=True)).to_be_visible()
    page.locator('[data-workspace-row="engagement-criteria"]').scroll_into_view_if_needed()
    screenshot(page, images, "taiwan-umc-ghg-protocol-desktop.png")
    earlier = _request(page, lambda: page.locator("#tw-knowledge-date").fill("2026-12-10"), company="umc",
                       workflow=ASSURANCE, variant="underlying")
    matches(earlier["status"], "review-required", "The UMC opinion had yet to enter the evidence snapshot")
    if UMC_OPINION in earlier["provenance"]["sources"]:
        raise RuntimeError("The UMC opinion leaked into an earlier evidence snapshot.")
    matches(errors, [], "Taiwan workspace desktop browser errors")
    page.close()


def mobile(browser, url, images):
    page = browser.new_page(
        viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True,
        device_scale_factor=1, accept_downloads=True,
    )
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    _request(page, lambda: page.goto(url), company="tsmc", workflow=REPORTING, variant="baseline")
    _select(page, "workflow", REUSE, company="tsmc", workflow=REUSE)
    page.locator("#tw-language").select_option("zh-Hant")
    _related(page, ASSURANCE, company="tsmc", mobile=True)
    expect(page.locator("html")).to_have_attribute("lang", "zh-Hant")
    expect(page.get_by_role("heading", name="確信證據適用範圍")).to_be_visible()
    expect(page.get_by_label("指定報告期間")).to_have_value("")
    public_opinion = _select(page, "variant", "underlying", company="tsmc", workflow=ASSURANCE, variant="underlying")
    matches(public_opinion["status"], READY, "Signed underlying opinion in the requested scope")
    _trace_and_brief(page, public_opinion, "TSMC", "zh-Hant", group_id="statement", row_id="document", mobile=True)
    ready = _select(page, "variant", "matched-example", company="tsmc", workflow=ASSURANCE, variant="matched-example")
    matches(ready["status"], READY, "Illustrative document in the requested scope")
    adverse = _scope_edit(page, "period", "fy2024", company="tsmc", workflow=ASSURANCE, variant="matched-example")
    matches(adverse["status"], BLOCKED, "Prior year is outside the document's scope")
    matches(_finding(adverse, ASSURANCE_PERIOD)["evaluation"], "blocked", "Refused mismatched assurance period")
    _check_rule_trace(page, adverse, ASSURANCE_PERIOD)
    _check_changed_input(ready, adverse)
    page.locator("#tw-language").select_option("en")
    expect(page.get_by_label("Requested period")).to_have_value("fy2024")
    page.locator("#tw-language").select_option("zh-Hant")
    expect(page.get_by_label("指定報告期間")).to_have_value("fy2024")
    page.locator("#tw-result .hero").scroll_into_view_if_needed()
    no_overflow(page, "Taiwan assurance workspace mobile")
    screenshot(page, images, "taiwan-assurance-workspace-mobile-zh-Hant.png")
    _trace_and_brief(page, adverse, "TSMC", "zh-Hant", group_id="match", row_id="period", mobile=True)

    _related(page, REUSE, company="tsmc", mobile=True)
    expect(page.locator("#tw-variant")).to_have_value("baseline")
    expect(page.locator("#tw-scope-inputs")).to_be_hidden()
    _related(page, ASSURANCE, company="tsmc", mobile=True)
    expect(page.locator("#tw-variant")).to_have_value("baseline")
    expect(page.get_by_label("指定報告期間")).to_have_value("")
    expect(page.locator("html")).to_have_attribute("lang", "zh-Hant")
    matches(errors, [], "Taiwan workspace mobile browser errors")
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
            print(f"Taiwan workspace desktop and Traditional Chinese mobile checks passed in Chromium {browser.version}.")
            browser.close()
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    main()
