"""Exercise the live ECO-17 material decision in Chromium, including a failed reassessment."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import urljoin
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

from adapters import xbrl
from apps.explorer.server import ExplorerHandler, ThreadingHTTPServer
from tests.explorer.check import ROOT, finding, matches, no_overflow, screenshot

API = "/api/change"
READY = "ready-within-assessed-scope"
REVIEW = "review-required"
BLOCKED = "blocked-under-assessed-rules"
SHEET = "tw.change.sheet"
EXPORTS = ("#brief", "#export", "#xbrl")


def assess(page, action, status, winner, **changed):
    with page.expect_response(
        lambda r: r.url.endswith(API) and r.request.method == "POST", timeout=90000
    ) as response:
        action()
    result = response.value.json()
    matches(response.value.status, 200, "ECO-17 assessment HTTP status")
    for key, value in changed.items():
        matches(result["request"][key], value, f"Applied {key} input")
    matches(result["status"], status, "Proposed change status")
    matches(result["recommendation"]["alternativeId"], winner, "Recommended alternative")
    expect(page.locator("#result")).to_have_attribute("data-status", status)
    expect(page.locator("#decision [data-state]")).to_have_attribute("data-state", status)
    expect(page.locator("#winner")).to_have_attribute("data-id", winner or "")
    expect(page.locator("#winner")).to_be_visible()
    if winner:
        language = page.locator("html").get_attribute("lang")
        expect(page.locator("#winner")).to_have_text(result["options"][winner]["zh" if language == "zh-Hant" else "label"])
    for control in EXPORTS:
        expect(page.locator(control)).to_be_enabled()
    no_overflow(page, f"ECO-17 {changed}")
    return result


def reveal(control):
    # Reach advanced fields through the same disclosures as a visitor.
    ancestors = control.locator("xpath=ancestor::details[not(@open)]")
    for _ in range(ancestors.count()):
        ancestors.first.locator(":scope > summary").click()
    expect(control).to_be_visible()
    return control


def select(page, key, value, status, winner):
    control = reveal(page.locator("#" + key))
    expect(control).to_have_accessible_name(re.compile(r"\S"))
    return assess(page, lambda: control.select_option(value), status, winner, **{key: value})


def snapshot(page, day, status, winner, *, mobile=False):
    button = reveal(page.locator(f'[data-date="{day}"]'))
    return assess(page, button.tap if mobile else button.click, status, winner, knowledge=day)


def inspect_sheet(page, result, evaluation, images, *, mobile=False):
    sheet = finding(result, SHEET)
    matches(sheet["evaluation"], evaluation, "Applicable sheet evidence")
    provenance = result["provenance"]
    reading = provenance["interpretations"][sheet["interpretationId"]]
    regulation = provenance["sources"]["tw.mol.sds.2026"]
    trace = page.locator(f'[data-rule="{SHEET}"]').first
    summary = reveal(trace).locator(":scope > summary")
    expect(summary).to_have_accessible_name(re.compile(r"\S"))
    if trace.get_attribute("open") is None:
        summary.tap() if mobile else summary.press("Enter")
    anchor = trace.locator('a[href*="N0060054"]').first
    expect(anchor).to_be_visible()
    expect(anchor).to_have_attribute("href", regulation["url"])
    expect(trace).to_contain_text(reading["propositionZh" if mobile else "proposition"])
    expect(trace).to_contain_text(result["options"]["switch"]["lot"])
    expect(trace).to_contain_text(sheet["reason"])
    expect(summary.locator("[data-state]")).to_have_attribute("data-state", evaluation)
    summary.evaluate("n => n.scrollIntoView({block: 'start', behavior: 'instant'})")
    no_overflow(page, "Expanded statutory evidence")
    suffix = "mobile-zh-Hant" if mobile else "desktop"
    screenshot(page, images, f"change-source-{suffix}.png")
    statutory = trace.locator("details").first
    statutory.locator("summary").click()
    article = next(item for item in regulation["provisions"] if item["article"] == "14")
    expect(statutory.get_by_text(article["text"], exact=False)).to_be_visible()
    checks = trace.locator("details").last
    checks.locator("summary").click()
    checked = json.loads(checks.locator("pre").inner_text())
    matches(checked["checks"], provenance["proofs"], "Proof references")
    matches(checked["requires"], provenance["rules"][SHEET]["requires"], "Evidence predicate")
    matches(checked["sourceRefs"], reading["sourceRefs"], "Primary source identifiers")
    no_overflow(page, "Expanded source and proof record")


def check_xbrl(path, result):
    # Revalidate what arrived in the download, and independently check the bundled files.
    with ZipFile(path) as archive, TemporaryDirectory() as directory:
        files = ["assessment.json", "validation.json", *xbrl.TAXONOMY_FILES]
        matches(sorted(archive.namelist()), sorted(files), "Standalone XBRL package members")
        for name in xbrl.TAXONOMY_FILES:
            if archive.read(name) != (xbrl.TAXONOMY_DIR / name).read_bytes():
                raise RuntimeError(f"Downloaded taxonomy differs from reviewed file {name}")
        report = Path(directory) / "assessment.json"
        report.write_bytes(archive.read("assessment.json"))
        validated = xbrl.read_report(report)
        matches(validated["validation"], json.loads(archive.read("validation.json")), "Arelle receipt")
    facts = {a["factId"]: a for a in validated["assertions"]}
    matches(facts["assessmentStatus"]["value"], result["status"], "Reported decision status")
    matches(facts["assessedRuleCount"]["value"], str(len(result["provenance"]["rules"])), "Rule count")
    for fact in facts.values():
        matches(fact["entity"], result["reportingEntity"], "Reporting entity")
        matches(fact["lexicalDimensions"]["wse:DecisionAxis"], result["decisionId"], "Evidence snapshot")


def downloads(page, result, lang, *, mobile=False):
    def download(selector):
        with page.expect_download() as downloaded:
            button = page.locator(selector)
            button.tap() if mobile else button.click()
        return downloaded.value.path()

    brief = download("#brief").read_text(encoding="utf-8")
    if brief != result["briefs"][lang]:
        raise RuntimeError("Downloaded brief differs from the displayed language and run")
    if "N0060054" not in brief or result["knowledgeDate"] not in brief:
        raise RuntimeError("The decision brief lacks the safety source or knowledge date")
    if lang == "zh-Hant" and not re.search(r"[一-鿿]", brief):
        raise RuntimeError("The mobile brief lacks Chinese text")
    record = json.loads(download("#export").read_bytes())
    if record != {k: v for k, v in result.items() if k != "briefs"}:
        raise RuntimeError("Downloaded assessment differs from its API response")
    cli = subprocess.run(
        [sys.executable, "-m", "wse.change", "--request", json.dumps(result["request"])],
        cwd=ROOT, check=True, capture_output=True, text=True, timeout=90,
    )
    if record != json.loads(cli.stdout):
        raise RuntimeError("Downloaded assessment differs from the CLI for identical inputs")
    check_xbrl(download("#xbrl"), result)


def no_stale_result(page):
    expect(page.locator("#winner")).to_be_hidden()
    expect(page.locator(f'#result[data-status="{READY}"]')).to_be_hidden()
    for control in EXPORTS:
        expect(page.locator(control)).to_be_disabled()


def outage(page):
    # Never leave a previously eligible result available, even while the request is in flight.
    pending = []
    page.route("**" + API, lambda route: pending.append(route))
    with page.expect_request("**" + API):
        page.locator('[data-date="2026-12-18"]').click()
    no_stale_result(page)
    pending.pop().fulfill(status=503, json={"error": "Injected failure"})
    expect(page.locator("#retry")).to_be_visible()
    no_stale_result(page)
    page.unroute("**" + API)
    return assess(page, page.locator("#retry").click, BLOCKED, "retain", knowledge="2026-12-18")


def profile_roundtrips(page):
    """Switching profiles cannot silently promote a pending R2 plan to ready."""
    for company, field in (("umc", "acknowledgment"), ("tsmc", "esh"), ("tsmc", "lab")):
        for value, status in (("yes", READY), ("no", "conditional"), ("unknown", REVIEW)):
            assess(page, page.locator("#reset").click, REVIEW, "retain")
            if company == "tsmc":
                select(page, "company", company, REVIEW, "retain")
            initial = snapshot(page, "2026-12-15", READY, "switch")
            choice = "switch" if status == READY else "retain"
            first = initial if value == "yes" else select(page, field, value, status, choice)
            other = "tsmc" if company == "umc" else "umc"
            select(page, "company", other, READY, "switch")
            restored = select(page, "company", company, status, choice)
            matches(restored["decisionId"], first["decisionId"], f"Restored {field} evidence")
            expect(page.locator("#" + field)).to_have_value(value)


def desktop(page, url, images):
    initial = assess(page, lambda: page.goto(url), REVIEW, "retain", company="umc", knowledge="2026-12-12")
    expect(page.locator("html")).to_have_attribute("lang", "en")
    screenshot(page, images, "change-overview-desktop.png")
    inspect_sheet(page, initial, "unresolved", images)
    downloads(page, initial, "en")

    ready = snapshot(page, "2026-12-15", READY, "switch")
    matches(finding(ready, SHEET)["evaluation"], "satisfied", "Newly recorded sheet")
    stale = page.request.post(urljoin(url, API + "/xbrl"), data={
        "request": ready["request"], "decisionId": initial["decisionId"],
    })
    matches(stale.status, 409, "Reject a stale decision ID on XBRL export")
    changed = outage(page)
    expect(page.locator("#difference")).to_contain_text(
        changed["provenance"]["rules"]["internal.change.controller"]["title"]
    )
    for key in ("retain", "backup"):
        before, after = (next(item for item in state["alternatives"] if item["id"] == key)
                         for state in (ready, changed))
        matches(after["status"], before["status"], f"{key} after controller change")
        matches(after["findings"], before["findings"], f"Unaffected {key} checks")
    page.evaluate("window.scrollTo(0, 0)")
    screenshot(page, images, "change-reassessment-desktop.png")
    controller = page.locator('[data-rule="internal.change.controller"]')
    controller.locator(":scope > summary").click()
    bom = next(row for row in changed["options"]["switch"]["evidence"] if row["id"] == "controller")
    expect(controller).to_contain_text(bom["path"])
    inventory = bom["details"]["inventory"]
    expect(controller).to_contain_text(inventory["request"]["firmwareSha256"])
    for claim in inventory["matchedFirmware"]["hashes"]:
        expect(controller).to_contain_text(claim["content"])
    no_overflow(page, "Native digest evidence")
    page.locator("#plans button").filter(has_text=changed["options"]["retain"]["label"]).click()
    expect(page.locator("#limits")).to_contain_text(changed["options"]["retain"]["lot"])
    select(page, "firmware", "conflict", REVIEW, "retain")
    select(page, "firmware", "current", READY, "switch")

    def edit_amount(key, value):
        control = reveal(page.locator("#" + key))
        control.fill(str(value))
        no_stale_result(page)
        control.press("Tab")

    tied = assess(page, lambda: edit_amount("premium", 60000), READY, None, premium=60000)
    matches(tied["recommendation"]["status"], "tied", "Cost tie has no unique winner")
    expect(page.locator("#winner")).to_contain_text(re.compile("tie", re.IGNORECASE))
    fallback = assess(page, lambda: edit_amount("days", 3), BLOCKED, "backup", days=3)
    matches(fallback["recommendation"]["eligibleIds"], ["backup"], "Three days only covers B1")
    restored = assess(page, page.locator("#reset").click, REVIEW, "retain", days=10, knowledge="2026-12-12")
    if restored != initial:
        raise RuntimeError("Reset failed to restore the original frozen assessment")
    bad = page.request.post(urljoin(url, API), data={"days": -1})
    matches(bad.status, 400, "Refuse invalid stock input")
    profile_roundtrips(page)


def mobile(page, url, images):
    assess(page, lambda: page.goto(url), REVIEW, "retain", company="umc")
    page.locator("#lang").tap()
    expect(page.locator("html")).to_have_attribute("lang", "zh-Hant")
    expect(page.locator("#result")).to_contain_text(re.compile(r"[一-鿿]"))
    select(page, "company", "tsmc", REVIEW, "retain")
    snapshot(page, "2026-12-15", READY, "switch", mobile=True)
    select(page, "sheet", "shared", READY, "switch")
    select(page, "composition", "short", "conditional", "retain")
    updated = select(page, "composition", "disclosed", READY, "switch")
    page.locator("#advanced > summary").tap()
    page.evaluate("window.scrollTo(0, 0)")
    screenshot(page, images, "change-overview-mobile-zh-Hant.png")
    page.locator("#summary").evaluate("n => n.scrollIntoView({block: 'start', behavior: 'instant'})")
    screenshot(page, images, "change-options-mobile-zh-Hant.png")
    inspect_sheet(page, updated, "satisfied", images, mobile=True)
    downloads(page, updated, "zh-Hant", mobile=True)
    site = select(page, "scope", "site", REVIEW, None)
    matches(site["recommendation"]["eligibleIds"], [], "Whole-site gaps exclude every option")
    page.set_viewport_size({"width": 320, "height": 720})
    no_overflow(page, "Narrow whole-site assessment")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", help="Base URL for an existing local explorer")
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()
    server = None
    if not args.url:
        server = ThreadingHTTPServer(("127.0.0.1", 0), ExplorerHandler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
    base = (args.url or f"http://127.0.0.1:{server.server_port}").rstrip("/")
    url = base if base.endswith("/change") else base + "/change"
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
            for check, width, height in ((desktop, 1440, 1000), (mobile, 390, 844)):
                errors = []
                page = browser.new_page(
                    viewport={"width": width, "height": height}, device_scale_factor=1,
                    is_mobile=check == mobile, has_touch=check == mobile, accept_downloads=True,
                )
                page.on("pageerror", lambda error: errors.append(str(error)))
                check(page, url, args.screenshots)
                matches(errors, [], f"ECO-17 {check.__name__} page errors")
                page.close()
            print(f"ECO-17 English desktop and Traditional Chinese mobile passed in Chromium {browser.version}.")
            browser.close()
    finally:
        if server:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    main()
