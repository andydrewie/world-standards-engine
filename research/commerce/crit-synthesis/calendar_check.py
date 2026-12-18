"""Exploratory retiming of the synthetic commitment study, outside its frozen score.

Run from the repository root. Only stdout is written. The optional --both
comparison additionally executes the pinned evaluator and local Lean binary.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import csv
import json
import sys

HERE = Path(__file__).resolve().parent
HOME = Path.cwd()
STUDY = HOME / "research" / "commerce" / "counterfactual-test"
LOCK = "38a72dec631782b66f3d7bba9c3330fb9b6191e5962614417ca700d9d1fd8c0e"
ASSESSOR = "0ac8547b8afd23f59b7bf3b311ff2cde1cb0b7b7cdf74b07d6ac26cf6757d7c7"
LABELS = {"hold-proposal": "H", "human-review": "R", "seek-evidence": "Q"}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def inputs():
    lock = (STUDY / "study-lock.json").read_bytes()
    check(sha256(lock).hexdigest() == LOCK, "trial manifest changed")
    for key in ("deck.py", "worksheet.py", "key.tsv"):
        check(sha256((STUDY / key).read_bytes()).hexdigest() == json.loads(lock)["files"][key], key)
    sys.path[:0] = [str(STUDY), str(HOME)]
    import deck
    with (STUDY / "key.tsv").open(encoding="utf-8") as stream:
        original = {r["key"]: r for r in csv.DictReader(stream, delimiter="\t")}
    records = {r["id"]: r["input"] for r in deck.cases()}
    check(records.keys() == original.keys(), "roster changed")
    check(all(digest(v) == original[k]["inputSha256"] for k, v in records.items()), "packet changed")
    groups = defaultdict(list)
    excluded = Counter()
    for code, (packet, when, actor, arm) in records.items():
        if arm != "D" or original[code]["handoff"] == "reject":
            continue
        match = code[:-1] + "C"
        check(records[match][:3] == [packet, when, actor], "unequal packet versions")
        if actor != "exporter":
            excluded["otherActor"] += 1
        elif packet["optionThrough"] is None:
            excluded["noDeadline"] += 1
        else:
            groups[digest(packet)].append((code[:-1], when, packet))
    return groups, excluded, original


def observed(report):
    return (report["handoff"], *(sorted(report[k]) for k in ("visible", "blocking", "open")),
            report["exposureMinor"], report["option"], report["permissions"])


def scenarios(both):
    groups, excluded, original = inputs()
    import worksheet
    if both:
        from wse.commerce import intervention
        check(sha256(Path(intervention.__file__).read_bytes()).hexdigest() == ASSESSOR, "assessor changed")

    def assess(packet, day, arm):
        args = (packet, day.isoformat(), "exporter", arm)
        answer = worksheet.assess(*deepcopy(args))
        if both:
            candidate = intervention.assess(*deepcopy(args))
            check(observed(answer) == observed(candidate), f"method disagreement {digest(args)}")
        return LABELS[answer["handoff"]]

    paths, selected = [], []
    for key, cases in groups.items():
        packet = cases[0][2]
        start, end = [date.fromisoformat(packet[k]) for k in ("lastChangeOn", "optionThrough")]
        route = {lag: [] for lag in range(8)}
        scheduled = []
        for offset in range((end - start).days + 1):
            day = start + timedelta(days=offset)
            c = assess(packet, day, "C")
            d = assess(packet, day, "D")
            route[0].append(c + d)
            for name, observed_day, _ in cases:
                if observed_day != day.isoformat():
                    continue
                check(c + d == "".join(LABELS[original[name + arm]["handoff"]] for arm in "CD"),
                      "overlap does not reproduce original")
                if c != d:
                    scheduled.append([name, observed_day])
            # Withhold a not-yet-arrived observation. Preserve the original evidence vintage.
            by_content = {digest(packet["events"]): d}
            for lag in range(1, 8):
                events = [e for e in packet["events"] if e["channel"] != "network" or
                          date.fromisoformat(e["known"]) + timedelta(days=lag) <= day]
                token = digest(events)
                if token not in by_content:
                    by_content[token] = assess({**packet, "events": events}, day, "D")
                route[lag].append(c + by_content[token])
        paths.append(route)
        for index, pair in enumerate(route[0]):
            if pair[0] != pair[1]:
                earliest = start + timedelta(days=index)
                selected.append(dict(packetSha256=key, cases=[r[0] for r in cases], scheduledChanges=scheduled,
                                     eligibleFrom=start.isoformat(), deadline=end.isoformat(),
                                     earliestChange=earliest.isoformat(), daysRemaining=(end - earliest).days,
                                     dailyCD=route[0]))
                break
    table = []
    for lag in range(8):
        earlier = expiry = diff = 0
        kinds, shared_prior = Counter(), Counter()
        for p in paths:
            seq = p[lag]
            for i, pair in enumerate(seq):
                if pair[0] != pair[1]:
                    kinds[pair] += 1
                    diff += 1
                    earlier += i < len(seq) - 1
                    expiry += seq[-1][0] != seq[-1][1]
                    if "RR" in seq[:i]:
                        shared_prior[pair] += 1
                    break
        table.append(dict(extraNetworkDays=lag, everDifferent=diff, beforeDeadline=earlier,
                          onDeadline=expiry, firstDifference=kinds, afterCommonReferral=shared_prior))
    return dict(classification="post-hoc synthetic sensitivity only", originalLock=LOCK,
                excluded=excluded, datedExporterGroups=sum(map(len, groups.values())), distinctPackets=len(groups),
                packetDays=sum(len(p[0]) for p in paths), scheduledChanges=sum(len(r["scheduledChanges"]) for r in selected),
                scheduledBeforeDeadline=sum(any(d < r["deadline"] for _, d in r["scheduledChanges"]) for r in selected),
                allPathsSha256=digest(paths), selected=selected, delays=table)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--both", action="store_true")
    args = parser.parse_args()
    result = json.dumps(scenarios(args.both), indent=2, sort_keys=True) + "\n"
    if args.check:
        check((HERE / "calendar.json").read_text() == result, "daily results changed")
        print("Daily sensitivity matches the saved record.", "Both methods agree." if args.both else "Worksheet only.")
    else:
        print(result, end="")
