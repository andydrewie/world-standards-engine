"""Test the public primitive wrappers separately from the proof environment."""

from collections import Counter
from datetime import date
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]
import vectors
from wse.commerce import kernel


def iso(value):
    return None if value == "-" else date.fromordinal(int(value)).isoformat()


def examples(groups):
    # The wire tests exercise all permutations. Here, use one ordering per
    # nonempty subset with both cutoffs, gains and every previous route.
    for row, expected in groups["route"]:
        _, hist, gain, prior, codes = row.split(".")
        if not codes or codes != "".join(c for c in vectors.CODES if c in codes):
            continue
        handoff, rights = kernel.route(
            [{"state": vectors.CODES[c]} for c in codes], bool(int(hist)),
            gain=int(gain), previous=None if prior == "-" else prior,
        )
        yield row, handoff, expected.split("/")[0]
        if set(rights) != {"approve", "authorize", "execute", "publish"} or any(
                value is not False for value in rights.values()):
            raise ValueError(f"permission escalation {row}: {rights}")

    claims = groups["reconciliation"]
    bits = [tuple(bool(int(bit)) for bit in row.split(".")[1:]) for row, _ in claims]
    for (row, expected), state in zip(claims, kernel.reconcile(bits), strict=True):
        yield row, state, expected

    for row, expected in groups["directives"]:
        _, need, forbid = row.split(".")
        yield row, kernel.directives(bool(int(need)), bool(int(forbid))), expected

    for row, expected in groups["money"] + groups["boundaries"]:
        _, cash, cost, floor, advance, complete = row.split(".")
        if cash != "-" and int(cash) > 2**53 - 1:
            continue
        actual = kernel.reserve(None if cash == "-" else int(cash), int(cost), int(floor),
                                int(advance), bool(int(complete)))
        yield row, actual, expected

    for key, group in groupby(groups["dates"], key=lambda x: x[0].split(".")[1:3]):
        effective, known = map(iso, key)
        rows = list(group)
        fields = ("validFrom", "validThrough", "recordedOn", "withdrawnOn")
        records = [dict(zip(fields, map(iso, row.split(".")[3:]), strict=True)) for row, _ in rows]
        states = kernel.currency(records, effective, known)
        for (row, expected), state in zip(rows, states, strict=True):
            yield row, state, expected

    comparisons = []
    for row, _ in groups["comparison"]:
        _, scope, basis, current, before, after = row.split(".")
        comparisons.append((scope == "1", basis == "1", current == "1",
                            vectors.CODES[before], vectors.CODES[after]))
    for (row, expected), actual in zip(groups["comparison"], kernel.unchanged(comparisons), strict=True):
        if type(actual) is not bool:
            raise ValueError(f"non-Boolean comparison {row}: {actual!r}")
        yield row, actual, expected == "1"


def failures():
    # The fault injections below test error handling, not executable identity.
    for label, stdout, stderr in (
        ("missing-output", b"", b""),
        ("unknown-route", b"approved/0000\n", b""),
        ("permission-bit", b"human-review/0001\n", b""),
        ("extra-row", b"human-review/0000\nreassess/0000\n", b""),
        ("error-channel", b"human-review/0000\n", b"unverified"),
        ("non-ascii", b"\xff", b""),
    ):
        yield label, patch.object(kernel.subprocess, "run",
                                  return_value=subprocess.CompletedProcess([], 0, stdout, stderr))
    yield "timeout", patch.object(kernel.subprocess, "run", side_effect=subprocess.TimeoutExpired("wse", 10))
    yield "wrong-manifest", patch.object(kernel, "LOCK", Path(__file__))
    yield "unavailable", patch.object(kernel, "EXE", Path(__file__).with_suffix(".absent"))


def main():
    if kernel.EXE.resolve() != (ROOT / ".lake/build/bin/wse-commerce").resolve():
        raise ValueError("adapter points to another executable")
    counts = Counter()
    for row, actual, expected in examples(vectors.cases()):
        if actual != expected:
            raise ValueError(f"adapter {row} expected {expected!r}, got {actual!r}")
        counts[row[0]] += 1
    rejected = []
    for label, fault in failures():
        with fault:
            try:
                kernel.route([{"state": "supported"}], False)
            except kernel.KernelUnavailable:
                rejected.append(label)
            else:
                raise ValueError(f"adapter returned a route on {label}")
    print(json.dumps({
        "wrapperSha256": sha256(Path(kernel.__file__).read_bytes()).hexdigest(),
        "validRows": sum(counts.values()), "byCommand": counts, "faultsRejected": rejected,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
