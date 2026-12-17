"""Post-design sensitivity for the fixed proposal. No opportunity probabilities or case weights."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import io
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from wse.commerce import option, scenarios  # noqa: E402

GRID = HERE / "sensitivity.tsv"


def _validate(ok, message):
    if not ok:
        raise ValueError(message)


def _amounts(row):
    c = row["comparison"]
    return [c["netIfNoRemedyMinor"], c["netIfLegitimateMinor"],
            *(v["netIfEffectiveMinor"] for v in row["matchedLagSensitivity"])]


def build():
    stream = io.StringIO()
    data = csv.writer(stream, delimiter="\t", lineterminator="\n")
    lags = option._settings()["lagDays"]
    data.writerow(["scene", "at", "asOf", "from", "to", "status", "sharedLeadDays", "addedRecords",
                   "extraLookupMinor", "waitingDeltaDays", "delayCensored", "noRemedyNetMinor",
                   "legitimateNetMinor", *(f"effectiveNetMinorLag{n}" for n in lags)])
    counts = Counter()
    for name, (_, end, deadline, *_) in scenarios.SCENES.items():
        for at, when in (("deadline", deadline), ("end", end)):
            for baseline in "AC":
                f = option.summary(name, when, baseline=baseline)
                r = option.summary(name, when, baseline="D", candidate=baseline)
                c = f["comparison"]
                _validate(not any(f["permissions"].values()) and c["actualBenefitMinor"] is None, name)
                _validate(c["status"] == r["comparison"]["status"], name)
                # Reversing the desks without a surcharge must reverse every monetary difference.
                if c["status"] == "conditional":
                    _validate([v["reviewDays"] for v in f["matchedLagSensitivity"]] == lags, name)
                    amounts = _amounts(f)
                    _validate(amounts == [-v for v in _amounts(r)], name + " failed sign reversal")
                else:
                    _validate(c["status"] == "valuation-missing" and _amounts(f) == [None, None], name)
                    amounts = [None] * (len(lags) + 2)
                counts[c["status"]] += 1
                row = [name, at, when, baseline, "D", c["status"], c["sameRecordLeadDays"],
                       c["additionalRecords"], c["incrementalCostMinor"], c["extraUnreadyDays"],
                       c["censored"], *amounts]
                data.writerow(["-" if v is None else int(v) if type(v) is bool else v for v in row])
    return stream.getvalue().encode(), counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="require exact agreement with the saved grid")
    args = parser.parse_args()
    grid, counts = build()
    if args.check:
        _validate(GRID.read_bytes() == grid, "sensitivity table changed")
        print(dict(counts))
    else:
        sys.stdout.buffer.write(grid)
