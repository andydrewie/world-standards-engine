"""Fixed, synthetic stress test of an exporter's request queue. No production inputs."""
from __future__ import annotations

import argparse
import csv
from datetime import date
from hashlib import sha256
import io
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from research.commerce.incumbents import evidence  # noqa: E402
from wse.commerce import option  # noqa: E402

PINS = {
    "incumbents/plan.md": "369c59cf35c9ee6b215b80e5a20bc9b2be88d141d81f7c89ed76ab1304bf2655",
    "incumbents/assumptions.json": "afeae8a5950cb9fb208e4d3f9ee2440e45f2249115ea299233764c8e1f944aee",
    "experiments/observations.json": "aa5f32d27bd72f75f701b000dfe5e3b255b3d11f215725e7ee93f9e725d92a8a",
    "counterfactual-test/score.json": "a45453f0ac279d80ae425d3fd29d4d09b688d4ac7f48c7d54d6bac82b312088c",
    "notice/results.json": "8f09a607757ee4abfc9b54325baaa98443ea354b48601986e7882369ea0d2a04",
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def inputs():
    docs = {}
    for rel, digest in PINS.items():
        data = (HERE.parent / rel).read_bytes()
        require(sha256(data).hexdigest() == digest, "changed premise " + rel)
        if rel.endswith(".json"):
            docs[rel] = json.loads(data)
    return docs


def controls(docs):
    """Recount archival equality only. The notice and challenge use different populations."""
    challenge = docs["counterfactual-test/score.json"]
    require(all(row == dict(both=81, worksheetOnly=0, candidateOnly=0, neither=0)
                for row in challenge["paired"].values()), "changed worksheet comparisons")
    exact = sum(row["both"] for row in challenge["paired"].values())
    notice = docs["notice/results.json"]
    paths = [row for case in notice["paths"].values() for row in case.values()]
    require(all(row["docket"] == row["register"] for row in paths), "docket disagreement")
    return dict(fixedWorksheetPairs=exact, matchedDailyViews=docs["experiments/observations.json"]["daily"]["matchedCells"],
                identicalDocketViews=sum(len(row["docket"]) for row in paths),
                deadlineReferrals={k:sum(row[k][-1] == "R" for row in paths) for k in ("docket", "register", "sent")},
                deadlineViews=len(paths))


def one_order(settings):
    src = settings["source"]
    result = option.summary(src["scene"], src["on"], baseline="C", actor=src["actor"])
    c = result["comparison"]
    require(result["matched"] and not any(result["permissions"].values()) and c["status"] == "conditional",
            "unmatched or unauthorized comparison")
    require(result["optionThrough"] == src["on"] and c["actualBenefitMinor"] is None
            and result["capital"]["verifiedAvoidableMinor"] is None, "wrong date or actual value imputed")
    require(not result["assumptions"]["externalInputsAuthenticated"]
            and not result["assumptions"]["amendmentRightEstablished"], "requires fictional inputs")
    desks = result["conditions"]
    require(desks["A"]["firstSignalOn"] is None and desks["B"]["exposureMinor"] is None, "wrong cutoff")
    require(c["additionalRecords"] == c["baselineOnlyRecords"] == 0
            and c["sameRecordLeadDays"] == 3, "date-only comparison required")
    access = {k: dict(first=desks[k]["firstSignalOn"], feeMinor=desks[k]["costMinor"]) for k in "CD"}
    require(all(row["first"] <= src["on"] for row in access.values()), "future observation")
    return dict(asOf=src["on"], access=access, endpointMinor=c["testedStakeMinor"],
                leadDays=c["sameRecordLeadDays"], optionVersion=result["version"], journal=result["journalSha256"])


def schedule(order_references, channels, lag, officers, premise):
    """Only the hypothetical opportunity to ask. Neither contracting nor legal approval is modeled."""
    orders = list(dict.fromkeys(order_references))
    require(len(channels) == len(orders) and set(channels) <= {"C","D"}, "one channel per distinct order")
    require(type(lag) is int and lag > 0 and type(officers) is int and officers > 0, "bad processing assumption")
    end = date.fromisoformat(premise["asOf"]).toordinal()
    work = []
    fees = 0
    for i, channel in enumerate(channels):
        file = premise["access"][channel]
        when = date.fromisoformat(file["first"]).toordinal()
        require(when <= end and type(file["feeMinor"]) is int and file["feeMinor"] >= 0, "unusable input")
        fees += file["feeMinor"]
        work.append((when, i))
    free = [0] * officers
    completed = {}
    for when, i in sorted(work):
        officer = min(range(officers), key=free.__getitem__)
        done = max(free[officer], when) + lag
        if done <= end:
            free[officer] = done
            completed[orders[i]] = date.fromordinal(done).isoformat()
    return dict(lookupMinor=fees, canRequestOn=completed)


def additional_gain(before, after, eligible, cap, endpoint):
    """Identical externally stipulated feasibility in both arms. No probability model."""
    require(type(cap) is int and cap >= 0 and type(endpoint) is int and endpoint >= 0, "bad stress range")
    def realized(row):
        return min(cap, len(eligible.intersection(row["canRequestOn"])))
    difference = realized(after) - realized(before)
    cost = after["lookupMinor"] - before["lookupMinor"]
    net = difference * endpoint - cost
    # The fixed paired plans here all have nonnegative incremental retrieval cost.
    require(cost >= 0, "these comparisons assume no retrieval rebate")
    if difference > 0:
        rule = "at-least"
        threshold = (cost + difference - 1) // difference
    elif cost:
        rule, threshold = "never", None
    elif difference == 0:
        rule, threshold = "always", None
    else:
        rule, threshold = "at-most", 0
    return dict(extraChanges=difference, extraLookupMinor=cost, zeroGainMinor=-cost,
                endpointNetMinor=net, rule=rule, thresholdPerChangeMinor=threshold,
                canCoverLookupsAtEndpoint=net >= 0,
                maximumFurtherPremiumMinor=net if net >= 0 else None)


def calculate():
    docs = inputs()
    settings = docs["incumbents/assumptions.json"]
    premise = one_order(settings)
    orders = settings["ordersInReferenceOrder"]
    ids = list(dict.fromkeys(orders))
    schedules = {f"{group}-{lag}-{n}":schedule(orders, group, lag, n, premise)
                 for group, lag, n in product(settings["groups"], settings["responseDays"], settings["officers"])}
    pairs, rows = {}, []
    for key, (old, new) in settings["pairs"].items():
        nets = []
        for cap, world in product(settings["jointRemedyCap"], product((0, 1), repeat=len(ids))):
            eligible = {order for order, ok in zip(ids, world, strict=True) if ok}
            r = additional_gain(schedules[old], schedules[new], eligible, cap, premise["endpointMinor"])
            nets.extend([r["zeroGainMinor"], r["endpointNetMinor"]])
            rows.append(dict(pair=key, capacity=cap, eligible="".join(map(str, world)), **r))
        pairs[key] = dict(baseline=old, candidate=new, rangeMinor=[min(nets),max(nets)])
    report = dict(version="incumbent-queue/1", scope=settings["status"], asOf=premise["asOf"],
                  archive=controls(docs), primary=evidence.verify(), singleOrder=premise,
                  referenceCount=len(orders), independentOrders=len(ids), schedules=schedules,
                  comparisons=pairs, rows=len(rows), actualBenefitMinor=None, operationalAuthority=False)
    return report, rows


def render():
    results, rows = calculate()
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows({k: "-" if v is None else int(v) if type(v) is bool else v for k,v in row.items()}
                     for row in rows)
    return {"results.json": (json.dumps(results, sort_keys=True, indent=2)+"\n").encode(),
            "worlds.tsv": stream.getvalue().encode()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--worlds", action="store_true", help="print table instead of JSON")
    args = parser.parse_args()
    outputs = render()
    if args.check:
        for file, raw in outputs.items():
            require((HERE / file).read_bytes() == raw, "changed " + file)
        print("Matched schedules and conditional differences in both files.")
    else:
        sys.stdout.buffer.write(outputs["worlds.tsv" if args.worlds else "results.json"])
