"""Exercise the local decision editor through Chromium and the real Lean service."""

import argparse
from decimal import Decimal
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from tests.scope.check_ui import WAIT, shot, upload, workspace
from wse.records import ROOT, canonical, decode_json, digest, load


REVIEW = "review-required"
READY = "ready-within-assessed-scope"
BLOCKED = "blocked-under-assessed-rules"


def download(page, selector):
    with page.expect_download() as received:
        page.locator(selector).click()
    return received.value.path().read_bytes()


def submit(page, selector, status):
    with page.expect_response("**/api/decision") as received:
        page.locator(selector).press("Enter")
    response = received.value
    assert response.ok, response.text()
    result = response.json()
    assert result["status"] == status and result["executionAuthorized"] is False
    expect(page.locator("dialog")).to_be_hidden(timeout=WAIT)
    expect(page.locator("#outcome")).to_have_attribute("data-status", status, timeout=WAIT)
    expect(page.locator("#progress")).to_be_empty(timeout=WAIT)
    expect(page.locator("#error")).to_be_hidden()
    return result


def record(page, key, state, ref, date, expected):
    page.locator(f"[data-add={key}]").click()
    form = page.locator("#record")
    form.locator("[name=state]").select_option(state)
    form.locator("[name=ref]").fill(ref)
    form.locator("[name=recorded]").fill(date)
    result = submit(page, "#record .primary", expected)
    return next(c for c in result["checks"] if c["id"] == key)


def economics(page):
    page.locator("#money").click()
    form = page.locator("#assumptions")
    form.locator("[name=currency]").select_option("USD")
    for key, value in dict(cost="5000", delayDays="2", dailyCost="2500", exposure="100000",
                           lowBps="5", highBps="12.5").items():
        form.locator(f"[name={key}]").fill(value)
    result = submit(page, "#assumptions .primary", READY)
    # Cost includes two days of delay. The reduction fields take percentage points.
    for key, value in dict(total=10000, breakEvenPct=10, netLow=-5000, netHigh=2500).items():
        assert Decimal(result["money"][key]) == value
        text = page.locator(f"[data-money={key}]").inner_text().replace(",", "").replace("−", "-")
        assert Decimal(re.search(r"-?\d+(?:\.\d+)?", text)[0]) == value, text


def check_archive(page, proposal, first, ref, suffix):
    saved = download(page, "#save")
    packet = decode_json(saved)
    history = packet["history"]
    assert not packet["example"] and history[0]["digest"] == first["digest"]
    assert packet["version"] == "decision-history/2"
    assert packet["head"] == history[-1]["revision"]
    assert history[-1]["previous"] == history[-2]["revision"]
    last = history[-1]["draft"]
    assert last["lowBps"] == 500 and last["highBps"] == 1250 and last["currency"] == "USD"
    assert last["records"][:-1] == history[-2]["draft"]["records"]
    assert last["records"][-1]["ref"] == ref and len(last["records"]) == 4
    for r in last["records"]:
        assert r["object"] == proposal["object"] and r["edition"] == first["editionFrom"]
    if suffix == "en-1440":
        with TemporaryDirectory() as folder:
            path = Path(folder) / "review.json"
            path.write_bytes(saved)
            replay = decode_json(subprocess.check_output([sys.executable, "-m", "wse.decision", path]))
        assert replay["historyIntegrity"]["head"] == packet["head"]
        assert replay["digest"] == history[-1]["digest"] and replay["status"] == BLOCKED
    brief = download(page, "#brief").decode()
    for value in (*proposal.values(), first["editionFrom"], ref, "USD"):
        assert value in brief, value
    page.emulate_media(media="print")
    expect(page.locator("#paper")).to_be_visible()
    expect(page.locator("#paper")).to_contain_text(ref)
    expect(page.locator("#workspace")).to_be_hidden()
    page.emulate_media(media="screen")

    # A corrupted archive must not replace the current assessment.
    with page.expect_response("**/api/decision-open") as rejected:
        upload(page, "#file", "changed.json", saved.replace(b"Tool 23", b"Tool 42", 1))
    assert rejected.value.status == 400
    expect(page.locator("#error")).to_be_visible(timeout=WAIT)
    assert decode_json(download(page, "#save")) == packet

    # Another file has a valid JSON checksum but a missing quote revision.
    damaged = load(ROOT / "runs/decision/offer-v2.json")
    damaged["history"].pop(3)
    del damaged["checksum"]
    damaged["checksum"] = digest(canonical(damaged))
    with page.expect_response("**/api/decision-open") as rejected:
        upload(page, "#file", "missing-quote.json", canonical(damaged))
    assert rejected.value.status == 400
    expect(page.locator("#error")).to_contain_text("修訂歷程" if suffix.startswith("zh") else "revision history")
    assert decode_json(download(page, "#save")) == packet
    page.reload()
    expect(page.locator("#proposal")).to_be_visible()
    upload(page, "#file", "trusted.json", saved)
    expect(page.locator("#outcome")).to_have_attribute("data-status", BLOCKED, timeout=WAIT)
    assert decode_json(download(page, "#save")) == packet
    assert download(page, "#brief").decode() == brief


def check_later_evidence(page, ref, zh):
    # Conflicting same-day observations cannot silently win by insertion order.
    conflict = record(page, "integrity", "yes", "Second lab", "2027-03-13", REVIEW)
    assert conflict["fit"] == "conflict" and set(conflict["refs"]) == {ref, "Second lab"}
    notice = "Retraction <ref-1>"  # Reference markup must remain inert.
    withdrawn = record(page, "integrity", "withdrawn", notice, "2027-03-14", REVIEW)
    assert withdrawn["fit"] == "withdrawn"
    expect(page.locator("[data-check=integrity] .trace")).to_contain_text(notice)

    # The earlier cutoff restores the original evidence and flags excluded records.
    page.locator("#edit").click()
    page.locator("#proposal [name=cutoff]").fill("2027-03-12")
    past = submit(page, "#assess", READY)
    excluded = page.locator("#excluded")
    expect(excluded).to_have_attribute("data-count", "3")
    expect(page.locator("[data-check=integrity] .trace")).to_have_text("Image log v1")
    expected = [("2027-03-13", ref), ("2027-03-13", "Second lab"), ("2027-03-14", notice)]
    assert [(r["recorded"], r["ref"]) for r in past["excluded"]] == expected
    caution = past["available"][int(zh)]
    expect(page.locator("#outcome")).to_contain_text(caution)
    brief = download(page, "#brief").decode()
    assert caution in brief
    rows = excluded.locator("li").all_inner_texts()
    assert len(rows) == len(expected)
    for row, (date, reference) in zip(rows, expected):
        assert date in row and reference in row
    for text in [excluded.locator("strong").inner_text(), *rows]:
        expect(page.locator(".compare")).to_contain_text(text)
        assert text in brief


def exercise(context, root, lang, directory):
    page = context.new_page()
    page.set_default_timeout(WAIT)
    errors = []

    def check_console(msg):
        if msg.type != "error":
            return
        if msg.location["url"] == root + "api/decision-open" and "400" in msg.text:
            return  # Deliberately corrupted archive below.
        errors.append(msg.text)

    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", check_console)
    page.on("request", lambda r: errors.append(r.url) if r.url.startswith(("http:", "https:"))
            and not r.url.startswith(root) else None)
    page.on("dialog", lambda d: d.accept())
    page.goto(root + "decision.html?lang=" + lang)
    expect(page.locator("#proposal")).to_be_visible()
    expect(page.locator("html")).to_have_attribute("lang", lang)
    suffix = f"{lang}-{page.viewport_size['width']}"
    expect(page.locator("#all-reviews")).to_have_attribute("href", "./reviews/" + ("zh-Hant.html" if lang == "zh-Hant" else ""))
    assert page.locator("#proposal input").evaluate_all("els => els.every(e => !e.value)")
    expect(page.locator("#outcome")).to_have_count(0)
    shot(page, directory, "empty-" + suffix)

    zh = lang == "zh-Hant"
    proposal = dict(entity="模擬試驗廠" if zh else "Fictional Test Works", site="Line 4",
                    object="Tool 23 / v1.0 / Network B", owner="林文" if zh else "Alex Chen",
                    date="2027-03-20", cutoff="2027-03-14")
    for key, value in proposal.items():
        page.locator(f"#proposal [name={key}]").fill(value)
    first = submit(page, "#assess", REVIEW)
    assert [c["fit"] for c in first["checks"]] == ["missing"] * 3
    shot(page, directory, "missing-" + suffix)

    for key, ref, state in (("isolate", "Lab plan §2", REVIEW), ("integrity", "Image log v1", REVIEW),
                            ("recovery", "Restore trial §4", READY)):
        check = record(page, key, "yes", ref, "2027-03-11", state)
        assert check["state"] == "yes" and ref in check["refs"]
        expect(page.locator(f"[data-check={key}]")).to_contain_text(ref)
    economics(page)
    shot(page, directory, "assessed-" + suffix)

    # A later contrary result must change the decision without losing earlier evidence.
    ref = "Failing retest / 複測未通過"
    check = record(page, "integrity", "no", ref, "2027-03-13", BLOCKED)
    assert check["state"] == "no"
    expect(page.locator(".compare")).to_contain_text("有佐證" if zh else "Supported")
    expect(page.locator(".compare")).to_contain_text("未符合" if zh else "Not met")
    shot(page, directory, "changed-" + suffix)

    check_archive(page, proposal, first, ref, suffix)
    check_later_evidence(page, ref, zh)
    page.evaluate("window.scrollTo(0,0)")
    shot(page, directory, "historical-" + suffix)
    page.locator("#edit").click()
    page.locator("#proposal [name=site]").fill("Line 5")
    changed = submit(page, "#assess", REVIEW)
    assert all(c["fit"] == "wrong-site" for c in changed["checks"])
    expect(page.locator(".compare")).to_contain_text("Line 5")

    # Positive spending cannot break even on a loss of zero.
    page.locator("#money").click()
    page.locator("#assumptions [name=exposure]").fill("0")
    zero = submit(page, "#assumptions .primary", REVIEW)
    assert zero["money"]["feasibility"] == "impossible" and zero["money"]["breakEvenPct"] is None
    warning = page.locator(".guide [data-feasibility=impossible]")
    expect(warning).to_be_visible()
    message = warning.inner_text().strip()
    assert message and message in download(page, "#brief").decode()

    page.locator("#new").click()
    expect(page.locator("#proposal [name=object]")).to_have_value("")
    profile = "equipment" if page.viewport_size["width"] > 500 else ("milestone" if zh else "design")
    page.locator(f"[name=profile][value={profile}]").check()
    page.locator("#example").click()
    expect(page.locator(".fiction")).to_be_visible(timeout=WAIT)
    sample = decode_json(download(page, "#save"))
    assert sample["example"] and sample["history"][-1]["draft"]["profile"] == profile
    page.locator("#lang").click()
    expect(page.locator("html")).to_have_attribute("lang", "en" if zh else "zh-Hant")
    assert decode_json(download(page, "#save")) == sample
    assert not errors, errors
    print("Local assessment, evidence revision, costs, reopen and example passed", suffix, flush=True)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--output", type=Path, help="Write screenshots to a new or empty directory")
    output = cli.parse_args().output
    if output and output.exists() and any(output.iterdir()):
        cli.error("Choose a new or empty output directory.")
    with workspace() as root, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
        for width in (1440, 390):
            mobile = width < 500
            for lang in ("en", "zh-Hant"):
                context = browser.new_context(
                    viewport={"width": width, "height": 844 if mobile else 960},
                    has_touch=mobile, is_mobile=mobile, reduced_motion="reduce",
                )
                exercise(context, root, lang, output)
                context.close()
        browser.close()


if __name__ == "__main__":
    main()
