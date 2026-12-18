"""Finite correspondence tests for the frozen arithmetic and observation statements.

The small oracle enumerates actual splits. The large oracle searches for the first
infeasible cent using independent tests on the two ends of an allocation interval.
No claim is made about a held-out population.
"""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from wse.commerce import facility, intervention, ledger, scenarios
from wse.commerce.wire import canonical


ROOT = Path(__file__).resolve().parents[3]
HIGH = 10**12


def need(test, error):
    if not test:
        raise ValueError(error)


def packets():
    # The same grid distinguishes infeasibility, exact fits and first-cent breaches.
    yield "small", product(range(5), range(5), range(-1, 5), range(-1, 5),
                           range(4), range(4), (None, *range(5)))

    def near(n):
        return n - 1, n, n + 1

    x, y = 2_000_000, 1_500_000
    yield "one_cent", product(near(x), near(y), near(x+y), near(x+y), near(x), near(y),
                              (None, *near(x+y)))
    big, signed = (HIGH-1, HIGH), (-HIGH, HIGH-1, HIGH)
    requested = (0, 1, *big)
    yield "wire_extremes", product(requested, requested, signed, signed, big, big, (None, 0, *big))
    yield "illustrations", [
        (x, y, x+y, 4_000_000, 4_250_000, 4_250_000, 4_250_000),
        (60, 60, 120, 120, 65, 75, None),
        (60, 60, 120, 120, 65, 75, 100),
        (66, 30, 120, 120, 65, 75, 100),
        (25, 55, 120, 120, 65, 75, 100),
        (0, 0, -1, 120, 65, 75, 100),
        (0, 0, 120, -1, 65, 75, None),
    ]


def fits(row):
    x, y, cash, gross, first, second, pool = row
    return (0 <= x <= first and 0 <= y <= second and x+y <= cash and x+y <= gross
            and (pool is None or x+y <= pool))


@lru_cache(maxsize=4096)
def all_splits(bounds):
    first, second = bounds[2:4]
    return [(x, y) for x in range(first+1) for y in range(second+1) if fits((x, y, *bounds))]


def search(hi, possible):
    """Last true point of a decreasing predicate over the inclusive range 0..hi."""
    if not possible(0):
        return None
    lo = 0
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if possible(mid):
            lo = mid
        else:
            hi = mid - 1
    return lo


def oracle(row, small):
    x, y, cash, gross, first, second, pool = row
    bounds = row[2:]
    if small:
        points = all_splits(bounds)
        peak = max((a+b for a, b in points), default=None)
        residual = max((b for a, b in points if a == x), default=None)
        witness = max(((a, b) for a, b in points if a+b == peak), default=(None, None))
        supported = (x, y) in points
    else:
        # For a proposed total reserve at most the second-line cap for production,
        # then check the smallest warehouse amount that could reach that total.
        def reaches(total):
            low = max(0, total-second)
            return fits((low, total-low, *bounds))

        peak = search(first+second, reaches)
        residual = search(second, lambda b: fits((x, b, *bounds)))
        witness = ((None, None) if peak is None else
                   (peak-max(0, peak-first), max(0, peak-first)))
        supported = fits(row)
    if peak is not None:
        need(sum(witness) == peak and fits((*witness, *bounds)), f"Invalid witness {row}")
    raw = peak if peak is not None else min(cash, gross)
    return ("supported" if supported else "block", x+y, raw, peak, residual, *witness)


def fields(row):
    x, y, cash, gross, first, second, pool = row
    return dict(warehouse=x, production=y, cash=cash, gross=gross, first=first, second=second,
                relation="independent" if pool is None else "shared", pool=pool,
                cashBest=cash, firstBest=first, secondBest=second, poolBest=pool)


def line(*row):
    return (" ".join("-" if x is None else str(x) for x in row) + "\n").encode("ascii")


def arithmetic():
    input_rows, expected = bytearray(), bytearray()
    by_class, examples = {}, []
    for name, cases in packets():
        tally = Counter()
        for row in cases:
            answer = oracle(row, name == "small")
            r = facility.allocate(fields(row))
            observed = (r["state"], r["total"], r["optimisticMinor"], r["maximum"],
                        r["otherAfterWarehouse"])
            need(observed == answer[:5] and r["missing"] == [], f"Python disagreed on {row}: {r} vs {answer}")
            input_rows += line("C", *row)
            expected += line("C", *answer)
            tally["rows"] += 1
            tally[answer[0]] += 1
            tally["shared" if row[-1] is not None else "independent"] += 1
            if answer[3] is None:
                tally["infeasibleAtZero"] += 1
            elif answer[4] is None:
                tally["warehouseInfeasibleOnly"] += 1
            else:
                tally["fixedSplitAvailable"] += 1
            if name == "illustrations":
                examples.append({"row": row, "answer": answer})
        by_class[name] = dict(tally)
    return input_rows, expected, {"byClass": by_class, "examples": examples,
                                  "rows": sum(t["rows"] for t in by_class.values())}


def histories():
    """Intern bytes by equality, never just by digest. Keep the hidden label out of the projection."""
    names = ("clean", "unreported")
    pin = json.loads((ROOT/"cases/commerce/experiments.json").read_bytes())["materials"]
    books = [scenarios.synthetic(k) for k in names]
    need(canonical(books[0]) == canonical(books[1]), "The two journals no longer agree")
    start, end, deadline = scenarios.SCENES["clean"][:3]
    need((start, end, deadline) == scenarios.SCENES["unreported"][:3], "Different horizons")
    days = list(scenarios.dates(start, end))
    rows, digests = bytearray(), sha256()
    interned = {}
    by_cutoff = 0
    for actor, condition in product(intervention.ACTORS, intervention.CONDITIONS):
        prefixes = ([], [])
        for d in days:
            pair = []
            for i, key in enumerate(names):
                packet, admission = ledger.project(books[i], pin[key], d, actor, condition)
                view = canonical(dict(day=d, actor=actor, condition=condition,
                                      packet=packet, admission=admission))
                pair.append(view)
                prefixes[i].append(str(interned.setdefault(view, len(interned))))
            need(pair[0] == pair[1] and prefixes[0] == prefixes[1], f"Histories diverged on {actor} {condition} {d}")
            digests.update(len(pair[0]).to_bytes(8, "big") + pair[0])
            rows += line("H", ",".join(prefixes[0]), ",".join(prefixes[1]))
            by_cutoff += int(d <= deadline)
    count = len(rows.splitlines())
    need(count == 216 and by_cutoff == 168, "Timing population changed")
    report = {"actors": list(intervention.ACTORS), "conditions": list(intervention.CONDITIONS),
              "firstDay": start, "deadline": deadline, "finalDay": end,
              "pairedPrefixes": count, "throughDeadline": by_cutoff,
              "orderedViewsSha256": digests.hexdigest(), "journalSha256": pin["clean"]}
    return rows, line("H", count, count, count), report


def batches():
    rows, expected, capital = arithmetic()
    sample = (0, 1, 3, 100_000)
    for delay, miss in product(sample, repeat=2):
        rows += line("T", delay, miss)
        expected += line("T", delay, delay, miss)
    histories_in, scores, timing = histories()
    rows += histories_in
    expected += scores
    timing["penaltyValues"] = sample
    timing["costPairs"] = len(sample)**2
    return bytes(rows), bytes(expected), {"capital": capital, "timing": timing}
