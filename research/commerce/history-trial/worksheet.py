"""A conventional transaction register for this synthetic study.

Independent of the tested program and judgments. The procedure assumes the five
prepared products, known independent issuers and the unmodified standing terms in
the examples. It is not a general decision procedure for arbitrary merchant files.
"""
from __future__ import annotations

from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

DIRECTORY = Path(__file__).resolve().parent
SCHEMA = Draft202012Validator(json.loads((DIRECTORY / "request.json").read_bytes()),
                              format_checker=FormatChecker())
HANDOFF = ("human-review", "seek-evidence", "hold-proposal")
DENY = dict.fromkeys(("approve", "authorize", "execute", "publish"), False)


def serialized(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def fingerprint(obj):
    return sha256(serialized(obj)).hexdigest()


@lru_cache(maxsize=150)
def schema_valid(wire):
    return SCHEMA.is_valid(json.loads(wire))


def check(condition):
    if not condition:
        raise ValueError("reconcile the submitted packet sequence with the authorized register")


def intake(request, register):
    check(type(request) is dict and set(request) == {"version", "packets"})
    check(request["version"] == "merchant-history/1")
    packets = request["packets"]
    check(type(packets) is list and packets and type(register) is list and len(packets) == len(register))
    last_rev, cutoff, subject = 0, "", None
    for packet, registered in zip(packets, register, strict=True):
        wire = serialized(packet)
        check(sha256(wire).hexdigest() == registered and schema_valid(wire))
        p = packet["proposal"]
        identity = (packet["action"], p["id"])
        check((subject is None or subject == identity) and p["revision"] > last_rev and packet["asOf"] >= cutoff)
        subject, last_rev, cutoff = identity, p["revision"], packet["asOf"]
    return packets


def valid_on(record, day):
    return (record["validFrom"] <= day <= record["validThrough"] and
            (not record["withdrawnOn"] or record["withdrawnOn"] > day))


def accessible(packet, event):
    return event["recordedOn"] <= packet["asOf"] and event["access"] == "review"


def claims(packet):
    return [c for c in packet["terms"]["claims"]
            if c["recordedOn"] <= packet["asOf"] and c["effective"] <= packet["actionDate"]]


def current_terms(packet, subject, scoped):
    """Recheck the individual attributes listed on the submitted record."""
    p = packet["proposal"]
    if (scoped["action"], scoped["case"], scoped["order"], scoped["policy"]) != (
            packet["action"], p["id"], p["order"], packet["policyId"]):
        return False
    companies = {line["id"]: fingerprint(line) for line in packet["entities"]}
    for alias, captured in scoped["entities"].items():
        who = p["roles"].get(alias, alias.removeprefix("related."))
        if companies.get(who) != captured:
            return False
    for path, captured in scoped["terms"].items():
        if path in ("$invoiceClaims", "$terms.claims"):
            actual = [c for c in claims(packet) if path == "$terms.claims" or c["asset"] == p["invoice"]]
        else:
            actual = packet if path.startswith("$") else p
            for field in path.lstrip("$").split("."):
                actual = actual.get(field) if isinstance(actual, dict) else None
        if isinstance(actual, (list, dict)):
            actual = fingerprint(actual)
        if actual != captured:
            return False
    return True


def independent_rows(packet):
    """Keep the checker's dated working papers, including in-file correction references."""
    available = [r for r in packet["evidence"] if accessible(packet, r)
                 and valid_on(r, packet["actionDate"])]
    positions = {r["id"]: r for r in available}
    retired = set()
    for amendment in available:
        if not amendment["value"] or not amendment["supersedes"]:
            continue
        for key in amendment["supersedes"]:
            earlier = positions.get(key)
            if not earlier or earlier["recordedOn"] >= amendment["recordedOn"]:
                continue
            if any(earlier[k] != amendment[k] for k in ("scope", "link", "issuer", "role", "method")):
                continue
            if not any(r["link"] == amendment["link"] and r["scope"] == amendment["scope"]
                       and r["value"] and r["role"] != amendment["role"]
                       and r["origin"] != amendment["origin"] for r in available):
                continue
            retired.add(fingerprint(earlier))
    return [r for r in available if fingerprint(r) not in retired], retired


def evidence_reconciliation(files, asks, holds):
    """Only current records can support the latest assessment. Maintain a separate objection ledger."""
    final = files[-1]
    refusals = {}
    books = defaultdict(set)
    for packet in files:
        active, retired = independent_rows(packet)
        for r in active:
            if r["value"] is False and current_terms(packet, r["link"], r["scope"]):
                refusals[fingerprint(r)] = r
        for old in retired:
            refusals.pop(old, None)
        # A positive review of something else cannot change a book entry.
        if packet["action"] == "export":
            continue
        is_bank = packet["action"] == "credit"
        link = "undertaking" if is_bank else "invoice"
        key = packet["proposal"]["instrument" if is_bank else "invoice"]
        for grant in active:
            if grant["link"] != link or grant["role"] != "verifier" or grant["value"] is not True:
                continue
            if not current_terms(packet, link, grant["scope"]):
                continue
            if not any(r["link"] == link and r["scope"] == grant["scope"] and r["value"] is True
                       and r["role"] == "claimant" and r["origin"] != grant["origin"] for r in active):
                continue
            books[key].add((grant["recordedOn"], packet["terms"]["faceMinor"], packet["terms"]["paidMinor"]))
    # No prior support is silently inserted into the current document set.
    for link in final["links"]:
        name, scope = link["id"], link["scope"]
        if not current_terms(final, name, scope):
            asks.add("scope:" + name)
            continue
        grants = [r for r in active if r["link"] == name and r["scope"] == scope and r["value"] is True]
        if not any(a["role"] == "claimant" and b["role"] == "verifier" and a["origin"] != b["origin"]
                   for a in grants for b in grants):
            asks.add("evidence:" + name)
    for refusal in refusals.values():
        if valid_on(refusal, final["actionDate"]) and current_terms(final, refusal["link"], refusal["scope"]):
            holds.add("objection:" + refusal["link"])
    return books


def funds(final, books, asks, holds):
    p, t = final["proposal"], final["terms"]
    if final["action"] == "export":
        return
    is_bank = final["action"] == "credit"
    key = p["instrument" if is_bank else "invoice"]
    requested = p["amountMinor"]
    if not books[key]:
        asks.add("no ledger")
    else:
        latest = max(row[0] for row in books[key])
        statements = [(face, paid) for day, face, paid in books[key] if day == latest]
        if len(statements) > 1 or statements[0] != (t["faceMinor"], t["paidMinor"]):
            asks.add("conflicting balance")
        if min(face - paid for face, paid in statements) < requested:
            holds.add("balance")
    if is_bank:
        if t["presentedOn"] > t["expiry"] or final["actionDate"] > t["bankDeadline"]:
            holds.add("bank review")
        return
    f = final["finance"]
    if requested > min(t["limitMinor"], 10_000_000 - f["outstandingMinor"],
                       f["cashMinor"] - f["committedMinor"] - f["stressMinor"] - 3_000_000):
        holds.add("funding limit")
    if final["action"] in ("factor", "inventory"):
        base = t["collateralMinor"]
        if final["action"] == "factor":
            base = min(base, t["faceMinor"] - t["paidMinor"])
        if requested > base * (10_000 - t["haircutBps"]) // 10_000 - t["seniorMinor"]:
            holds.add("secured amount")


def adverse_files(files, holds, asks):
    final = files[-1]
    p = final["proposal"]
    outstanding, prohibited = {}, {}
    for packet in files:
        for c in claims(packet):
            key = (c["id"], c["creditor"], c["asset"], c["facility"])
            if c["state"] in ("active", "filed", "disputed"):
                outstanding[key] = c
            elif (c["state"] in ("released", "subordinated") and c["verified"] and key in outstanding
                  and c["recordedOn"] > outstanding[key]["recordedOn"]):
                del outstanding[key]
        for d in packet["terms"]["directives"]:
            if d["mode"] == "forbid" and d["action"] == final["action"] and d["recordedOn"] <= packet["asOf"]:
                prohibited[(d["source"], d["id"])] = d
        if not packet["custody"] or not final["custody"]:
            continue
        prior = packet["proposal"]
        if (prior["lot"], prior["product"]) != (p["lot"], p["product"]):
            continue
        rows = [r for r in packet["custody"]["events"] if accessible(packet, r)
                and r["observedOn"] <= packet["actionDate"]]
        if len({r["seal"] for r in rows if r["seal"]}) > 1:
            holds.add("physical conflict")
        if packet is final and {r["step"] for r in rows} != {"commission", "dispatch", "receive"}:
            asks.add("incomplete custody")
    if any(r["asset"] in (p["invoice"], final["terms"]["asset"]) for r in outstanding.values()):
        holds.add("unreleased claim")
    if any(valid_on(d, final["actionDate"]) for d in prohibited.values()):
        holds.add("active restriction")


def decide(files):
    holds, asks = set(), set()
    books = evidence_reconciliation(files, asks, holds)
    funds(files[-1], books, asks, holds)
    adverse_files(files, holds, asks)
    rank = 2 if holds else 1 if asks else 0
    return {"handoff": HANDOFF[rank], "holds": sorted(holds), "asks": sorted(asks),
            "permissions": DENY.copy()}


def assess(request, register):
    return decide(intake(request, register))

