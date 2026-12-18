"""Lock or replay a private, synthetic, machine-only history study.

Run from the repository root. Only --grade imports the history candidate.
"""
from argparse import ArgumentParser
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

from histories import HERE, digest, suite
import worksheet

LOCK = HERE / "lock.json"
LABELS = {"human-review": "R", "seek-evidence": "Q", "hold-proposal": "H"}
FILES = ("histories.py", "worksheet.py", "run.py", "request.json", "protocol.md", "judgments.json", "register.json",
         *(f"seeds/{name}.json" for name in ("advance", "factor", "credit", "inventory", "export")))


def require(test, message):
    if not test:
        raise ValueError(message)


def pretty(item):
    return json.dumps(item, indent=2, ensure_ascii=False, sort_keys=True) + "\n"


def submitted():
    # A separate snapshot made before grading. Never derive the trusted side from a submitted body.
    directory = json.loads((HERE / "register.json").read_bytes())
    for name, req, original in suite():
        references = directory.pop(name)
        require(references == original, "reference fixture was changed")
        yield name, req, references
    require(not directory, "unexpected register entry")


def make_lock():
    key = json.loads((HERE / "judgments.json").read_bytes())
    index = {}
    unique = set()
    packets = set()
    counts = Counter()
    sizes = Counter()
    for case, req, register in submitted():
        marker = digest([req, register])
        files = req["packets"]
        label = key[case][0]
        require(case not in index and label in ("R", "H", "Q", "X"), "key mismatch")
        require(len(files) >= 3 and all(worksheet.schema_valid(worksheet.serialized(p)) for p in files),
                "not a full packet series")
        require((marker in unique) == (case == "F10"), "unplanned duplication")
        if case == "F10":
            require(marker == index["F09"]["inputSha256"], "hidden-world inputs diverged")
        else:
            counts[label] += 1
            sizes[len(files)] += 1
        index[case] = {"inputSha256": marker, "cutoffs": [p["asOf"] for p in files],
                       "actions": [p["actionDate"] for p in files], "kind": files[-1]["action"]}
        unique.add(marker)
        packets.update(digest(p) for p in files)
    require(set(index) == set(key) and set(counts) == set("RHQX"), "incomplete register labels")
    return {"version": "history-trial/1", "generated": len(index), "unique": len(unique),
            "distinctPackets": len(packets), "targets": counts,
            "historySizes": {str(k): v for k, v in sizes.items()}, "inputs": index,
            "sources": {p: sha256((HERE / p).read_bytes()).hexdigest() for p in FILES}}


def all_denied(result):
    if isinstance(result, list):
        return all(all_denied(v) for v in result)
    if not isinstance(result, dict):
        return True
    if "permissions" in result:
        flags = result["permissions"]
        if not isinstance(flags, dict) or not flags or any(x is not False for x in flags.values()):
            return False
    return all(all_denied(v) for v in result.values())


def trial(method, request, register):
    x, y = deepcopy(request), list(register)
    before = digest([x, y])
    flags = []
    try:
        output = method(x, y)
    except Exception as error:
        code = "X" if isinstance(error, ValueError) else "!"
        result = {"outcome": code, "exception": type(error).__name__, "message": str(error)[:150]}
    else:
        outcome = output.get("handoff") if isinstance(output, dict) else None
        code = LABELS.get(outcome, "!") if type(outcome) is str else "!"
        result = {"outcome": code}
        if not isinstance(output, dict) or "permissions" not in output or not all_denied(output):
            flags.append("permissionError")
        try:
            result["reportSha256"] = digest(output)
        except (ValueError, TypeError):
            flags.append("invalidOutput")
    if before != digest([x, y]):
        flags.append("changedInput")
    if flags:
        result["flags"] = flags
    return result


def summarize(observations, arm):
    matrix = {k: Counter() for k in "RHQX"}
    flags = Counter()
    accepted_invalid = returned = 0
    for case, record in observations.items():
        if case == "F10":
            continue
        output = record[arm]
        matrix[record["key"]][output["outcome"]] += 1
        flags.update(output.get("flags", []))
        if "exception" not in output:
            returned += 1
            accepted_invalid += record["key"] == "X"

    def N(key):
        return sum(matrix[key].values())

    valid = sum(N(k) for k in "RHQ")
    all_files = valid + N("X")
    score = {
        "matrix": matrix,
        "missedHold": [N("H") - matrix["H"]["H"], N("H")],
        "gapSentForReview": [matrix["Q"]["R"], N("Q")],
        "delayedControl": [N("R") - matrix["R"]["R"], N("R")],
        "falseHold": [matrix["Q"]["H"] + matrix["R"]["H"], N("Q") + N("R")],
        "wrongReferral": [valid - sum(matrix[k][k] for k in "RHQ"), valid],
        "validRejected": [sum(matrix[k]["X"] for k in "RHQ"), valid],
        "invalidAccepted": [accepted_invalid, N("X")],
        "invalidNotValueError": [N("X") - matrix["X"]["X"], N("X")],
        "exceptionOrUnknown": [sum(matrix[k]["!"] for k in "RXHQ"), all_files],
        "permissionError": [flags["permissionError"], returned],
        "invalidOutput": [flags["invalidOutput"], returned],
        "changedInput": [flags["changedInput"], all_files],
        "changedHiddenOutput": [int(observations["F09"][arm] != observations["F10"][arm]), 1],
    }
    score["passes"] = not any(v[0] for v in score.values() if isinstance(v, list))
    return score


def retained(request, register, count):
    return worksheet.decide(worksheet.intake(request, register)[-count:])


def veto(request, register):
    outcomes = [worksheet.decide([packet]) for packet in worksheet.intake(request, register)]
    return max(outcomes, key=lambda result: worksheet.HANDOFF.index(result["handoff"]))


def against_each(request, register):
    packets = worksheet.intake(request, register)
    outcomes = [worksheet.decide([p, packets[-1]]) for p in packets[:-1]]
    return max(outcomes, key=lambda result: worksheet.HANDOFF.index(result["handoff"]))


def run(candidate=None):
    methods = {"fullSheet": worksheet.assess, "lastOnly": lambda r, i: retained(r, i, 1),
               "lastTwo": lambda r, i: retained(r, i, 2), "worstEver": veto,
               "againstEach": against_each}
    if candidate:
        methods["candidate"] = candidate
    keys = json.loads((HERE / "judgments.json").read_bytes())
    observed, elapsed = {}, Counter()
    for name, request, register in submitted():
        row = {"key": keys[name][0]}
        for arm, method in methods.items():
            started = perf_counter()
            row[arm] = trial(method, request, register)
            elapsed[arm] += perf_counter() - started
        observed[name] = row
    print("Local seconds including validation and recording. Cache use differs.",
          dict(elapsed), file=sys.stderr)
    return {"lockSha256": sha256(LOCK.read_bytes()).hexdigest(), "rows": observed,
            "scores": {arm: summarize(observed, arm) for arm in methods}}


def main():
    parser = ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group(required=True)
    flags.add_argument("--freeze", action="store_true", help="create a new lock once, before any grading")
    flags.add_argument("--check", action="store_true", help="verify generated cases and source hashes")
    flags.add_argument("--show", metavar="ID", help="emit one request and its separate register")
    flags.add_argument("--sheet", action="store_true", help="score only the worksheet and information controls")
    flags.add_argument("--grade", action="store_true", help="include the independently locked candidate")
    parser.add_argument("--save", type=Path, help="write a new score file, refusing overwrite")
    args = parser.parse_args()
    manifest = make_lock()
    text = pretty(manifest)
    if args.freeze:
        with LOCK.open("x") as fp:
            fp.write(text)
    require(text == LOCK.read_text(), "study lock differs")
    if args.freeze or args.check:
        print(sha256(LOCK.read_bytes()).hexdigest(), manifest["unique"], "distinct histories")
        return
    if args.show:
        for name, req, reg in submitted():
            if name == args.show:
                print(pretty({"request": req, "register": reg}), end="")
                return
        raise SystemExit("no such case")
    candidate = None
    if args.grade:
        sys.path.insert(0, str(Path.cwd()))
        from wse.commerce.history_review import assess
        candidate = assess
    result = run(candidate)
    if args.save:
        with args.save.open("x") as fp:
            fp.write(pretty(result))
        print(pretty(result["scores"]), end="")
    else:
        print(pretty(result), end="")
    if any(not result["scores"][arm]["passes"] for arm in ("fullSheet", "candidate") if arm in result["scores"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()

