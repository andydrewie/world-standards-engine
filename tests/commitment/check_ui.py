"""Replay browser exports and exercise both continuations of a meeting in Chromium."""
import argparse
from functools import partial
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

from apps.commitment.server import Handler, packet
from tests.board.check_ui import Reader, Quiet, activate, capture, download, input_values, serve
from tests.explorer.check import ROOT, matches, no_overflow, screenshot
from wse.board_brief import WORDS
from wse.followthrough import journey
from wse.records import canonical, decode_json, digest, load


class Workspace(Quiet, Handler):
    pass


def exports(page, language, expected=None):
    """Independently rebuild the downloaded document, brief and report via the CLI."""
    doc = load(download(page, "#save"))
    expect(page.locator("#room")).to_have_attribute("data-head", doc["head"])
    matches(doc["executionAuthorized"], False, "Permission boundary")
    if expected is not None:
        matches(digest(canonical(doc)), digest(canonical(expected)), "Prepared meeting")
    with TemporaryDirectory() as tmp:
        path = Path(tmp)
        history = path / "history.json"
        history.write_bytes(canonical(doc))
        process = subprocess.run(
            [sys.executable, "-m", "wse.meeting", "--resume", str(history), "--head", doc["head"],
             "--save", str(path / "restored.json"), "--language", language,
             "--brief", str(path / "brief.txt"), "--xbrl", str(path / "report.zip")],
            capture_output=True, cwd=ROOT, timeout=90)
        if process.returncode:
            raise RuntimeError(process.stderr.decode())
        matches(process.stdout.decode().strip(), doc["head"], "CLI verified head")
        matches(digest(canonical(load(path / "restored.json"))), digest(canonical(doc)), "CLI replay")
        matches(digest(download(page, "#brief").read_bytes()), digest((path / "brief.txt").read_bytes()),
                language + " director brief")
        archive = download(page, "#xbrl")
        matches(digest(archive.read_bytes()), digest((path / "report.zip").read_bytes()), "CLI report")
        with ZipFile(archive) as package:
            receipt = decode_json(package.read("validation.json"))
            latest = doc["versions"][-1]["assessment"]
            matches(receipt["valid"], True, "Arelle validation")
            matches(receipt["decisionId"], latest["decisionId"], "Current projection")
            facts = decode_json(package.read("assessment.json"))["facts"]
            matches(facts.get("selected", {}).get("value"), latest["recommendation"]["alternativeId"],
                    "Meeting and assessment remain distinct")
    return doc


def select(page, kind, key, mobile):
    button = page.locator(f'[data-{kind}="{key}"]')
    activate(button, mobile)
    expect(button).to_have_attribute("aria-pressed", "true")


def rendered(page, mobile, doc):
    """Check what the director sees against the packet, including the outcome branch."""
    assessment = doc["versions"][-1]["assessment"]
    language = int(mobile)
    for row in assessment["alternatives"]:
        button = page.locator(f'[data-plan="{row["id"]}"]')
        expect(button).to_contain_text(row["label"][language])
        expect(button).to_contain_text(WORDS[row["status"]][language])
    expect(page.locator(".result")).to_contain_text(WORDS[assessment["recommendation"]["status"]][language])
    expect(page.locator("details.area")).to_have_count(8)
    expect(page.locator("aside blockquote")).to_contain_text(doc["challenges"][0]["text"])
    if doc["decision"]:
        for key in ("text", "condition", "due"):
            expect(page.locator("aside")).to_contain_text(doc["decision"][key])
    for issue in doc["reopen"]:
        expect(page.locator("aside .attention")).to_contain_text(issue)
    if doc["observations"]:
        for item in ("742,000,000", "32,000,000", "2027-02-08"):
            expect(page.locator("aside")).to_contain_text(item)


def compare(page, mobile, shots, label, example):
    room = page.locator("#room")
    rendered(page, mobile, example)
    for key in ("rush", "phased", "relay"):
        select(page, "plan", key, mobile)
        expect(room).to_have_attribute("data-head", example["head"])
        expect(page.locator(".panel > .issue.action")).to_have_count({"rush":4, "phased":1, "relay":1}[key])
        if key == "rush":
            shift = page.locator(".panel > .issue.action").filter(has_text="720").first
            activate(shift.locator("summary"), mobile)
            expect(shift.locator("a").first).to_have_attribute("href", re.compile("N0030001"))
            expect(shift.locator("pre")).to_contain_text("750")
            capture(page, shots, label + "-labor")
        no_overflow(page, label + "-" + key)
    activate(page.locator("#limits > summary"), mobile)
    expect(page.locator("#limits")).to_contain_text("7,932,842,500,000")
    expect(page.locator("#limits pre")).to_contain_text("0001628280-26-025362")
    no_overflow(page, label + "-assets")
    activate(page.locator("#limits > summary"), mobile)


def review(page, mobile, shots, label, examples, language):
    expect(page.locator("#tools")).to_have_count(0)
    # A failed snapshot load must preserve the displayed version until a retry succeeds.
    if not mobile:
        page.route("**/3.json", lambda route: route.fulfill(status=503, body="Unavailable"))
        activate(page.locator('[data-stage="3"]'))
        expect(page.locator("#error")).to_be_visible()
        expect(page.locator("#room")).to_have_attribute("data-head", examples[0]["head"])
        expect(page.locator('[data-stage="0"]')).to_have_attribute("aria-pressed", "true")
        page.unroute("**/3.json")
        # A successful response can be a perfectly valid packet for a different stage.
        page.route("**/3.json", lambda r: r.fulfill(status=200, body=canonical(packet(examples[0]))))
        activate(page.locator('[data-stage="3"]'))
        expect(page.locator("#error")).to_contain_text("verify")
        expect(page.locator("#room")).to_have_attribute("data-head", examples[0]["head"])
        expect(page.locator('[data-stage="0"]')).to_have_attribute("aria-pressed", "true")
        page.unroute("**/3.json")
        page.route("**/0.zip", lambda r: r.fulfill(status=200, body=b"stale report"))
        activate(page.locator("#xbrl"))
        expect(page.locator("#error")).to_contain_text("XBRL")
        page.unroute("**/0.zip")
        exports(page, language, examples[0])
    for i in (1, 2, 3, 4):
        select(page, "stage", i, mobile)
        expect(page.locator("#room")).to_have_attribute("data-head", examples[i]["head"])
        expect(page.locator("#error")).to_be_hidden()
        rendered(page, mobile, examples[i])
        if i == 3:
            issue = page.locator(".panel > .issue.action")
            activate(issue.locator("summary"), mobile)
            expect(issue.locator(".receipt").filter(has_text="SIM/Agency/withdraw-4")).to_be_visible()
            expect(issue.locator("a").first).to_have_attribute("href", re.compile("O0090001"))
        page.evaluate("window.scrollTo(0, 0)")
        capture(page, shots, f"{label}-stage-{i}")
        if i == (4 if mobile else 3):
            exports(page, language, examples[i])
    select(page, "stage", 0, mobile)
    expect(page.locator("#room")).to_have_attribute("data-head", examples[0]["head"])
    if mobile:
        page.set_viewport_size({"width": 320, "height": 740})
        capture(page, shots, "compact-zh-Hant")


def update(page, mobile, name, expected=200, **values):
    room = page.locator("#room")
    previous = room.get_attribute("data-head")
    activate(page.locator("#tools"), mobile)
    form = page.locator("#" + name)
    activate(page.locator(f"details:has(> #{name}) > summary"), mobile)
    input_values(form, **values)
    with page.expect_response("**/step") as response:
        activate(form.locator("button"), mobile)
    matches(response.value.status, expected, name + " status")
    if expected == 422:
        expect(page.locator("#problem")).to_be_visible()
        expect(room).to_have_attribute("data-head", previous)
        activate(page.locator("#close"), mobile)
    else:
        expect(page.locator("#editor")).not_to_be_visible()
        expect(room).not_to_have_attribute("data-head", previous)


def follow(page, mobile, shots, label):
    challenge = "Retest the <water> line before adding shifts. / 增班前應複測。"
    update(page, mobile, "challenge", author="Operations / 營運", kind="dissent", target="relay/delivery",
           text=challenge)
    expect(page.locator("aside")).to_contain_text(challenge)
    update(page, mobile, "resolve", text="Reserve one line.", condition="Secure a retest slot.",
           owner="Engineering", due="2027-01-09")
    expect(page.locator("aside")).to_contain_text("Secure a retest slot.")
    receipt = "SIM/WEB/slot-07"
    delivery = dict(delivered="2027-02-09", spent="731000000", ref="SIM/WEB/ledger", recorded="2027-02-10")
    if mobile:
        update(page, mobile, "fulfill", recorded="2027-01-10", ref=receipt)
        update(page, mobile, "observe", expected=422, **delivery)
        doc = load(download(page, "#save"))
        matches(doc["decision"]["receipt"]["late"], True, "Late receipt requires reconsideration")
        matches(doc["observations"], [], "Rejected observation absent")
    else:
        update(page, mobile, "fulfill", recorded="2027-01-08", ref=receipt)
        update(page, mobile, "observe", **delivery)
        doc = load(download(page, "#save"))
        matches(doc["reopen"], ["relay/delivery", "relay/funding"], "Targeted follow-up")
        matches(doc["observations"][-1]["aboveHigh"], 21_000_000, "High estimate variance")
        matches(doc["observations"][-1]["vsTarget"], 4, "Delivery variance")
        expect(page.locator("aside")).to_contain_text("21,000,000")
    matches(doc["executionAuthorized"], False, "Conditional exercise grants no execution")
    expect(page.locator("#room")).to_have_attribute("data-head", doc["head"])
    capture(page, shots, label + "-follow")


def revise(page, mobile, shots, label, initial, language):
    activate(page.locator("#tools"), mobile)
    form = page.locator("#revise")
    reference = "SIM/WEB/accept-01"
    input_values(form, key="customer", state="yes", ref=reference, cutoff="2026-12-14")
    capture(page, shots, label + "-evidence")
    activate(form.locator("button"), mobile)
    expect(page.locator("#room")).not_to_have_attribute("data-head", initial["head"])
    doc = exports(page, language)
    matches(len(doc["versions"]), 2, "Revision count")
    matches(digest(canonical(doc["versions"][0])), digest(canonical(initial["versions"][0])), "Historical view")
    record = doc["versions"][-1]
    matches(record["proposal"]["records"][-1]["ref"], reference, "New buyer evidence")
    matches(record["assessment"]["recommendation"]["alternativeId"], "relay", "Eligible partner")
    matches([(change["option"], change["ruleId"]) for change in record["changes"]],
            [("relay", "customer")], "Affected conclusions")
    rendered(page, mobile, doc)
    capture(page, shots, label + "-revised")
    follow(page, mobile, shots, label)


def exercise(browser, url, local, mobile, shots, examples):
    mode = "local" if local else "reader"
    language = "zh-Hant" if mobile else "en"
    label = f"{mode}-{language}"
    viewport = {"width": 390, "height": 844} if mobile else {"width": 1440, "height": 1000}
    page = browser.new_page(viewport=viewport, has_touch=mobile, is_mobile=mobile, accept_downloads=True)
    page.set_default_timeout(15000)
    errors, posts = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("requestfailed", lambda req: errors.append(f"{req.url} {req.failure}"))
    page.on("request", lambda req: posts.append(req.url) if req.method == "POST" else None)
    try:
        page.goto(url)
        room = page.locator("#room")
        expect(room).to_have_attribute("data-head", examples[0]["head"], timeout=30000)
        expect(page.locator("html")).to_have_attribute("data-mode", mode)
        if mobile:
            activate(page.locator("#language"), True)
        else:
            page.keyboard.press("Tab")
            expect(page.locator("#skip")).to_be_focused()
            page.keyboard.press("Enter")
            expect(room).to_be_focused()
        expect(page.locator("html")).to_have_attribute("lang", language)
        expect(page.get_by_role("heading", level=1)).to_have_accessible_name(re.compile(r"\S"))
        page.evaluate("window.scrollTo(0, 0)")
        capture(page, shots, label + "-start")
        compare(page, mobile, shots, label, examples[0])
        if local:
            revise(page, mobile, shots, label, examples[0], language)
            matches(set(posts), {url + "step", url + "report"}, "Endpoints follow the mounted room")
        else:
            review(page, mobile, shots, label, examples, language)
            matches(posts, [], "Public reader makes no submissions")
        matches(errors, [], "Browser errors")
    except Exception as exc:
        screenshot(page, shots, f"failure-{label}.png")
        raise RuntimeError(f"{url} at {page.viewport_size}, browser errors {errors}") from exc
    finally:
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--site", type=Path)
    target.add_argument("--hosted")
    parser.add_argument("--screenshots", type=Path)
    parser.add_argument("--browser", default=os.getenv("WSE_CHROMIUM_BIN"))
    args = parser.parse_args()
    examples = list(journey())
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.browser)
        try:
            print("Chromium", browser.version, flush=True)
            for mobile in (False, True):
                if args.hosted:
                    exercise(browser, args.hosted, False, mobile, args.screenshots, examples)
                else:
                    with serve(Workspace) as url:
                        exercise(browser, url + ("prepare/" if mobile else ""), True, mobile, args.screenshots, examples)
                    with serve(partial(Reader, directory=str(args.site.resolve()))) as url:
                        exercise(browser, url, False, mobile, args.screenshots, examples)
        finally:
            browser.close()
    print("EN and zh-Hant, 1440/390/320 px, keyboard and touch, both outcomes, CLI replay, brief and XBRL parity.")
    if args.site:
        print("Local buyer evidence changed one finding. Conditional choice, delivery and late receipt rejection passed.")


if __name__ == "__main__":
    main()
