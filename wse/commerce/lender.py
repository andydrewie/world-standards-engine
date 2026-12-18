"""Minute-level evidence availability on a single stipulated New York day.

A causal projection of a fictional lender file, not a scheduled payment. A
calendar date alone supplies no intraday knowledge. Independently reconcile
a *separate* holder's commitment register against the request. The register
contains one claimed reduction or none. Actual legal effect is an input.
"""
from __future__ import annotations

from datetime import date, timedelta
import hashlib
from pathlib import Path
import re

from . import borrowing, draw, wire
from .wire import need, exact, sha

VERSION = "lender-clock/1"
PROFILE = "lender-observation/1"
DUE = "13:00"
ZONE = "America/New_York"
POLICY = {
    "id": PROFILE, "source": "DN-CW40", "url": draw.CONTRACT, "edition": "2026-03-30",
    "publicFrom": "2026-03-31", "type": "contract-and-internal-review",
    "applies": "One stipulated noninitial borrowing on 4 June 2026, selected conditions only. "
               "Separate, authorized statement of all intervening commitment changes. No other changes assumed.",
    "clauses": ["2.03", "2.04", "2.06(a)(ii)"],
    "interpretation": "By 13:00 New York to the agent. Borrower credit is separate. "
                      "Require three intervening open days for this review of a claimed reduction.",
    "reserved": "Obtain operative documents and check legal effectiveness, notice, conditions, reserve amounts, "
                "calendar, proportional allocation, authority, commitments and the treatment of pending requests. "
                "No conclusion about a lender's duty, available waiver or right to suspend a wire.",
    "owner": "Independent loan operations and credit counsel",
    "review": "pending-independent-specialist",
}


def minute(text):
    need(type(text) is str and re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", text),
         "expected a New York local minute HH:MM")
    return int(text[:2])*60 + int(text[3:])


def _seen(row, at):
    t = row["minute"]
    need(row["access"] in ("review", "private"), "invalid receipt scope")
    return t is not None and minute(t) <= at and row["access"] == "review"


def _visible(packet, at):
    request = packet["request"]
    borrowing._validate(request)
    original = request["draw"]
    need(original["asOf"] == draw.DAY and not original["drawn"],
         "use an application for this day, without conclusions about a disbursement")
    # The parent packet permits 160 price records plus 40 lender statements.
    times = wire.unique(packet["receipts"], "dated receipt", 200)
    for r in times.values():
        exact(r, ("id", "minute"), "receipt")
        if r["minute"] is not None:
            minute(r["minute"])
    seen = set()
    admitted = []

    def retained(rows):
        result = []
        for r in rows:
            key = r["id"]
            if r["known"] == draw.DAY:
                need(key not in seen and key in times, "missing or ambiguous time record")
                seen.add(key)
                if times[key]["minute"] is None or minute(times[key]["minute"]) > at:
                    continue
                if r.get("kind") == "received" and r["value"][:10] == draw.DAY:
                    need(r["value"][11:] <= times[key]["minute"], "receipt precedes signed delivery")
                if r["access"] == "review":
                    admitted.append(times[key])
            if r["access"] == "review" and r["known"] <= draw.DAY:
                result.append(r)
        return result

    narrowed = dict(request, draw=dict(original, evidence=retained(original["evidence"])),
                    statements=retained(request["statements"]))
    need(seen == times.keys(), "one time record required for each draw-day source")
    return borrowing.review(narrowed), sorted(admitted, key=lambda t: t["id"])


def _register(row, at):
    exact(row, ("openingMinor","cutMinor","notice","effective","minute","access"), "commitment register")
    initial = wire.integer(row["openingMinor"], "opening commitments")
    reduction = wire.integer(row["cutMinor"], "claimed reduction")
    if reduction:
        for key in ("notice", "effective"):
            need("2026-05-27" <= wire.day(row[key]) <= "2026-06-03", "outside register dates")
    else:
        need(row["notice"] is row["effective"] is None, "unexpected notice without a reduction")
    if not _seen(row, at):
        return None, None, [], []
    stops, open_days = [], []
    if reduction:
        if reduction < 100_000_000 or reduction % 50_000_000 or reduction > initial:
            stops.append("reduction.amount")
        start = date.fromisoformat(row["notice"])
        end = date.fromisoformat(row["effective"])
        d = start + timedelta(days=1)
        while d < end:
            if d.weekday() < 5:
                open_days.append(d.isoformat())
            d += timedelta(days=1)
        # These fixed dates contain no stipulated holiday or overnight ambiguity.
        if start.weekday() >= 5 or end.weekday() >= 5 or len(open_days) < 3:
            stops.append("reduction.notice")
    return row, None if stops else initial - reduction, stops, open_days


def _settlement(row, at):
    if row is None:
        return None
    exact(row, ("wire","reported","access"), "wire notice")
    need(row["access"] in ("private","review"), "invalid notice scope")
    need(minute(row["wire"]) <= minute(row["reported"]), "wire was not yet sent")
    if row["access"] == "review" and minute(row["reported"]) <= at:
        return row
    return None


def review(packet):
    wire.clean(packet)
    exact(packet, ("version","at","request","receipts","register","settlement"), "lender file")
    need(packet["version"] == VERSION, "unknown lender time profile")
    at = minute(packet["at"])
    conditions, receipts = _visible(packet, at)
    reg, balance, faults, days = _register(packet["register"], at)
    settlement = _settlement(packet["settlement"], at)
    checks = conditions["original"]
    stops, missing = checks["blocking"] + faults, list(checks["open"])
    if reg is None:
        missing.append("independent-register")
    reported = checks["checks"]["remaining"]["value"]
    if balance is not None:
        if reported is not None and reported != balance:
            stops.append("register.disagreement")
        if checks["requestedMinor"] > balance:
            stops.append("register.excess")
    decision = "hold-proposal" if stops else "seek-evidence" if missing else "human-review"
    delta = minute(DUE) - at
    observed = dict(version=PROFILE, policy=POLICY, conditions=conditions, receipts=receipts, register=reg,
                    date=draw.DAY, at=packet["at"], timeZone=ZONE, utcOffset="-04:00",
                    remainingByRegisterMinor=balance, interveningDays=days, blocking=stops, open=missing,
                    handoff=decision, settlement=settlement, settlementKnown=settlement is not None,
                    toAgentBy=DUE, minutesToDeadline=delta, borrowerCredit="unverified",
                    wireTiming="unverified" if not settlement else (
                        "after-deadline" if settlement["wire"] > DUE else "by-deadline"),
                    risk="already-reported" if settlement else (
                        "deadline-reached" if delta <= 0 else "wire-may-already-have-occurred"),
                    disclosure=dict(default="withhold", audience="internal-review"),
                    permissions=dict(draw.NO_RIGHT), implementationSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    return wire.clean(dict(observed, digest=sha(observed)))
