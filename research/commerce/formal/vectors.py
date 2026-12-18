"""Synthetic acceptance examples for the six Lean commands, independent of WSE code.

These are test expectations for supplied flags. They do not decide which real
records or rules to send to the evaluator.
"""

from datetime import date
from itertools import permutations, product

CODES = {"y": "supported", "u": "open", "x": "conflict", "b": "block", "o": "outside"}
PRIOR = ("-", "human-review", "reassess", "seek-evidence", "hold-proposal")
HIGH_GAIN = 2**53 - 1
BITS = (0, 1)
DAY = date(2026, 12, 17).toordinal()
DAYS = (DAY - 1, DAY, DAY + 1)


def route_rows():
    # Cover every ordering of each subset, including no findings and all outside.
    for size in range(len(CODES) + 1):
        for order in permutations(CODES, size):
            present = set(order)
            if present.intersection({"x", "b"}):
                current, historical = "hold-proposal", "hold-proposal"
            elif "y" in present and "u" not in present:
                current, historical = "human-review", "reassess"
            else:
                current, historical = "seek-evidence", "reassess"
            for prior, gain in product(PRIOR, (0, HIGH_GAIN)):
                for old, outcome in enumerate((current, historical)):
                    yield f"r.{old}.{gain}.{prior}.{''.join(order)}", outcome + "/0000"


def repeated_rows():
    for codes, expected in (
        ("y" * 511 + "b", "hold-proposal"),
        ("x" + "y" * 511, "hold-proposal"),
        ("y" * 256 + "u" + "y" * 255, "seek-evidence"),
        ("o" * 512, "seek-evidence"),
        ("oy" * 256, "human-review"),
    ):
        yield f"r.0.{2**128}.human-review.{codes}", expected + "/0000"


def claim_rows():
    # Rows describe the claimant and columns the reviewer. Each has four
    # possibilities, in order: absent, adverse, positive, both. Only the
    # unopposed positive/positive cell depends on independence.
    table = (
        ("open", "block", "open", "conflict"),
        ("open", "block", "conflict", "conflict"),
        ("open", "conflict", "pair", "conflict"),
        ("conflict", "conflict", "conflict", "conflict"),
    )
    for p, n, c, d, independent in product(BITS, repeat=5):
        expected = table[2 * p + n][2 * c + d]
        if expected == "pair":
            expected = ("open", "supported")[independent]
        yield f"v.{p}.{n}.{c}.{d}.{independent}", expected


def comparison_rows():
    for scope, basis, current in product(BITS, repeat=3):
        for before, after in product(CODES, repeat=2):
            keep = (scope, basis, current, before) == (1, 1, 1, after)
            yield f"b.{scope}.{basis}.{current}.{before}.{after}", "1" if keep else "0"


def day_rows():
    # Include reversed intervals and impossible withdrawal sequences at the
    # primitive boundary. The application separately validates the calendar.
    for e, k, start, end, learned in product(DAYS, repeat=5):
        for revoked in (None, *DAYS):
            failures = (
                (learned > k, "later"),
                (revoked is not None and revoked <= k, "withdrawn"),
                (e < start, "not-effective"),
                (e > end, "expired"),
            )
            expected = next((label for fails, label in failures if fails), "current")
            w = "-" if revoked is None else str(revoked)
            yield f"w.{e}.{k}.{start}.{end}.{learned}.{w}", expected


def money_rows():
    # Signed subtraction distinguishes a genuine shortfall at zero cash from
    # saturation at zero in truncated natural-number subtraction.
    for cash in (None, *range(8)):
        for known, floor, advance in product(range(3), repeat=3):
            for ready in BITS:
                if cash is None:
                    expected = "open"
                elif cash - known - floor - advance < 0:
                    expected = "block"
                else:
                    expected = ("open", "supported")[ready]
                c = "-" if cash is None else str(cash)
                yield f"m.{c}.{known}.{floor}.{advance}.{ready}", expected


def cases():
    return {
        "route": list(route_rows()),
        "repetitions": list(repeated_rows()),
        "reconciliation": list(claim_rows()),
        "directives": [
            ("d.0.0", "supported"), ("d.1.0", "supported"),
            ("d.0.1", "block"), ("d.1.1", "conflict"),
        ],
        "comparison": list(comparison_rows()),
        "dates": list(day_rows()),
        "money": list(money_rows()),
        "boundaries": [
            # The request passes the ordinary reserve. The extra 20,000 USD
            # stress reduces the ceiling to 35,000 USD in this screen alone.
            ("m.15000000.6500000.3000000.4000000.1", "supported"),
            ("m.15000000.8500000.3000000.4000000.1", "block"),
            ("m.15000000.8500000.3000000.3500000.1", "supported"),
            ("m.15000000.8500000.3000000.3500001.1", "block"),
            ("m.15000000.8500000.3000000.3500000.0", "open"),
            ("m.15000000.8500000.3000000.3500001.0", "block"),
            ("m.-.8500000.3000000.3500000.1", "open"),
            # Deliberately beyond the application's interoperable JSON bound.
            (f"m.{2**128}.{2**128 - 2}.1.1.1", "supported"),
            (f"m.{2**128}.{2**128 - 2}.1.2.1", "block"),
        ],
    }


def invalid_batches():
    # The process must reject the entire batch, with no partial route.
    yield "no-commands", []
    yield "too-many-commands", ["d.0.0"] * 2049
    for label, bad in (
        ("unknown-command", "q.0.0"),
        ("wrong-history", "r.2.0.-.y"),
        ("negative-gain", "r.0.-1.-.y"),
        ("unrecognized-prior", "r.0.0.approve.y"),
        ("unknown-finding", "r.0.0.-.yZ"),
        ("missing-date", "w.0.0.-.1.0.-"),
        ("bad-withdrawal", "w.0.0.0.1.0.x"),
        ("wrong-independent", "v.1.0.1.0.2"),
        ("negative-cash", "m.-1.0.0.0.1"),
        ("bad-cost", "m.0.1e2.0.0.1"),
        ("unknown-amount", "m.0.0.0.-.1"),
        ("bad-forbidden", "d.0.true"),
        ("multiple-states", "b.1.1.1.yy.o"),
        ("extra-field", "b.1.1.1.y.o.1"),
    ):
        yield label, ["r.0.0.-.y", bad, "d.1.1"]
