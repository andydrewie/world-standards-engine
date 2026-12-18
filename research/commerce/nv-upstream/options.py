"""Fictional upstream capacity options and the timing of a separate export review.

Enumerates all worlds. No clearance, export decision, monetary execution or trained
model. These are research comparators, not inputs to WSE's merchant evaluator.
"""
from __future__ import annotations

from collections import Counter
from datetime import date, timedelta
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIN = "e75975f00ec5d8fa40a8335fe64fe534d1eba09770212cb15f0d1bda66582543"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read():
    b = (HERE / "design.json").read_bytes()
    require(sha256(b).hexdigest() == PIN, "changed experiment")
    return json.loads(b)


def occasions(spec):
    # 0 and 3 are resolved in the firm file, 1 and 2 need a headquarters finding.
    for second, mapping, available in product((1, 2), permutations(range(4)), combinations(range(4), 2)):
        yield {0, second}, mapping, frozenset(available)


def examine(spec, scenario, world, mode):
    covered, mapping, available = world
    deadlines = spec["slotDeadlines"]
    review = spec["schedule"]
    decisions = [0, scenario["hq"], scenario["hq"], 0]
    late = {i for i, day in enumerate(decisions) if day > review}
    adverse = covered - late
    considered = adverse | late
    recovered = set()
    for order in covered:
        slot = mapping[order]
        day = max(decisions[order], scenario["offer"])
        deadline = deadlines[slot]
        if mode == "closed":
            deadline = -1
        if mode == "free-preservation":
            day = 0
        if slot in available and day <= deadline:
            recovered.add(slot)
    return dict(
        correctStops=len(adverse), pending=len(late), missed=len(covered - considered),
        falseAdverse=len(adverse - covered), unnecessaryDeferrals=len(late - covered),
        lineDays=sum(decisions[i] - review for i in late - covered),
        creditCount=len(recovered),
        credits=spec["creditPerTimelyOffer"] * len(recovered),
        residual=spec["grossPerAffected"] * len(covered) - spec["creditPerTimelyOffer"] * len(recovered),
    )


def spreadsheet(spec, scenario, world, mode):
    # Slot-first independent formulation. Each row is a reservation, its order
    # lookup, an attested offer and an absolute closing date.
    targets, order_map, offered = world
    zero = date.fromisoformat(spec["date"])
    credit = 0
    for n, expiry in enumerate(spec["slotDeadlines"]):
        who = order_map.index(n)
        if who not in targets or n not in offered or mode == "closed":
            continue
        headquarters = zero if who == 0 else zero + timedelta(days=scenario["hq"])
        letter = zero + timedelta(days=scenario["offer"])
        timely = max(headquarters, letter) <= zero + timedelta(days=expiry)
        if (expiry >= 0 if mode == "free-preservation" else timely):
            credit += spec["creditPerTimelyOffer"]
    return credit


def summary(spec, worlds, scenario, mode):
    stats = Counter()
    hist = Counter()
    for world in worlds:
        trial = examine(spec, scenario, world, mode)
        require(trial["credits"] == spreadsheet(spec, scenario, world, mode), "spreadsheet disagreement")
        stats.update(trial)
        hist[str(trial["creditCount"])] += 1
    n = len(worlds)
    # Keep all total event counts. The only weights here are equal enumerations.
    summary = dict(totals=dict(stats), worldsByCredits=dict(hist))
    for k in ("lineDays", "residual", "credits"):
        require(stats[k] % n == 0, "noninteger design mean")
        summary[k + "PerWorld"] = stats[k] // n
    if "preparation" in scenario:
        summary.update(preparation=scenario["preparation"], conditional=scenario["conditional"],
                       shockBenefit=summary["creditsPerWorld"] - scenario["conditional"] -
                       summary["lineDaysPerWorld"] * spec["clearLineDayCost"])
    return summary


def bound(spec, worlds):
    # Even a generous unlabelled capacity oracle knows that exactly two of
    # four slots are attached to affected demand. Can it identify which?
    possible = {tuple(sorted(mapping[i] for i in target)) for target, mapping, _ in worlds}
    witnesses = []
    for size in range(5):
        for chosen in combinations(range(4), size):
            deficits = [(len(set(pair) - set(chosen)), len(set(chosen) - set(pair))) for pair in possible]
            witnesses.append(dict(marked=list(chosen), maximumMiss=max(x for x, _ in deficits),
                                  maximumExtra=max(y for _, y in deficits)))
    return dict(possible=[list(pair) for pair in sorted(possible)], rules=witnesses)


def run():
    spec = read()
    worlds = list(occasions(spec))
    zero = date.fromisoformat(spec["date"])
    event = date.fromisoformat(spec["public"])
    expected = spec["expect"]
    require(len(worlds) == expected["worlds"], "changed denominator")
    report = {
        "version": "upstream-options-results/1", "specification": PIN, "worlds": len(worlds),
        "lineReviews": 4 * len(worlds), "affected": 2 * len(worlds),
        "observerAlertDay": (event - zero).days,
        "observerMissedWindowDays": (event - zero).days - spec["schedule"],
        "slotDates": [(zero + timedelta(days=x)).isoformat() for x in spec["slotDeadlines"]],
        "anonymousBound": bound(spec, worlds),
    }
    require(len(report["anonymousBound"]["possible"]) == expected["anonymousCoveredSets"], "symmetry")
    for mode in ("main", "free-preservation", "closed"):
        report[mode] = {}
        for name, scenario in spec["scenarios"].items():
            report[mode][name] = summary(spec, worlds, scenario, mode)
        scores = report[mode]
        for label in ("C", "D"):
            require(scores[label]["totals"] == scores["same-"+label+"-spreadsheet"]["totals"],
                    "matched-time control failed")
    main = report["main"]
    require(main["A"] == main["A-plus-public"], "public link changed evidence")
    require(main["A"]["totals"] == main["D-neither"]["totals"], "fallback changed")
    for key in ("A", "C", "D"):
        require(main[key]["totals"]["creditCount"] == expected[key], "unexpected " + key)
        require(report["free-preservation"][key]["totals"]["creditCount"] == expected["ceiling"], "option")
        require(report["closed"][key]["totals"]["creditCount"] == 0, "closed slots")
    comparisons = []
    for a,b in (("A","C"), ("A","D"), ("C","D")):
        fixed = main[b]["preparation"] - main[a]["preparation"]
        per_shock = main[b]["shockBenefit"] - main[a]["shockBenefit"]
        counts = Counter()
        for world in worlds:
            x, y = [examine(spec, spec["scenarios"][k], world, "main") for k in (a,b)]
            counts[str(y["creditCount"] - x["creditCount"])] += 1
        comparisons.append(dict(base=a, change=b, incrementalPreparation=fixed,
                                incrementalConditional=per_shock, breakEven=str(Fraction(fixed, per_shock)),
                                worldsByAdditionalCredits=dict(counts)))
    report["comparisons"] = comparisons
    report["AtoCInteraction"] = (main["C"]["creditsPerWorld"] - main["A-faster-offer"]["creditsPerWorld"]
                                   - main["A-faster-hq"]["creditsPerWorld"] + main["A"]["creditsPerWorld"])
    report["permission"] = False
    return report


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, ensure_ascii=False, sort_keys=True))
