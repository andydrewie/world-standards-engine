"""Reproduce a private synthetic machine comparison. The 'freeze' and 'check' paths never load the candidate."""
from collections import Counter, defaultdict
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

from wse.commerce.wire import canonical, sha
from . import cases, worksheet

HERE = Path(__file__).resolve().parent
LOCK = HERE / "lock.json"
LITERALS = {"human-review": "R", "seek-evidence": "Q", "hold-proposal": "H"}
SIX = worksheet.ANCHORED
SEVEN = SIX | {"move.deliverTo"}
ALL = frozenset(cases.SLOTS)
PIN = "5fae8d1d0ed4f9b067fbb10f42de0f692e112a2c"


def to_json(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, indent=2) + "\n"


def lock():
    assert ALL == worksheet.ALL and len(SIX) == 6
    inputs, keys = {}, {}
    withheld = {}
    groups = Counter()
    repeated = {}
    counts = Counter()
    for t in cases.suite():
        i = t.group + "/" + t.name
        assert i not in inputs
        inputs[i] = sha(t.file)
        keys[i] = [t.key(), t.reason, t.trace]
        groups[t.group] += 1
        counts[t.route] += 1
        if inputs[i] in repeated:
            assert t.group == "unobservable" and repeated[inputs[i]] == "unobservable/delivery-unchanged"
        repeated[inputs[i]] = i
        if t.group in ALL:
            masked = sha(worksheet.restrict(t.file, ALL - {t.group}))
            assert withheld.setdefault(t.group, masked) == masked
    assert len(groups) and len(withheld) == 10 and min(counts.values()) > 0 and len(counts) == 4
    assert len(repeated) == len(inputs) - 1
    sources = {s: sha256((HERE / s).read_bytes()).hexdigest()
               for s in ("cases.py", "worksheet.py", "trial.py", "protocol.md")}
    sources["party-study.md"] = sha256(Path("research/commerce/record/party-study.md").read_bytes()).hexdigest()
    return {"trial": "roletrial/1", "candidateCommit": PIN, "sources": sources, "arms": len(inputs),
            "groups": groups, "distinct": len(repeated), "routesBeforeDedup": counts,
            "inputsSha256": sha(inputs), "judgmentsSha256": sha(keys), "withheldSha256": sha(withheld)}


def inspect_result(function, packet, traces=(), audit_base=False):
    """Record an outcome even on a failure. Never infer a correct outcome from an exception."""
    try:
        result = function(deepcopy(packet))
    except Exception as err:
        return ("X" if isinstance(err, ValueError) else "!"), type(err).__name__, None
    if not isinstance(result, dict):
        return "!", "non-dict", None

    def route(tag):
        return LITERALS.get(tag, "!") if type(tag) is str else "!"

    def ids(value):
        if isinstance(value, str):
            yield value
        if isinstance(value, dict):
            yield from value
            for val in value.values():
                yield from ids(val)
        if isinstance(value, (list, tuple)):
            for val in value:
                yield from ids(val)

    def denied(obj):
        if not isinstance(obj, dict):
            return True
        if "permissions" in obj:
            p = obj["permissions"]
            if not isinstance(p, dict) or not p or any(v is not False for v in p.values()):
                return False
        for val in obj.values():
            if not all(denied(v) for v in (val if isinstance(val, list) else [val])):
                return False
        return True

    slots = result.get("slots")
    if not isinstance(slots, dict):
        slots = {}
    code = route(result.get("handoff")) + route(result.get("merchantHandoff"))
    code += "".join(route(slots[s].get("handoff")) if isinstance(slots.get(s), dict)
                    else "!" for s in cases.SLOTS)
    flags = []
    if "!" in code or slots.keys() != ALL:
        flags.append("shape")
    if "permissions" not in result or not denied(result):
        flags.append("permissions")
    for idx, *required in traces:
        known = set(ids(slots.get(cases.SLOTS[idx])))
        if not set(required) <= known:
            flags.append("trace" + str(idx))
    if audit_base:
        base = worksheet.merchant(canonical(packet["merchant"]))
        if not any(base == value for value in result.values()):
            flags.append("inspectMerchant")
    try:
        fingerprint = sha(result)
    except (ValueError, TypeError):
        flags.append("non-json")
        fingerprint = None
    return code, ",".join(flags), fingerprint


def limited(packet, visible, required):
    restricted = worksheet.restrict(packet, visible)
    r = worksheet.assess(restricted, required)
    return LITERALS[r["handoff"]], len(restricted["fields"]), len(restricted["reviews"])


def alternatives(packet, sheet):
    base = worksheet.merchant(canonical(packet["merchant"]))
    m = LITERALS[base["handoff"]]
    six, f, r = limited(packet, SIX, SIX)
    seven, a, b = limited(packet, SEVEN, SEVEN)
    masked, _, _ = limited(packet, SIX, ALL)
    # Catch-all shortcut. Retain every worksheet gap. Escalate even unresolved current stop bindings.
    warning = any(row["known"] <= packet["merchant"]["asOf"] and
                  row["from"] <= packet["merchant"]["actionDate"] <= row["through"] and
                  row["result"] == "stop" for row in packet["reviews"])
    return {"merchant": m, "six": six, "seven": seven, "sixOfTen": masked,
            "allStops": "H" if warning else sheet[0]}, {
                "six": [f, r], "seven": [a, b], "ten": [len(packet["fields"]), len(packet["reviews"])]}


def summarize(rows, arm, detailed):
    valid = [v for v in rows if v["key"] != "X"]
    invalid = [v for v in rows if v["key"] == "X"]
    n = len(valid)
    matrix = {k: dict(Counter(v[arm][0] for v in valid if v["key"][0] == k)) for k in "RQH"}
    metric = {"matrix": matrix, "valid": n}
    for name, gold, wrong in (("missedHold", "H", "QRX!"), ("promotedGap", "Q", "R"),
                              ("falseHold", "RQ", "H"), ("delayedEligible", "R", "QHX!"),
                              ("unsupportedReferral", "QH", "R"), ("wrongRoute", "RQH", "")):
        metric[name] = [sum(v[arm][0] != v["key"][0] if not wrong else v[arm][0] in wrong
                            for v in valid if v["key"][0] in gold),
                        sum(v["key"][0] in gold for v in valid)]
    if detailed:
        metric["validRejected"] = [sum(v[arm] == "X" for v in valid), n]
        metric["invalidAccepted"] = [sum(len(v[arm]) > 1 or v.get(arm + "Note") == "non-dict"
                                         for v in invalid), len(invalid)]
        metric["wrongInvalidResponse"] = [sum(v[arm] != "X" for v in invalid), len(invalid)]
        metric["wrongSlot"] = [sum(sum(x != y for x, y in zip(v["key"][2:], v[arm][2:].ljust(10, "!")))
                                    for v in valid), 10 * n]
        metric["wrongMerchant"] = [sum(v["key"][1] != v[arm][1:2] for v in valid), n]
        metric["structuralError"] = [sum("shape" in v.get(arm + "Note", "") or
                                         "non-json" in v.get(arm + "Note", "") for v in valid), n]
        metric["permissionError"] = [sum("permissions" in v.get(arm + "Note", "") for v in rows),
                                     sum(len(v[arm]) > 1 for v in rows)]
        if arm == "candidate":
            metric["inspectMerchant"] = [sum("inspectMerchant" in v.get(arm + "Note", "") for v in valid), n]
        metric["missingTrace"] = [sum(v.get(arm + "Note", "").count("trace") for v in valid),
                                  sum(v.get("traces", 0) for v in valid)]
    return metric


def run(candidate=None):
    arms = ["worksheet"] + (["candidate"] if candidate else [])
    answers, observed, dupe = {}, {k: {} for k in arms}, {}
    exposure = defaultdict(Counter)
    paired = defaultdict(Counter)
    written = set()
    elapsed = Counter()
    for t in cases.suite():
        case_id = t.group + "/" + t.name
        item = {"key": t.key()}
        if t.trace:
            item["traces"] = len(t.trace)
        for arm in arms:
            start = perf_counter()
            code, note, fingerprint = inspect_result(worksheet.assess if arm == "worksheet" else candidate,
                                                     t.file, t.trace, arm == "candidate" and t.route != "X")
            elapsed[arm] += perf_counter() - start
            observed[arm][case_id] = fingerprint or note
            item[arm] = code
            if note and not (code == "X" and t.route == "X"):
                item[arm + "Note"] = note
        h = sha(t.file)
        if h in written:
            dupe[case_id] = item
            continue
        written.add(h)
        if t.route != "X":
            thinner, sizes = alternatives(t.file, item["worksheet"])
            item.update(thinner)
            for method, (fields, reviews) in sizes.items():
                exposure[method].update(fields=fields, opinions=reviews)
            if t.group in ALL:
                for method in (*arms, *thinner):
                    paired[method][t.route + item[method][0]] += 1
        answers[case_id] = item

    methods = arms + ["merchant", "six", "seven", "sixOfTen", "allStops"]
    measures = {a: summarize(answers.values(), a, a in arms) for a in methods}
    hidden = {a: (observed[a]["unobservable/delivery-unchanged"]
                  == observed[a]["unobservable/undisclosed-physical-redirection"]) for a in arms}
    out = {"lockSha256": sha256(LOCK.read_bytes()).hexdigest(), "methods": measures,
           "matched": paired, "inputRows": exposure, "fullResultSha256": {a: sha(fps) for a, fps in observed.items()},
           "unobservedWorldSameResult": hidden, "duplicateExcluded": dupe, "rows": answers}
    for a in arms:
        out["methods"][a]["passes"] = hidden[a] and all(
            v[0] == 0 for k, v in measures[a].items() if isinstance(v, list) and k not in ("missingTrace", "inspectMerchant"))
    print("Timed seconds for calls and recording, merchant memoized only for the worksheet.",
          dict(elapsed), file=sys.stderr)
    return out


def main():
    command, *rest = sys.argv[1:]
    if command == "show":
        t = next(t for t in cases.suite() if rest == [t.group + "/" + t.name])
        print(to_json({"key": t.key(), "reason": t.reason, "file": t.file}), end="")
        return
    proposed = to_json(lock())
    if command == "freeze":
        with LOCK.open("x") as f:
            f.write(proposed)
    if proposed != LOCK.read_text():
        raise SystemExit("Trial lock differs. Keep the original version and investigate.")
    if command in ("freeze", "check"):
        print(sha256(LOCK.read_bytes()).hexdigest(), len(lock()["groups"]), "groups")
        return
    if command == "worksheet":
        report = run()
    elif command == "score":
        from wse.commerce.parties import assess
        report = run(assess)
    else:
        raise SystemExit("Expected check, worksheet, score or show GROUP/CASE")
    if rest:
        with Path(rest[0]).open("x") as f:
            f.write(to_json(report))
        print(to_json(report["methods"]), end="")
    else:
        print(to_json(report), end="")
    if not all(m.get("passes", True) for m in report["methods"].values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()

