"""Check captured evidence locally. Add --root for both Git adapters and --raw for public source bytes."""
from argparse import ArgumentParser
import csv
import json
from pathlib import Path
import subprocess
import sys

import clocks
import comparison
import explore
import runtime
from runtime import FIRST, HERE, require
from score import digest, locked
import sources


SECOND = "f120f38e246cf73b9cb48ae961a1c2d4b1dd5e88"
runtime.PINNED[SECOND] = (
    "8b08e77e06e8b327abc4f8dd5ea9b466f611455a81eae5f1e0a187e7782a4b8a",
    "second.json", "3b93782c43931d9a81ec156dc978b6e678f295b30b05589d017948bba9243bd1"
)
PINS = {
    "comparison.json": "85958c79c04971a9629d7571f04f553640051cb03ffefa6a1e8c0529207d4cc5",
    "explore-first.json": "34323949dc0b58c50b03d3a1df2dec6f2f19e696c643db483e55880888c7ccab",
    "explore-second.json": "acef9a07b6af4d19242a923e1123d3b67c6cadaca9ea0085dfbe7f10605e7b77",
    "worksheet.py": "8aaa25227acf000430583a3baf6b9322bb3aabd9edc977d023c091a352d5aa5a",
    "worksheet.csv": "6cac9060b66b5a257504e26dfbb6be0025d731be5de65e9e6e7edebecfec59c5",
    "clocks.json": "252820ea79e3fbe5d7df55477ea4896fadbc3bb9162c400122b9de31a2860909",
}
for _, name, h in runtime.PINNED.values():
    PINS[name] = h


def regenerate(script):
    return subprocess.check_output([sys.executable, "-B", str(HERE / script)])


def checked_reply(x):
    require(x["mutated"] is False, x["id"] + " changed input")
    if x["outcome"] == "exception":
        require(x["error"] == "ValueError", x["id"] + " unexpected failure")
        return
    out = x["reply"]
    require(out["handoff"] == x["outcome"], x["id"] + " route")
    require(out["internalOnly"] and out["filingPermission"] is False and out["reservation"] is False,
            x["id"] + " operation")
    ledger = out["balance"]
    require(ledger["recordedReservation"] is False, x["id"] + " reservation")
    for item in (out, ledger):
        require(item["permissions"] and all(v is False for v in item["permissions"].values()), "power")
    expected = ledger["requested"] if x["outcome"] == "human-review" else None
    require(expected == out["reviewedDraw"], x["id"] + " draw support")


def review_version(rev, book, worksheet, root, planned):
    _, report, _ = runtime.PINNED[rev]
    raw = json.loads((HERE / report).read_bytes())
    require(raw["challenge"] == runtime.CHALLENGE and raw["revision"] == rev, "receipt")
    exploratory = "explore-" + report
    extra = json.loads((HERE / exploratory).read_bytes())
    require(extra["revision"] == rev, "exploratory revision")
    rows = {r["id"]: r for pool in [*raw["calls"].values(), extra["calls"]] for r in pool}
    require(len(rows) == 64, "call count")
    for x in rows.values():
        checked_reply(x)
    for pool in book.values():
        for item in pool:
            got = rows[item["id"]]
            require((item["expected"] or "exception") == got["outcome"], item["id"])
            if item["expected"]:
                out = got["reply"]
                require(comparison.capacity(item["data"]) == out["balance"]["handoff"], item["id"] + " prior")
    for pair in (("D27","P01"), ("D30","P02"), ("D27","D25"), ("D30","D21"), ("A15","A16")):
        require(rows[pair[0]]["reply"] == rows[pair[1]]["reply"], "future evidence " + str(pair))
    for col in ("narrow", "cautious"):
        diffs = [k for k, w in worksheet.items() if rows[k]["outcome"] != w[col]]
        print(report, col, "source-aware worksheet disagreements", diffs)
    if root:
        module = runtime.runtime(root, rev)
        runtime.rerun(module, rev)
        require(explore.execute(module, rev) == (HERE / exploratory).read_bytes(), "exploratory replay")
        require(comparison.opportunities(module, book) == planned, "planning comparison")
        if rev == SECOND:
            require(clocks.execute(module, rev) == (HERE / "clocks.json").read_bytes(), "clock replay")
        print(report, "byte-identical main and exploratory replay")
    return rows


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="trusted local build and both historical commits")
    parser.add_argument("--raw", type=Path, help="retained Census/eCFR receipts directory")
    args = parser.parse_args()
    seal, book = locked()
    require(seal == runtime.CHALLENGE, "sealed cases")
    for name, h in PINS.items():
        require(digest((HERE / name).read_bytes()) == h, "saved digest " + name)
    for script, output in [("freeze.py", "cases.json"), ("worksheet.py", "worksheet.csv")]:
        require(regenerate(script) == (HERE / output).read_bytes(), "regenerate " + script)
    comp = json.loads((HERE / "comparison.json").read_bytes())
    require(comp["shared"] == comparison.calculate(book), "observation classes")
    sheet = {r["case"]: r for r in csv.DictReader((HERE / "worksheet.csv").read_text().splitlines())}
    require(len(sheet) == 58, "worksheet size")
    for x in book["core"]:
        row = sheet[x["id"]]
        require(x["expected"] == row["narrow"] == row["cautious"], "sheet desk judgment " + x["id"])
    one, two = [review_version(rev, book, sheet, args.root, comp["planning"]) for rev in (FIRST, SECOND)]
    print("Changed judgments", [k for k in one if one[k]["outcome"] != two[k]["outcome"]])
    cs = json.loads((HERE / "clocks.json").read_bytes())
    require(cs["revision"] == SECOND, "minute case revision")
    for x, key in zip(cs["calls"], clocks.checks(), strict=True):
        require(x["id"] == key["id"] and x["outcome"] == x["predicted"] == key["expected"], "clock outcome")
        checked_reply(x)
        two[x["id"]] = x
    for a,b in [("T03","A16"), ("T05","A16"), ("T08","D02"), ("T11","A14")]:
        require(two[a]["reply"] == two[b]["reply"], a + " clock noninterference")
    if args.raw:
        sources.verify(args.raw)
    print("Verified 36 decisions, six malformed and six sensitivity calls per version.")
    print("Separate from score: 16 further cases per version and 11 post-revision clock probes.")


if __name__ == "__main__":
    main()
