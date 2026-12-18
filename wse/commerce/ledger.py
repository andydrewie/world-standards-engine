"""Time-limited evidence fixtures for the second intervention study.

The ledger is local to the custodian. This is an experiment with trusted input bytes,
not a key service. Issue, arrival, lawful access and effective dates are distinct.
A digest from the same untrusted file is insufficient. See also the separate signed
predicate in privacy.py. Never transmit this ledger or an internal decision report.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import date
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import importlib.util

from . import intervention as trial
from .wire import clean, day, exact, integer, need, sha, token, unique

VERSION = "commerce-journal/1"
PURPOSE = "commitment-review"
WORKSHEET = Path(__file__).resolve().parents[2] / "research/commerce/counterfactual-test/worksheet.py"
WORKSHEET_HASH = "a3b5fe2aaa3b9419edfa70b8a492aa58e698b894a27d99ecbce36e3d16986d66"
SCOPE = ("case", "version", "entries", "valuation")
ENTRY = ("id", "subject", "issued", "effective", "through", "withdrawn", "key", "kind", "value",
         "source", "roots", "grants")
GRANT = ("id", "reader", "purpose", "channel", "arrived", "available", "until", "revoked", "costMinor")
VALUES = ("subject", "known", "through", "source", "kind", "readers")
DENIED = dict(approve=False, authorize=False, execute=False, release=False)


def _subject(packet):
    # All proposal and financial terms, including the case, date and revision, bind the trial.
    return sha({k: v for k, v in packet.items() if k != "events"})


def _prepare(book):
    exact(book, SCOPE, "ledger")
    need(book["version"] == VERSION, "unsupported ledger")
    packet = trial.validate(book["case"])
    need(not packet["events"], "the case must contain terms only")
    subject = _subject(packet)
    valuation = book["valuation"]
    if valuation:
        exact(valuation, VALUES, "valuation")
        need(valuation["subject"] == subject, "valuation for different terms")
        need(valuation["kind"] in ("independent-review", "forecast"), "invalid valuation basis")
        token(valuation["source"], "valuation source")
        need(day(valuation["known"]) <= day(valuation["through"]), "expired before valuation")
        need(type(valuation["readers"]) is list and all(r in trial.ACTORS for r in valuation["readers"])
             and len(set(valuation["readers"])) == len(valuation["readers"]), "invalid valuation audience")
    else:
        need(valuation is None, "expected an explicit valuation or null")
    grants = set()
    validation = {**packet, "events": []}
    for entry in unique(book["entries"], "journal observation", 256).values():
        exact(entry, ENTRY, "observation")
        need(entry["subject"] == subject, "evidence for different terms")
        issued = day(entry["issued"])
        need(day(entry["effective"]) <= day(entry["through"]), "invalid observation window")
        if entry["withdrawn"] is not None:
            need(day(entry["withdrawn"]) >= issued, "correction predates receipt")
        audience = set()
        need(type(entry["grants"]) is list and entry["grants"], "no delivery record")
        for grant in entry["grants"]:
            exact(grant, GRANT, "access record")
            ident = token(grant["id"], "delivery")
            need(ident not in grants, "duplicate delivery")
            grants.add(ident)
            channel, reader = grant["channel"], grant["reader"]
            need(channel in trial.CONDITIONS["D"], "invalid channel")
            need(reader == "all" if channel == "public" else reader in trial.ACTORS[:-1], "invalid audience")
            need((channel, reader) not in audience, "duplicate channel for recipient")
            audience.add((channel, reader))
            need(grant["purpose"] == PURPOSE, "unrelated purpose")
            need(day(grant["arrived"]) >= issued, "delivery before source")
            need(day(grant["available"]) <= day(grant["until"]), "invalid permission interval")
            if grant["revoked"] is not None:
                need(day(grant["revoked"]) >= grant["available"], "invalid grant withdrawal")
            integer(grant["costMinor"], "review cost")
        public = ("public", "all") in audience
        need(not public or len(audience) == 1, "do not repurpose a public account as a private observation")
        if not public:
            need(issued >= packet["lastChangeOn"], "evidence predates revision")
        validation["events"].append(_record(entry, entry["grants"][0], issued, packet["revision"]))
    trial.validate(validation)
    return subject


def _record(e, grant, known, revision):
    public = grant["channel"] == "public"
    return dict(id=e["id"], channel=grant["channel"], readers=[] if public else [grant["reader"]],
                source=e["source"], roots=sorted(e["roots"]), known=known, through=e["through"],
                revision=0 if public else revision, revoked=None,
                key=e["key"], kind=e["kind"], value=e["value"], **{"from": e["effective"]})


def project(book, trusted, as_of, actor, condition):
    """Return only permitted fields at this cutoff. Bad control inputs yield no projection."""
    clean(book)
    need(sha(book) == trusted, "unrecognized ledger, obtain an independent receipt")
    _prepare(book)
    need(actor in trial.ACTORS and type(condition) is str and condition in trial.CONDITIONS,
         "unknown participant or channel")
    packet = deepcopy(book["case"])
    need(day(as_of) >= packet["lastChangeOn"], "proposal not yet available")
    valuation = book["valuation"]
    # An unknown recovery is deliberately left unknown, including in public-only mode.
    if not (valuation and valuation["kind"] == "independent-review" and actor != "observer"
            and actor in valuation["readers"] and condition != "B"
            and valuation["known"] <= as_of <= valuation["through"]):
        packet["recoverableMinor"] = None
        valuation = None
    arrivals, ledger = {}, {}
    for e in book["entries"]:
        for g in e["grants"]:
            if g["channel"] not in trial.CONDITIONS[condition] or g["reader"] not in ("all", actor):
                continue
            admitted = max(e["issued"], g["arrived"], g["available"])
            if (admitted > as_of or g["until"] < as_of or (g["revoked"] and g["revoked"] <= as_of)
                    or (e["withdrawn"] and e["withdrawn"] <= as_of)):
                continue
            # The same underlying observation via two channels still counts once.
            first = (admitted, trial.CONDITIONS["D"].index(g["channel"]), g["id"])
            if e["id"] in arrivals and first >= arrivals[e["id"]]:
                continue
            arrivals[e["id"]] = first
            ledger[e["id"]] = (e, g)
    active_changes = [max(arrivals[k][0], e["effective"])
                      for k, (e, _) in ledger.items() if e["key"] == "watch" and e["value"] == "change"
                      and e["effective"] <= as_of <= e["through"]]
    refresh = max(active_changes, default=None)
    rights = []
    for k in sorted(ledger):
        e, g = ledger[k]
        # A later receipt is not a later review. For a favorable scoped opinion
        # the effective day is the day of the actual assessment on this basis.
        # A date alone cannot order two events within the same day.
        stale = bool(refresh and min(e["issued"], e["effective"]) <= refresh
                     and e["key"] in ("permission", "restriction")
                     and e["value"] in ("granted", "clear"))
        if not stale:
            packet["events"].append(_record(e, g, arrivals[k][0], packet["revision"]))
        rights.append(dict(id=k, channel=g["channel"], issued=e["issued"], received=g["arrived"],
                           firstUse=arrivals[k][0], purpose=g["purpose"], until=g["until"],
                           costMinor=g["costMinor"], staleBeforeChange=stale))
    # Internal cost is the cost of selected observations, not sunk collection fees.
    # The full commitment to hidden rows never appears in a recipient report.
    information = dict(deliveries=rights, costMinor=sum(g["costMinor"] for g in rights),
                       valuationKnown=valuation["known"] if valuation else None,
                       valuationSource=valuation["source"] if valuation else None)
    return packet, information


@lru_cache(maxsize=1)
def worksheet():
    # Independently written and frozen assessment. Never import from a caller path.
    data = WORKSHEET.read_bytes()
    need(sha256(data).hexdigest() == WORKSHEET_HASH, "independent worksheet mismatch")
    spec = importlib.util.spec_from_file_location("wse_independent_worksheet", WORKSHEET)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.assess


def run(book, trusted, as_of, actor, condition):
    packet, information = project(book, trusted, as_of, actor, condition)
    conventional = worksheet()(packet, as_of, actor, condition)
    report = trial.assess(packet, as_of, actor, condition)
    comparison = {k: sorted(report[k]) if k in ("blocking","open","visible") else report[k]
                  for k in conventional}
    need(conventional == comparison, "unexplained difference from the matched worksheet")
    return {"report": report, "admission": information, "worksheet": conventional,
            "matched": True, "replay": {"version": VERSION, "inputViewDigest": sha(packet),
                                       "worksheet": WORKSHEET_HASH}, "permissions": dict(DENIED)}


def selector(book, trusted, as_of, actor):
    """Use identical conditions for each method, holding the decision date fixed."""
    return {v: run(book, trusted, as_of, actor, v) for v in trial.CONDITIONS}
