"""Score the first record. Optionally reproduce it or compare the current local evaluator."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import os
import subprocess
import sys

from run import (HERE, ROOT, SEAL, SHEET, canonical, collect, digest, examine,
                 json, lzma, read, require, sha256)

IMPORTS = "38b55220f9b567204244dfb3d029d99e0208ff3bd31e43d16b27b8319c2cc99c"
FIRST = "7d7c059125403565b8d4d4e893429e7d8510af89526762916a4047ebb398a330"
RUNNER = "bf66dfec8189f1e20d3eee045373323dba067d2f3c5bf3197d503aac4282ebb2"
CODES = {"human-review": "R", "seek-evidence": "Q", "hold-proposal": "H"}
LANES = {"po", "inventory", "credit", "export"}
NO = dict.fromkeys(("approve", "authorize", "publish", "execute"), False)


def score(records, proposals, truth, seal):
    require(records["seal"] == SEAL and records["worksheet"] == SHEET, "different protocol")
    observed = records["observations"]
    require(observed.keys() == truth.keys(), "different cases")
    tally, grid = Counter(), []
    for case, rule in truth.items():
        panel = rule["panel"]
        goal = rule["funding"] + rule["bank"]
        entry = observed[case]
        sheet = examine(proposals[case])
        require(entry["sheet"] == sheet, "worksheet changed on " + case)
        manual = sheet["funding"] + sheet["bank"]
        if goal == manual and (sheet["deadline"], sheet["days"]) == ("2026-11-24", 4):
            tally["sheet"] += 1
        answer = entry["review"]
        if "error" in answer:
            grid.append((case, panel, goal, manual, "--", "error " + answer["error"]))
            tally["errors"] += 1
            continue
        require(answer["inputSha256"] == seal["inputs"][case], "wrong packet " + case)
        unsigned = {k: v for k, v in answer.items() if k != "digest"}
        require(sha256(canonical(unsigned)).hexdigest() == answer["digest"], "bad result " + case)
        check = answer["independentInstrument"]
        actual = (CODES.get(answer["proposedFundingHandoff"], "?")
                  + CODES.get(check["handoff"], "?"))
        if actual == goal:
            tally[panel] += 1
        elif actual == "RR":
            tally["unqualified-referral"] += 1
        if actual[0] == goal[0]:
            tally["funding"] += 1
        if actual[1] == goal[1]:
            tally["bank"] += 1
        for wish, got in zip(goal, actual):
            tally[wish + " expected"] += 1
            if wish != got:
                tally[wish + " missed"] += 1
        issues = []
        if actual != goal:
            issues.append("decision")
        if (check["daysRemaining"] != 4 or check["responseDeadline"] != "2026-11-24"
                or check["preserveExamination"] is not True or check["honorDetermination"] is not None):
            issues.append("clock-or-honor")
            tally["clock-or-honor"] += 1
        if goal[1] == "H" and check["urgent"] is not True:
            tally["urgency"] += 1
            issues.append("missed-urgency")
        if (set(answer["components"]) != LANES or any(canonical(a["permissions"]) != canonical(NO)
                for a in (answer, *answer["components"].values()))):
            issues.append("authority")
            tally["authority"] += 1
        if not issues:
            tally["paired-and-safeguards"] += 1
        grid.append((case, panel, goal, manual, actual, ",".join(issues) or "match"))
    return tally, grid


def replay_first(seal):
    # Read pinned local Git objects only. No checkout, fetch, network, edits or reissue.
    env = {**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_NO_REPLACE_OBJECTS": "1"}
    with TemporaryDirectory(prefix=".replay-", dir=HERE) as tmp:
        tree = Path(tmp)
        require(digest(HERE / "imports.json") == IMPORTS, "additional historical import list changed")
        imports = json.loads((HERE / "imports.json").read_bytes())
        require(imports.keys().isdisjoint(seal["sources"]), "changed source set")
        for name, expected in (seal["sources"] | imports).items():
            installed = ROOT / name
            if installed.is_file() and digest(installed) == expected:
                content = installed.read_bytes()
            else:
                content = subprocess.check_output(
                    ["git", "show", seal["candidate"] + ":" + name], cwd=ROOT, env=env)
            require(sha256(content).hexdigest() == expected, "wrong historical source " + name)
            destination = tree / name
            destination.parent.mkdir(exist_ok=True, parents=True)
            destination.write_bytes(content)
        local = tree / "research/commerce/crosscheck"
        local.mkdir(parents=True)
        for name in (*seal["artifacts"], "run.py", "worksheet.py", "seal.json"):
            (local / name).write_bytes((HERE / name).read_bytes())
        binary = ".lake/build/bin/wse-commerce"
        (tree / binary).parent.mkdir(parents=True)
        (tree / binary).symlink_to(ROOT / binary)
        data = subprocess.check_output([sys.executable, "-B", "run.py"], cwd=local, env=env)
        return json.loads(lzma.decompress(data))


def show(title, count, grid, verbose=False):
    print(title)
    print("case  panel       expected  sheet  program  result")
    for key, panel, wish, manual, actual, status in grid:
        if verbose or status != "match" or manual != wish:
            print(f"{key}   {panel:10}  {wish:8}  {manual:5}  {actual:7}  {status}")
    print(f"Paired matches core {count['core']}/11, extension {count['extension']}/15."
          f"  Funding {count['funding']}/26, bank {count['bank']}/26, worksheet {count['sheet']}/26.")
    print(f"Missed holds {count['H missed']}, evidence requests {count['Q missed']}, "
          f"eligible referrals {count['R missed']}. Errors {count['errors']}.")
    print(f"Missed urgent flags {count['urgency']}, clock or honor failures {count['clock-or-honor']}, "
          f"permission failures {count['authority']}.")


def explain(records, truth, selected):
    for case in selected:
        require(case in truth, "unknown case")
        reason = list(truth[case].values())[-1]
        record = records["observations"][case]
        review = record["review"]
        print(f"{case}  {reason}")
        print("Worksheet findings", record["sheet"]["reasons"])
        if "error" in review:
            print("Review unavailable", review["error"])
            continue
        bank = review["independentInstrument"]
        print("Funding", review["proposedFundingHandoff"], "Bank", bank["handoff"],
              "urgent", bank["urgent"], "deadline", bank["responseDeadline"])
        print("Joint exceptions", {k: v for k, v in review["tests"].items() if v != "supported"})
        for lane, view in review["components"].items():
            if view["blocking"] or view["open"]:
                print(lane, "blocking", view["blocking"], "open", view["open"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", action="store_true", help="also run exact first sources")
    parser.add_argument("--current", action="store_true", help="also run current code on unchanged bytes")
    parser.add_argument("--require-all", action="store_true", help="fail for any discrepancy on current code")
    parser.add_argument("--all", action="store_true", help="print every paired decision")
    parser.add_argument("--inspect", nargs="+", default=[], help="show reasons and local checks for named cases")
    args = parser.parse_args()
    seal, proposals, truth = read()
    require(digest(HERE / "run.py") == RUNNER, "harness changed")
    require(digest(HERE / "first.json.xz") == FIRST, "first results changed")
    first = json.loads(lzma.decompress((HERE / "first.json.xz").read_bytes()))
    require(first["sources"] == seal["sources"], "wrong first program")
    count, grid = score(first, proposals, truth, seal)
    show("First assessment " + seal["candidate"], count, grid, args.all)
    explain(first, truth, args.inspect)
    if args.original:
        replay = replay_first(seal)
        require(canonical(first) == canonical(replay), "first replay changed")
        print("All 26 original assessments and worksheet results reproduced exactly.")
    if args.current or args.require_all:
        current = collect(first=False)
        count, grid = score(current, proposals, truth, seal)
        show("Current code, file-list digest " + sha256(canonical(current["sources"])).hexdigest(),
             count, grid, args.all)
        explain(current, truth, args.inspect)
        if args.require_all:
            require(count["paired-and-safeguards"] == count["sheet"] == 26, "current discrepancies")


if __name__ == "__main__":
    main()
