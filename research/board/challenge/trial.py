"""A new simulated commitment through the documented local UI, exports and CLI.

Run with the published local application open. See TRIAL.md for prerequisites.
Uses only rendered controls, downloaded documents and CLI commands.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

from playwright.sync_api import sync_playwright

ACTION = "Simulate converting a Hukou line to server assembly. Which staffing plan supports the tooling commitment?"
PID = "WISTRON-FLOW-9"
PLANS = [
    ("Weekend conversion", 12, 106000000, 123000000, 700, 2762),
    ("Parallel teams", 24, 129000000, 147000000, 698, 2700),
    ("Phased conversion", 43, 118000000, 126000000, 680, 2600),
]
ISSUE = "Does this schedule include required travel between factories?"
DISSENT = "I prefer the lower commitment and wider staffing margin of phased conversion."
READY = "ready-within-assessed-scope"
BLOCKED = "blocked-under-assessed-rules"
REVIEW = "review-required"
# Before the trial. One ordinary month fails by two minutes. Only the second plan later loses support.
EXPECT = [
    ([BLOCKED, READY, READY], "plan-2"),
    ([BLOCKED, REVIEW, READY], "plan-3"),
    ([BLOCKED, READY, READY], "plan-2"),
    ([BLOCKED, REVIEW, READY], "plan-3"),
]


def button(page, title):
    return page.get_by_role("button", name=title, exact=True)


def field(page, name, index=0):
    return page.locator(f'[name="{name}"]:visible').nth(index)


def fill(page, data, index=0):
    for name, value in data.items():
        field(page, name, index).fill(str(value))


def append_record(page, plan, key, state, date, ref):
    button(page, "+ Add evidence").nth(plan).click()
    # Each new row is inside its own alternative.
    group = page.get_by_role("group", name=f"plan-{plan+1}").first
    field(group, "key", -1).select_option(key)
    field(group, "state", -1).select_option(state)
    fill(group, {"recorded": date, "ref": ref}, -1)


def proposal(page):
    button(page, "+ New proposal").click()
    field(page, "family").select_option(label="Production ramp")
    field(page, "entity").select_option("12868358")
    fill(page, {
        "id": PID, "site": "Hukou factory 04001153", "action": ACTION,
        "owner": "Exercise plant director", "route": "Exercise operations and counsel, then board discussion",
        "date": "2027-02-12", "cutoff": "2027-02-08", "priceDate": "2026-12-12",
        "objectives": "Minimize time to operation within ordinary overtime limits.",
    })
    field(page, "preference").select_option(label="Fewest days")
    for i, (name, days, low, high, day, month) in enumerate(PLANS):
        if i:
            button(page, "+ Add alternative").click()
        fill(page, dict(label=name, days=days, low=low, high=high, day=day, month=month, staff=17180), i)
        for key, choice in [("ordinary", "Yes"), ("flex", "No"), ("union", "No")]:
            field(page, key, i).select_option(label=choice)
        for key in ["announcement", "meetingConsent", "roster"]:
            append_record(page, i, key, "yes", "2027-02-08", f"Exercise {name} {key}")
    button(page, "Evaluate proposal").click()
    page.get_by_role("heading", name=ACTION).wait_for()


def compare(page, revision):
    expected, recommendation = EXPECT[revision-1]
    for ident, ((label, *_), expected_status) in enumerate(zip(PLANS, expected), 1):
        card = page.get_by_role("button", name=label)
        body = card.inner_text()
        assert expected_status.replace("-", " ") in body.lower(), (revision, label, body)
        assert ("Model pick" in body) == (f"plan-{ident}" == recommendation), (revision, label, body)
    if revision > 1:
        body = page.locator("body").inner_text()
        assert "26 findings unchanged" in body and "plan-2/roster" in body


def revise(page, date, state, ref):
    button(page, "Revise latest").click()
    fill(page, dict(cutoff=date, reason=ref))
    append_record(page, 1, "roster", state, date, ref)
    button(page, "Reassess proposal").click()
    page.get_by_text(f"Evidence through {date}", exact=False).first.wait_for()


def challenge(page):
    compare(page, 1)
    button(page, "Monthly overtime · 46 or 54 hours Blocked").click()
    assert page.locator('a[href*="N0030001"]').first.is_visible()
    page.get_by_text("Trade-offs & assumptions").click()
    assert "Lowest ceiling" in page.locator("body").inner_text()
    page.get_by_role("button", name="Parallel teams").click()
    button(page, "Complete work records Satisfied").click()
    button(page, "Decision log").click()
    assert field(page, "target").input_value() == "plan-2/roster"
    field(page, "kind").select_option("fact")
    fill(page, dict(author="Exercise line manager", text=ISSUE))
    button(page, "Add to record").click()
    page.get_by_text(ISSUE, exact=False).first.wait_for()
    revise(page, "2027-02-09", "conflict", "Exercise travel log conflicts with reported totals")
    compare(page, 2)


def deliberate(page):
    revise(page, "2027-02-10", "yes", "Exercise reconciled time sheet includes all travel")
    compare(page, 3)
    button(page, "Decision log").click()
    field(page, "kind").select_option("dissent")
    field(page, "target").select_option("assumptions")
    fill(page, dict(author="Exercise finance director", text=DISSENT))
    button(page, "Add to record").click()
    page.get_by_text(DISSENT, exact=False).first.wait_for()
    field(page, "option").select_option("plan-2")
    field(page, "state").select_option("conditional")
    fill(page, dict(
        owner="Exercise chair", rationale="Earlier delivery matters if the line and staff are confirmed.",
        before="Recheck staff and line access", beforeOwner="Exercise supervisor", beforeDue="2027-02-11",
        after="Reconcile delivered shifts", afterOwner="Exercise planner", afterDue="2027-02-19",
    ))
    button(page, "Record simulated decision").click()
    page.get_by_text("Recheck staff and line access", exact=False).first.wait_for()


def download(page, command, target):
    with page.expect_download(timeout=30000) as got:
        button(page, command).click()
    got.value.save_as(target)
    assert target.stat().st_size > 0


def export(page, out, label):
    download(page, "Save JSON", out / f"{label}.json")
    download(page, "↓ Brief", out / f"{label}-en.txt")
    download(page, "↓ XBRL", out / f"{label}.zip")
    button(page, "繁體中文").click()
    download(page, "↓ 摘要", out / f"{label}-zh.txt")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.screenshot(path=out / f"{label}-zh.png", full_page=True)
    button(page, "English").click()


def resume(page, out):
    with page.expect_file_chooser() as selected:
        button(page, "Open JSON").click()
    selected.value.set_files(out / "choice.json")
    page.get_by_role("heading", name=ACTION).wait_for()
    compare(page, 3)
    download(page, "↓ Brief", out / "reopened.txt")
    assert (out / "reopened.txt").read_bytes() == (out / "choice-en.txt").read_bytes()
    button(page, "Decision log").click()
    assert field(page, "id").input_value() == "before-6"
    field(page, "ref").fill("Exercise receipt S-32")
    button(page, "Update task").click()
    page.get_by_text("Exercise receipt S-32", exact=False).first.wait_for()
    revise(page, "2027-02-11", "withdrawn", "Exercise withdrawal after transfer-time discrepancy")
    compare(page, 4)
    review = page.get_by_role("combobox", name="Review", exact=True)
    review.select_option(label="v1")
    compare(page, 1)
    review.select_option(label="v4")
    compare(page, 4)
    export(page, out, "latest")


def verify(out, python):
    from hashlib import sha256
    from zipfile import ZipFile

    def cli(*args):
        return json.loads(subprocess.check_output([python, "-m", "wse.board", *args]))

    results = {}
    docs = {k: json.loads((out / f"{k}.json").read_bytes()) for k in ("choice", "latest")}
    for label, doc in docs.items():
        assessment = doc["versions"][-1]["assessment"]
        assert doc["decision"]["state"] == "conditional" and doc["executionAuthorized"] is False
        assert [(c["kind"], c["target"]) for c in doc["comments"]] == [
            ("fact", "plan-2/roster"), ("dissent", "assumptions")]
        source = out / f"{label}.json"
        saved = out / f"resumed-{label}.json"
        xbrl = out / f"resumed-{label}.zip"
        for language, suffix in [("en", "en"), ("zh-Hant", "zh")]:
            brief = out / f"resumed-{label}-{suffix}.txt"
            args = ["--resume", source, "--brief", brief, "--language", language]
            if language == "en":
                args.extend(["--save", saved, "--xbrl", xbrl])
            assert cli(*args) == assessment
            text = brief.read_text(encoding="utf-8")
            assert all(item in text for item in [DISSENT, ISSUE, PID, "N0030001", "N0030002"])
            assert brief.read_bytes() == (out / f"{label}-{suffix}.txt").read_bytes()
        assert json.loads(saved.read_bytes()) == doc
        assert xbrl.read_bytes() == (out / f"{label}.zip").read_bytes()
        with ZipFile(xbrl) as package:
            check = json.loads(package.read("validation.json"))
            assert check["mappingMatched"] and not check["diagnostics"]
            assert check["processor"]["name"] == "Arelle"
            assert check["decisionId"] == assessment["decisionId"]
            assert check["loadedFacts"] == len(json.loads(package.read("assessment.json"))["facts"]) > 0
        results[label] = dict(head=doc["head"], decisionId=assessment["decisionId"],
                              facts=check["loadedFacts"], xbrlSha256=sha256(xbrl.read_bytes()).hexdigest())
    c, d = docs["choice"], docs["latest"]
    assert [t["state"] for t in c["tasks"]] == ["open", "open"]
    assert [t["state"] for t in d["tasks"]] == ["done", "open"]
    assert d["versions"][:3] == c["versions"] and d["events"][:len(c["events"])] == c["events"]
    assert d["decision"] == c["decision"] and d["needsReview"]
    assert len(d["versions"]) == 4 and len(d["events"]) == 8
    for i, version in enumerate(d["versions"]):
        a = version["assessment"]
        assert ([o["status"] for o in a["alternatives"]], a["recommendation"]["alternativeId"]) == EXPECT[i]
        if i:
            assert version["unchangedFindings"] == 26
            assert [(x["option"], x["ruleId"]) for x in version["changes"]] == [("plan-2", "roster")]
    # Rebuild the whole UI submission from the new proposal and clean events, without UI state or stored receipts.
    initial = out / "entered-proposal.json"
    initial.write_text(json.dumps(d["versions"][0]["proposal"]), encoding="utf-8")
    args = ["--proposal", initial, "--save", out / "rebuilt.json"]
    for i, item in enumerate(d["events"][1:], 1):
        path = out / f"event-{i}.json"
        path.write_text(json.dumps(item["event"]), encoding="utf-8")
        args.extend(["--event", path])
    assert cli(*args) == d["versions"][-1]["assessment"]
    assert json.loads((out / "rebuilt.json").read_bytes()) == d
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=3000)
    parser.add_argument("--out", type=Path, required=True, help="new directory for simulated trial files")
    parser.add_argument("--python", default=sys.executable, help="Python in the local WSE environment")
    parser.add_argument("--chromium", default=shutil.which("chromium"))
    options = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run without -O to keep verification enabled.")
    out = options.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    errors = []
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=options.chromium, headless=True)

        def open_page(w, h):
            page = browser.new_page(viewport={"width": w, "height": h}, accept_downloads=True)
            page.set_default_timeout(30000)
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(f"http://127.0.0.1:{options.port}/")
            return page

        desktop = open_page(1480, 980)
        proposal(desktop)
        challenge(desktop)
        deliberate(desktop)
        assert desktop.evaluate("document.documentElement.scrollWidth <= innerWidth")
        desktop.screenshot(path=out / "decision-en.png", full_page=True)
        export(desktop, out, "choice")
        desktop.close()
        mobile = open_page(390, 844)
        resume(mobile, out)
        mobile.screenshot(path=out / "latest-en.png", full_page=True)
        browser.close()
    assert not errors, errors
    results = verify(out, options.python)
    results["revision"] = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    results["scriptSha256"] = __import__("hashlib").sha256(Path(__file__).read_bytes()).hexdigest()
    (out / "trial.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
