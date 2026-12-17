"""A conventional worksheet under the same synthetic agreement, no candidate code.

Read the complete file, reconcile two lists by exact field ID, mark exception columns,
and count exceptions by role. Shared merchant result and wire primitives are intentional.
"""
import re
from functools import lru_cache

from wse.commerce import wire
from wse.commerce.engine import evaluate

REFERENCE = {
    "sale.buyer": "buyer", "invoice.billTo": None, "cash.remitter": "payer",
    "move.consignee": "consignee", "move.deliverTo": None, "work.processor": None,
    "title.owner": "owner", "site.operator": "operator", "account.user": "endUser",
    "benefit.recipient": None,
}
ALL = frozenset(REFERENCE)
ANCHORED = frozenset(s for s, ref in REFERENCE.items() if ref)
ROUTE = ("human-review", "seek-evidence", "hold-proposal")
NAMES = ("approve", "authorize", "execute", "publish")


def digest(s):
    wire.need(type(s) is str and re.fullmatch(r"[a-f0-9]{64}", s), "expected SHA-256")


@lru_cache(maxsize=12)
def merchant(raw):
    x = wire.decode(raw)
    wire.need(x["action"] == "export", "export only")
    return evaluate(x)


def intake(x):
    wire.clean(x)
    wire.need(len(wire.canonical(x)) <= wire.MAX_BYTES, "size")
    wire.exact(x, ("version", "merchant", "fields", "reviews"), "file")
    wire.need(x["version"] == "role-file/1", "unsupported format")
    m = x["merchant"]
    wire.need(type(m) is dict and m.get("action") == "export", "need an export packet")
    report = merchant(wire.canonical(m))
    orgs = {r["id"]: wire.sha(r) for r in m["entities"] if r["kind"] == "organization"}
    fields = wire.unique(x["fields"], "observations", 100)
    reviews = wire.unique(x["reviews"], "opinions", 200)
    for line in [*fields.values(), *reviews.values()]:
        wire.day(line.get("known"))
        wire.need(wire.day(line.get("from")) <= wire.day(line.get("through")), "interval")
        wire.token(line.get("origin"), "source")
    for f in fields.values():
        wire.exact(f, "id field known from through scope origin party identity site".split(), "observation")
        wire.need(wire.token(f["field"], "role") in ALL, "unknown role")
        wire.token(f["site"], "node")
        digest(f["scope"])
        if f["party"] is None:
            wire.need(f["identity"] is None, "unpaired identity")
        else:
            wire.need(wire.token(f["party"], "party") in orgs, "unrecognized organization")
            digest(f["identity"])
    for r in reviews.values():
        wire.exact(r, "id target binding known from through origin reviewer result".split(), "review")
        wire.need(wire.token(r["target"], "target") in fields, "unknown target")
        digest(r["binding"])
        wire.token(r["reviewer"], "reviewer")
        wire.need(r["result"] in ("clear", "question", "stop"), "unknown result")
    return fields, reviews, orgs, report


def restrict(x, visible):
    """Remove excluded role rows and every dependent opinion before reconciliation."""
    fields = [f for f in x["fields"] if f["field"] in visible]
    ids = {f["id"] for f in fields}
    return {**x, "fields": fields, "reviews": [r for r in x["reviews"] if r["target"] in ids]}


def assess(x, required=ALL):
    fields, reviews, orgs, base = intake(x)
    m = x["merchant"]
    proposal = m["proposal"]
    expected = wire.sha(proposal)
    roles = proposal["roles"]

    def live(r):
        return r["known"] <= m["asOf"] and r["from"] <= m["actionDate"] <= r["through"]

    # A row of the exception log names all contributing records, including favorable checks.
    tally = {s: {"lines": [], "issues": [], "pairs": set()} for s in sorted(required)}
    for fid, f in fields.items():
        s = f["field"]
        tab = tally[s]
        opinions = [r for r in reviews.values() if r["target"] == fid and live(r)]
        if not live(f) and not opinions:
            continue
        flags = []
        votes = []
        for r in opinions:
            if not live(f) or r["known"] < f["known"] or r["binding"] != wire.sha(f):
                flags.append((1, "reconcile-review"))
            elif r["result"] == "stop" and f["scope"] == expected:
                flags.append((2, "adverse"))
            elif r["result"] == "question":
                flags.append((1, "question"))
            elif r["result"] == "clear" and r["origin"] != f["origin"]:
                votes.append(r["id"])
        if live(f):
            if not votes:
                flags.append((1, "no-independent-grant"))
            p = f["party"]
            if p is None or f["scope"] != expected or orgs[p] != f["identity"]:
                flags.append((1, "unresolved-field"))
            else:
                tab["pairs"].add((p, f["site"]))
                anchor = REFERENCE[s]
                if anchor and not roles[anchor]:
                    flags.append((1, "no-reference"))
                elif anchor and p != roles[anchor]:
                    flags.append((2, "different-party"))
        tab["lines"].append([fid, [r["id"] for r in opinions], votes, flags])
        tab["issues"].extend(flags)

    slots = {}
    for s, tab in tally.items():
        n = len(tab["pairs"])
        if n != 1:
            tab["issues"].append((1, "no-resolved-line") if n == 0 else (2, "conflicting-lines"))
        rank = max([0] + [level for level, _ in tab["issues"]])
        slots[s] = {"handoff": ROUTE[rank], "issues": tab["issues"], "lines": tab["lines"]}
    rank = max([ROUTE.index(base["handoff"])] + [ROUTE.index(t["handoff"]) for t in slots.values()])
    return {"handoff": ROUTE[rank], "merchantHandoff": base["handoff"],
            "slots": slots, "permissions": dict.fromkeys(NAMES, False)}

