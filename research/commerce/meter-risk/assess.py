"""Meter sensitivity on a fixed synthetic challenge. No production action or private records."""
from __future__ import annotations

import csv
from dataclasses import dataclass, replace
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "nv-environment"
PINS = {
    "sites.csv": "0e7e404e4a0587a51fffe055d4c6a3ab23eacaf1b519ea5f38293c8d35256686",
    "parameters.json": "b9a5e839024a7542ccbd6f0c9bcd147bed5231ffe21bb6ff2c8e9147c8fad2d3",
    "results.json": "4b15a787a9b2b341818ed7f38138d1f176ba68ae06a24457bd0bef33752140f9",
    "study.py": "bd0aed7ec54c6b9da6742ecc22395b7f35bd328dc9a83f5418c2cb18f8dd6a62",
}

# All gains, delay prices and the number of distinct interventions are scenarios.
# They are never inputs to the physical test.
DAY_USD = 50
ACTION_USD = 250
ONE = Fraction(1)
PERCENTAGES = ("80", "90", "95", "100", "100.025", "100.026", "100.75", "101", "105", "110")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def read(name):
    raw = (SOURCE / name).read_bytes()
    need(sha256(raw).hexdigest() == PINS[name], "Changed reference " + name)
    return raw.decode("utf-8")


@dataclass(frozen=True)
class Evidence:
    claimed: int
    count: int | None
    status: str
    meter: int | None = None
    error: int | None = None
    aux: int | None = None
    other: int | None = None
    hours: int | None = None
    watts: int | None = None


def admitted(r, channel):
    quality = r[channel + "_quality"]
    x = Evidence(r["devices_claimed"], r["documented_count"], quality)
    if quality != "admitted":
        return x
    return replace(x, meter=r["meter_kwh"], error=r["error_kwh"], hours=r["hours"],
                   aux=r[channel + "_aux_max"], other=r[channel + "_other_min"], watts=r["minimum_w"])


def data():
    records = {}
    for q in csv.DictReader(read("sites.csv").splitlines()):
        records[q["id"]] = {k: int(v) if v.isdigit() else (v or None) for k, v in q.items()}
    packets = {c: {i: admitted(r, c) for i, r in records.items()} for c in "CD"}
    # Hold these labels outside the mathematical test and the eligibility calculation.
    truth = {i for i, r in records.items() if r["truth_active"] < r["devices_claimed"]}
    labor = json.loads(read("parameters.json"))["labor_assumptions"]
    return packets, truth, labor


def limits(x):
    """Return the upper available Wh and minimum required Wh, or no conclusion."""
    if x.status != "admitted" or None in (x.meter, x.error, x.other, x.aux) or not x.watts or not x.hours:
        return None
    upper = 1000 * (x.meter + x.error + x.aux - x.other)
    required = x.claimed * x.hours * x.watts
    return upper, required


def challenge(x, scale=ONE):
    bound = limits(x)
    return bool(bound and bound[0] * scale.denominator < bound[1] * scale.numerator)


def flags(packet, scale):
    direct = {i for i, x in packet.items() if x.count is not None and x.count < x.claimed}
    metered = {i for i, x in packet.items() if challenge(x, scale)}
    return direct, metered


def account(packet, requests, scale, labor):
    direct, metered = flags(packet, scale)
    extra = metered - direct
    minutes = ((len(packet) - requests) * labor["minutes_per_site_C"]
               + requests * labor["minutes_per_site_D"]
               + len(extra) * labor["extra_review_minutes"])
    cost = Fraction(minutes * labor["usd_per_hour"], 60)
    need(cost.denominator == 1, "cost precision")
    return {"challenged": sorted(direct | metered), "bothCountAndMeter": sorted(direct & metered),
            "energyOnly": sorted(extra), "minutes": minutes, "laborUSD": int(cost),
            "caseDays": labor["delay_days_if_new_exception"] * len(extra)}


def score(state, truth):
    hits = set(state["challenged"])
    return dict(state, correct=len(hits & truth), false=sorted(hits - truth),
                missed=sorted(truth - hits))


def compare(packets, scale, labor, requests=None):
    """Compare alternatives. Both start with the same counts. No scoring labels here."""
    first = packets["C"]
    requests = set(first) if requests is None else requests
    next_view = {i: packets["D"][i] if i in requests else x for i, x in first.items()}
    c = account(first, 0, scale, labor)
    d = account(next_view, len(requests), scale, labor)
    added = set(d["challenged"]) - set(c["challenged"])
    need(set(c["challenged"]) <= set(d["challenged"]), "non-nested flags require separate lost actions")
    # Do not credit a coincidental hit that fails a rerun on warranted minima.
    defensible = added & (set.union(*flags(next_view, ONE)) - set.union(*flags(first, ONE)))
    days = d["caseDays"] - c["caseDays"]
    delta = d["laborUSD"] - c["laborUSD"]
    total = delta + days * DAY_USD
    n = len(defensible)
    marginal = {
        "requests": len(requests), "new": sorted(added), "surviveRecheck": sorted(defensible),
        "laborUSD": delta, "caseDays": days, "costWithDelayUSD": total,
        "minimumWholeCentsEachForGainIfAllDistinct": (100 * total // n + 1) if n else None,
        "netUSDByUsefulDecisionCountStartingAtZero": [i * ACTION_USD - total for i in range(n + 1)]}
    return c, d, marginal


def focused(first):
    """Post hoc comparator, selected from C alone. No D readings or truth labels."""
    return {i for i, x in first.items() if x.status == "copied"
            or (x.status == "admitted" and x.aux is None)}


def trial(packets, truth, labor, scale):
    c, d, marginal = compare(packets, scale, labor)
    _, selected, delta = compare(packets, scale, labor, focused(packets["C"]))
    return {"scale": str(scale), "C": score(c, truth), "D": score(d, truth),
            "DminusC": dict(marginal, extraFalse=sorted(set(marginal["new"]) - truth)),
            "focused": score(selected, truth),
            "focusedMinusC": dict(delta, extraFalse=sorted(set(delta["new"]) - truth))}


def upgrades(packets):
    return sorted(i for i in packets["C"] if packets["C"][i] != packets["D"][i])


def subsets(packets, labor, scale):
    """Pay for attempting the network on all sites. Only some information arrives."""
    changed = upgrades(packets)
    output = []
    for n in range(len(changed) + 1):
        for received in combinations(changed, n):
            d = {i: packets["D"][i] if i in received else x for i, x in packets["C"].items()}
            _, _, delta = compare({"C": packets["C"], "D": d}, scale, labor)
            output.append({"received": list(received), "new": delta["new"],
                           "validated": delta["surviveRecheck"], "costUSD": delta["costWithDelayUSD"],
                           "bestCaseNetUSD": delta["netUSDByUsefulDecisionCountStartingAtZero"][-1]})
    return output


def boundaries(packets, truth):
    rows, scales = {}, {}
    for channel, packet in packets.items():
        rows[channel], scales[channel] = {}, {}
        for key, x in packet.items():
            bound = limits(x)
            if bound is None:
                rows[channel][key] = x.status if x.status != "admitted" else (
                    "unknown-feed" if x.aux is None else "unknown-floor")
                continue
            upper, required = bound
            scales[channel][key] = Fraction(upper, required)
            rows[channel][key] = dict(upperWh=upper, requiredWh=required,
                                      thresholdPercent=str(scales[channel][key] * 100))
    extra = flags(packets["D"], ONE)[1] - flags(packets["C"], ONE)[1]
    minimum_extra = max(scales["D"][k] for k in extra)
    first_false = min(v for k, v in scales["D"].items() if k not in truth)
    return {"byCase": rows, "allThreeRequireScaleAbove": str(minimum_extra),
            "firstFalseAbove": str(first_false),
            "allThreeRequireOverstatementCapBelow": str(ONE / minimum_extra - 1)}


def circularity(x):
    """E05: compare a measured lower bound to a residual generated from an assumed count."""
    assumed = 650
    need(x.hours * x.watts % 1000 == 0, "fractional kWh in residual")
    deduction = x.meter - assumed * x.hours * x.watts // 1000
    need(deduction == x.other, "residual did not match")
    worlds = []
    for actual in (640, 800):
        unrelated = x.meter - actual * x.hours * x.watts // 1000
        worlds.append({"devices": actual, "actualOtherKWh": unrelated,
                       "warrantedFloorPossible": unrelated >= x.other,
                       "claimTrue": actual >= x.claimed})
    # If the claimed count itself is used in the residual, no tension can ever be found.
    from_claim = x.meter - x.claimed * x.hours * x.watts // 1000
    return {"site": "E05", "assumedDevices": assumed, "worlds": worlds,
            "observedGridKWh": x.meter, "deductionFromAssumedKWh": deduction,
            "improperChallengeIfAccepted": challenge(replace(x, other=deduction)),
            "deductionFromClaimKWh": from_claim,
            "improperChallengeFromClaim": challenge(replace(x, other=from_claim)),
            "challengeWithoutIndependentDeduction": challenge(replace(x, other=0))}


def report():
    packets, truth, labor = data()
    need(len(truth) == 8 and len(packets["D"]) == 16, "challenge mix")
    return {
        "version": "meter-risk/1", "inputsSHA256": PINS,
        "scope": "Fixed synthetic claims. Questions only. No legal outcomes, prices or observed savings.",
        "labor": labor, "illustrationsUSD": dict(caseDay=DAY_USD, oneUsefulAction=ACTION_USD),
        "baselineCountOnly": sorted(flags(packets["C"], ONE)[0]),
        "changedInformation": upgrades(packets), "focusedRequests": sorted(focused(packets["C"])),
        "boundaries": boundaries(packets, truth),
        "fixedTruth": {pct: trial(packets, truth, labor, Fraction(pct) / 100) for pct in PERCENTAGES},
        "safeFloorByMaximumOverstatementPct": {
            str(pct): trial(packets, truth, labor, Fraction(100, 100 + pct)) for pct in (5, 6)},
        "partialAccess": {str(pct): subsets(packets, labor, Fraction(pct, 100)) for pct in (100, 101)},
        "circularity": circularity(packets["D"]["E05"])}


def encode(result):
    return json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


if __name__ == "__main__":
    print(encode(report()), end="")
