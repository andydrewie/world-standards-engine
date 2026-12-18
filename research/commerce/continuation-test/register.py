"""Conventional day register for the constructed panel only. No WSE imports."""
from datetime import date, timedelta
from hashlib import sha256
from itertools import combinations, product
import json


FIELDS = ("launchAccess", "opening", "launches", "attachments", "other", "closing")
TOPICS = ("rights", "service")


def canonical(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True)


def digest(value):
    return sha256(canonical(value).encode()).hexdigest()


def principal_context(p):
    roles = p["roles"]
    m = roles["merchant"]
    return dict(version=p["version"], terms=m["proposal"], entities=m["entities"],
                regulatory=m["regulatory"], actionDate=m["actionDate"],
                fields=sorted((r for r in roles["fields"] if r["known"] <= m["asOf"]),
                              key=lambda f: f["id"]), allocation=p["allocation"])


def binding(s):
    return digest(dict(mandate=s["mandate"], context=principal_context(s["principal"])))


def dates(start, end):
    left, right = map(date.fromisoformat, (start, end))
    return {(left + timedelta(days=i)).isoformat() for i in range((right - left).days + 1)}


def complete_histories():
    # Each nonempty subset of the four ways in can leave a survivor or release all.
    for permission in (False, True):
        for size in range(5):
            for paths in combinations(range(4), size):
                for survivor in ((False, True) if size else (False,)):
                    yield (permission, *(i in paths for i in range(4)), survivor)


def truth_table():
    histories = list(complete_histories())
    for obs in product(("present", "absent", "unknown"), repeat=6):
        compatible = [h for h in histories
                      if all(v == "unknown" or (v == "present") == b for v, b in zip(obs, h))]
        possible = {any(h[1:]) for h in compatible}
        # Impossible testimony remains a warning even though it establishes no history.
        finding = {frozenset([True, False]): "unknown", frozenset([False]): "confirmed",
                   frozenset([True]): "exception", frozenset(): "exception"}[frozenset(possible)]
        yield obs, (finding, len(compatible))


HISTORIES = dict(truth_table())


def allowed_parties(ctx):
    names = set(ctx["terms"]["roles"].values()) | {x["party"] for x in ctx["fields"]}
    groups = {e["group"] for e in ctx["entities"] if e["id"] in names}
    return names | groups | {e["id"] for e in ctx["entities"] if e["group"] in groups}


def prior(p, ctx):
    # The original ten role opinions and merchant are fixed and permitted in all main
    # cases. The only principal variants omit a view, change its conclusion, hide it,
    # or move the start of a correctly bound allocation.
    seen = {r["topic"]: r["finding"] for r in p["opinions"] if r["access"] == "review"
            and r["binding"] == digest(ctx) and r["known"] <= p["roles"]["merchant"]["asOf"]}
    if "covered" in seen.values():
        return "hold-proposal"
    if len(seen) < 3 or set(seen.values()) != {"excluded"}:
        return "seek-evidence"
    return "human-review"


def evaluate(doc, *, removal=False):
    """Reconstruct a custodian's paper ledger from exactly the same visible rows."""
    s = doc["service"]
    p, m = s["principal"], s["mandate"]
    ctx = principal_context(p)
    cutoff = p["roles"]["merchant"]["asOf"]
    action = ctx["actionDate"]
    parties = ctx["terms"]["roles"]
    allocation = ctx["allocation"]
    matched = (m["user"] == parties["endUser"] and m["operator"] == parties["operator"]
               and m["site"] == allocation["site"] and m["agreement"] == allocation["agreement"]
               and allocation["periodFrom"] <= m["start"] <= m["end"] <= allocation["periodThrough"]
               and m["end"] < min(action, cutoff))
    visible = lambda r: r["access"] == "review" and r["known"] <= cutoff
    ledger = [r for r in s["attestations"] if visible(r)]
    observations = {}
    for row in doc["observations"]:
        if not visible(row):
            continue
        if removal:
            grade = "confirmed" if row["launchAccess"] == "absent" else "unknown"
        else:
            grade = HISTORIES[tuple(row[f] for f in FIELDS)][0]
        observations[row["id"]] = grade
        ledger.append(dict(row, topic="service", finding=grade))
    results = dict(observations=observations, prior=prior(p, ctx), matched=matched)
    conflicts = allowed_parties(ctx)
    working = dates(m["start"], m["end"])
    scope = binding(s)
    for topic in TOPICS:
        missing = set(working)
        adverse = {}
        support = {day: ([], []) for day in working}
        for entry in ledger:
            if not (matched and entry["topic"] == topic and entry["binding"] == scope
                    and m["start"] <= entry["from"] <= entry["through"] <= m["end"]
                    and entry["known"] > entry["through"]):
                continue
            operator = entry["role"] == "operator"
            if operator != (entry["issuer"] == m["operator"]):
                continue
            if entry["finding"] == "exception":
                adverse[entry["id"]] = [entry["from"], entry["through"]]
            if entry["finding"] != "confirmed" or entry["expires"] < action:
                continue
            origins = set(entry["roots"]) | {entry["issuer"]}
            if not operator and origins.intersection(conflicts):
                continue
            for day in dates(entry["from"], entry["through"]):
                support[day][0 if operator else 1].append(origins)
        for day, (ops, reviewers) in support.items():
            if any(a.isdisjoint(b) for a, b in product(ops, reviewers)):
                missing.remove(day)
        state = "open" if missing else "supported"
        if adverse:
            state = ("conflict" if any(dates(*period).isdisjoint(missing)
                                       for period in adverse.values()) else "block")
        results[topic] = dict(state=state, missing=sorted(missing), exceptions=adverse)
    if results["prior"] == "hold-proposal" or any(results[t]["exceptions"] for t in TOPICS):
        results["handoff"] = "hold-proposal"
    elif results["prior"] != "human-review" or any(results[t]["missing"] for t in TOPICS):
        results["handoff"] = "seek-evidence"
    else:
        results["handoff"] = "human-review"
    return results
