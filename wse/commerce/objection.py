"""An advisory order check and a separately governed record of objections.

For use in an authorized synthetic workspace only. A grant over the current
record does not imply permission to preserve or even consult the history.
The second file models an independently supplied checkpoint. The holder who
controls both files can counterfeit a complete history. No remote trust here.
"""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import re
import secrets

from . import continuation, kernel, wire

SPEC = Path(__file__).resolve().parents[2] / "research/commerce/record/objection-plan.md"
FILE = "objection-file/1"
ANCHOR = "objection-anchor/1"
VERSION = "objection-review/1"
LIMIT = 256
ROLES = {"object":"recorder", "challenge":"recorder", "resolve":"reviewer", "accept":"owner"}
HISTORY_FIELDS = ("seq", "day", "actor", "act", "ticket", "target", "binding")
ANCHOR_FIELDS = ("version", "case", "order", "on", "through", "permit", "digest", "recorder", "reviewer", "owner")
CURRENT_STATES = {"hold-proposal":"block", "seek-evidence":"open",
                  "reassess":"open", "human-review":"supported"}


def _hex(value, n, name):
    wire.need(type(value) is str and len(value)==n and re.fullmatch("[0-9a-f]+",value),
              "invalid "+name)


def _validate_journal(journal):
    wire.exact(journal,("case","events"),"register")
    _hex(journal["case"],32,"case alias")
    events = journal["events"]
    wire.need(type(events) is list and len(events)<=LIMIT,"invalid register length")
    for event in events:
        wire.exact(event,HISTORY_FIELDS,"register event")
        wire.integer(event["seq"],"sequence",1,LIMIT)
        wire.day(event["day"])
        wire.token(event["actor"],"office")
        _hex(event["ticket"],32,"ticket alias")
        act = event["act"]
        wire.need(type(act) is str and act in ROLES,"unknown register action")
        if act=="accept":
            wire.integer(event["target"],"resolution reference",1,LIMIT)
        else:
            wire.need(event["target"] is None,"unexpected resolution reference")
        if act in ("accept","resolve"):
            _hex(event["binding"],64,"order scope")
        else:
            wire.need(event["binding"] is None,"unexpected order scope")


def _validate_anchor(anchor):
    wire.exact(anchor,ANCHOR_FIELDS,"independent checkpoint")
    wire.need(anchor["version"]==ANCHOR,"unsupported checkpoint profile")
    _hex(anchor["case"],32,"case alias")
    _hex(anchor["digest"],64,"checkpoint digest")
    wire.day(anchor["on"])
    wire.day(anchor["through"])
    wire.need(type(anchor["permit"]) is bool,"explicit permission required")
    for field in ("order","recorder","reviewer","owner"):
        wire.token(anchor[field],field)


def _authorized(journal, anchor, result):
    """The custodian confirms the entire register, including when empty."""
    if journal is None or anchor is None:
        return False
    return (anchor["permit"] and anchor["on"]==result["asOf"] and
            anchor["through"]>=max(result["asOf"],result["actionDate"]) and
            len({anchor[role] for role in ROLES.values()})==3 and
            anchor["order"]==result["order"] and anchor["case"]==journal["case"] and
            anchor["digest"]==wire.sha(journal))


def _outstanding(events, anchor, binding):
    """Return True, False or None for an unusable sequence.

    Each ticket has a separate, single pending resolution or a final scope.
    A fresh proposal cancels prior acceptance. A challenge leaves the issue
    unresolved even if its earlier disposition once covered this order.
    """
    tickets = {}
    previous = ""
    for index,event in enumerate(events,1):
        act, key = event["act"], event["ticket"]
        if (event["seq"]!=index or not previous<=event["day"]<=anchor["on"]
                or event["actor"]!=anchor[ROLES[act]]):
            return None
        previous = event["day"]
        if act=="object":
            if key in tickets:
                return None
            tickets[key] = (None,None)
        elif key not in tickets:
            return None
        elif act=="challenge":
            tickets[key] = (None,None)
        elif act=="resolve":
            tickets[key] = (index,event["binding"])
        else:
            # target is a positive integer, so it cannot match None.
            if tickets[key]!=(event["target"],event["binding"]):
                return None
            tickets[key] = (None,event["binding"])
    return any(pair!=(None,binding) for pair in tickets.values())


def _state(journal, anchor, result):
    if not _authorized(journal,anchor,result):
        return {"state":"unavailable","stop":False}
    events = journal["events"]
    answer = _outstanding(events,anchor,result["reproducibility"]["binding"])
    if answer is None:
        # Scan all records, even after the first defect. An unrelated defect
        # must not remove an otherwise visible objection. Do not trust closure.
        stop = any(r["act"]=="object" and r["actor"]==anchor["recorder"]
                   and r["day"]<=anchor["on"] for r in events)
        return {"state":"defective","stop":stop}
    return {"state":"outstanding" if answer else "clear","stop":answer}


def review(packet, anchor):
    """Internal response only. No journal, case, ticket or history hash returned."""
    for value in (packet,anchor):
        wire.clean(value)
        wire.need(len(wire.canonical(value))<=wire.MAX_BYTES,"objection review exceeds packet limit")
    wire.exact(packet,("version","current","journal"),"objection file")
    wire.need(packet["version"]==FILE,"unsupported objection profile")
    if packet["journal"] is not None:
        _validate_journal(packet["journal"])
    if anchor is not None:
        _validate_anchor(anchor)
    now = continuation.review(packet["current"])
    order = now["review"]
    history = _state(packet["journal"],anchor,order)
    history_state = ("block" if history["stop"] else
                     "supported" if history["state"]=="clear" else "open")
    current = now["handoff"]
    route,permissions = kernel.route(
        [{"state":CURRENT_STATES[current]},{"state":history_state}],
        order["asOf"]>order["actionDate"])
    wire.need(not any(permissions.values()) and not any(now["permissions"].values()),
              "an order assessment must never grant authority")
    return dict(version=VERSION, handoff=route, currentHandoff=current,
                asOf=order["asOf"], actionDate=order["actionDate"],
                order=order["order"], revision=order["revision"], history=history,
                permissions=permissions, disclosure=dict(audience="order-desk",onward=False),
                reproducibility=dict(currentReviewSha256=now["digest"],
                    policySha256=sha256(SPEC.read_bytes()).hexdigest(),
                    implementationSha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                    kernelLock=kernel.PIN))


def open_ticket(packet, anchor):
    """Propose one minimal event for an observed stop on the day of intake.

    Called only at the custodian under a separate lawful retention grant.
    An institution separately appends it and supplies a fresh checkpoint.
    No subject, reason or old scope hash goes into this record.
    """
    verdict = review(packet,anchor)
    wire.need(verdict["history"]["state"] in ("clear","outstanding"),
              "current retention permission and a complete register required")
    wire.need(verdict["currentHandoff"]=="hold-proposal","no current stop to record")
    events = packet["journal"]["events"]
    wire.need(len(events)<LIMIT,"register full")
    ticket = secrets.token_hex(16)
    wire.need(all(e["ticket"]!=ticket for e in events),"ticket collision")
    return dict(seq=len(events)+1,day=verdict["asOf"],actor=anchor["recorder"],
                act="object",ticket=ticket,target=None,binding=None)
