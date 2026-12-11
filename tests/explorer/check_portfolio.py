"""Replay the Taiwan portfolio in Chromium against the local evaluator and exported records."""

import argparse
from contextlib import contextmanager
from functools import partial
import gzip
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import urldefrag
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

from adapters import xbrl
from operations.portfolio_receipts import RELEASE_BINARY
from tests.benchmark.portfolio import checked_lock
from tests.explorer.check import ROOT, matches, no_overflow, screenshot
from wse.portfolio import BASE, CHANGE, CHALLENGES, OPEN, WITHDRAW, assess
from wse.portfolio_brief import brief
from wse.records import decode_json, digest

DAYS = (OPEN, CHANGE, WITHDRAW)
NOTES = decode_json((BASE / "review-notes.json").read_bytes())
EXAMPLE = "2330-tool-review"
LABELS = {
    "blocked-under-assessed-rules": ("Blocked", "受阻"),
    "conditional": ("Conditional", "有條件可行"),
    "ready-within-assessed-scope": ("Ready in scope", "範圍內可行"),
    "review-required": ("Review required", "待複核"),
}


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@contextmanager
def origin(args):
    if args.url:
        yield urldefrag(args.url).url
        return
    if not (args.site / "index.html").is_file():
        raise ValueError("Pass the directory containing the built portfolio index.html")
    handler = partial(QuietHandler, directory=str(args.site.resolve()))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/"
        finally:
            server.shutdown()
            worker.join()


def packages():
    lock = checked_lock()
    matches(set(json.loads((BASE / "pins.json").read_bytes())["records"]), set(lock["cohort"]), "Pinned issuers")
    matches(set(CHALLENGES), {t["challenge"] for t in lock["controls"]}, "Locked challenges")
    cases = {p["id"]: p["family"] for p in lock["packages"]}
    return {EXAMPLE: cases.pop(EXAMPLE), **cases}


def cli():
    run = subprocess.run(
        [sys.executable, "-m", "wse.portfolio", "--request", json.dumps({"id": EXAMPLE})],
        cwd=ROOT, capture_output=True, text=True, check=True, timeout=90,
    )
    return json.loads(run.stdout)


def replay_archives(site, cases):
    """Optional full comparison of every encoded decision and both brief translations."""
    catalog = decode_json((site / "index.json").read_bytes())
    matches(catalog["dates"], list(DAYS), "Archive dates")
    matches(catalog["challenges"], list(CHALLENGES), "Archive controls")
    matches(sorted(item["id"] for item in catalog["items"]), sorted(cases), "Indexed packages")
    count = 0
    for item in catalog["items"]:
        key = item["id"]
        matches(item["family"], cases[key], key + " family")
        path = f"data/{key}-{item['sha256'][:16]}.bin"
        matches(item["path"], path, key + " archive path")
        raw = (site / path).read_bytes()
        matches(digest(raw), item["sha256"], key + " archive checksum")
        views = decode_json(gzip.decompress(raw))
        matches(sorted(views), sorted(DAYS), key + " timeline")
        for day in DAYS:
            matches(sorted(views[day]), sorted(CHALLENGES), f"{key} {day} challenges")
            for challenge in CHALLENGES:
                packet = views[day][challenge]
                request = {"id": key, "knowledge": day, "challenge": challenge}
                expected = assess(request)
                if packet["result"] != expected:
                    raise RuntimeError(f"{path} record mismatch for {request}")
                if challenge == "none":
                    matches(item["dates"][day], expected["status"], f"{key} {day} index status")
                for language in ("en", "zh-Hant"):
                    if packet[language] != brief(expected, language):
                        raise RuntimeError(f"{path} {language} brief mismatch for {request}")
                count += 1
    print(f"Replayed {count} local decisions and {2 * count} precompiled briefs.", flush=True)


def reveal(control):
    parents = control.locator("xpath=ancestor::details[not(@open)]")
    for _ in range(parents.count()):
        parents.first.locator(":scope > summary").click()
    expect(control).to_be_visible()
    return control


def activate(control, mobile):
    reveal(control)
    control.tap() if mobile else control.click()


def displayed(page, result, lang):
    request = result["request"]
    app = page.locator("#app")
    expect(app).to_have_attribute("data-decision", result["decisionId"], timeout=15000)
    expect(app).to_have_attribute("aria-busy", "false")
    expect(app).to_have_attribute("data-package", request["id"])
    expect(app).to_have_attribute("data-status", result["status"])
    expect(page.locator("html")).to_have_attribute("lang", lang)
    i = int(lang == "zh-Hant")
    decision = result["case"]["decision"]
    expect(app.locator("h1")).to_have_text(decision["title"][i])
    note = app.locator(".review-note")
    if decision["id"] in NOTES:
        expect(note).to_be_visible()
        expect(note).to_contain_text(NOTES[decision["id"]][i])
    else:
        expect(note).to_have_count(0)
    label = LABELS[result["status"]][i]
    expect(app.locator(".hero .badge")).to_have_text(label)
    selected = app.locator(".step[aria-pressed=true]")
    expect(selected).to_have_attribute("data-date", request["knowledge"])
    expect(selected.locator(".badge")).to_have_text(label)
    expect(app.locator("#challenge")).to_have_value(request["challenge"])
    expect(app.locator(".pair h3")).to_have_text([decision[key][i] for key in ("proposal", "fallback")])
    expect(app).to_contain_text(result["decisionId"], use_inner_text=True)
    no_overflow(page, str(request))


def inspect_sources(page, result, mobile, images):
    trace = page.locator("details.trace").first
    summary = reveal(trace).locator(":scope > summary")
    expect(summary).to_have_accessible_name(re.compile(r"\S"))
    if trace.get_attribute("open") is None:
        summary.tap() if mobile else summary.press("Enter")
    source = result["case"]["observations"][0]
    anchor = trace.locator(f'a[href="{source["url"]}"]').first
    expect(anchor).to_be_visible()
    expect(trace).to_contain_text(source["sha256"], use_inner_text=True)
    expect(trace).to_contain_text(source["locator"], use_inner_text=True)
    summary.evaluate("el => el.scrollIntoView({block:'start', behavior:'instant'})")
    no_overflow(page, "Source trace")
    screenshot(page, images, f"portfolio-trace-{'zh-Hant' if mobile else 'en'}.png")
    basis = reveal(page.locator("details.basis"))
    toggle = basis.locator("summary")
    toggle.tap() if mobile else toggle.press("Enter")
    expect(basis).to_contain_text(result["execution"]["inputSha256"], use_inner_text=True)
    no_overflow(page, "Rule and verification trace")


def check_zip(path, result):
    with ZipFile(path) as archive, TemporaryDirectory() as directory:
        files = ["assessment.json", "validation.json", *xbrl.TAXONOMY_FILES]
        matches(sorted(archive.namelist()), sorted(files), "XBRL package members")
        for name in xbrl.TAXONOMY_FILES:
            if archive.read(name) != (xbrl.TAXONOMY_DIR / name).read_bytes():
                raise RuntimeError(f"Unexpected taxonomy file {name}")
        report = Path(directory) / "assessment.json"
        report.write_bytes(archive.read("assessment.json"))
        validated = xbrl.read_report(report)
        matches(json.loads(archive.read("validation.json")), validated["validation"], "Arelle receipt")
    facts = {f["factId"]: f for f in validated["assertions"]}
    rule_ids = {f["ruleId"] for a in result["alternatives"] for f in a["findings"]}
    matches(facts["assessmentStatus"]["value"], result["status"], "XBRL status")
    matches(facts["assessedRuleCount"]["value"], str(len(rule_ids)), "XBRL count")
    for f in facts.values():
        matches(f["entity"], result["reportingEntity"], "XBRL entity")
        matches(f["lexicalDimensions"]["wse:DecisionAxis"], result["decisionId"], "XBRL decision")
        matches(f["period"], result["actionDate"] + "T00:00:00", "XBRL date")


def exports(page, expected, lang, hosted, *, report=False):
    def download(selector):
        with page.expect_download() as downloaded:
            activate(page.locator(selector), lang == "zh-Hant")
        return downloaded.value.path()

    record = json.loads(download("#record").read_bytes())
    if hosted:
        # A published build may run a different Lean binary. Check every other field.
        binary = record["execution"]["binarySha256"]
        matches(binary, RELEASE_BINARY, "Published Lean build")
        expected = {**expected, "execution": {**expected["execution"], "binarySha256": binary}}
    if record != expected:
        changed = sorted(k for k in set(record) | set(expected) if record.get(k) != expected.get(k))
        raise RuntimeError(f"Export differs from CLI for {expected['request']} in {changed}")
    text = download("#brief").read_text(encoding="utf-8")
    if text != brief(expected, lang):
        raise RuntimeError(f"Exported {lang} brief differs from CLI for {expected['request']}")
    if report:
        check_zip(download("#xbrl"), expected)


def challenge_grid(page, hosted):
    select = reveal(page.locator("#challenge"))
    expect(select).to_have_accessible_name(re.compile(r"\S"))
    choices = select.locator("option").evaluate_all("opts => opts.map(o => o.value)")
    matches(sorted(choices), sorted(CHALLENGES), "Evidence challenges")
    for day in DAYS:
        activate(page.locator(f'.step[data-date="{day}"]'), False)
        for challenge in CHALLENGES:
            select.select_option(challenge)
            result = assess({"id": EXAMPLE, "knowledge": day, "challenge": challenge})
            displayed(page, result, "en")
            if challenge == "public-conflict" and day == CHANGE:
                exports(page, result, "en", hosted, report=True)
        select.select_option("none")


def search(page, ids, mobile):
    if mobile:
        page.locator("#browse").tap()
        expect(page.locator("#browse")).to_have_attribute("aria-expanded", "true")
    family = reveal(page.locator("#family"))
    expect(family).to_have_accessible_name(re.compile(r"\S"))
    picks = page.locator(".pick:visible")

    def filtered(expected):
        expect(picks).to_have_count(len(expected))
        values = picks.evaluate_all("els => els.map(el => el.dataset.package)")
        matches(sorted(values), sorted(expected), "Filtered decisions")

    filtered(ids)
    for value in sorted(set(ids.values())):
        family.select_option(value)
        filtered([k for k, v in ids.items() if v == value])
    family.select_option(index=0)
    control = reveal(page.locator("#search"))
    expect(control).to_have_accessible_name(re.compile(r"\S"))
    control.fill("0000zz")
    filtered([])
    control.fill("2412")
    filtered([identifier for identifier in ids if identifier.startswith("2412-")])
    button = picks.first
    chosen = button.get_attribute("data-package")
    button.tap() if mobile else button.press("Enter")
    displayed(page, assess({"id": chosen}), "zh-Hant" if mobile else "en")


def altered_archive(page, url):
    """A valid gzip with different bytes must fail without leaving a previous decision available."""
    intercepted = []
    pattern = "**/data/2330-tool-review-*.bin"
    page.route(pattern, lambda route: intercepted.append(route))
    with page.expect_request(pattern):
        page.goto(url + "#" + EXAMPLE)
    app = page.locator("#app")
    expect(app).to_have_attribute("aria-busy", "true")
    stale = page.locator("#app[data-decision], #app[data-status], #record, #xbrl, #brief")
    expect(stale).to_have_count(0)
    route, = intercepted
    response = route.fetch()
    raw = bytearray(response.body())
    raw[4] ^= 1  # Change only gzip MTIME, so decompression would still work.
    route.fulfill(response=response, body=bytes(raw))
    expect(app.locator("[role=alert]")).to_be_visible()
    expect(stale).to_have_count(0)
    page.unroute(pattern)
    page.reload()
    displayed(page, cli(), "en")


def exercise(browser, url, ids, args, *, mobile):
    viewport = {"width": 390, "height": 844} if mobile else {"width": 1440, "height": 1000}
    page = browser.new_page(viewport=viewport, device_scale_factor=1, is_mobile=mobile, has_touch=mobile,
                            accept_downloads=True)
    errors = []
    page.set_default_timeout(15000)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: errors.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    page.on("requestfailed", lambda r: errors.append(f"{r.failure} {r.url}"))
    last = []
    page.on("request", lambda r: last.append(r.url))
    try:
        walk(page, url, ids, args, mobile)
        matches(errors, [], "Browser or resource errors")
    except Exception as exc:
        raise RuntimeError(
            f"Explorer check failed at {page.url} from {url} ({viewport}). "
            f"Recent requests {last[-3:]!r}, errors {errors!r}"
        ) from exc
    finally:
        page.close()


def walk(page, url, ids, args, mobile):
    viewport = page.viewport_size
    lang = "zh-Hant" if mobile else "en"
    hosted = bool(args.url)
    for identifier in ids:
        page.goto(url + "#" + identifier)
        opening = cli() if identifier == EXAMPLE else assess({"id": identifier})
        if mobile and identifier == EXAMPLE:
            displayed(page, opening, "en")
            activate(page.locator("#lang"), True)
        displayed(page, opening, lang)
        links = page.locator("details.trace a[href]").evaluate_all("links => links.map(a => a.getAttribute('href'))")
        for f in opening["case"]["observations"]:
            if f["url"] not in links:
                raise RuntimeError(f"Missing source link for {identifier} / {f['source']}")
        if identifier == EXAMPLE:
            screenshot(page, args.screenshots, f"portfolio-{lang}.png")
            inspect_sources(page, opening, mobile, args.screenshots)
        if not mobile:
            exports(page, opening, lang, hosted, report=identifier == EXAMPLE)
        for day in (CHANGE, WITHDRAW, OPEN):
            activate(page.locator(f'.step[data-date="{day}"]'), mobile)
            result = opening if day == OPEN else assess({"id": identifier, "knowledge": day})
            displayed(page, result, lang)
            if mobile and day == CHANGE:
                exports(page, result, lang, hosted, report=identifier == EXAMPLE)
        if mobile:
            page.set_viewport_size({"width": 320, "height": 740})
            no_overflow(page, "320px " + identifier)
            page.set_viewport_size(viewport)
    if not mobile:
        page.goto(url + "#" + EXAMPLE)
        displayed(page, cli(), "en")
        challenge_grid(page, hosted)
    search(page, ids, mobile)
    if not mobile and not hosted:
        altered_archive(page, url)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--site", type=Path, help="Directory of the already-built static explorer")
    target.add_argument("--url", help="Published explorer URL")
    parser.add_argument("--screenshots", type=Path)
    parser.add_argument("--all-records", action="store_true", help="Also replay every packed local record and brief")
    args = parser.parse_args()
    if args.all_records and not args.site:
        parser.error("--all-records requires --site and the same evaluator build")
    ids = packages()
    with origin(args) as url, sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
        try:
            for mobile in (True, False):
                exercise(browser, url, ids, args, mobile=mobile)
        finally:
            browser.close()
    if args.all_records:
        replay_archives(args.site, ids)
    print(f"Portfolio {args.url or args.site}: 40 decisions × 3 dates, {len(CHALLENGES)} challenges per date "
          f"on {EXAMPLE}, EN and zh-Hant record and brief parity, 3 XBRL downloads, 1440 / 390 / 320 px.")


if __name__ == "__main__":
    main()
