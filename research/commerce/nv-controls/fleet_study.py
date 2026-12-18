"""Synthetic logical possibilities. No release or operational reliance."""
from dataclasses import dataclass, replace
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
PROTOCOL = "bfcb1d85197811b3946a6d4bffed4040abfac5563110684d917d93e51959c202"
DAY = date(2026, 12, 17)
KEYS = ("inventory", "site", "beneficiary")
WORLDS = tuple(dict(zip(KEYS, values)) for values in product((False, True), repeat=3))


@dataclass(frozen=True)
class Comparison:
    name: str
    matches: bool
    root: str
    allowed: bool = True
    known: date = DAY
    through: date = DAY
    revoked: date | None = None
    revision: int = 2


def available(submitted):
    # Each layer contributes one observation. Repackaging is no addition.
    known = {}
    roots = set()
    for record in submitted:
        if (record.allowed and record.revision == 2 and record.known <= DAY <= record.through
                and (not record.revoked or DAY < record.revoked) and record.root not in roots):
            known[record.name] = record.matches
            roots.add(record.root)
    return known


def assess(visible):
    possible = [w for w in WORLDS if visible.items() <= w.items()]
    supported = sum(all(w.values()) for w in possible)
    if not possible:
        raise ValueError("invalid projection")
    if not supported:
        return "conflict"
    return "match" if supported == len(possible) else "open"


def worksheet(visible):
    # COUNTIF(range,FALSE)>0, otherwise COUNTBLANK(range)>0, otherwise aligned.
    cells = [visible.get(k) for k in KEYS]
    return "conflict" if False in cells else "open" if None in cells else "match"


def evaluate(keys, changes=None, false_agreement=False):
    counts = dict(found=0, hidden=0, falseMatch=0, falseConflict=0, alignedOpen=0,
                  alignedMatch=0, worksheetDisagreements=0)
    decisions = []
    for truth in WORLDS:
        records = [Comparison(k, truth[k], k) for k in keys]
        if changes:
            records = [replace(r, **changes) if r.name == "beneficiary" else r for r in records]
        if false_agreement and tuple(truth.values()) == (True, True, False):
            records = [replace(r, matches=True) if r.name == "beneficiary" else r for r in records]
        supplied = available(records)
        result = assess(supplied)
        manual = worksheet(supplied)
        decisions.append([truth, supplied, result, manual])
        counts["worksheetDisagreements"] += result != manual
        if all(truth.values()):
            counts[dict(open="alignedOpen", conflict="falseConflict", match="alignedMatch")[result]] += 1
        else:
            counts["found" if result == "conflict" else "hidden"] += 1
            counts["falseMatch"] += result == "match"
    return {"counts":counts, "rows":decisions}


def costs():
    hourly = Fraction(120, 60)
    public = 6 * hourly
    inventory = 8 * hourly
    site = 30 * hourly + 180
    beneficiary = 15 * hourly + Fraction(6000, 200)
    levels = {"A":public + inventory, "B":public, "C":public + inventory + site,
              "D":public + inventory + site + beneficiary}
    table = []
    for response in (Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(1)):
        for extra in (0, 100):
            gain = response * Fraction(1, 4) * 100000
            threshold = 10000 * (beneficiary + extra) / gain if gain else None
            table.append({"responsePercent":int(100*response), "extraCostUSD":extra,
                          "breakEvenPrevalenceBasisPoints":float(threshold) if threshold else None})
    return {"totalUSDPerRequest":{k:int(v) for k,v in levels.items()},
            "incrementalNetworkUSD":int(beneficiary), "sensitivity":table}


def run():
    if sha256((HERE / "experiment.md").read_bytes()).hexdigest() != PROTOCOL:
        raise ValueError("protocol changed")
    conditions = {"A":KEYS[:1], "B":(), "C":KEYS[:2], "D":KEYS}
    cases = {k:evaluate(v) for k,v in conditions.items()}
    ablated = {k:evaluate(tuple(v for v in KEYS if v != k))["counts"] for k in KEYS}
    changes = {"refused":{"allowed":False}, "stale":{"through":date(2026, 12, 16)},
               "revoked":{"revoked":DAY}, "changedRevision":{"revision":1},
               "late":{"known":date(2026, 12, 18)}, "sameRoot":{"root":"site"}}
    refused = {k:evaluate(KEYS, v) for k,v in changes.items()}
    unreliable = evaluate(KEYS, false_agreement=True)
    if not all(s == cases["C"] for s in refused.values()):
        raise ValueError("an inadmissible observation changed a result")
    if unreliable["counts"]["falseMatch"] != 1:
        raise ValueError("lost the unreliable-evidence counterexample")
    return {"type":"synthetic illustration", "asOf":DAY.isoformat(), "protocolSHA256":PROTOCOL,
            "rowOrder":["truth","supplied","logicalResult","matchedWorksheet"],
            "comparisons":cases, "leaveOneOut":ablated,
            "unavailableBeneficiary":{k:s["counts"] for k,s in refused.items()},
            "trustedPremiseBroken":unreliable, "costSensitivity":costs()}


if __name__ == "__main__":
    out = json.dumps(run(), ensure_ascii=False, indent=2) + "\n"
    if sys.argv[1:] == ["--check"]:
        if out != (HERE / "experiment.json").read_text(encoding="utf-8"):
            raise SystemExit("different output")
        print("matched synthetic results")
    elif not sys.argv[1:]:
        print(out, end="")
    else:
        raise SystemExit("use --check or no arguments")
