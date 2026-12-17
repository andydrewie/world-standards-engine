"""A private source-column comparison, prior to any real filing or action.

This deliberately small profile supports one USD line and known whole devices.
Every row is fictional. Never supply or relay official filing information.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta

from . import balance, kernel, wire
from .wire import need

POLICY = {
    "id": "delivered-price/2",
    "edition": "2026-12-15",
    "authority": "Fictional export controller",
    "type": "internal-policy",
    "owner": "Authorized domestic shipping reviewer and independent controller",
    "review": "pending-independent-specialist",
    "applicability": "Single USD line, whole devices, reviewed delivered prices. Proposed air or vessel moves.",
    "evidence": ["holder schedule", "independent value review", "fresh booking lineage",
                 "allocation by movement", "applicable timing and domestic acceptance evidence for dispatch"],
    "interpretation": "Reconcile delivered invoice to goods and domestic and foreign carriage. "
                      "Compare the rounded port value separately from the reviewed draw on this line. "
                      "One carrier split may require several business movements for a single reference.",
    "exceptions": "Renumbering, amendments, exceptions, other valuation conventions, units, currencies, "
                  "ports and modes require a different profile or review. No tolerance is presumed.",
    "background": ["15 CFR 30.1", "15 CFR 30.4(b)(2)", "15 CFR 30.6", "15 CFR 30.28", "15 CFR 30.60",
                   "15 CFR 748.4", "15 CFR 750.7", "15 CFR 750.11", "15 CFR 758.4",
                   "Census FTR FAQ, 7 April 2026, pp. 7–9, 12"],
    "scope": "Internal conditional arithmetic only. No submission, permission, restoration or legal conclusion."
}

BASE = ("at", "stage", "schedule", "priorRefs", "groups")
GROUP = ("ref", "proof", "known", "invoiceCents", "currency", "unit", "goodsCents", "inlandCents",
         "overseasCents", "exportDollars", "licensedCents", "parts", "mode", "split", "due", "receipt")
PART = ("move", "units", "drawCents", "carrier", "port", "depart")
RECEIPT = ("itn", "accepted", "given", "known", "proof")
MODE = {"air": 168, "vessel": 24}


def _minute(raw):
    try:
        need(type(raw) is str, "expected UTC minute")
        stamp = datetime.strptime(raw, "%Y-%m-%dT%H:%MZ")
        need(stamp.isoformat(timespec="minutes") + "Z" == raw, "noncanonical minute")
        return stamp
    except ValueError:
        raise ValueError("use a valid UTC minute YYYY-MM-DDTHH:MMZ") from None


def _visible_group(row, at):
    wire.exact(row, GROUP, "reviewed delivery")
    for k in ("ref", "currency", "unit"):
        wire.token(row[k], k)
    need(row["proof"] in balance.EVIDENCE, "unrecognized evidence")
    need(type(row["split"]) is bool and row["mode"] in tuple(MODE), "invalid booking")
    _minute(row["due"])
    _minute(row["known"])
    for k in ("invoiceCents", "goodsCents", "licensedCents"):
        wire.integer(row[k], k, lower=1)
    for k in ("inlandCents", "overseasCents", "exportDollars"):
        wire.integer(row[k], k)
    parts = row["parts"]
    need(type(parts) is list and 1 <= len(parts) <= 16, "expected 1–16 parts")
    for p in parts:
        wire.exact(p, PART, "movement allocation")
        for k in ("move", "carrier", "port"):
            wire.token(p[k], k)
        for k in ("units", "drawCents"):
            wire.integer(p[k], k, lower=1)
        _minute(p["depart"])
    receipt = row["receipt"]
    if receipt is not None:
        wire.exact(receipt, RECEIPT, "review receipt")
        wire.token(receipt["itn"], "receipt alias")
        need(receipt["proof"] in balance.EVIDENCE, "unrecognized receipt evidence")
        for k in ("accepted", "given", "known"):
            _minute(receipt[k])
        need(receipt["known"] >= max(receipt["accepted"], receipt["given"]),
             "receipt known before event")
        if receipt["known"] > at:
            receipt = None
    return {**row, "receipt": receipt} if row["known"] <= at else None


def _known(data):
    wire.clean(data)
    need(len(wire.canonical(data)) <= wire.MAX_BYTES, "too much data")
    wire.exact(data, BASE + (("entryMinutes",) if "entryMinutes" in data else ()), "basis check")
    stamp, s = data["at"], data["schedule"]
    _minute(stamp)
    need(data["stage"] in ("plan", "dispatch"), "unknown review stage")
    balance._checked(s)
    need(s["asOf"] == stamp[:10], "different record dates")
    prior = data["priorRefs"]
    need(type(prior) is list and len(prior) <= 256, "invalid prior references")
    need(len({wire.token(x, "prior reference") for x in prior}) == len(prior), "duplicate prior reference")
    groups = data["groups"]
    need(type(groups) is list and len(groups) <= 16, "invalid allocation groups")
    known = [_visible_group(row, stamp) for row in groups]
    times = data.get("entryMinutes", {})
    need(type(times) is dict and times.keys() <= {r["id"] for r in s["entries"]},
         "invalid register time references")
    entries, dates, untimed = [], {}, []
    for r in s["entries"]:
        key = r["id"]
        if key in times:
            _minute(times[key])
            need(times[key][:10] == r["known"], "incompatible register receipt clocks")
            if times[key] > stamp:
                continue
            dates[key] = times[key]
        elif r["known"] > s["asOf"]:
            continue
        elif r["known"] == s["asOf"]:
            # A same-day cancellation can free capacity only with a cutoff.
            # Keep the independently attested prior commitments in the book.
            untimed.append(key)
            continue
        entries.append(r)
    # Never fingerprint an unavailable event or expose its alias.
    return {**data, "groups": [g for g in known if g is not None],
            "entryMinutes": dates, "needsClock": bool(untimed),
            "schedule": {**s, "entries": entries}}


def _timing(g, at, sched, stage, receipts, stops, asks):
    key = g["ref"]
    dates = [p["depart"] for p in g["parts"]]
    if any(not sched["effective"] <= t[:10] <= sched["through"] for t in dates):
        stops.append(key + ".term")
    if at >= min(dates):
        asks.append(key + ".recheck-departure")
    # For a vessel the legal reference is LOADING, which may be earlier.
    # Sailing is only an impossibility test. The actual deadline is supplied.
    hours = 2 if g["mode"] == "air" else 24
    if _minute(min(dates)) - _minute(g["due"]) < timedelta(hours=hours):
        stops.append(key + ".unsafe-deadline")
    r = g["receipt"]
    if not r or r["proof"] != "independent":
        if stage == "dispatch" and (not r or r["proof"] != "conflict"):
            asks.append(key + ".receipt")
        return
    if r["itn"] in receipts:
        stops.append(key + ".receipt-reused")
    receipts.add(r["itn"])
    if r["given"] < r["accepted"] or max(r["accepted"], r["given"]) > g["due"]:
        stops.append(key + ".deadline")


def check(data):
    """Read a local, permissioned snapshot. A credible receipt never proves departure."""
    visible = _known(data)
    sched = visible["schedule"]
    b = balance.check(sched)
    stops = ["ledger." + k for k in b["blocking"]]
    asks = ["ledger." + k for k in b["open"]]
    if visible["needsClock"]:
        asks.append("ledger.cutoff")
    refs = set(visible["priorRefs"])
    receipts = set()
    seen = defaultdict(int)
    demand = {r["move"]: r for r in sched["batch"]}
    values = []
    for g in visible["groups"]:
        key = g["ref"]
        # A known explicit dispute warrants a pause even if commercial
        # values are copied. It supplies no positive support to the sale.
        if g["receipt"] and g["receipt"]["proof"] == "conflict":
            stops.append(key + ".receipt-conflict")
        if g["proof"] == "conflict":
            stops.append(key + ".conflict")
            continue
        if g["proof"] != "independent":
            asks.append(key + ".source")
            continue
        if key in refs:
            stops.append(key + ".reuse")
        refs.add(key)
        split = g["parts"]
        if len(split) > 1:
            if not g["split"] or len({(p["carrier"], p["port"]) for p in split}) != 1:
                stops.append(key + ".carrier-split")
            departures = [_minute(p["depart"]) for p in split]
            if max(departures) - min(departures) > timedelta(hours=MODE[g["mode"]]):
                stops.append(key + ".window")
        elif g["split"]:
            asks.append(key + ".remaining-parts")

        _timing(g, visible["at"], sched, visible["stage"], receipts, stops, asks)
        usd = g["currency"] == "USD"
        unit = g["unit"] == "device"
        if not usd:
            asks.append(key + ".currency")
        if not unit:
            asks.append(key + ".unit")
        if usd:
            total = g["goodsCents"] + g["inlandCents"]
            if total + g["overseasCents"] != g["invoiceCents"]:
                stops.append(key + ".delivered")
            if (total + 50) // 100 != g["exportDollars"]:
                stops.append(key + ".port-value")
            if sum(p["drawCents"] for p in split) != g["licensedCents"]:
                stops.append(key + ".allocation")
            values.append(dict(ref=key, invoiceCents=g["invoiceCents"],
                               portDollars=g["exportDollars"], drawCents=g["licensedCents"]))
        for p in split:
            move = p["move"]
            seen[move] += 1
            if move not in demand or seen[move] > 1:
                stops.append(move + ".duplicate-or-unbound")
                continue
            if unit and demand[move]["units"] != p["units"]:
                stops.append(move + ".units")
            if usd and demand[move]["cents"] != p["drawCents"]:
                stops.append(move + ".value")
    for move in demand:
        if move not in seen:
            asks.append(move + ".source")
    disposition = "block" if stops else "open" if asks else "supported"
    route, permissions = kernel.route([{"state": disposition}], False)
    out = dict(version="basis-comparison/1", policy=POLICY["id"], at=visible["at"], stage=visible["stage"],
               handoff=route, blocking=stops, open=asks, balance=b, permissions=permissions,
               internalOnly=True, amounts=values, filingPermission=False, reservation=False,
               reviewedDraw=b["requested"] if disposition == "supported" else None,
               source=wire.sha(visible), filingChecked=False,
               legalConclusion=None, priorityAssigned=False)
    return {**out, "digest": wire.sha(out)}
