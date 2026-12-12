"""Supplemental EIA probes, kept separate from the independent release challenge.

Run the complete frozen matrix with WSE_ENV_FULL=1. The default covers every pair
of response states in both directions, shared outcomes and all corruptions.
"""
from collections import Counter
from copy import deepcopy
from datetime import date
import hashlib
from itertools import product
import json
import os
import unittest

from wse.board import assess, evidence, example


# Digest of the 618 expectations generated before the first supplemental run.
LOCK = "c15cefc7f0bbc887a3419e49ebcd85f0302b8e9ebccefa4b974f2063fd7c765e"
OLD = "2027-02-28"
SHORT = "2027-02-15"
LATE = "2027-03-31"
REVIEW = "review-required"
READY = "ready-within-assessed-scope"
BLOCKED = "blocked-under-assessed-rules"


def probes():
    states = ("yes", "no", "unknown", "withdrawn", "conflict")
    dates = (SHORT, "2027-02-23", OLD, "2027-03-15", LATE, "2027-04-01")
    for agency, industry, revised, finish in product(states, states, (None, SHORT, OLD, LATE), dates):
        # A refused or pending change retains the prior date. Matching affirmative
        # records bind the revision. Otherwise compare every possible deadline.
        if revised is None or "no" in (agency, industry):
            possible = {OLD}
        elif agency == industry == "yes":
            possible = {revised}
        else:
            possible = {OLD, revised}
        passes = {finish <= deadline for deadline in possible}
        expected = REVIEW if len(passes) > 1 else (READY if True in passes else BLOCKED)
        yield dict(agency=agency, industry=industry, revised=revised, completion=finish,
                   expected=expected)

    base = dict(agency="yes", industry="yes", revised=LATE, completion="2027-03-15", expected=REVIEW)
    for key, field in product(("agency", "industry", "baseline"), ("entity", "site", "period", "scope", "future")):
        yield dict(base, corrupt=[key, field])
    for key in ("deadline", "completion"):
        yield dict(base, missing=key)
    yield dict(base, completion="2026-10-28")


def quick(index, case):
    # 50 approval-sensitive cases, 12 common-outcome boundaries and 18 adverse inputs.
    return (index >= 600
            or (case["revised"], case["completion"]) in {(LATE, "2027-03-15"), (SHORT, OLD)}
            or (case["agency"] == case["industry"] == "unknown"
                and case["revised"] in (OLD, None)))


def add_option(proposal, template, index, case):
    option = deepcopy(template)
    name = option["id"] = f"probe-{index}"
    option["label"] = f"Schedule {index}"
    option["inputs"].update(deadline=OLD, revised=case["revised"], completion=case["completion"])
    option["days"] = max(0, (date.fromisoformat(case["completion"]) - date.fromisoformat(proposal["date"])).days)
    if "missing" in case:
        option["inputs"][case["missing"]] = None
    proposal["options"].append(option)
    for key in ("baseline", "agency", "industry"):
        record = evidence(proposal, name, key, case.get(key, "yes"), f"SIM/matrix/{key}")
        if "corrupt" in case and case["corrupt"][0] == key:
            field = case["corrupt"][1]
            if field == "future":
                record["recorded"] = "2026-12-13"
            else:
                record[field] = {"entity": "86522210", "site": "different site",
                                 "period": "2027-01-16", "scope": "f" * 64}[field]
        proposal["records"].append(record)


class EnvironmentalTiming(unittest.TestCase):
    def test_supplemental_timing_matrix(self):
        cases = list(probes())
        self.assertEqual(len(cases), 618)
        raw = (json.dumps(cases, sort_keys=True) + "\n").encode("utf-8")
        self.assertEqual(hashlib.sha256(raw).hexdigest(), LOCK)
        full = os.environ.get("WSE_ENV_FULL") == "1"
        selected = [(i, case) for i, case in enumerate(cases) if full or quick(i, case)]
        self.assertEqual(len(selected), 618 if full else 80)

        template = example("environment")
        seed = template["options"][0]
        self.assertEqual(template["date"], "2027-01-15")
        self.assertEqual(template["cutoff"], "2026-12-12")
        observed = Counter()
        for start in range(0, len(selected), 4):
            group = selected[start:start + 4]
            proposal = dict(template, records=[], options=[])
            for i, case in group:
                add_option(proposal, seed, i, case)
            assessment = assess(proposal)
            self.assertFalse(assessment["executionAuthorized"])
            for alt, (i, case) in zip(assessment["alternatives"], group, strict=True):
                with self.subTest(index=i, probe=case):
                    observed[alt["status"]] += 1
                    self.assertEqual(alt["id"], f"probe-{i}")
                    self.assertEqual(alt["status"], case["expected"])
                    self.assertEqual(alt["id"] in assessment["recommendation"]["eligibleIds"],
                                     case["expected"] == READY)
        self.assertEqual(observed, Counter(case["expected"] for _, case in selected))

    def test_no_operative_date_without_applicable_baseline(self):
        # Reproducer. Review status alone did not suppress an asserted effective
        # date on the investigation screen when the underlying facts were absent.
        for reason in ("missing-baseline", "out-of-scope", "missing-date"):
            proposal = example("environment")
            if reason == "missing-baseline":
                proposal["records"] = []
            elif reason == "out-of-scope":
                for option in proposal["options"]:
                    option["inputs"]["ordinary"] = False
            else:
                for option in proposal["options"]:
                    option["inputs"]["deadline"] = None
                proposal["records"] = []
                for option in proposal["options"]:
                    for key in ("baseline", "agency", "industry"):
                        proposal["records"].append(evidence(proposal, option["id"], key, "yes", "SIM/unchecked"))
            for alt in assess(proposal)["alternatives"]:
                with self.subTest(reason=reason, option=alt["id"]):
                    rule = next(f for f in alt["findings"] if f["ruleId"] == "deadline")
                    self.assertEqual(alt["status"], REVIEW)
                    self.assertIsNone(rule["operative"])

    def test_operative_date_tracks_effective_approval(self):
        for state, expected in (("no", OLD), ("yes", LATE), ("withdrawn", None)):
            proposal = example("environment")
            proposal["cutoff"] = "2026-12-13"
            proposal["records"].append(evidence(proposal, "bundle", "agency", state, "SIM/record"))
            for alt in assess(proposal)["alternatives"]:
                with self.subTest(state=state, option=alt["id"]):
                    rule = next(f for f in alt["findings"] if f["ruleId"] == "deadline")
                    self.assertEqual(rule["operative"], expected if alt["id"] == "bundle" else OLD)
