"""Independent arithmetic and evidence checks for the six fictional mandate pairs.

Only the standard library and the public case records are needed. This is an
oracle for a finite grid of known facts, not a second treasury evaluator.
"""

import argparse
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
TARGET_SHA256 = "6a78627e07351ef1dd74e456c222101ad50807b6d310bfa17a6b7046b08b92cd"
FILES = ("initial", "change", "limit", "renewed", "conflict", "withdrawn")
LIMITS = {"balanced": (3_000_000, 6000, 2), "guarded": (6_000_000, 4500, 1)}
UNITS = ["minimumCashUsdCents", "maximumShareBasisPoints", "maximumUncoveredDays"]
DENIED = {"approve": False, "execute": False, "publish": False}

# The payee change reopens seven payment questions and five buyer questions.
# Increasing the advance also reopens capacity and exposure.
CHANGED = ["wse-advance." + q for q in (
    "account", "authority", "conduct", "discharge", "provider", "recourse", "restrictions"
)] + ["party-" + q for q in ("ownership", "restrictions", "account", "contract", "provider")]
OPEN = {"change": CHANGED, "limit": CHANGED + ["wse-advance.capacity", "wse-advance.exposure"],
        "withdrawn": ["wse-advance.account"]}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")


def digest(value):
    return sha256(canonical(value)).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def scenarios():
    """Apply a mandate from inception. Rebuild the history and register hashes."""
    trials = [(None, None, None, False), *product((-1, 0, 1), (0, 1), (0, 1), (False, True))]
    for key in FILES:
        source = json.loads((HERE.parent / "examples" / f"{key}.request.json").read_bytes())
        for profile, (floor, share, gap) in LIMITS.items():
            for dc, ds, dg, newer in trials:
                data = deepcopy(source)
                packet = data["request"]["packet"]
                advance = packet["context"]["advances"][-1]["exposure"]["advanceMinor"]
                previous = None
                for row in data["dossiers"]:
                    c = row["capital"]
                    c["intent"]["appetite"] = profile
                    if dc is not None:
                        costs = c["operating"]["committedMinor"] + c["operating"]["stressMinor"]
                        c["cash"]["availableMinor"] = floor + dc + advance + costs
                        c["supply"]["shareBps"] = share + ds
                        c["recovery"]["restoreDays"] = c["supply"]["stockDays"] + gap + dg
                    row["previousSha256"] = previous
                    previous = digest(row)
                data["register"]["state"] = "newer" if newer else "matched"
                data["register"]["expectedSha256"] = digest({
                    "profile": data["profile"], "packet": packet, "dossiers": data["dossiers"]
                })
                kind = "existing" if dc is None else "boundary"
                yield [key, profile, kind, dc, ds, dg, newer], data


def predict(key, data):
    """Use monetary facts and buyer-capital/1 directly, never the trial offsets."""
    x = data["request"]["packet"]["context"]["advances"][-1]["exposure"]
    c = data["dossiers"][-1]["capital"]
    floor, share, gap = LIMITS[c["intent"]["appetite"]]
    cash = c["cash"]["availableMinor"] - x["advanceMinor"]
    stress = cash - c["operating"]["committedMinor"] - c["operating"]["stressMinor"]
    outage = max(0, c["recovery"]["restoreDays"] - c["supply"]["stockDays"])
    # All cases have a valid Line 7 mandate and the same independent backup.
    tests = {
        "capital-intent": c["intent"]["purpose"] == "line-7" and c["intent"]["owner"] == "operations-director",
        "capital-liquidity": cash >= floor,
        "capital-stress": stress >= floor,
        "capital-delegation": x["advanceMinor"] <= 5_000_000,
        "capital-independence": c["delegation"]["maker"] != c["delegation"]["checker"],
        "capital-concentration": c["supply"]["shareBps"] <= share,
        "capital-recovery": outage <= gap,
    }
    capital = {name: "supported" if passed else "block" for name, passed in tests.items()}
    blocks = [name for name, passed in tests.items() if not passed]
    if x["advanceMinor"] + x["existingMinor"] > x["limitMinor"]:
        blocks.append("gross-limit")
    if key == "conflict":
        blocks.append("wse-advance.discharge")
    questions = sorted(OPEN.get(key, ()))
    dated = "hold" if blocks else "investigate" if questions else "human-review"
    stale = data["register"]["state"] == "newer"
    current = {"hold": "hold-proposal", "investigate": "seek-evidence", "human-review": "human-review"}
    return dict(request=digest(data), blocking=sorted(blocks), open=questions, status=dated,
                handoff="reassess" if stale else current[dated], historicalOnly=stale,
                permissions=DENIED, retainsBase=True, retainsParty=True, intactInput=True,
                validDigest=True), capital


def exhibit(rows):
    totals, large, reasons = Counter(), Counter(), Counter()
    fixed = {}
    for row in rows:
        key, profile, mode, *_ = row["label"]
        actual = row["actual"]
        totals[actual["handoff"]] += 1
        if key == "limit":
            large[actual["handoff"]] += 1
            reasons[tuple(actual["blocking"])] += 1
        if mode == "existing":
            fixed[key, profile] = row
    pairs = []
    for key in ("initial", "change", "renewed", "withdrawn", "conflict", "limit"):
        a, b = fixed[key, "balanced"], fixed[key, "guarded"]
        left, right = a["actual"], b["actual"]
        pairs.append(dict(id=key, balanced=left["handoff"], guarded=right["handoff"],
                          open=len(left["open"]), original=left["blocking"],
                          additional=sorted(set(right["blocking"]) - set(left["blocking"])),
                          balancedDigest=a["recordSha256"], guardedDigest=b["recordSha256"]))
    return dict(targets=TARGET_SHA256, observationsSha256=digest(rows),
                all=totals, limit=large,
                stops=[dict(reasons=list(k), count=v) for k, v in sorted(reasons.items())],
                paired=pairs, limits=LIMITS, limitFields=UNITS,
                scope=dict(fictional=True, files=len(pairs), pairedRuns=len(fixed),
                           boundaryRuns=len(rows) - len(fixed),
                           stops="Blocking reasons across the 50 variants of the USD 50,000 advance, "
                                 "including dated findings on older files."))


def check(rows, summary):
    targets = (HERE / "mandate-targets.json").read_bytes()
    require(sha256(targets).hexdigest() == TARGET_SHA256, "frozen targets changed")
    requests = set()
    for (label, data), target, row in zip(scenarios(), json.loads(targets), rows, strict=True):
        expected, capital = predict(label[0], data)
        requests.add(expected["request"])
        require(canonical(target) == canonical(dict(label=label, expected=expected)), f"target {label}")
        require(canonical(row["label"]) == canonical(label), f"trial order {label}")
        require(canonical(row["actual"]) == canonical(expected), f"observation {label}")
        require(row["capital"] == capital, f"capital states {label}")
    require(len(requests) == len(rows) == 300, "incomplete or duplicate trials")
    require(canonical(exhibit(rows)) == canonical(summary), "exhibit differs from observations")


def verified_rows():
    rows = [json.loads(line) for line in (HERE / "observations.jsonl").read_bytes().splitlines()]
    check(rows, json.loads((HERE / "exhibit.json").read_bytes()))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=int, metavar="INDEX", help="show one input by zero-based index")
    args = parser.parse_args()
    verified_rows()
    if args.request is None:
        print("PASS 300 distinct requests and predictions, recorded outcomes and paired exhibit")
    elif 0 <= args.request < 300:
        request = next(data for i, (_, data) in enumerate(scenarios()) if i == args.request)
        print(json.dumps(request, indent=2, ensure_ascii=False))
    else:
        parser.error("INDEX must be between 0 and 299")
