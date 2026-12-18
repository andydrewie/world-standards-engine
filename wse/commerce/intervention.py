"""Prospective test on fictional commitments. No real order or historical WSE use is asserted.

Compare explicitly supplied information sets. An institution already holding evidence gets to
use it in the conventional review. Never credit software for making an observation available.
The trial agreement predates this implementation. See research/commerce/record/nv-trial.md.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import date
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

from . import kernel
from .wire import MAX_BYTES, canonical, clean, day, exact, integer, need, sha, token, unique


VERSION = "commitment-trial/1"
ACTORS = ("exporter", "supplier", "distributor", "financier", "regulator", "observer")
CONDITIONS = {
    "A": ("public", "local"),
    "B": ("public",),
    "C": ("public", "local", "shared"),
    "D": ("public", "local", "shared", "network"),
}
PARTIES = ("buyer", "billedTo", "beneficialOwner", "recipient", "owner", "operator", "user", "beneficiary")
TERMS = (*PARTIES, "serial", "site", "use")
SCALARS = {"permission": ("granted", "denied"), "restriction": ("clear", "barred"),
           "alert": ("reported", "resolved"), "operating": ("tension", "consistent"),
           "watch": ("change", "stable")}
KEYS = (*TERMS, *SCALARS)
PACKET = ("version", "id", "revision", "proposal", "commitMinor", "releasedMinor",
          "recoverableMinor", "riskLimitMinor", "lastChangeOn", "optionThrough", "events")
EVENT = ("id", "channel", "readers", "source", "roots", "known", "from", "through", "revoked",
         "revision", "key", "kind", "value")


def _distinct(values, name, minimum, cap):
    need(type(values) is list and minimum <= len(values) <= cap, f"invalid {name} list")
    for value in values:
        token(value, name)
    need(len(set(values)) == len(values), f"duplicate {name}")


def validate(packet):
    """Input is a custodial bundle already legally available to the offline experiment."""
    clean(packet)
    need(len(canonical(packet)) <= MAX_BYTES, "trial packet too large")
    exact(packet, PACKET, "trial")
    need(packet["version"] == VERSION, "trial version required")
    token(packet["id"], "trial id")
    integer(packet["revision"], "revision", 1, 1_000_000)
    day(packet["lastChangeOn"])
    if packet["optionThrough"] is not None:
        day(packet["optionThrough"])
    exact(packet["proposal"], TERMS, "trial proposal")
    for key, value in packet["proposal"].items():
        if value is not None:
            token(value, key)
    cost = integer(packet["commitMinor"], "total commitment", 1)
    integer(packet["releasedMinor"], "released", 0, cost)
    if packet["recoverableMinor"] is not None:
        integer(packet["recoverableMinor"], "assumed recovery", 0, cost)
    if packet["riskLimitMinor"] is not None:
        integer(packet["riskLimitMinor"], "risk limit")
    for e in unique(packet["events"], "trial event", 256).values():
        exact(e, EVENT, "trial event")
        need(e["channel"] in CONDITIONS["D"], "unknown channel")
        _distinct(e["readers"], "readers", 0, len(ACTORS))
        need(set(e["readers"]).issubset(ACTORS), "unknown grant")
        token(e["source"], "source")
        _distinct(e["roots"], "roots", 1, 16)
        day(e["known"])
        need(day(e["from"]) <= day(e["through"]), "invalid effective window")
        if e["revoked"] is not None:
            need(day(e["revoked"]) >= e["known"], "premature withdrawal")
        lo, hi = (0, 0) if e["channel"] == "public" else (1, 1_000_000)
        integer(e["revision"], "event revision", lo, hi)
        key = e["key"]
        need(key in KEYS and e["kind"] in ("statement", "independent"), "unknown trial record")
        if key in TERMS:
            token(e["value"], key)
        else:
            need(e["value"] in SCALARS[key], "invalid trial observation")
    return packet


def _project(record, as_of, actor, condition):
    if record["known"] > as_of or record["channel"] not in CONDITIONS[condition]:
        return None
    if record["channel"] != "public" and (actor == "observer" or actor not in record["readers"]):
        return None
    # The point-in-time view carries neither the identities of other reviewers
    # nor a future correction nor the existence of a prohibited observation.
    visible = {k: v for k, v in record.items() if k not in {"readers", "revoked", "roots"}}
    visible["roots"] = sorted(record["roots"])
    revocation = record["revoked"]
    visible["revoked"] = revocation if revocation and revocation <= as_of else None
    return visible


@lru_cache(maxsize=1024)
def _windows(anchors, as_of):
    return kernel.currency([dict(recordedOn=k, validFrom=start, validThrough=end, withdrawnOn=lost)
                            for k, start, end, lost in anchors], as_of, as_of)


def _visible(packet, as_of, actor, condition):
    rows = []
    for record in packet["events"]:
        row = _project(record, as_of, actor, condition)
        if row is not None:
            rows.append(row)
    rows.sort(key=lambda e: e["id"])
    statuses = _windows(tuple((r["known"], r["from"], r["through"], r["revoked"]) for r in rows), as_of)
    for row, status in zip(rows, statuses, strict=True):
        if status == "current":
            if row["channel"] != "public" and row["revision"] != packet["revision"]:
                status = "other-revision"
            elif row["channel"] == "public" and row["key"] in TERMS:
                status = "general-only"
        row["status"] = status
    return rows


def _roots(row):
    return {row["source"], *row["roots"]}


def _parties(key, target, records):
    definitions = [r for r in records if r["kind"] == "statement"]
    observations = [r for r in records if r["kind"] == "independent"]
    values = {r["value"] for r in observations}
    if len(values) > 1 or (target is not None and values - {target}):
        return "block", "independent-contradiction", []
    if target is None:
        return "open", "proposed-value-unknown", []
    if any(d["value"] != target for d in definitions):
        return "open", "opposed-statement", []
    if not definitions or not observations:
        return "open", ("missing-statement" if observations else
                        "missing-observation" if definitions else "no-particular-evidence"), []
    for statement in definitions:
        for record in observations:
            if _roots(statement).isdisjoint(_roots(record)):
                return "supported", "scoped-pair", [statement["id"], record["id"]]
    return "open", "dependent-sources", []


def _permission(key, records, refresh):
    ok, stop = SCALARS[key]
    adverse = [r["id"] for r in records if r["value"] == stop and (
        r["channel"] != "public" or (key == "restriction" and r["kind"] == "independent"))]
    if adverse:
        return "block", "adverse-direction", adverse
    grants = [r for r in records if r["value"] == ok and r["channel"] != "public"
              and r["kind"] == "independent"]
    fresh = [r["id"] for r in grants if not refresh or r["known"] >= refresh]
    if fresh:
        return "supported", "reviewed-after-change" if refresh else "reviewed", fresh
    return "open", "stale-after-change" if grants else "specific-review-missing", []


@lru_cache(maxsize=256)
def _route(states):
    # Fresh checks only. No execution or prior authorization can be supplied.
    route, flags = kernel.route([{"state": state} for state in states], False)
    return route, tuple(flags.items())


def _digest():
    paths = [Path(__file__).with_name(f + ".py") for f in ("kernel", "wire", "intervention")]
    return sha({p.name: sha256(p.read_bytes()).hexdigest() for p in paths})


def assess(packet, as_of, actor, condition):
    """Internal view. The projection is a research fixture, not credential authentication."""
    validate(packet)
    need(day(as_of) >= packet["lastChangeOn"], "proposal revision not yet known")
    need(actor in ACTORS and isinstance(condition, str) and condition in CONDITIONS, "bad review context")
    kernel.attested_sources()
    visible = _visible(packet, as_of, actor, condition)
    by_key = {k: [e for e in visible if e["status"] == "current" and e["key"] == k] for k in KEYS}
    live_change = [r for r in by_key["watch"] if r["value"] == "change"]
    refresh = max((max(r["from"], r["known"]) for r in live_change), default=None)
    checks = []

    def add(name, state, reason, used, also=()):
        related = by_key.get(name, []) + list(also)
        checks.append(dict(id=name, state=state, reason=reason, used=sorted(used),
                           considered=sorted(r["id"] for r in related)))

    for k in TERMS:
        add(k, *_parties(k, packet["proposal"][k], by_key[k]))
    for k in ("permission", "restriction"):
        add(k, *_permission(k, by_key[k], refresh), also=live_change)
    for k, flag in (("alert", "reported"), ("operating", "tension")):
        flags = [r["id"] for r in by_key[k] if r["value"] == flag]
        add(k, "open" if flags else "outside", "review-signal" if flags else "no-active-signal", flags)
    cost, recovery, limit = (packet[k] for k in ("commitMinor", "recoverableMinor", "riskLimitMinor"))
    exposure = None if recovery is None else cost - recovery
    exposure_state = ("open" if exposure is None or limit is None else
                      "block" if exposure > limit else "supported")
    add("exposure", exposure_state, {"open": "assumptions-missing", "block": "above-risk-cap",
                                      "supported": "within-risk-cap"}[exposure_state], [])
    deadline = packet["optionThrough"]
    option = "unknown" if deadline is None else "elapsed" if as_of > deadline else "available"
    route, gates = _route(tuple(c["state"] for c in checks))
    need(not any(v for _, v in gates), "unexpected authority")
    record = {
        "version": VERSION, "id": packet["id"], "asOf": as_of, "actor": actor, "condition": condition,
        "scope": {k: deepcopy(v) for k, v in packet.items() if k not in ("events", "id", "version")},
        "visible": [r["id"] for r in visible], "events": visible, "checks": checks,
        "blocking": [x["id"] for x in checks if x["state"] == "block"],
        "open": [x["id"] for x in checks if x["state"] == "open"],
        "refreshFrom": refresh, "exposureMinor": exposure, "option": option,
        "daysToOption": None if not deadline else (date.fromisoformat(deadline) - date.fromisoformat(as_of)).days,
        "roomMinor": None if exposure is None or limit is None else limit - exposure,
        "unreleasedMinor": cost - packet["releasedMinor"],
        "handoff": route, "permissions": dict(approve=False, authorize=False, execute=False, release=False),
        "sourceDigest": _digest(), "kernelLock": kernel.PIN,
        "limits": "Conditional experiment for one lot. The reviewer must verify the records, access rights and law. "
                  "This file contains permitted internal observations and is unsuitable for onward disclosure.",
    }
    record["digest"] = sha(record)
    return record
