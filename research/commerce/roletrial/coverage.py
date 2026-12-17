"""Exploratory only. Count coincident inputs and vary the choice of added roles."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path

from wse.commerce.wire import sha
from . import cases, trial, worksheet

ORDER = "RQH"


def projected(row, slots):
    # This worksheet reconciles each line against the same merchant file independently.
    # Project the recorded slot and merchant values, without recomputing judgments from the answer key.
    result = row["worksheet"]
    visible = [result[1]] + [result[i + 2] for i, role in enumerate(cases.SLOTS) if role in slots]
    return max(visible, key=ORDER.index)


def compare(rows, matched, extra):
    visible = trial.SIX | set(extra)
    matrix = Counter()
    by_input = defaultdict(Counter)
    match_matrix = Counter()
    for name, r in rows.items():
        if r["key"] == "X":
            continue
        outcome = projected(r, visible)
        if visible in (trial.SIX, trial.SEVEN, trial.ALL):
            expected = r["six"] if visible == trial.SIX else r["seven"] if visible == trial.SEVEN else r["worksheet"][0]
            if outcome != expected:
                raise ValueError("projection no longer reproduces the observed worksheet")
        pair = r["key"][0] + outcome
        matrix[pair] += 1
        if name in matched:
            match_matrix[pair] += 1
            obs = worksheet.restrict(matched[name], visible)
            by_input[sha(obs)][pair[0]] += 1
    # No deterministic decision on one input can match more than the largest judgment class.
    ambiguous = [v for v in by_input.values() if len(v) > 1]
    return {
        "added": list(extra), "fullErrors": sum(n for (a, b), n in matrix.items() if a != b),
        "missedHolds": matrix["HR"] + matrix["HQ"], "promotedGaps": matrix["QR"],
        "matchedErrors": sum(n for (a, b), n in match_matrix.items() if a != b),
        "ambiguousInputs": len(ambiguous),
        "matchedErrorFloor": sum(sum(v.values()) - max(v.values()) for v in ambiguous),
        "matchedFalseHoldsIfNoMiss": sum(v["Q"] + v["R"] for v in ambiguous if v["H"]),
    }


def analyze():
    raw = json.loads(Path(__file__).with_name("retest.json").read_bytes())
    matched = {t.group + "/" + t.name: t.file for t in cases.matched()}
    free = [s for s in cases.SLOTS if s not in trial.SIX]
    return [compare(raw["rows"], matched, chosen)
            for n in range(len(free) + 1) for chosen in combinations(free, n)]


if __name__ == "__main__":
    for row in analyze():
        print(json.dumps(row, ensure_ascii=False))

