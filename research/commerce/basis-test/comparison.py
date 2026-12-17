"""Audit the locked desk cases and two post-score information comparisons offline."""
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import datetime
import json


def prefilter(d):
    # Discard unseen groups / receipt details before making observation classes.
    x = deepcopy(d)
    x["groups"] = [v for v in x["groups"] if v["known"] <= d["at"]]
    for g in x["groups"]:
        if g["receipt"] and g["receipt"]["known"] > x["at"]:
            g["receipt"] = None
    s = x["schedule"]
    s["entries"] = [u for u in s["entries"] if u["known"] <= s["asOf"]]
    return x


def observe(case, projection):
    d = prefilter(case["data"])
    if projection == "schedule":
        return d["schedule"]
    if projection == "noGroups":
        del d["groups"]
    else:
        for g in d["groups"]:
            if projection == "groupOnly":
                del g["parts"]
                continue
            for p in g["parts"]:
                keys = {"noLegValues": ["units", "drawCents"], "noTransport": ["carrier", "port", "depart"],
                        "full": []}[projection]
                for key in keys:
                    del p[key]
    return d


def best(cases, projection):
    # With no other inputs, identical observed data require one decision.
    # An oracle picks a modal gold label per class, even where reality would
    # require caution. The sum of the maxima upper-bounds exact agreement.
    classes = defaultdict(list)
    for x in cases:
        key = json.dumps(observe(x, projection), sort_keys=True, separators=(",", ":"))
        classes[key].append((x["id"], x["expected"]))
    ceiling = 0
    collisions = []
    for group in classes.values():
        n = Counter(label for _, label in group)
        ceiling += max(n.values())
        if len(n) > 1:
            collisions.append([key for key, _ in group])
    return dict(distinct=len(classes), hindsightUpperBound=ceiling, mixed=collisions)


def capacity(d):
    # Only the narrow casebook histories. Positive shipments with at most
    # one reserve followed by one independently confirmed or copied cancel.
    s = d["schedule"]
    cap, = s["limits"]
    spent = {}
    for key in ("units", "cents"):
        signs = {"ship": 1, "reserve": 1, "cancel": -1}
        net = sum(x[key] * signs[x["kind"]] for x in s["entries"] if x["proof"] == "independent")
        spent[key] = cap[key] - net - sum(x[key] for x in s["batch"])
    if min(spent.values()) < 0:
        return "hold-proposal"
    return ("seek-evidence" if any(x["proof"] != "independent" for x in s["entries"])
            else "human-review")


def shortcuts(d):
    groups = d["groups"]
    s = d["schedule"]
    room = s["limits"][0]["cents"] - sum(e["cents"] for e in s["entries"])
    return {label: room - scale * sum(g[field] for g in groups)
            for label, field, scale in [("invoice", "invoiceCents", 1), ("export", "exportDollars", 100),
                                        ("reviewed", "licensedCents", 1)]}


def minutes(start, end):
    return int((datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds() // 60)


def calculate(book):
    core = book["core"]
    data = {item["id"]: item["data"] for item in core}
    labels = {item["id"]: item["expected"] for item in core}
    alone = {k: capacity(d) for k, d in data.items()}
    x = data["D28"]["groups"][0]
    return dict(
        normalizedAgreement=sum(alone[k] == lbl for k, lbl in labels.items()),
        missedHolds=[k for k, lbl in labels.items() if lbl == "hold-proposal" and alone[k] != lbl],
        missedQuestions=[k for k, lbl in labels.items() if lbl == "seek-evidence" and alone[k] != lbl],
        residualCents={k: shortcuts(data[k]) for k in ("D01", "D02", "D06", "D07")},
        observed={p: best(core, p) for p in
                  ("schedule", "noGroups", "groupOnly", "noLegValues", "noTransport", "full")},
        D28=dict(minToDue=minutes(x["receipt"]["known"], x["due"]),
                 minToDeparture=minutes(x["receipt"]["known"], x["parts"][0]["depart"])),
    )


def opportunities(mod, book):
    # Post-score hypothetical. Only the port amount varies in the independent
    # comparison. No transition, amendment, acceptance or exercise is assumed.
    data = {item["id"]: item["data"] for item in book["core"]}
    result = []
    for case in ("D03", "D02"):
        d = deepcopy(data[case])
        d["at"], d["stage"] = data["D01"]["at"], "plan"
        d["groups"][0]["receipt"] = None
        out = mod.check(d)
        result.append(dict(fromCase=case, at=d["at"], stage=d["stage"], givenReceipt=False,
                           minutesUntilStipulatedDue=minutes(d["at"], d["groups"][0]["due"]),
                           handoff=out["handoff"], blocking=out["blocking"],
                           reservation=out["reservation"], filingPermission=out["filingPermission"]))
    return result
