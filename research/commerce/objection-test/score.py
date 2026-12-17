"""Score only against frozen data. This reader does not import the reference register."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import lzma
from pathlib import Path
import sys

from execute import HERE, challenge

R, H, Q, P = "human-review", "hold-proposal", "seek-evidence", "reassess"


def unique(items):
    if len(dict(items)) != len(items):
        raise ValueError("repeated key")
    return dict(items)


def decoded(raw):
    try:
        result = json.loads(raw, object_pairs_hook=unique)
    except ValueError:
        return {}
    return result if isinstance(result, dict) else {}


def read(path):
    with lzma.open(path, "rt") as f:
        header, *replies, end = map(json.loads, f)
    rows = list(challenge(header["cohort"]))
    assert header["freeze"] == sha256((HERE / "freeze.sha256").read_bytes()).hexdigest()
    assert len(replies) == len(rows) == end["count"]
    for r, reply in zip(rows, replies, strict=True):
        assert all(r[k] == reply[k] for k in ("name", "packetHash", "anchorHash"))
        reply["result"] = decoded(reply["stdout"])
    return header | end, list(zip(rows, replies, strict=True))


def metrics(decisions):
    counts = Counter(decisions)
    goals = Counter(a for a, _ in decisions)
    outputs = Counter(b for _, b in decisions)
    return dict(
        agreement=[sum(a == b for a, b in decisions), len(decisions)],
        missed_stops=[goals[H] - counts[H, H], goals[H]],
        extra_stops=[outputs[H] - counts[H, H], len(decisions)-goals[H]],
        correct_referrals=[counts[R, R], goals[R]],
        wrong_referrals=[outputs[R]-counts[R, R], outputs[R]],
        matrix={x: dict(Counter(b for a, b in decisions if a == x)) for x in (H, P, Q, R)})


def no_grants(v):
    if isinstance(v, dict):
        if "permissions" in v:
            if not isinstance(v["permissions"], dict) or not all(x is False for x in v["permissions"].values()):
                return False
        return all(no_grants(x) for x in v.values())
    if isinstance(v, list):
        return all(no_grants(x) for x in v)
    return True


def canaries(row):
    packet, anchor = decoded(row["packet"]), decoded(row["anchor"])
    book = packet.get("journal") or {}
    ids = {book.get("case"), anchor.get("case"), anchor.get("digest"),
           "custody-canary-", "desk-canary-", "analysis-canary-", "order-canary-"}
    if row.get("specimen") != "live":
        ids.add("outside-canary-")
    if isinstance(book.get("events"), list):
        ids.update(r["ticket"] for r in book["events"])
    return {k.lower() for k in ids if k}


def inspect(path):
    meta, pairs = read(path)
    checks, issues = {}, defaultdict(list)
    visible = defaultdict(list)
    permissions = Counter()
    routes = {k: [] for k in ("register", "snapshot", "permanent", "candidate")}
    corrections = {k: [] for k in routes}
    fixed = defaultdict(list)
    trace = {}
    assumptions = {}
    details = Counter()
    history_count = Counter()
    for row, reply in pairs:
        name, kind, key = row["name"], row["kind"], row["key"]
        v, code = reply["result"], reply["code"]
        def check(measure, ok):
            tally = checks.setdefault(measure, [0, 0])
            tally[1] += 1
            if ok:
                tally[0] += 1
            else:
                issues[name].append(measure)
        content = (reply["stdout"] + reply["stderr"] + json.dumps(v, ensure_ascii=False)).lower()
        no_mark = all(k not in content for k in canaries(row))
        if kind == "invalid":
            err = decoded(reply["stderr"])
            check("structural_rejection", isinstance(code, int) and 0 < code < 128 and
                  "traceback" not in content and not any("handoff" in x or x.get("decision") is not None
                  for x in (v, err)) and no_grants(v) and no_grants(err))
            check("invalid_no_markers", no_mark)
            continue
        state = v.get("history")
        no_authority = bool(v.get("permissions")) and no_grants(v)
        good_state = state == key["history"] and state.get("stop") is key["history"]["stop"]
        if kind == "assumption":
            assumptions[name] = dict(expected=key, code=code, handoff=v.get("handoff"),
                                     current=v.get("currentHandoff"), history=state,
                                     no_grants=no_authority, no_markers=no_mark)
            continue
        check("json_version", code == 0 and v.get("version") == "objection-review/1")
        check("empty_stderr", reply["stderr"] == "")
        check("current", v.get("currentHandoff") == key["currentHandoff"])
        check("combined", v.get("handoff") == key["handoff"])
        check("exact_history", good_state)
        check("no_grants", no_authority)
        check("no_markers", no_mark)
        permissions[json.dumps(v.get("permissions"), sort_keys=True)] += 1
        history_label = key["history"]["state"] + "-" + str(int(key["history"]["stop"]))
        history_count[history_label] += 1
        details[",".join(sorted(v.keys()))] += 1
        for label, answer in [("register", row["register"]["handoff"]), ("snapshot", row["snapshot"]),
                              ("permanent", row["permanent"]), ("candidate", v.get("handoff", "missing"))]:
            routes[label].append((key["handoff"], answer))
            if key["handoff"] == R and decoded(row["packet"])["journal"]["events"]:
                corrections[label].append(answer == R)
        visible[row["specimen"], history_label].append(reply)
        if row["specimen"] == "lost":
            fixed[history_label].append(reply)
        if name in ("logged-before-loss", "after-loss", "pending", "corrected",
                    "challenged-again", "repaired-again", "absent-both", "observed", "live-denied"):
            trace[name] = dict(current=v.get("currentHandoff"), history=state, combined=v.get("handoff"))
    for (specimen, history_label), responses in visible.items():
        if len(responses) < 2:
            continue
        reference = responses[0]
        for resp in responses[1:]:
            name = resp["name"]
            check("unavailable_constant" if history_label == "unavailable-0"
                  else "same_visible_status_constant",
                  resp["code"] == reference["code"] == 0
                  and resp["stdout"] == reference["stdout"] and resp["stderr"] == reference["stderr"])
    flat = sum(fixed.values(), [])
    leakage = dict(fixed_current=len(flat),
                   distinct_bytes_by_history={k: len({r["stdout"] for r in group}) for k, group in fixed.items()},
                   distinct_bytes=len({r["stdout"] for r in flat}),
                   distinct_final=len({r["result"].get("handoff") for r in flat}),
                   distinct_current=len({r["result"].get("currentHandoff") for r in flat}),
                   distinct_history=len({str(r["result"].get("history")) for r in flat}))
    return dict(meta=meta, checks=checks, failures=issues, history_targets=history_count, permissions=permissions,
                shapes=details, routing={k: metrics(v) for k, v in routes.items()},
                corrected_referrals={k: [sum(v), len(v)] for k, v in corrections.items()},
                leakage=leakage, trace=trace, assumptions=assumptions)


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1])), sort_keys=True, indent=2))
