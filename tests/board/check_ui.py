"""Exercise the built reader and local proposal evaluator in real Chromium."""
import argparse
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

from apps.board.server import Handler, Server
from tests.explorer.check import ROOT, matches, no_overflow, screenshot
from wse.board_brief import WORDS
from wse.records import canonical, decode_json, digest, load

# The published simulations have distinct intervention targets. The treasury
# and bank examples also guard against inferring a recommendation from a vote.
FAMILIES = {
    "labor": ("relay", "roster"),
    "bank": ("switch", "drill"),
    "rights": ("east", "ownerConsent"),
    "treasury": ("expand", "regulator"),
    "environment": ("bundle", "deadline"),
}


class Quiet:
    def log_message(self, *args):
        pass


class Reader(Quiet, SimpleHTTPRequestHandler):
    pass


class Workspace(Quiet, Handler):
    pass


@contextmanager
def serve(handler):
    with Server(("127.0.0.1", 0), handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/"
        finally:
            server.shutdown()
            worker.join()


def activate(control, mobile=False):
    expect(control).to_be_visible()
    expect(control).to_have_accessible_name(re.compile(r"\S"))
    if mobile:
        control.tap()
    else:
        control.focus()
        expect(control).to_be_focused()
        control.press("Enter")


def contrast(page):
    """Check text on flat opaque fills. Images, blending and placeholders need visual review."""
    pairs = page.evaluate("""() => {
      const pairs = []
      for (const el of document.body.querySelectorAll('*')) {
        if (!el.checkVisibility() || el.disabled ||
            ![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue
        const style = getComputedStyle(el)
        let bg = 'rgb(255, 255, 255)'
        for (let p = el; p; p = p.parentElement) {
          const s = getComputedStyle(p)
          if (s.backgroundImage !== 'none' || +s.opacity < 1) { bg = null; break }
          if (s.backgroundColor !== 'rgba(0, 0, 0, 0)') { bg = s.backgroundColor; break }
        }
        if (!bg?.startsWith('rgb(') || !style.color.startsWith('rgb(')) continue
        const large = parseFloat(style.fontSize) >= (parseFloat(style.fontWeight) >= 700 ? 18.67 : 24)
        pairs.push([el.tagName, el.textContent.trim().slice(0, 30), style.color, bg, large])
      }
      return pairs
    }""")

    def luminance(rgb):
        values = [int(x) / 255 for x in re.findall(r"\d+", rgb)]
        return sum(w * (c / 12.92 if c <= .04045 else ((c + .055) / 1.055)**2.4)
                   for w, c in zip((.2126, .7152, .0722), values, strict=True))

    weak = []
    for tag, text, fg, bg, large in pairs:
        lo, hi = sorted([luminance(fg), luminance(bg)])
        ratio = (hi + .05) / (lo + .05)
        if ratio < (3 if large else 4.5):
            weak.append((tag, text, fg, bg, round(ratio, 2)))
    if not pairs or weak:
        raise RuntimeError(f"Check contrast of {len(pairs)} flat text samples. Low ratios {weak[:10]}")


def capture(page, directory, name):
    no_overflow(page, name)
    contrast(page)
    screenshot(page, directory, name + ".png")


def download(page, selector):
    # Pace only file transfers, so Chromium’s burst limiter does not drop downloads.
    page.wait_for_timeout(140)
    with page.expect_download(timeout=30000) as saved:
        activate(page.locator(selector), page.viewport_size["width"] < 600)
    return saved.value.path()


def history(page):
    doc = decode_json(download(page, "#save").read_bytes())
    expect(page.locator("#record")).to_have_attribute("data-head", doc["head"])
    matches(doc["executionAuthorized"], False, "No simulated authorization")
    return doc


def parity(page, doc, lang, *, report=False):
    """CLI reads UI bytes and recomputes every event and finding with both Lean executables."""
    with TemporaryDirectory() as temp:
        work = Path(temp)
        record = work / "history.json"
        record.write_bytes(canonical(doc))
        cmd = [sys.executable, "-m", "wse.board", "--resume", str(record), "--language", lang,
               "--brief", str(work / "brief.txt"), "--save", str(work / "replayed.json")]
        if report:
            cmd.extend(["--xbrl", str(work / "report.zip")])
        run = subprocess.run(cmd, cwd=ROOT, capture_output=True, timeout=90)
        if run.returncode:
            raise RuntimeError(run.stderr.decode())
        expected = doc["versions"][-1]["assessment"]
        matches(digest(canonical(decode_json(run.stdout))), digest(canonical(expected)), "CLI assessment")
        matches(digest(canonical(load(work / "replayed.json"))), digest(canonical(doc)), "CLI replay")
        matches(download(page, "#brief").read_bytes(), (work / "brief.txt").read_bytes(), lang + " brief")
        if report:
            archive = download(page, "#xbrl")
            matches(digest(archive.read_bytes()), digest((work / "report.zip").read_bytes()), "CLI report")
            with ZipFile(archive) as package:
                data = decode_json(package.read("assessment.json"))["facts"]
                matches(data["selected"]["value"], expected["recommendation"]["alternativeId"], "XBRL selection")
                matches(decode_json(package.read("validation.json"))["valid"], True, "Arelle receipt")


def ledger(page, mobile, shots):
    activate(page.locator("#research"), mobile)
    search = page.locator(".wl-ledger input[type=search]")
    expect(search).to_have_accessible_name(re.compile(r"\S"))
    expect(page.locator(".wl-issuer")).to_have_count(20)
    search.fill("04231910")
    expect(page.locator(".wl-issuer")).to_have_count(1)
    expect(page.locator(".wl-party")).to_contain_text("國泰世華商業銀行")
    expect(page.locator(".wl-party")).to_contain_text("04231910")
    detail = page.locator(".wl-panel").last
    activate(detail.locator("summary"), mobile)
    expect(detail.locator("a").first).to_be_visible()
    expect(detail.locator("code").first).to_contain_text(re.compile(r"[0-9a-f]{64}"))
    capture(page, shots, "ledger-" + ("zh-Hant" if mobile else "en"))
    search.fill("no-such-record")
    expect(page.locator(".wl-empty")).to_be_visible()
    search.fill("")
    activate(page.locator("#meeting"), mobile)


def input_values(scope, **fields):
    for name, value in fields.items():
        control = scope.locator(f'[name="{name}"]')
        expect(control).to_have_accessible_name(re.compile(r"\S"))
        if control.evaluate("el => el.tagName") == "SELECT":
            control.select_option(value)
        else:
            control.fill(value)


def add_record(plan, key, state, ref):
    activate(plan.get_by_role("button", name=re.compile("Add evidence|新增證據")))
    entry = plan.locator(".we-evidence").last
    input_values(entry, key=key, state=state, ref=ref)


def submit(page):
    previous = page.locator("#record").get_attribute("data-head")
    with page.expect_response("**/api/step") as submitted:
        activate(page.locator(".we-submit"))
    matches(submitted.value.status, 200, "Successful reassessment")
    expect(page.locator("#record")).not_to_have_attribute("data-head", previous)
    expect(page.locator("#record")).to_have_attribute("aria-busy", "false")
    return history(page)


def post_form(page, name, status=200, **values):
    form = page.locator(name)
    input_values(form, **values)
    with page.expect_response("**/api/step") as response:
        activate(form.locator("button"))
    matches(response.value.status, status, name + " submission")
    expect(page.locator("#record")).to_have_attribute("aria-busy", "false")
    if status == 422:
        expect(page.locator("#error")).to_be_visible()
    else:
        expect(page.locator("#error")).to_be_hidden()


def fresh(page, shots):
    """New exercise. EIA arts 16 and 17 require both approvals to use the revised date."""
    activate(page.locator("#new"))
    editor = page.locator("#editor")
    title = "Fund a <trial> thermal-control shutdown in January?"
    input_values(editor, family="environment", id="WEB-HEAT-8", action=title, entity="11913502",
                 site="Hoping · hypothetical line 8", owner="Project lead", route="Investment committee",
                 date="2027-01-15", cutoff="2026-12-19", priceDate="2026-12-17",
                 objectives="Minimize the implementation budget", preference="cost")
    first = editor.locator(".we-plan").first
    input_values(first, label="Wait for a combined shutdown", days="30", low="20000000", high="22000000",
                 ordinary="true", deadline="2027-02-03", revised="2027-03-01", completion="2027-02-14")
    add_record(first, "baseline", "yes", "Simulated commitment")
    add_record(first, "industry", "yes", "Simulated assent")
    add_record(first, "agency", "no", "Simulated refusal")
    activate(editor.get_by_role("button", name=re.compile("Add alternative")))
    second = editor.locator(".we-plan").nth(1)
    input_values(second, label="Book overtime separately", days="19", low="33000000", high="35000000",
                 ordinary="true", deadline="2027-02-03", completion="2027-02-03")
    add_record(second, "baseline", "yes", "Simulated original deadline")
    capture(page, shots, "editor-en")
    original = submit(page)
    start = original["versions"][0]["assessment"]
    matches(start["status"], "blocked-under-assessed-rules", "A refused extension changes no date")
    matches(start["recommendation"]["alternativeId"], "plan-2", "On-time fallback")
    expect(page.locator("h1")).to_have_text(title)
    expect(page.locator("trial")).to_have_count(0)
    activate(page.locator("#revise"))
    input_values(editor, cutoff="2026-12-22", reason="Review a superseding grant on the same schedule")
    add_record(first, "agency", "yes", "Simulated superseding grant")
    revised = submit(page)
    old, new = revised["versions"]
    matches(old, original["versions"][0], "Earlier version preserved")
    matches(new["assessment"]["recommendation"]["alternativeId"], "plan-1", "Lower eligible upper cost")
    change, = new["changes"]
    matches((change["option"], change["ruleId"], change["before"], change["after"]),
            ("plan-1", "deadline", "blocked", "satisfied"), "Only the revised milestone changed")
    matches(new["unchangedFindings"], 5, "Other findings preserved")
    parity(page, revised, "en", report=True)
    activate(page.locator("#actions"))
    post_form(page, "#noteForm", kind="dissent", target="plan-1/deadline",
              author="Risk", text="Check grant validity again before signing.")
    contested = history(page)
    matches(contested["comments"][0]["version"], 2, "Dissent attached to exact revision")
    post_form(page, "#voteForm", option="plan-1", state="conditional", owner="Chair",
              rationale="Lower cost subject to final permits", before="Check contractor permit",
              beforeOwner="Counsel", beforeDue="2027-01-02", after="Verify thermal performance",
              afterOwner="Works lead", afterDue="2027-02-23")
    voted = history(page)
    matches(voted["decision"]["state"], "conditional", "Conditional vote")
    matches(voted["tasks"][0]["state"], "open", "Precondition remains")
    post_form(page, "#voteForm", status=422, option="plan-1", state="approved",
              owner="Chair", rationale="Premature attempt")
    matches(history(page), voted, "Refused approval may not erase the recorded choice")
    capture(page, shots, "refused-en")
    # Reopen exact exported bytes after loading a different case.
    saved = download(page, "#save")
    page.reload()
    expect(page.locator("#record")).to_have_attribute("aria-busy", "false")
    page.locator("#upload").set_input_files(saved)
    expect(page.locator("#record")).to_have_attribute("data-head", voted["head"])
    matches(history(page), voted, "Reopened history reproducibility")
    activate(page.locator("#actions"))
    post_form(page, "#taskForm", id=voted["tasks"][0]["id"], ref="Simulated permit 8")
    completed = history(page)
    matches([t["state"] for t in completed["tasks"]], ["done", "open"], "Follow-up still open")
    matches(completed["needsReview"], True, "Receipt alone cannot replace the conditional choice")
    activate(page.locator("#revise"))
    input_values(editor, cutoff="2026-12-28", reason="Grant withdrawn")
    add_record(first, "agency", "withdrawn", "Simulated withdrawal 8")
    revised = submit(page)
    matches(revised["versions"][:2], voted["versions"], "Previous votes and assessments retained")
    last = revised["versions"][-1]
    matches(last["assessment"]["recommendation"]["alternativeId"], "plan-2", "Fallback restored")
    matches(last["unchangedFindings"], 5, "Unaffected plans and conditions")
    matches(last["changes"][0]["after"], "unresolved", "Withdrawn support cannot clear a plan")
    parity(page, revised, "en")
    forged = {**revised, "executionAuthorized": True}
    bad = dict(name="altered.json", mimeType="application/json", buffer=canonical(forged))
    with page.expect_response("**/api/step") as response:
        page.locator("#upload").set_input_files(bad)
    matches(response.value.status, 422, "Refusal of altered authority")
    expect(page.locator("#error")).to_be_visible()
    matches(history(page), revised, "A failed import cannot replace the reviewed record")


def narrow_edit(page, shots):
    activate(page.locator("#revise"), True)
    editor = page.locator("#editor")
    input_values(editor, cutoff="2026-12-24", reason="撤回唯一可行方案的紀錄")
    plan = editor.locator(".we-plan").nth(2)
    add_record(plan, "roster", "withdrawn", "演練撤回紀錄")
    capture(page, shots, "editor-zh-Hant")
    doc = submit(page)
    version = doc["versions"][-1]
    matches(version["assessment"]["recommendation"]["eligibleIds"], [], "No fallback after withdrawal")
    matches(version["unchangedFindings"], 26, "Only the phased roster changed")
    parity(page, doc, "zh-Hant")


def choose(page, family, mobile):
    title = load(ROOT / "cases" / "board" / (family + ".json"))["action"][int(mobile)]
    if page.locator("#family").input_value() != family:
        page.locator("#family").select_option(family)
    expect(page.locator("h1")).to_have_text(title, timeout=30000)
    expect(page.locator("#record")).to_have_attribute("aria-busy", "false")
    expect(page.locator("#error")).to_be_hidden()
    expect(page.locator("#steps button")).to_have_count(5)


def walk(page, family, mobile, shots):
    target, rule = FAMILIES[family]
    lang = "zh-Hant" if mobile else "en"
    choose(page, family, mobile)
    old = None
    for index in range(5):
        button = page.locator(f'#steps [data-index="{index}"]')
        if index:
            activate(button, mobile)
        expect(button).to_have_attribute("aria-pressed", "true")
        doc = history(page)
        if old:
            matches(doc["events"][:len(old["events"])], old["events"], "Exact prior events retained")
        old = doc
        v = doc["versions"][-1]
        matches(v["proposal"]["family"], family, "Family")
        matches(v["version"], (1, 2, 2, 2, 3)[index], "Proposal revision")
        assessment = v["assessment"]
        if index in (2, 3):
            matches(doc["decision"]["state"], "conditional", "Scoped choice")
            matches(doc["tasks"][0]["state"], "open" if index == 2 else "done", "Precondition")
            matches(doc["tasks"][1]["state"], "open", "Follow-through")
            expect(page.locator("#view")).to_contain_text(doc["comments"][-1]["text"])
            expect(page.locator("#view")).to_contain_text(doc["tasks"][0]["text"])
        else:
            for o in assessment["alternatives"]:
                control = page.locator(f'.option[data-id="{o["id"]}"]')
                expect(control).to_contain_text(o["label"][int(mobile)])
                expect(control).to_contain_text(WORDS[o["status"]][int(mobile)])
            if family == "labor":
                matches(assessment["recommendation"]["alternativeId"],
                        "relay" if index == 1 else "phased", "Fastest eligible labor plan")
        if index == 4:
            change, = v["changes"]
            matches((change["option"], change["ruleId"], change["before"], change["after"]),
                    (target, rule, "satisfied", "unresolved"), "Withdrawal targets the right finding")
            matches(doc["needsReview"], True, "Conditional decision needs another review")
            expect(page.locator(".delta").filter(has_text=target + "/" + rule)).to_be_visible()
            parity(page, doc, lang)
            if family == "labor":
                page.locator("#version").select_option("0")
                expect(page.locator("#record")).to_have_attribute("data-version", "1")
                expect(page.locator(".sub")).to_contain_text("2026-12-12")
                page.locator("#version").select_option("2")
                expect(page.locator("#record")).to_have_attribute("data-version", "3")
        no_overflow(page, f"{family} at step {index}")
        if family == "labor":
            page.evaluate("window.scrollTo(0,0)")
            capture(page, shots, f"step-{index}-{lang}")
        if not index and family == "labor":
            parity(page, doc, lang)
            activate(page.locator("#economics summary"), mobile)
            expect(page.locator("#economics")).to_contain_text("7,932,842,500,000")
            expect(page.locator("#economics")).to_contain_text("#f-132")
            expect(page.locator("#economics a").first).to_have_attribute("href", re.compile("https://www.sec.gov/Archives/"))
            no_overflow(page, lang + " preference details")
            activate(page.locator('#findings button[data-rule="day"]'), mobile)
            source = assessment["sources"]["labor-act"]
            expect(page.locator("#sources")).to_contain_text(source["locator"])
            expect(page.locator("#sources")).to_contain_text(source["rule"][int(mobile)])
            expect(page.locator("#sources").locator(f'a[href="{source["url"]}"]').first).to_be_visible()
            activate(page.locator("#sources details summary").first, mobile)
            expect(page.locator("#sources")).to_contain_text(source["sha256"], use_inner_text=True)
            capture(page, shots, "sources-" + lang)
            activate(page.locator("#meeting"), mobile)
            activate(page.locator('.option[data-id="relay"]'), mobile)
            activate(page.locator('#findings button[data-rule="roster"]'), mobile)
            expect(page.locator("#sources")).to_contain_text("SIM/RAMP-01/relay/roster")
            expect(page.locator(".receipt")).to_contain_text(WORDS["conflict"][int(mobile)])
            activate(page.locator("#meeting"), mobile)


def stale(page):
    record = page.locator("#record")
    old = record.get_attribute("data-head")
    page.route("**/bank.json", lambda route: route.fulfill(status=503, body="Drill · source unavailable"))
    page.locator("#family").select_option("bank")
    expect(page.locator("#error")).to_be_visible()
    expect(record).to_have_attribute("aria-busy", "false")
    expect(record).to_have_attribute("data-head", old)
    expect(page.locator("#family")).to_have_value("labor")
    page.unroute("**/bank.json")


def exercise(browser, url, args, local, mobile):
    page = browser.new_page(viewport={"width": 390, "height": 844} if mobile else {"width": 1440, "height": 1000},
                            has_touch=mobile, is_mobile=mobile, accept_downloads=True)
    errors, posts = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("requestfailed", lambda r: errors.append(r.url + " " + (r.failure or "")))
    page.on("request", lambda r: posts.append(r.url) if r.method == "POST" else None)
    page.set_default_timeout(15000)
    try:
        page.goto(url + "#labor")
        expect(page.locator("#record")).to_have_attribute("aria-busy", "false", timeout=30000)
        expect(page.locator("html")).to_have_attribute("data-mode", "local" if local else "reader")
        if mobile:
            activate(page.locator("#language"), True)
        else:
            page.keyboard.press("Tab")
            expect(page.locator("#skip")).to_be_focused()
            page.keyboard.press("Enter")
            expect(page.locator("#record")).to_be_focused()
        expect(page.locator("html")).to_have_attribute("lang", "zh-Hant" if mobile else "en")
        if local:
            choose(page, "labor", mobile)
            if mobile:
                narrow_edit(page, args.screenshots)
            else:
                stale(page)
                fresh(page, args.screenshots)
        else:
            expect(page.locator("#new,#upload,#revise,#xbrl")).to_have_count(0)
            expect(page.locator("#tools a[href$='docs/BOARD.md']")).to_be_visible()
            for family in FAMILIES:
                walk(page, family, mobile, args.screenshots)
            if mobile:
                page.set_viewport_size({"width": 320, "height": 740})
                capture(page, args.screenshots, "narrow-zh-Hant")
            ledger(page, mobile, args.screenshots)
            matches(posts, [], "Read-only hosted experience")
        matches(errors, [], "Browser errors")
    except Exception as exc:
        screenshot(page, args.screenshots, "failure.png")
        raise RuntimeError(f"{url} at {page.viewport_size}, browser errors {errors}") from exc
    finally:
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--site", type=Path)
    target.add_argument("--hosted", help="Published board reader URL")
    parser.add_argument("--browser", default=os.getenv("WSE_CHROMIUM_BIN"))
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.browser)
        try:
            print("Browser", browser.version, flush=True)
            for mobile in (False, True):
                if args.hosted:
                    exercise(browser, args.hosted, args, False, mobile)
                else:
                    with serve(Workspace) as url:
                        exercise(browser, url, args, True, mobile)
                    with serve(partial(Reader, directory=str(args.site.resolve()))) as url:
                        exercise(browser, url, args, False, mobile)
        finally:
            browser.close()
    print("Five examples × five stages · EN and zh-Hant · 1440, 390 and 320 px · "
          "keyboard, flat text contrast, sources, ledger, CLI replay and briefs.")
    if args.site:
        print("Local fresh intake, revisions, withdrawal, XBRL and stale-response containment passed.")


if __name__ == "__main__":
    main()
