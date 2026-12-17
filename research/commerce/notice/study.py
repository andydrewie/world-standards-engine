"""Reproduce the predeclared, synthetic notice comparison. No external sources.

The comparator shares the approved projection and merchant result. It rechecks
the workflow from the admitted records without consulting the register's result.
"""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from wse.commerce import engine, notice
from wse.commerce.wire import canonical, need, sha

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PLAN = "2c373b01f94150da11a0ad391fe6a7bf44723a3c72e745dc82eb3ff16c714c3e"
DAYS = tuple(f"2026-12-{n:02d}" for n in range(1, 16))
HOLD, SEEK, REFER = "hold-proposal", "seek-evidence", "human-review"
SYMBOLS = {HOLD: "H", SEEK: "Q", REFER: "R"}
METHODS = ("sent", "docket", "register")


def sent(view, merchant):
    """A weak checklist. Credit the dispatch marker and visible corrections too soon."""
    active = set()
    for slot in view["entries"]:
        rows = slot["records"]
        if slot["retained"] or any(k != "dispatch" and r["value"] == "stop" for k, r in rows.items()):
            return HOLD
        if "dispatch" in rows:
            r = rows["dispatch"]
            if r["value"] == "stop":
                active.add(slot["request"])
            elif r["value"] == "correction":
                active.discard(r["corrects"])
    if active or merchant == HOLD:
        return HOLD
    if not view["entries"] or not view["matches"]:
        return SEEK
    return merchant


def ordered(rows, dispatch, names):
    """A docket reader checks dates backwards from the last required task."""
    upper = None
    for name in reversed(names):
        r = rows.get(name)
        if not r or r["through"] < DAYS[-1] or (upper and r["known"] >= upper):
            return False
        upper = r["on"]
    permit = rows.get("grant")
    return bool(permit and permit["through"] >= DAYS[-1] and
                permit["known"] < rows["delivery"]["on"] and upper == dispatch)


def docket(view, merchant):
    """Check each issue separately with a competent shared docket and the same visible facts."""
    admission = ("dispatch", "delivery", "acknowledgement")
    complete = admission + ("verification", "disposition", "closure")
    if merchant == HOLD:
        return HOLD
    tasks, releases = {}, set()
    for item in view["entries"]:
        rows = item["records"]
        if item["retained"] or any(k != "dispatch" and r["value"] == "stop" for k, r in rows.items()):
            return HOLD
        communication = rows.get("dispatch", {})
        kind = communication.get("value")
        if kind == "stop":
            state = HOLD
        elif not ordered(rows, item["sent"], complete):
            state = SEEK
        elif kind == "correction":
            prior = communication["corrects"]
            target = tasks.get(prior)
            acceptable = (target and target[0] == HOLD and prior not in releases and
                          ordered(target[1], target[2], admission) and
                          target[1]["acknowledgement"]["known"] < item["sent"])
            if acceptable:
                releases.add(prior)
            state = REFER if acceptable else SEEK
        else:
            state = REFER
        tasks[item["request"]] = state, rows, item["sent"]
    outstanding = [entry[0] for key, entry in tasks.items() if key not in releases]
    if HOLD in outstanding:
        return HOLD
    if not tasks or SEEK in outstanding or not view["matches"]:
        return SEEK
    return merchant


def _visible(view):
    """Distinct admitted tasks for one desk at one cutoff. A retained pause is not a new source."""
    return {(r["request"], k) for r in view["entries"] for k in ("index", *r["records"])}


def score():
    need(sha256((HERE / "design.md").read_bytes()).hexdigest() == PLAN, "changed experiment design")
    by_method = {m: dict(all=Counter(), deadline=Counter(), changes=0) for m in METHODS}
    gains, losses = Counter(), Counter()
    pairs, endpoints = Counter(), Counter()
    traces, cache, fingerprints, admitted = {}, {}, {}, []
    for name in notice.CASES:
        book = notice.register(name)
        notice._authenticated(name, book)
        traces[name] = {}
        for actor in notice.ACTORS:
            previous = set()
            columns = dict.fromkeys(METHODS, "")
            for on in DAYS:
                packet = notice._packet(name, on)
                # The base merchant packet repeats across desks and cases. Evaluate
                # each distinct dated packet once. Never reuse across changed terms.
                identity = canonical(packet)
                if identity not in cache:
                    cache[identity] = engine.evaluate(packet)
                assessment = cache[identity]
                view = notice._project(book, packet, on, actor)
                a = sent(view, assessment["handoff"])
                b = docket(view, assessment["handoff"])
                evaluated = notice._result(view, assessment)
                c = evaluated["handoff"]
                need(b == c, f"shared docket differs for {name} {actor} {on}")
                need(not any(evaluated["permissions"].values()), "unexpected execution permission")
                need(assessment["handoff"] != HOLD or c == HOLD, "lost independent merchant hold")
                need(c != REFER or (assessment["handoff"] == REFER and
                     all(r["state"] == "supported" for r in evaluated["agreementSteps"])), "unsafe referral")
                current = _visible(view)
                gains.update(k for _, k in current - previous)
                losses.update(k for _, k in previous - current)
                previous = current
                # Full local results remain in memory. Only digest comparisons
                # and compact outcomes are saved. Omit host-specific code hashes.
                fingerprints[name, actor, on] = evaluated["digest"]
                admitted.append(sha([view, assessment["requestSha256"], assessment["handoff"],
                                     assessment["blocking"], assessment["open"]]))
                for m, result in zip(METHODS, (a, b, c), strict=True):
                    symbol = SYMBOLS[result]
                    if columns[m] and columns[m][-1] != symbol:
                        by_method[m]["changes"] += 1
                    columns[m] += symbol
                    by_method[m]["all"][result] += 1
                    if on == DAYS[-1]:
                        by_method[m]["deadline"][result] += 1
                pairs[SYMBOLS[a] + SYMBOLS[c]] += 1
                if on == DAYS[-1]:
                    endpoints[SYMBOLS[a] + SYMBOLS[c]] += 1
            traces[name][actor] = columns

    def identical(left, right, last):
        for actor in notice.ACTORS:
            for on in DAYS[:last]:
                need(fingerprints[left, actor, on] == fingerprints[right, actor, on],
                     f"unavailable fact changed {left} vs {right} on {on}")
        return last * len(notice.ACTORS)

    controls = {f"{a}/{b}": identical(a, b, n) for a, b, n in (
        ("complete", "hidden", 15), ("complete", "hidden-withdrawal", 15),
        ("complete", "omitted", 9), ("complete", "withdrawn", 11), ("complete", "revoked", 11),
        ("corrected", "acknowledged", 9), ("corrected", "late", 14), ("corrected", "stale", 12),
        ("sent", "delivered", 2))}
    # Withheld truth is used only here. These adverse changes are stipulated
    # outside the observed register on the 10th, after the original closure.
    missed = {m: sum(traces[name][actor][m][-1] == "R"
                     for name in ("hidden", "hidden-withdrawal") for actor in notice.ACTORS)
              for m in METHODS}
    n = len(traces) * len(notice.ACTORS)
    differences = sum(x != y for case in traces.values() for paths in case.values()
                      for x, y in zip(paths["docket"], paths["register"], strict=True))
    delays = {}
    for name in ("complete", "corrected", "late"):
        cases = {}
        for actor in notice.ACTORS:
            baseline = traces["complete"][actor]["register"]
            observed = traces[name][actor]["register"]
            cases[actor] = dict(firstReferral=next((d for d, r in zip(DAYS, observed) if r == "R"), None),
                                missingReferralDays=sum(x == "R" and y != "R"
                                                        for x, y in zip(baseline, observed, strict=True)),
                                unresolvedAtDeadline=observed[-1] != "R")
        delays[name] = cases
    return dict(version=notice.VERSION, designSha256=PLAN, registerSha256=notice.PIN,
                reviewedSources={str(f.relative_to(ROOT)): sha256(f.read_bytes()).hexdigest() for f in
                                 (Path(notice.__file__).resolve(), Path(__file__).resolve())},
                symbols=SYMBOLS, cases=len(traces), actors=list(notice.ACTORS), days=list(DAYS),
                views=n * len(DAYS), deadlineViews=n, distinctMerchantPackets=len(cache),
                admittedInputsSha256=sha(admitted), methods=by_method,
                sentThenRegister=dict(all=pairs, deadline=endpoints),
                docketDifferences=differences, newVisibleTasks=gains, lostVisibleTasks=losses,
                identicalResultPairs=controls, hiddenDeadlineReferrals=missed,
                falseAlarm=delays, paths=traces)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = score()
    if args.check:
        need(result == json.loads((HERE / "results.json").read_bytes()), "notice comparison changed")
        print(f"Reproduced {result['views']} desk-days and {result['deadlineViews']} deadline decisions.")
    else:
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
