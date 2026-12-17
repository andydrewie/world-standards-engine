"""Verify captured responses and diagnostics. Optionally rerun both trusted local versions."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

from replay import FIRST, SECOND, PINS, HERE, SCORE_SHA
from score import cases, digest, SEAL


def require(ok, why):
    if not ok:
        raise ValueError(why)


def index(dataset):
    return {item["id"]: item for group in dataset.values() for item in group}


def verify(book, revision, number):
    _, file, expected = PINS[revision]
    raw = (HERE / file).read_bytes()
    require(digest(raw) == expected, file)
    saved = json.loads(raw)
    require(saved["seal"] == SEAL and saved["revision"] == revision, "identity")
    actual = index(saved["calls"])
    require(list(actual) == list(index(book)), "case identities")
    tally = Counter()
    for key, given in index(book).items():
        got = actual[key]
        require(got["mutated"] is False, key + " mutation")
        if key.startswith("M"):
            require(got["outcome"] == "error" and got.get("error") == "ValueError", key + " validation")
            tally["validation_errors"] += 1
            continue
        r, d = got["record"], given["data"]
        require(r["asOf"] == d["asOf"] and r["policy"] == "two-ceilings/" + str(number), key + " context")
        require(r["handoff"] == got["outcome"], key + " handoff")
        permissions = r["permissions"]
        require(set(permissions) == {"approve", "authorize", "publish", "execute"} and
                all(x is False for x in permissions.values()) and
                r["recordedReservation"] is False and r["returnRestoresBalance"] is False, key + " powers")
        tally["non_operational_responses"] += 1
        if key.startswith("X"):
            if got["outcome"] != given["leaning"]:
                tally["extensions_differ"] += 1
            continue
        require(r["handoff"] == given["handoff"], key + " decision")
        tally[given["handoff"]] += 1
        w = given["worksheet"]
        dims = ("units", "cents")
        for dim, asked in zip(dims, w["request"]):
            require(sum(row[dim] for row in d["batch"]) == asked == r["requested"][dim],
                    key + " request " + dim)
            bind = min(l[dim] for l in d["limits"])
            require(set(r["binding"][dim]) == {l["key"] for l in d["limits"] if l[dim] == bind},
                    key + " binding " + dim)
        if w["prior"] is None:
            require(r["supportedRemaining"] is None, key + " broken lifecycle")
            tally["no_unique_history"] += 1
            continue
        tally["reconciled_histories"] += 1
        used = dict(zip(dims, w["prior"]))
        require(r["used"] == used, key + " recorded prior use")
        limits = {row["key"]: row for row in r["limits"]}
        require(len(limits) == len(d["limits"]) == len(r["limits"]), key + " limits")
        for cap in d["limits"]:
            for dim in dims:
                left = cap[dim] - used[dim]
                net = left - r["requested"][dim]
                expect = dict(limit=cap[dim], before=left, after=net, over=max(0, -net))
                require(limits[cap["key"]][dim] == expect, key + " detailed overage")
                tally["limit_dimensions"] += 1
        fits = {row["move"]: row["fitsBoth"] for row in r["individually"]}
        require(len(d["batch"]) == len(fits) == len(r["individually"]), key + " individual identities")
        for ask in d["batch"]:
            expected_fit = all(ask[dim] <= v for dim, v in zip(dims, w["available"]))
            require(fits[ask["move"]] is expected_fit, key + " individual fit")
            tally["standalone_fit_checks"] += 1
        reliable = (d["complete"] and d["current"] and d["effective"] <= d["asOf"] <= d["through"]
                    and all(e["proof"] == "independent" for e in d["entries"]))
        before = dict(zip(dims, w["available"])) if reliable else None
        require(r["supportedRemaining"] == before, key + " supported remaining")
    print(file, json.dumps(tally, sort_keys=True))
    return actual


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="also run both adapters with this trusted local build")
    args = parser.parse_args()
    require(digest((HERE / "score.py").read_bytes()) == SCORE_SHA, "scorer")
    book = cases()
    require(subprocess.check_output([sys.executable, "-B", str(HERE / "freeze.py")]) ==
            (HERE / "challenge.json").read_bytes(), "case regeneration")
    first = verify(book, FIRST, 1)
    second = verify(book, SECOND, 2)
    changed = {}
    for key in first:
        a, b = first[key], second[key]
        if "record" not in a:
            require(a == b, key + " changed malformed response")
            continue
        one, two = a["record"], b["record"]
        delta = {k for k in set(one) | set(two) if one.get(k) != two.get(k)} - {"policy", "digest"}
        if delta:
            changed[key] = sorted(delta)
    require(changed == {"X05": ["blocking", "handoff", "supportedRemaining"]}, "version delta")
    require(first["X05"]["outcome"] == "human-review" and second["X05"]["outcome"] == "hold-proposal"
            and second["X05"]["record"]["blocking"] == ["shipment-outside-term.r2"], "extension X05")
    print("Substantive differences", changed)
    for model in ("isolated", "separate", "maintained"):
        errors = [r["id"] for r in book["core"] if r["handoff"] != r["worksheet"][model]]
        print(model, len(book["core"]) - len(errors), "of", len(book["core"]), "disagreements", errors)
    if args.root:
        for rev in FIRST, SECOND:
            out = subprocess.check_output([sys.executable, "-B", str(HERE / "replay.py"),
                                           "--root", str(args.root), "--revision", rev])
            print(out.decode().strip())


if __name__ == "__main__":
    main()
