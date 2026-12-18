"""Verify first and later CLI receipts offline. --live DIR additionally runs today's checkout."""
from argparse import ArgumentParser
from collections import Counter
import gzip
import json
from pathlib import Path
import re
import subprocess

import checklist
from design import digest
from diagnostics import build
from probe import capture
from run import HERE, dispatch, ensure, materialize, seal, sha
from tabulate import classes, csv_bytes


PINS = {
    "first": (
        "89a01d4cf3b06ddb9e81b211680e0518bf29c334",
        "50f9a8aff13fedead6fcc18214353c61144365b9de1fbbd114c0b2763cf75cec",
        "7b1b2a9360be0e75bda6c9cda8648e32aca7cfcb306ad1de6c402ec2e880539a"),
    "second": (
        "9936da9aa9a8d84629fdbfa2365a6d990c31859f",
        "e0362310038fdb8c7d5192849eeee1d8f3329eb9216a3f1568685b208aa4c589",
        "2792eb3882743489ab4cfd9ef7250c30959f9c03dba267577418deb2298a7f46"),
}
LABELS = {"supported":"S", "open":"O", "block":"B", "conflict":"X"}


def load(name, pin):
    packed = (HERE / name).read_bytes()
    ensure(sha(packed) == pin, name + " original bytes changed")
    raw = gzip.decompress(packed)
    ensure(not re.search(rb'"(?:/|[a-zA-Z]:\\\\)', raw), "absolute path " + name)
    ensure(not any(x in raw for x in (b"/workspace/", b"/usr/", b"/tmp/", b"/home/")), "local path")
    return json.loads(raw)


def no_privileges(data, k):
    p = data["permissions"]
    ensure(p and all(v is False for v in p.values()), "operation " + k)


def stamp(data):
    return digest({k:v for k,v in data.items() if k != "digest"})


def check_case(case, record):
    k = case["id"]
    data = case["data"]
    raw = record["calls"][k]
    ensure(raw["input"] == digest(data) and raw["roleFile"] == digest(data["roles"]), k + " input")
    if k.startswith("M"):
        ensure(raw["returncode"] != 0 and raw["reply"] is None and raw["errors"]["decision"] is None,
               k + " malformed decision")
        no_privileges(raw["errors"], k)
        return
    report = raw["reply"]
    role = record["legacy"][raw["roleFile"]]
    earlier = role["reply"]
    ensure(raw["returncode"] == role["returncode"] == 0, k + " CLI error")
    ensure(stamp(report) == report["digest"] and stamp(earlier) == earlier["digest"], k + " digest")
    for x in report, earlier, earlier["merchant"]:
        no_privileges(x, k)
    ensure(report["roleHandoff"] == earlier["handoff"] and
           report["merchantHandoff"] == earlier["merchantHandoff"], k + " old file")
    ensure(report["asOf"] == data["roles"]["merchant"]["asOf"] and
           report["actionDate"] == data["roles"]["merchant"]["actionDate"], k + " clock")
    for row in report["observations"]:
        ensure(row["access"] == "review" and row["known"] <= report["asOf"]
               and row["from"] <= report["actionDate"], k + " hidden item")
    if report["asOf"] < "2026-12-01":
        ensure("bisRemoteFAQ" not in report["sources"], k + " early FAQ")
    if k.startswith("K"):
        results = {x["id"]: x for x in report["checks"]}
        ensure(len(results) == 3 and all(t["en"] and t["zh"] for t in results.values()), k + " labels")
        states = "".join(LABELS[results[t]["state"]] for t in ("purchaser", "remote", "other"))
        w = checklist.review(data)
        ensure(w == record["sheet"][k], k + " saved checklist")
        ensure(report["reproducibility"]["scopeSha256"] == w["binding"], k + " scope")
        ensure(earlier["handoff"] == case["legacy"] == w["role"], k + " legacy route")
        ensure(report["handoff"] == case["expected"] == w["handoff"], k + " outer route")
        ensure(states == case["topics"] == w["states"], k + " topic outcomes")
        ensure(report["aggregateTPP"] == 12000000, k + " capacity control")
    if k.startswith("E"):
        ensure(report["handoff"] != "human-review", k + " extension clearance")
        if case["test"] == "outside":
            ensure(not report["applies"] and all(t["state"] == "open" for t in report["checks"]),
                   k + " out of scope")
        if case["test"] == "hold":
            ensure(report["handoff"] == "hold-proposal", k + " missing stop")


def inspect(data, extra, label):
    jobs = materialize(data["base"]["reply"])
    ensure(csv_bytes(jobs["valid"]) == (HERE / "worksheet.csv").read_bytes(), label + " worksheet")
    ensure(len(data["calls"]) == 71 and len(extra["calls"]) == 18, label + " count")
    for group in jobs.values():
        for c in group:
            check_case(c, data)
    for c in build(jobs):
        check_case(c, extra)
    for k in ("K19","K21","K24","K43","K44","K47"):
        ensure(data["calls"][k]["reply"] == data["calls"]["K01"]["reply"], k + " visible change")
    x = {k:v["reply"] for k,v in extra["calls"].items()}
    ensure("bisRemoteFAQ" not in x["A04"]["sources"] and "bisRemoteFAQ" in x["A05"]["sources"],
           "December reference timing")
    for k in ("A01","A02"):
        ensure("74973" in str(x[k]["policy"]) if label == "first" else "74973" not in str(x[k]),
               label + " pre-publication record")
    if label != "first":
        for k in ("A01","A02","A06","A07","A17","A18"):
            ensure(not x[k]["observations"] and not x[k]["sources"], k + " profile visibility")
        for k in ("A03","A04"):
            ensure(all(t["state"] == "open" for t in x[k]["checks"]), k + " incomplete role inputs")
    print(label, "52/52, all topic states and legacy handoffs matched. 8 extension properties, 11 refusals.")
    return jobs


def read(label):
    revision, main, more = PINS[label]
    data = load(label+".json.gz", main)
    extra = load("extra-"+label+".json.gz", more)
    ensure(revision == data["revision"] == extra["revision"], label + " revision")
    ensure(data["adapterTree"] == data["endAdapterTree"] and
           data["executable"] == data["endExecutable"], label + " capture stability")
    return data, extra


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--live", type=Path, help="also evaluate the current trusted local CLI")
    args = parser.parse_args()
    seal()
    first, a = read("first")
    second, b = read("second")
    jobs = inspect(first, a, "first")
    inspect(second, b, "second")
    ensure(first["base"] == second["base"] and first["legacy"] == second["legacy"] and
           a["legacy"] == b["legacy"], "legacy fixture or result drift")
    counts = Counter((x["legacy"], x["expected"]) for x in jobs["valid"])
    print("Old to new", dict(counts))
    print("Observation bounds", classes(jobs["valid"]))
    delta = [k for k in a["calls"] if a["calls"][k]["reply"]["handoff"] != b["calls"][k]["reply"]["handoff"]]
    ensure(delta == ["A14"], "diagnostic difference")
    print("Additional diagnostic route changes", delta)
    if args.live:
        root = args.live.resolve()
        revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"]).decode().strip()
        live = dispatch(root, revision)
        extra = capture(root, live)
        inspect(live, extra, "current")
        for record, saved in [(live, second), (extra, b)]:
            changed = [k for k,item in record["calls"].items() if item["reply"] != saved["calls"][k]["reply"]]
            print("Current vs second changed reply objects", changed)


if __name__ == "__main__":
    main()
