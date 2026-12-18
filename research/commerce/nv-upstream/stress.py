"""Stress early private reliance in the fictional booking test.

The review functions see a file and a clock, never a history type or audit truth.
No transactions, deployment, legal classification or proof of source truth.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

import options

HERE = Path(__file__).resolve().parent
PIN = "78257b3eececd350355716695cc0a9ce51d404656769940dbe5d1546360842a4"


@dataclass(frozen=True)
class Finding:
    line: int
    revision: int
    adverse: bool
    dependencies: frozenset[str]


@dataclass(frozen=True)
class Letter:
    line: int
    slot: int
    revision: int
    issuer: str
    ceiling: int
    effective: int
    through: int
    signed: int
    original_cutoff: int


@dataclass(frozen=True)
class File:
    current_revision: int
    booking: tuple[int, ...]
    latest_cutoff: tuple[int, ...]
    owner: str
    amount: int
    findings: tuple[Finding, ...]
    letters: tuple[Letter, ...]


def snapshot(spec, world, hq, rights, day):
    """Create a visible file as of day 0 or 2, using the stipulated histories."""
    covered, booking, offered = world
    answers = []
    for line in (1, 2):
        if hq == "withheld":
            continue
        for j in (0, 1):
            wrong = hq in ("old-entity", "common-wrong", "independent-wrong") or (hq == "conflict" and j == 0)
            roots = {"attestor-" + str(j)}
            if hq in ("common-correct", "common-wrong"):
                roots.add("shared-register")
            answers.append(Finding(line, 1 if hq == "old-entity" else 2,
                                   (line in covered) != wrong, frozenset(roots)))
    original = tuple(spec["slotDeadlines"])
    current = (-1,) * 4 if rights == "updated-cutoff" else original
    letters = []
    for slot in sorted(offered):
        if rights == "withheld":
            continue
        line = booking.index(slot)
        delayed = rights == "delayed-mandate"
        letters.append(Letter(
            3-line if rights == "reassigned" else line, slot, 1 if rights == "reassigned" else 2,
            "affiliate" if rights == "sister-company" else "supplier",
            30000 if rights == "limited" else 60000,
            2 if delayed else -10, -1 if rights == "revoked" else 10,
            2 if delayed and day >= 2 else 0, original[slot],
        ))
    return File(2, booking, current, "supplier", spec["creditPerTimelyOffer"],
                tuple(answers), tuple(letters))


def assess(file, policy):
    # Counsel has already resolved L1 and L4. Additional HQ evidence concerns L2/L3.
    decision = [True, None, None, False]
    for line in (1, 2):
        entries = [e for e in file.findings if e.line == line]
        if not entries:
            continue
        if policy == "face":
            decision[line] = entries[0].adverse
            continue
        current = [e for e in entries if e.revision == file.current_revision]
        if len({e.adverse for e in current}) != 1:
            continue
        if policy == "separate" and not any(
            a.dependencies.isdisjoint(b.dependencies) for a, b in combinations(current, 2)
        ):
            continue
        decision[line] = current[0].adverse
    return tuple(decision)


def proposals(file, policy, decision, day):
    for letter in file.letters:
        if letter.signed != day or day > letter.original_cutoff or decision[letter.line] is not True:
            continue
        if policy == "face":
            if day == 0:
                yield letter
            continue
        if (file.current_revision == letter.revision and file.booking[letter.line] == letter.slot
                and day <= file.latest_cutoff[letter.slot] and letter.issuer == file.owner
                and letter.effective <= letter.signed <= letter.through and file.amount <= letter.ceiling):
            yield letter


def score(spec, world, rights, decisions, requests):
    """Ex-post audit. Even undisclosed adverse states now affect realizability."""
    target, mapping, offered = world
    expired = rights in ("updated-cutoff", "unseen-withdrawal")
    ordinary = {
        slot for slot in offered if mapping.index(slot) in target
        and spec["slotDeadlines"][slot] >= 5 and not expired
    }
    realized = {
        r.slot for r in requests if r.slot in offered and r.line in target and mapping[r.line] == r.slot
        and r.signed <= spec["slotDeadlines"][r.slot] and
        (rights == "ready" or (rights == "delayed-mandate" and r.signed == 2))
    }
    # +5 independent recovery, no further rights assumed from inaccurate requests.
    return (
        sum(decisions[i] is False for i in target),
        sum(x is True and i not in target for i, x in enumerate(decisions)),
        sum(x is None for x in decisions),
        sum(x is None and i not in target for i, x in enumerate(decisions)),
        len(requests), len(requests)-len(realized), len(realized), len(ordinary), len(realized | ordinary),
    )


FIELDS = ("missed", "falseAdverse", "open", "unnecessaryOpen", "earlyRequests", "invalidEarly",
          "earlyHonored", "ordinaryOnly", "withOrdinaryFallback")


def check(stress, table, matches):
    expect = stress["expect"]
    need = options.require
    need(len(table) == expect["cells"], "cell count")
    need(all(x == expect["indistinguishablePairs"] for x in matches.values()), "paired files")
    for (hq, rights, policy), r in table.items():
        need(r["invalidEarly"] + r["earlyHonored"] == r["earlyRequests"], "request counts")
        need(r["ordinaryOnly"] <= r["withOrdinaryFallback"], "free fallback")
        if hq == "ready":
            if rights == "ready":
                need(r["earlyHonored"] == expect["readyEarly"] and
                     r["ordinaryOnly"] == expect["readyFallback"], "timing bridge")
            if rights == "delayed-mandate" and policy != "face":
                need(r["earlyHonored"] == expect["delayEarly"], "new signature")
            if rights == "unseen-withdrawal":
                need(r["invalidEarly"] == expect["readyEarly"] and r["withOrdinaryFallback"] == 0,
                     "concealed withdrawal")
        if policy != "face" and rights not in ("ready", "unseen-withdrawal", "delayed-mandate"):
            need(r["earlyRequests"] == 0, "visible supplier defect")
        if policy == "separate":
            if hq == "independent-wrong":
                need(r["missed"] == r["falseAdverse"] == 288, "unobservable HQ defect")
            else:
                need(r["missed"] == r["falseAdverse"] == 0, "observable HQ defect")


def run():
    payload = (HERE / "stress-design.json").read_bytes()
    options.require(sha256(payload).hexdigest() == PIN, "stress design")
    stress = json.loads(payload)
    options.require(stress["parent"] == options.PIN, "stress parent")
    spec = options.read()
    worlds = list(options.occasions(spec))
    matches = Counter({"oppositeHeadquarters": 0, "withdrawnRights": 0})
    for world in worlds:
        covered, mapping, offers = world
        different = ({0, 1 if 1 not in covered else 2}, mapping, offers)
        visible = snapshot(spec, world, "ready", "ready", 0)
        matches["oppositeHeadquarters"] += visible == snapshot(spec, different, "independent-wrong", "ready", 0)
        matches["withdrawnRights"] += visible == snapshot(spec, world, "ready", "unseen-withdrawal", 0)

    table = {}
    for hq, rights in product(stress["headquarters"], stress["reservation"]):
        counters = {p: Counter() for p in stress["policies"]}
        for world in worlds:
            early = snapshot(spec, world, hq, rights, 0)
            later = snapshot(spec, world, hq, rights, 2)
            for policy, counts in counters.items():
                decisions = assess(early, policy)
                requests = list(proposals(early, policy, decisions, 0))
                requests.extend(proposals(later, policy, decisions, 2))
                counts.update(dict(zip(FIELDS, score(spec, world, rights, decisions, requests), strict=True)))
        for name in counters:
            table[(hq, rights, name)] = dict(counters[name])
    check(stress, table, matches)
    return {"version": "upstream-reliance-results/1", "design": PIN, "worldsPerCell": len(worlds),
            "identicalDayZeroFiles": dict(matches), "permission": False,
            "columns": ["headquarters", "reservation", "policy", *FIELDS],
            "cells": [[*k, *(v[name] for name in FIELDS)] for k, v in table.items()]}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, ensure_ascii=False))
