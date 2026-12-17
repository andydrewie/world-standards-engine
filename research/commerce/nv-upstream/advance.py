"""Earliest fictional reservation only. Post-inspection sensitivity, no legal forecast."""
from __future__ import annotations

from collections import Counter
from datetime import date, timedelta
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import options

HERE = Path(__file__).resolve().parent
PIN = "0833c692052fb70d51f9b27ca063f4e69f6c0ef6ab12e9dee866f4023de56b51"


def prepare(strategy, line, watch, room, work, wait, answer):
    """A staged plan with no access to the eventual event or coverage."""
    if strategy == "public" or work > room:
        return False, False
    if strategy == "calendar":
        return False, True
    if strategy == "selective" and line not in watch:
        return False, False
    if work + wait > room:
        return False, False
    return True, answer()


def outcomes(spec, study, worlds, strategy, watch, room, work, wait):
    total = Counter()
    for target, booking, offered in worlds:
        line = booking.index(0)
        ask, paid = prepare(strategy, line, watch, room, work, wait, lambda: 0 in offered)
        eligible = line in target and 0 in offered
        gained = paid and eligible
        total.update(queries=int(ask), dossiers=int(paid), nonproductiveDossiers=int(paid and not gained),
                     credits=int(gained), missedCredits=int(eligible and not gained))
    n = len(worlds)
    cost = Fraction(study["precheck"]*total["queries"] + study["dossier"]*total["dossiers"], n)
    value = Fraction(spec["creditPerTimelyOffer"]*total["credits"], n)
    result = dict(total)
    result.update(costPerWorld=str(cost), grossIfShockPerWorld=str(value),
                  breakEvenIfApplicable=str(cost/value) if value else None)
    return result


def run():
    payload = (HERE / "advance-design.json").read_bytes()
    options.require(sha256(payload).hexdigest() == PIN, "advance design")
    study = json.loads(payload)
    options.require(study["parent"] == options.PIN, "advance parent")
    spec = options.read()
    worlds = list(options.occasions(spec))
    ledger = json.loads((HERE / "sources.json").read_bytes())["sources"]
    today = date.fromisoformat(spec["date"])
    cutoff = today + timedelta(days=spec["slotDeadlines"][0])
    extension = today + timedelta(days=spec["scenarios"]["A"]["offer"])
    anchors = {key: spec["date"] if key == "company-notice" else ledger[key]["known"]
               for key in study["anchors"]}
    windows = {k: (cutoff - date.fromisoformat(v)).days for k, v in anchors.items()}
    expect = study["expect"]
    options.require(list(windows.values()) == expect["days"], "historical availability")
    policies = {k: (k, ()) for k in study["strategies"] if k != "selective"}
    pairs = tuple(combinations(range(4), 2))
    options.require(len(pairs) == expect["lists"], "watchlists")
    for a,b in pairs:
        policies[f"watch-L{a+1}-L{b+1}"] = ("selective", (a,b))

    results = {name: outcomes(spec, study, worlds, action, watch, 67, 60, 2)
               for name, (action, watch) in policies.items()}
    blank = results["public"]
    options.require(results["calendar"]["dossiers"] == expect["allDossiers"] and
                    results["precheck"]["dossiers"] == expect["conditionalDossiers"], "precheck workload")
    options.require(results["calendar"]["credits"] == results["precheck"]["credits"] ==
                    expect["possibleCredits"], "eligible slots")
    grid = []
    for key, room in windows.items():
        for work in study["workDaysCalendar"]:
            for wait in study["precheckDays"]:
                open_work = work <= room
                open_check = work + wait <= room
                for name,(action, watch) in policies.items():
                    result = outcomes(spec, study, worlds, action, watch, room, work, wait)
                    valid = open_work if action == "calendar" else open_check
                    options.require(result == (results[name] if valid else blank), "window shape")
                grid.append([key, work, wait, open_work, open_check])
    return {
        "version": "upstream-advance-results/1", "design": PIN, "permission": False,
        "worldsPerPolicy": len(worlds), "anchors": anchors, "availableCalendarDays": windows,
        "cutoff": cutoff.isoformat(), "extension": extension.isoformat(),
        "policiesIfTimely": results,
        "timingColumns": ["anchor", "calendarWork", "additionalPrecheckWait", "calendarFeasible", "precheckFeasible"],
        "timing": grid,
        "whenInfeasible": "Use public row, no spending or request by this strategy. Calendar alternative can still be feasible.",
        "ifNoRight": "Zero gross benefit. Any spent diligence cost remains lost.",
        "ifNoShock": "Zero gross benefit. Every requested dossier is nonproductive.",
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, ensure_ascii=False))
