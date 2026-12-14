"""Exercise the supply review in Chromium using loopback and an intercepted static page."""

import argparse
from functools import partial
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect, sync_playwright

from operations.decision_site import front
from tests.board.check_ui import Reader, contrast, download as download_file, serve
from tests.scope.check_ui import WAIT, shot, upload, workspace
from tests.scope.decision_ui import BLOCKED, READY, REVIEW
from wse.records import ROOT, canonical, decode_json, load

OUT = ROOT / "runs/chain"
EXAMPLES = dict(base=READY, source=REVIEW, air=REVIEW, combined=REVIEW, withdraw=REVIEW,
                glue=REVIEW, tested=REVIEW, refused=BLOCKED, written=READY)


def download(page, selector):
    # Use the shared burst-safe file helper for consecutive full and compact exports.
    return download_file(page, selector).read_bytes()


def field(page, name):
    return page.locator(f"#chain-form [name={name}]")


def fill(page, data):
    for key, value in data.items():
        field(page, key).fill(value)


def ready(page, status):
    expect(page.locator("#progress")).to_be_empty(timeout=WAIT)
    expect(page.locator("#error")).to_be_hidden()
    expect(page.locator("#decision")).to_have_attribute("data-status", status, timeout=WAIT)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def submit(page, status, selector="#submit-chain"):
    with page.expect_response("**/api/chain") as response:
        page.locator(selector).press("Enter")
    assert response.value.ok, response.value.text()
    report = response.value.json()
    current = report["history"][-1]
    assert current["status"] == status
    assert current["executionAuthorized"] is False and current["publicationAuthorized"] is False
    expect(page.locator("#chain-form")).to_be_hidden(timeout=WAIT)
    ready(page, status)
    return report


def form(page, selector):
    page.locator(selector).press("Enter")
    expect(page.locator("#chain-form-title")).to_be_focused()
    assert page.locator("#chain-form").evaluate("e => e.scrollWidth <= e.clientWidth + 1")


def first_order(page, directory, suffix):
    form(page, "#new-order")
    zh = page.locator("html").get_attribute("lang") == "zh-Hant"
    assert page.locator("#chain-form input").evaluate_all(
        "a => a.every(e => e.type==='checkbox' ? !e.checked : !e.value)")
    expect(field(page, "mode")).to_have_value("auto")
    expect(field(page, "site")).to_have_accessible_name("供應商廠區識別碼" if zh else "Supplier site ID")
    expect(field(page, "current-route")).to_have_accessible_name(
        "現行 · 承運人與路線" if zh else "Current · Carrier and route")
    route = field(page, "proposal-route")
    expect(route).to_have_accessible_name("擬議 · 承運人與路線" if zh else "Proposed · Carrier and route")
    expect(route).to_have_accessible_description("尚未填寫現行值" if zh else "Current value missing")
    page.locator("#submit-chain").click()
    expect(field(page, "entity")).to_be_focused()
    assert field(page, "entity").evaluate(
        "e => e.closest('label').getBoundingClientRect().top >= e.closest('dialog').getBoundingClientRect().top")
    shot(page, directory, "intake-" + suffix)
    identity = dict(entity="Maker 83 / 模擬製造商", buyer="Retailer 6", site="Plant 5", market="US · Outlet 3",
                    item="Handset L5", order="RFQ 12", terms="Test agreement v1", date="2027-01-31")
    fill(page, dict(identity, cutoff="2027-01-17"))
    page.locator("[name=commitments][value=delivery]").check()
    config = dict(feed="Lot 23", processor="Metal 7", equipment="Stack D", pack="Carton 4",
                  adhesive="Mixture 8", route="Road 5", service="Recovery A")
    fill(page, {"current-" + k: v for k, v in config.items()})
    route.fill("Rail 9")
    page.locator("#copy-config").click()
    expect(field(page, "proposal-feed")).to_be_focused()
    # A one-time copy fills the blanks only. Later edits update the comparison, not the proposal.
    expect(route).to_have_value("Rail 9")
    expect(route).to_have_accessible_description("現行值 · Road 5" if zh else "Current · Road 5")
    expect(field(page, "proposal-feed")).to_have_value(config["feed"])
    field(page, "current-feed").fill("Lot 24")
    expect(field(page, "proposal-feed")).to_have_value(config["feed"])
    expect(field(page, "proposal-feed")).to_have_accessible_description(
        "現行值 · Lot 24" if zh else "Current · Lot 24")
    field(page, "current-feed").fill(config["feed"])
    route.fill(config["route"])
    expect(route).to_have_accessible_description("沿用現行值" if zh else "Same as current")
    page.locator("#include-freight").check()
    field(page, "currency").select_option("TWD")
    fill(page, dict(massKg="1000", basis="Synthetic transport factors"))
    for prefix in ("current", "proposal"):
        field(page, prefix + "-mode-0").select_option("road")
        for k, v in (("km-0", "150"), ("days", "6"), ("cost", "900")):
            field(page, prefix + "-" + k).fill(v)
    field(page, "current-intensity-0").fill("100")
    page.locator("#add-proposal-leg").press("Enter")
    expect(field(page, "proposal-mode-1")).to_be_focused()
    page.locator("#proposal-remove-1").click()
    expect(page.locator("#add-proposal-leg")).to_be_focused()
    review = submit(page, REVIEW)
    expect(page.locator("#consent-trace, #prior-consent, #shift-note, .shift-source, .copy-block")).to_have_count(0)
    case = review["packet"]["case"]
    assert case == dict(identity, commitments=["delivery"], current=config, example=False)
    assert review["packet"]["steps"][0]["input"]["proposal"] == config
    assert not review["ledger"]
    first = review["history"][0]
    assert {r["id"] for r in first["requests"]} == {"terms", "lane", "arrival"}
    assert first["freight"]["currentKg"] == "15" and first["freight"]["proposalKg"] is None
    return first


def evidence_and_revision(page, directory, suffix):
    form(page, "#evidence")
    # The delivery commitment accepts only its own evidence, never an asserted arithmetic result.
    assert set(field(page, "check-0").locator("option").evaluate_all("a=>a.map(o=>o.value)")) == {
        "", "terms", "lane", "arrival"}
    for n, key in enumerate(("terms", "lane", "arrival")):
        if n:
            page.locator("#add-evidence").press("Enter")
        field(page, f"check-{n}").select_option(key)
        field(page, f"state-{n}").select_option("yes")
        field(page, f"recorded-{n}").fill("2027-01-16")
        field(page, f"ref-{n}").fill("Simulated / " + key + ("-record" * 28 if n == 1 else ""))
    result = submit(page, READY)
    assert len(result["ledger"]) == 3
    wider = submit(page, REVIEW, "#all-checks")["history"][-1]
    assert wider["requiredStatus"] == READY
    assert "figures" in {r["id"] for r in wider["requests"]}
    submit(page, READY, "#auto-checks")

    form(page, "#revise")
    expect(field(page, "proposal-intensity-0")).to_have_value("")
    field(page, "proposal-mode-0").select_option("air")
    fill(page, {"proposal-route": "Express 7", "proposal-km-0": "1200", "proposal-days": "2",
                "proposal-cost": "1200", "proposal-intensity-0": "600", "cutoff": "2027-01-20"})
    zh = page.locator("html").get_attribute("lang") == "zh-Hant"
    expect(field(page, "proposal-route")).to_have_accessible_description(
        "現行值 · Road 5" if zh else "Current · Road 5")
    field(page, "proposal-route").evaluate("e => e.scrollIntoView({block:'center'})")
    shot(page, directory, "proposal-" + suffix)
    field(page, "mode").select_option("custom")
    page.locator("[name=extra][value=fiber]").check()
    revised = submit(page, REVIEW)
    latest = revised["history"][-1]
    assert latest["delta"]["reopened"] == ["delivery"]
    assert latest["checks"]["terms"]["state"] == "yes"
    assert latest["checks"]["lane"]["fit"] == latest["checks"]["arrival"]["fit"] == "wrong-scope"
    assert latest["promises"]["delivery"]["required"] and not latest["promises"]["fiber"]["required"]
    assert {r["id"] for r in latest["requests"]} == {"lane", "arrival", "pack"}
    assert latest["freight"] == dict(currentKg="15", proposalKg="720", deltaKg="705",
                                      daysSaved=4, deltaCost="300")
    page.locator("#decision").evaluate("el => el.scrollIntoView({block:'start'})")
    shot(page, directory, "revised-" + suffix)
    return revised


def round_trip(page, report, check_cli):
    raw = download(page, "#save-order")
    full = download(page, "#export-result")
    tasks = decode_json(download(page, "#export-actions"))
    assert tasks == report["actions"]
    assert {r["id"] for r in tasks["tasks"]} == {"lane", "arrival", "pack"}
    assert decode_json(raw) == report["packet"]
    exported = decode_json(full)
    for k in ("history", "packet", "ledger"):
        assert exported[k] == report[k]
    if check_cli:
        with TemporaryDirectory() as temp:
            saved = Path(temp) / "review.json"
            saved.write_bytes(full)
            replay = subprocess.check_output([sys.executable, "-m", "wse.chain", saved])
            compact = subprocess.check_output([sys.executable, "-m", "wse.chain", "--actions", saved])
        assert decode_json(replay) == report
        assert decode_json(compact) == tasks
    # A damaged archive must not replace the last intact review.
    damaged = decode_json(raw)
    damaged["case"]["market"] = "A different destination"
    upload(page, "#open-order", "damaged.json", canonical(damaged))
    expect(page.locator("#error")).to_be_visible(timeout=WAIT)
    assert decode_json(download(page, "#save-order")) == report["packet"]
    for name, data in (("order.json", raw), ("review.json", full)):
        page.reload()
        expect(page.locator("#new-order")).to_be_visible()
        with page.expect_response("**/api/chain") as response:
            upload(page, "#open-order", name, data)
        assert response.value.ok
        ready(page, REVIEW)
        assert decode_json(download(page, "#export-result"))["history"] == report["history"]


def illustrations(page, lang, directory, suffix):
    expect(page.locator("html")).to_have_attribute("lang", lang)
    for code in ("zh-Hant" if lang == "en" else "en", lang):
        page.locator("#lang").click()
        expect(page.locator("html")).to_have_attribute("lang", code)
    assert page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
    page.evaluate("window.scrollTo(0,0)")
    shot(page, directory, "map-" + suffix)
    expect(page.locator("g[data-stage]")).to_have_count(8)
    atlas = load(ROOT / "research/chain/map.json")
    lang_id = 1 if lang == "zh-Hant" else 0
    for i, row in enumerate(atlas["stages"]):
        stage = row["id"]
        node = page.locator("#stage-" + stage)
        expect(node).to_have_accessible_name(row["name"][lang_id])
        node.focus()
        expect(node).to_be_focused()
        node.press("Space" if i % 2 else "Enter")
        expect(page.locator("#inspector")).to_have_attribute("data-stage", stage)
        expect(node).to_have_attribute("aria-pressed", "true")
        expect(page.locator("#inspector")).to_contain_text(row["title"][lang_id])
        expect(page.locator("#stage-note")).to_have_text(row["summary"][lang_id])
        expect(page.locator("#inspector")).to_contain_text(row["links"][0]["missing"][lang_id])
        if stage == "refine":
            for marker in ("2026-09-30", "4.2m + 75.8m = 80m", "mp:AppleMember"):
                expect(page.locator("#inspector .fact")).to_contain_text(marker)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), stage
    if page.viewport_size["width"] < 500:
        page.locator("#stage-refine").tap()
        expect(page.locator("#inspector")).to_have_attribute("data-stage", "refine")
    page.locator("#inspector").evaluate("el => el.scrollIntoView({block:'start'})")
    shot(page, directory, "evidence-" + suffix)
    # Retain the reported bound and inspect the exact source behind the lifecycle estimate.
    page.locator("#metrics summary").press("Enter")
    for marker in ("256 GB", "55 kg", "512 GB", "61 kg", "<1%"):
        expect(page.locator("#metrics")).to_contain_text(marker)
    page.locator("#metrics [data-source=phone-per]").press("Enter")
    receipt = next(r for r in load(ROOT / "research/chain/product.json") if r["id"] == "phone-per")
    entry = page.locator("#source-phone-per")
    expect(entry).to_be_visible()
    expect(entry).to_contain_text(receipt["sha256"])
    expect(entry).to_contain_text(receipt["locator"])
    expect(entry.locator("a")).to_have_attribute("href", receipt["url"])


def check_input_output(page, audit, result):
    # The side-by-side view and both downloads must match the audit packet.
    for pane, button, wanted in (("#io-input", "#io-save-input", audit["packet"]),
                                 ("#io-json", "#io-save-brief", result)):
        raw = page.locator(pane)
        expect(raw).to_be_hidden()
        raw.locator("xpath=..").locator("summary").press("Enter")
        expect(raw).to_be_visible()
        assert decode_json(raw.text_content().encode()) == wanted
        assert decode_json(download(page, button)) == wanted
        raw.locator("xpath=..").locator("summary").press("Enter")
    expect(page.locator("#model-io")).to_contain_text(result["handoff"])


def check_handoff(page, key, lang):
    """The supplier alert is a suggestion. Only the policy's actual tasks belong in JSON."""
    zh = lang == "zh-Hant"
    note = page.locator("#shift-note")
    brief = decode_json(page.locator("#io-json").text_content().encode())
    owner = brief["owner"][brief["languages"].index(lang)]
    expect(note.locator("b")).to_have_text([owner + " →", ("供應商主管" if zh else "Supplier lead") + " →"])
    expect(note.locator(".shift-limit")).to_contain_text("A1 僅能在原核准範圍" if zh else "A1 is a fallback only")
    expect(note.locator(".shift-limit")).to_contain_text(
        "不授權投產、安裝或出貨" if zh else "cannot authorize production, installation or shipment")
    expect(page.locator(".shift-source")).to_contain_text("未附買方回覆原件" if zh else "No original buyer reply")
    condition, alert = {
        "tested": ("若仍查無回覆" if zh else "only if no reply was on file", "暫緩改用 A2" if zh else "hold A2"),
        "refused": ("只索取缺少的資料" if zh else "request only missing records", "停止改用 A2" if zh else "stop the switch to A2"),
        "written": ("僅在缺件時" if zh else "only if missing",
                    "等候內部核准" if zh else "await internal approval"),
    }[key]
    first = note.locator("p").first.inner_text()
    assert first.index("核准的訂單檔案" if zh else "approved order file") < first.index(condition)
    if key == "refused":
        assert ("保留拒絕紀錄" if zh else "Keep the refusal") in first
        assert ("修訂提案" if zh else "Any revision") in first
    if key == "written":
        assert ("A2 書面同意原件" if zh else "original A2 consent") in first
        assert ("權責人員審查" if zh else "authorized reviewer") in first
    expect(note.locator("p").nth(1)).to_contain_text(alert)
    text = page.locator("#handoff-text").text_content()
    for marker in ("RFQ 21", "TW-41", "A1 → A2", "Line 7", "L8", "2027-02-15", brief["cutoff"],
                   brief["assessment"][:12], page.locator("#answer").inner_text(),
                   page.locator(".call .reason").inner_text(), *note.locator("p").all_inner_texts(),
                   "不授予執行或發布權限" if zh else "No authority to act or publish"):
        assert marker in text, (key, marker, text)
    warning = note.locator(".shift-warning")
    if key == "tested":
        expect(warning).to_be_visible()
        expect(warning).to_contain_text("2027-01-12")
        expect(warning).to_contain_text("勿依這份舊紀錄派工" if zh else "Do not assign work")
        assert warning.inner_text() in text and "2027-01-13" not in text
    else:
        expect(warning).to_have_count(0)
        assert "2027-01-12" not in text
    assert [task["id"] for task in brief["tasks"]] == ([] if key == "written" else ["consent"])
    assert brief["permissions"] == {"execute": False, "publish": False}


def consent_trail(page, key, lang):
    """Only this branch's dated records belong in the audit, including the A1 mismatch."""
    zh = lang == "zh-Hant"
    state, material, reply = {
        "tested": ("yes", "A1", "尚無 A2" if zh else "No reply for A2"),
        "refused": ("no", "A2", "拒絕改用 A2" if zh else "refused A2"),
        "written": ("yes", "A2", "書面同意改用 A2" if zh else "approved A2 in writing"),
    }[key]
    expect(page.locator("#executive .call .reason")).to_contain_text(reply)
    check_handoff(page, key, lang)
    page.locator("#inspect-primary").press("Enter")
    expect(page.locator("#audit summary")).to_be_focused()
    panel = page.locator("#consent-trace")
    expect(panel).to_be_in_viewport()
    packet = decode_json(page.locator("#io-input").text_content().encode())
    rows = panel.locator("li")
    days = ["04", "11", "12"] + ([] if key == "tested" else ["13"])
    assert rows.locator("time").all_text_contents() == ["2027-01-" + day for day in days]
    assert rows.locator("code").all_text_contents() == [s["digest"][:12] for s in packet["steps"]]
    expect(panel.locator("[aria-current=step]")).to_contain_text("16/16" if key == "written" else "15/16")
    records = [(s["input"]["proposal"]["adhesive"], r) for s in packet["steps"]
               for r in s["input"]["add"] if r["check"] == "consent"]
    covered, record = records[-1]
    assert (covered, record["state"]) == (material, state)
    notes = panel.locator(".consent-notes")
    if key == "tested":
        expect(notes).to_contain_text("不適用於 A2" if zh else "Does not cover A2")
    else:
        expect(notes).to_contain_text("與提案範圍相符" if zh else "Scope matches")
    for marker in (record["ref"], material, "Line 7", "L8", "069-0135-N", "§6.1", "客戶主管" if zh else "Account lead"):
        expect(notes).to_contain_text(marker)
    for marker in ("收件時間", "未納入本次審查", "驗收設備", "提供回收服務") if zh else (
            "receipt time", "Outside this review", "Accept the equipment", "Offer take-back"):
        expect(panel).to_contain_text(marker)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator("#audit summary").press("Enter")


def ready_banner(page):
    # The archived homepage adds a dark .banner override absent from the local editor.
    cover = page.add_style_tag(content=(ROOT / "media/sign/home.css").read_text())
    try:
        expect(page.locator("#decision .banner #save-order")).to_be_visible()
        contrast(page)
    finally:
        cover.evaluate("el=>el.remove()")


def executive(page, lang, output, suffix, archived_home):
    card = page.locator("#executive")
    expect(card).to_have_attribute("data-answer", "open")
    control = lambda key: page.locator(f"[data-trial={key}]")
    expect(control("tested")).to_have_attribute("aria-pressed", "true")
    expect(page.locator("#executive .count")).to_contain_text("15 / 16")
    if not archived_home:
        consent_trail(page, "tested", lang)
    for key, verdict, n in (("written", "yes", 16), ("refused", "no", 15)):
        control(key).press("Enter")
        expect(control(key)).to_be_focused()
        expect(card).to_have_attribute("data-answer", verdict)
        expect(page.locator("#executive .count")).to_contain_text(f"{n} / 16")
        if not archived_home:
            consent_trail(page, key, lang)
            if key == "written" and page.locator("html").get_attribute("data-mode") == "prepared":
                ready_banner(page)
        page.evaluate("window.scrollTo(0,0)")
        shot(page, output, key + "-brief-" + suffix)
    expected = load(OUT / "brief.json")
    index = expected["languages"].index(lang)
    expect(card).to_have_attribute("data-assessment", expected["assessment"])
    for field in ("headline", "reason", "nextStep", "watch", "fallback"):
        expect(card).to_contain_text(expected[field][index])
    page.locator("#to-tasks").press("Enter")
    expect(page.locator("#work-list")).to_be_focused()
    page.locator("#inspect-primary").press("Enter")
    expect(page.locator("#audit summary")).to_be_focused()
    expect(page.locator("#audit tbody tr")).to_have_count(16)
    if not archived_home:
        shot(page, output, "consent-trace-" + suffix)
    page.locator("#audit [data-source=phone-rss]").first.press("Enter")
    expect(page.locator("#source-phone-rss")).to_be_focused()
    page.locator("#to-agent").press("Enter")
    expect(page.locator("#agent summary")).to_be_focused()
    result = decode_json(download(page, "#export-brief"))
    assert result == expected
    audit = decode_json(download(page, "#export-audit"))
    assert audit["brief"] == result and audit["history"][-1]["digest"] == result["assessment"]
    if not archived_home:
        check_input_output(page, audit, result)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.emulate_media(media="print")
    page.evaluate("""() => { window.print = () => {
      window.onePager = document.body.classList.contains('summary-only')
        && document.querySelector('#executive').offsetHeight > 0
        && !document.querySelector('#decision').offsetHeight
        && !document.querySelector('#agent').offsetHeight;
    }; document.getElementById('print-summary').click(); }""")
    assert page.evaluate("window.onePager && !document.body.classList.contains('summary-only')")
    page.emulate_media(media="screen")
    control("tested").press("Enter")


def share_example(page, url, lang):
    """An address copied after a switch must identify the same read-only brief."""
    assessments = load(OUT / "build.json")["scenarios"]

    def check(key, language, fragment="executive"):
        link = urlsplit(page.url)
        params = parse_qs(link.query)
        assert link.fragment == fragment and params["example"] == [key]
        assert params.get("lang", ["en"]) == [language]
        assert set(params) <= {"example", "lang"}
        expect(page.locator("html")).to_have_attribute("lang", language)
        expect(page.locator(f"[data-trial={key}]")).to_have_attribute("aria-pressed", "true")
        expect(page.locator(f"[data-example={key}]")).to_have_attribute("aria-pressed", "true")
        expect(page.locator("#executive")).to_have_attribute("data-assessment", assessments[key])
        brief = decode_json(page.locator("#io-json").text_content().encode())
        assert brief["assessment"] == assessments[key]
        assert brief["permissions"] == {"execute": False, "publish": False}
        expect(page.locator("#answer")).to_have_text(brief["headline"][brief["languages"].index(language)])
        expect(page.locator("#executive time").first).to_have_text(brief["cutoff"])
        check_handoff(page, key, language)

    page.goto(url + "?example=refused&lang=" + lang + "#executive")
    check("refused", lang)
    page.locator("[data-trial=tested]").press("Enter")
    check("tested", lang)
    page.go_back()
    check("refused", lang)
    page.locator("#to-audit").press("Enter")
    expect(page.locator("#consent-trace")).to_be_in_viewport()
    page.locator("#prior-consent").press("Enter")
    check("tested", lang)
    expect(page.locator("#prior-consent")).to_have_count(0)
    expect(page.locator("#consent-trace li")).to_have_count(3)
    page.go_back()
    check("refused", lang)
    expect(page.locator("#consent-trace li")).to_have_count(4)
    page.go_forward()
    check("tested", lang)
    # A reader may have followed the stage link and scrolled back manually.
    page.evaluate("history.replaceState(null, '', '#intro')")
    page.locator("[data-example=written]").click()
    check("written", lang)
    page.go_back()
    check("tested", lang, "intro")
    page.go_forward()
    check("written", lang)
    page.reload()
    check("written", lang)
    page.locator("#lang").click()
    page.reload()
    check("written", "en" if lang == "zh-Hant" else "zh-Hant")


def phone_handoff(browser):
    """Open the prepared reader directly at the answer. Keep even clipboard writes local to the test."""
    root = "https://example.test/project/"
    document = front("a" * 40)
    errors = []

    def static(route):
        req = route.request
        if req.method != "GET" or req.resource_type != "document" or not req.url.startswith(root + "?"):
            errors.append(req.url)
            route.abort()
            return
        route.fulfill(body=document, content_type="text/html; charset=utf-8")

    page = browser.new_page(viewport=dict(width=320, height=640), has_touch=True, is_mobile=True)
    page.route("**/*", static)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard', {configurable:true,
        value:{writeText:async text=>{window.copied=text}}})""")
    for zh in (False, True):
        lang = "zh-Hant" if zh else "en"
        query = "&lang=zh-Hant" if zh else ""
        page.goto(root + "?example=refused" + query + "&unrelated=omit#executive")
        other = page.locator("#other-decisions")
        expect(other).to_be_in_viewport()
        expect(other).to_have_attribute("href", "reviews/zh-Hant.html" if zh else "reviews/")
        expect(page.locator("#start-local")).not_to_be_in_viewport()
        expect(page.locator("input, form, textarea, [contenteditable]")).to_have_count(0)
        copy = page.get_by_role("button", name="複製交接範例" if zh else "Copy handoff", exact=True)
        for key in ("refused", "tested", "written"):
            if key == "tested":
                page.locator("#inspect-primary").tap()
                page.locator("#prior-consent").tap()
                # A late denial for yesterday's selection must not reveal a stale reply.
                page.evaluate("window.denyCopy(new Error('denied')); navigator.clipboard.writeText=window.write")
                expect(page.locator("#handoff-text")).to_be_hidden()
            elif key == "written":
                page.locator("[data-trial=written]").tap()
            check_handoff(page, key, lang)
            expect(copy).to_be_in_viewport()
            expect(page.locator(".call .copy-status")).to_be_empty()
            copy.tap()
            expect(page.locator(".call .copy-status")).to_contain_text("已複製" if zh else "Copied")
            text = page.evaluate("window.copied")
            assert text == page.locator("#handoff-text").text_content()
            assert text.splitlines()[-1] == root + "?example=" + key + query + "#executive"
            assert "unrelated" not in text
            if key == "refused":
                page.evaluate("""() => {
                    window.write=navigator.clipboard.writeText;
                    navigator.clipboard.writeText=()=>new Promise((_,reject)=>{window.denyCopy=reject});
                }""")
                copy.tap()

        page.locator("#open-checklist").tap()
        page.locator("#copy-checklist").press("Enter")
        assert page.evaluate("window.copied") == page.locator("#checklist-text").text_content()

        # Permission denied or no API. The entire note remains selectable without editing.
        page.evaluate("() => { navigator.clipboard.writeText = () => Promise.reject(new Error('denied')) }")
        copy.press("Enter")
        plain = page.locator("#handoff-text")
        expect(plain).to_be_focused()
        assert page.evaluate("getSelection().toString()") == text
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator("#open-checklist").tap()
        expect(page.locator("#order-checklist summary")).to_be_focused()
        page.evaluate("Object.defineProperty(navigator, 'clipboard', {value:undefined})")
        page.locator("#copy-checklist").tap()
        blank = page.locator("#checklist-text")
        expect(blank).to_be_focused()
        template = blank.text_content()
        assert page.evaluate("getSelection().toString()") == template
        assert "___" in template and ("缺少的佐證" if zh else "Missing evidence") in template
        assert not any(x in template for x in ("RFQ 21", "TW-41", "A1", "A2", "2027", root))
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator("#lang").press("Enter")
        expect(plain).to_be_hidden()
        expect(blank).to_be_hidden()
        expect(other).to_have_attribute("href", "reviews/" if zh else "reviews/zh-Hant.html")
    page.close()
    assert not errors, errors
    print("Order handoff, clipboard fallback and private blank checklist · 320 px · en and zh-Hant", flush=True)


def exercise(page, origin, offline, lang, output, *, archived_home=False):
    page.set_default_timeout(WAIT)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("dialog", lambda dialog: dialog.accept())

    def watch(req):
        if req.url.startswith(("http:", "https:")) and (not req.url.startswith(origin)
                                                        or (offline and "/api/" in req.url)):
            errors.append(req.url)

    page.on("request", watch)
    width = page.viewport_size["width"]
    suffix = f"{'prepared' if offline else 'local'}-{lang}-{width}"
    page.goto(origin + ("phone.html" if offline else "chain.html") + "?lang=" + lang)
    expect(page.locator("#stage-ship")).to_be_visible(timeout=WAIT)
    illustrations(page, lang, output, suffix)
    executive(page, lang, output, suffix, archived_home)
    page.locator("#work-toggle").press("Enter")
    expect(page.locator("#decision")).to_be_focused()
    manifest = load(OUT / "build.json")
    assert set(manifest["scenarios"]) == EXAMPLES.keys()
    for name, status in EXAMPLES.items():
        page.locator(f"[data-example={name}]").click()
        ready(page, status)
        if name not in ("tested", "refused", "written"):
            expect(page.locator("#shift-note, .shift-source, .shift-links, .copy-block")).to_have_count(0)
        report = decode_json(download(page, "#export-result"))
        result = report["history"][-1]
        assert result["digest"] == manifest["scenarios"][name]
        assert result["status"] == status and result["executionAuthorized"] is False
        if name in ("air", "refused"):
            tasks = decode_json(download(page, "#export-actions"))
            assert tasks == report["actions"] and tasks["assessment"] == result["digest"]
            assert [r["id"] for r in tasks["tasks"]] == [r["id"] for r in result["requests"]]
        if name == "refused":
            page.locator("#decision").evaluate("el => el.scrollIntoView({block:'start'})")
            shot(page, output, "refused-" + suffix)
    if offline:
        expect(page.locator("#new-order, #open-order, #evidence, #revise")).to_have_count(0)
        if not archived_home:
            share_example(page, origin + "phone.html", lang)
    else:
        initial = first_order(page, output, suffix)
        report = evidence_and_revision(page, output, suffix)
        assert report["history"][0] == initial
        round_trip(page, report, lang == "en" and width == 1440)
        assert page.url == origin + "chain.html?lang=" + lang
    assert not errors, errors
    print("Supply map and exports" if offline else "Supply map, fresh review, revisions and replay",
          suffix, flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, help="Screenshot directory, new or empty")
    output = parser.parse_args().output
    if output and output.exists() and any(output.iterdir()):
        parser.error("Choose a new or empty directory")
    with serve(partial(Reader, directory=str(OUT))) as static, workspace() as local, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
        phone_handoff(browser)
        for width, lang in ((1440, "en"), (390, "zh-Hant"), (390, "en"), (1440, "zh-Hant")):
            for offline, root in ((False, local), (True, static)):
                mobile = width < 500
                page = browser.new_page(viewport=dict(width=width, height=844 if mobile else 960),
                                        has_touch=mobile, is_mobile=mobile, reduced_motion="reduce")
                exercise(page, root, offline, lang, output)
                page.close()
        browser.close()


if __name__ == "__main__":
    main()
