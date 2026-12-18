"""Ordinary use of the local app with generated synthetic data only."""
import json
import os
import shutil
import subprocess
import sys
from threading import Thread

sys.dont_write_bytecode = True
from verify import ROOT, saved
from playwright.sync_api import sync_playwright
from wse.commerce import server


def cli(*args, packet=None):
    raw = json.dumps(packet).encode() if packet is not None else None
    return json.loads(subprocess.check_output(
        [sys.executable, "-B", "-m", "wse.commerce", *args], input=raw, cwd=ROOT))


def ready(page):
    page.wait_for_selector("main[data-ready][aria-busy=false],#fail", state="attached")
    assert not page.locator("#fail").count(), "Local UI rejected this review"


def change(page, selector, value=None):
    prior = page.locator("main").get_attribute("data-render")
    control = page.locator(selector).first
    if value is None:
        control.click()
    else:
        control.select_option(value)
    page.wait_for_function("old => document.querySelector('main').dataset.render!==old", arg=prior)
    ready(page)


def download(page, scope, expected, *, kind=None):
    buttons = page.locator(scope + ' button[data-act="save"]')
    button = buttons.nth(1 if kind == "output" else 0)
    with page.expect_download() as event:
        button.click()
    file = event.value
    if kind == "notice":
        caption = button.inner_text().lower()
        assert "internal" in caption or "內部" in caption
        assert "-distributor-" in file.suggested_filename
    value = json.loads(file.path().read_bytes())
    assert value == expected, "Saved file differs from the matching CLI or submitted file"
    return value


def notices(page, lang, rows):
    change(page, 'nav [data-val="trial"]')
    change(page, '[data-val="simTab!notice"]')
    change(page, "#deskN", "distributor")
    views = downloads = 0
    for row in rows:
        if row["lang"] != lang:
            continue
        name, date = row["name"], row["asOf"]
        change(page, "#notice", name)
        change(page, "#dayN", date)
        outcome = page.locator("main .aside").first.inner_text()
        caption = page.locator("#notice option:checked").inner_text()
        scenario = page.locator("main .picker").first.inner_text()
        assert date in outcome and ("Distributor" if lang == "en" else "經銷商") in outcome
        assert caption not in outcome and row["first"] not in outcome, (lang, name, date)
        assert ("Training setup" if lang == "en" else "完整情節") in scenario
        model = cli("notice", name, "--date", date, "--actor", "distributor")
        assert model["handoff"] == row["handoff"] and len(model["stops"]) == row["stops"]
        assert bool(model["receipt"]) == row["receiptPresent"]
        assert (model["challenge"] and model["challenge"]["id"]) == row["challenge"]
        if name in ("sent", "complete"):
            obj = download(page, "main .aside", model, kind="notice")
            assert "proposal" in obj["merchant"] and obj != obj["receipt"]
            downloads += 1
        views += 1
    return views, downloads


def submitted(page):
    change(page, 'nav [data-val="review"]')
    change(page, "#case", "restricted")
    change(page, '[data-val="fileTab!edit"]')
    p = cli("example", "restricted")
    marker = "SyntheticInputOnly"
    row = next(e for e in p["evidence"] if e["access"] == "private")
    row.update(id=marker+"ID", source=marker+"Source", issuer=marker+"Issuer", limit=marker+"Limit",
               reviewer=marker+"Reviewer", origin=marker+"Origin")
    page.locator("#raw").fill(json.dumps(p))
    page.locator("#earlier").fill("")
    change(page, "#json-form [type=submit]")
    assert marker not in page.locator("#file-result").text_content()
    change(page, '[data-val="fileTab!records"]')
    raw = download(page, "#file-result", p)
    report = download(page, "#file-result", cli("evaluate", "-", packet=p), kind="output")
    assert marker in json.dumps(raw) and marker not in json.dumps(report)
    assert not any(report["permissions"].values())
    return 2


def joint(page, lang):
    change(page, 'nav [data-val="finance"]')
    for fixture in ("bank-alert", "misfiled"):
        change(page, "#joint", fixture)
        warning = page.locator("#custody-rule").inner_text()
        assert ("authorized joint reviewer" if lang == "en" else "獲授權的合併覆核人員") in warning
        assert "objection-27" in page.locator("#facility-result").inner_text()
        report = download(page, "#facility-files", cli("joint", fixture), kind="output")
        assert "reports" not in report
    sample = cli("facility-example", "misfiled")
    marker = "SyntheticPrivateObjection"
    obj = next(e for e in sample["packets"]["inventory"]["evidence"] if e["id"] == "objection-27")
    obj.update(access="private", id=marker, limit=marker+"Limit", source=marker+"Source")
    page.locator("details:has(#linked-form)>summary").click()
    page.locator("#jointJson").fill(json.dumps(sample))
    change(page, "#linked-form button")
    raw = download(page, "#facility-files", sample)
    report = download(page, "#facility-files", cli("facility", "-", packet=sample), kind="output")
    assert marker in json.dumps(raw) and marker not in json.dumps(report)
    assert marker not in page.locator("#facility-result").text_content()
    assert not report["jointReview"]["commonEvidence"]["issues"]
    assert report["reviewState"] == "different-terms"
    assert report["independentInstrument"]["responseDeadline"] == "2026-11-24"
    return 4


def run():
    record = saved()
    binary = os.environ.get("WSE_CHROMIUM_BIN") or shutil.which("chromium")
    with server.Local() as local, sync_playwright() as pw:
        url = "http://" + local.authority
        Thread(target=local.serve_forever, daemon=True).start()
        try:
            browser = pw.chromium.launch(headless=True, executable_path=binary,
                                         args=["--disable-background-networking", "--disable-component-update"])
            count = views = 0
            for lang, path in (("en", "/"), ("zh", "/zh-Hant.html")):
                ctx = browser.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
                ctx.route("**/*", lambda route: route.continue_() if route.request.url.startswith(url+"/") else route.abort())
                page = ctx.new_page()
                page.goto(url + path)
                ready(page)
                n, files = notices(page, lang, record["noticeOutcomes"])
                views += n
                count += files + submitted(page) + joint(page, lang)
                ctx.close()
            assert views == 10 and count == 16
            print(json.dumps({"chromium": browser.version, "noticeViews": views, "internalDownloads": count}))
            browser.close()
        finally:
            local.shutdown()


if __name__ == "__main__":
    run()
