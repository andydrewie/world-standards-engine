"""Independent register for the synthetic study. No imports from the product."""
import json
from collections import defaultdict
from hashlib import sha256


def hash_object(x):
    wire = json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return sha256(wire.encode()).hexdigest()


def scope(current):
    s = current["service"]
    p = s["principal"]
    roles = p["roles"]
    m = roles["merchant"]
    context = dict(version=p["version"], terms=m["proposal"], entities=m["entities"],
                   regulatory=m["regulatory"], actionDate=m["actionDate"], allocation=p["allocation"],
                   fields=sorted([r for r in roles["fields"] if r["known"] <= m["asOf"]],
                                 key=lambda f: f["id"]))
    return hash_object(dict(mandate=s["mandate"], context=context))


def current_state(current):
    """Restricted to the fixed, permitted merchant and stated edits to that specimen."""
    s = current["service"]
    p = s["principal"]
    m = p["roles"]["merchant"]
    answers = defaultdict(set)
    for r in s["attestations"]:
        assert r["binding"] == scope(current)
        if r["topic"] in ("rights", "service"):
            assert r["finding"] == "confirmed" and r["access"] == "review"
            answers[r["topic"]].add(r["role"])
    for row in current["observations"]:
        assert row["binding"] == scope(current) and row["attachments"] == "present"
        if row["access"] == "review" and row["known"] <= m["asOf"]:
            return "hold-proposal"
    if any(item["finding"] == "covered" for item in p["opinions"]):
        return "hold-proposal"
    if m["actionDate"] < m["asOf"]:
        return "reassess"
    if not all(answers[t] == {"operator", "reviewer"} for t in ("rights", "service")):
        return "seek-evidence"
    return "human-review"


def permitted(book, issuer, merchant):
    if not book or not issuer:
        return False
    return (issuer["on"] == merchant["asOf"]
            and max(issuer["on"], merchant["actionDate"]) <= issuer["through"]
            and issuer["permit"] is True
            and issuer["case"] == book["case"]
            and issuer["order"] == merchant["proposal"]["order"]
            and len({issuer["owner"], issuer["reviewer"], issuer["recorder"]}) == 3
            and hash_object(book) == issuer["digest"])


def history(packet, authority):
    """Audit receipt order globally, then check each ticket's own ordered transcript."""
    book = packet["journal"]
    current = packet["current"]
    merchant = current["service"]["principal"]["roles"]["merchant"]
    if not permitted(book, authority, merchant):
        return "unavailable", False, False
    records = book["events"]
    recorded = any(x["act"] == "object" and x["day"] <= authority["on"]
                   and x["actor"] == authority["recorder"] for x in records)
    dates = [x["day"] for x in records]
    flawed = ([x["seq"] for x in records] != list(range(1, len(records)+1))
              or dates != sorted(dates) or any(day > authority["on"] for day in dates))
    roles = {"object": "recorder", "challenge": "recorder", "resolve": "reviewer", "accept": "owner"}
    files = defaultdict(list)
    for x in records:
        files[x["ticket"]].append(x)
        if authority[roles[x["act"]]] != x["actor"]:
            flawed = True
    resolved = set()
    for ticket, rows in files.items():
        # Each ticket must start once and every acceptance must follow, on this
        # same ticket, its immediately preceding resolution with that exact reference.
        if rows[0]["act"] != "object" or any(x["act"] == "object" for x in rows[1:]):
            flawed = True
        for prev, item in zip(rows, rows[1:]):
            if item["act"] == "accept" and (prev["act"] != "resolve"
                    or (item["target"], item["binding"]) != (prev["seq"], prev["binding"])):
                flawed = True
        if rows[-1]["act"] == "accept" and rows[-1]["binding"] == scope(current):
            resolved.add(ticket)
    if flawed:
        return "defective", recorded, recorded
    if len(resolved) != len(files):
        return "outstanding", True, recorded
    return "clear", False, recorded


def combine(current, state, stop):
    if stop or current == "hold-proposal":
        return "hold-proposal"
    if current == "reassess":
        return "reassess"
    if state != "clear" or current == "seek-evidence":
        return "seek-evidence"
    return "human-review"


def compare(packet, anchor):
    current = current_state(packet["current"])
    state, stop, has_object = history(packet, anchor)
    register = dict(currentHandoff=current, history=dict(state=state, stop=stop),
                    handoff=combine(current, state, stop))
    return dict(register=register, snapshot=current, permanent=combine(current, state, has_object))
