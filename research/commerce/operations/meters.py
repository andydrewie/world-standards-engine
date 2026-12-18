"""Sensitivity to measurement error. Separate from the frozen feasibility grid."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from fractions import Fraction

from wse.commerce import operations as op

from .study import check, run

LOCK = "fd1bb69973f83563fb7a6748f9e9850a5dbc8e126f7986af7741909f27053d24"


def assess(center, quality):
    packet = op.example()
    meter = next(r for r in packet["records"] if r["family"] == "electricity")
    meter["values"]["meter"] = [1000 * (center - 24), 1000 * (center + 24)]
    meter["quality"] = quality
    meter["review"]["covers"] = op.statement_id(meter)  # fictitious, including bad attestations
    return run(packet)["status"]


def experiment():
    check(sha256(Path(__file__).with_suffix(".md").read_bytes()).hexdigest() == LOCK, "meter control")
    rows = []
    naive = Counter()
    decisions = Counter()
    for actual, truth, shock in ((12_000, "supported", -100), (11_988, "conflict", 100)):
        for bias in (-24, -12, 0, 12, 24, shock):
            measured = actual + bias
            status = assess(measured, "bounded")
            point = "conflict" if measured < 12_000 else "supported"
            row = dict(trueKWh=actual, biasKWh=bias, displayedKWh=measured, pointOnly=point,
                       measuredRange=[measured-24, measured+24], evaluated=status, reference=truth)
            if bias == shock:
                check(status != truth and status != "open", "unexpected robustness to false bound")
                row["afterQualityWithdrawal"] = assess(measured, "unknown")
                check(row["afterQualityWithdrawal"] == "open", "bad meter retained")
            else:
                decisions[status] += 1
                if point != truth:
                    naive[point] += 1
                check(status in ("open", truth), "erroneous comparison within bounds")
            rows.append(row)
    check(decisions == {"open": 8, "supported": 1, "conflict": 1}, "meter coverage")
    check(naive == {"conflict": 2, "supported": 2}, "point errors")
    # The factors here are invented. Neither is supplied as evidence.
    first = 12_000 * Fraction("0.35")
    second = 14_000 * Fraction("0.30")
    check(first == second == 4200, "grid scalar")
    return dict(lock=LOCK, correctBounds=dict(decisions), pointErrors=dict(naive), scenarios=rows,
                scope2Kg=dict(locationBased=[int(first), int(second)], marketIfAllEligible=12_000*0))


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2, sort_keys=True))
