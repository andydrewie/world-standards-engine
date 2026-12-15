"""Compare live treasury results with the recorded observations.

Run with python -m research.treasury.mandates.replay from the project root.
"""

import argparse
from copy import deepcopy
import sys

from .verify import DENIED, canonical, digest, require, scenarios, verified_rows


def result_digest(record):
    return digest({k: v for k, v in record.items() if k != "digest"})


def portable_digest(record):
    """Omit the three executable hashes and the two digests that cover them."""
    view = deepcopy(record)
    del view["digest"], view["base"]["digest"], view["execution"]["binarySha256"]
    execution = view["base"]["native"]["execution"]
    del execution["binarySha256"], execution["evidenceBinarySha256"]
    return digest(view)


def observation(label, request, record, original):
    """Summarize an observed result without deriving any field from its target."""
    base = record["base"]
    require(canonical(base["permissions"]) == canonical(DENIED), f"base authority {label}")
    require(base["native"]["executionAuthorized"] is False, f"payment authority {label}")
    require(record["followUp"]["historicalOnly"] is record["historicalOnly"], f"follow-up {label}")
    require(len(record["checks"]) == 12, f"buyer checks {label}")
    actual = {k: record[k] for k in ("historicalOnly", "handoff", "permissions", "status")}
    actual.update(blocking=sorted(record["blocking"]), open=sorted(record["open"]),
                  request=record["requestSha256"],
                  retainsBase=canonical(base) == canonical(original["base"]),
                  retainsParty=canonical(record["checks"][:5]) == canonical(original["checks"][:5]),
                  intactInput=digest(request) == record["requestSha256"],
                  validDigest=record["digest"] == result_digest(record) and base["digest"] == result_digest(base))
    return dict(label=label, actual=actual, capital={c["id"]: c["state"] for c in record["checks"][5:]},
                recordSha256=record["digest"], portableSha256=portable_digest(record))


def replay(output=None):
    from wse.treasury import evaluate

    rows = verified_rows()
    originals = {}
    exact = 0
    for (label, data), saved in zip(scenarios(), rows, strict=True):
        key = label[0]
        record = evaluate(data)
        # The first run per file is the original balanced case, on this build.
        original = originals.setdefault(key, record)
        current = observation(label, data, record, original)
        exact += current.pop("recordSha256") == saved["recordSha256"]
        comparable = {k: v for k, v in saved.items() if k != "recordSha256"}
        require(canonical(current) == canonical(comparable), f"replay differs {label}")
        if output is not None:
            output.write(canonical(dict(label=label, record=record)) + b"\n")
    return len(rows), exact


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", action="store_true", help="write full fresh results to stdout as JSON Lines")
    args = parser.parse_args()
    count, exact = replay(sys.stdout.buffer if args.records else None)
    print(f"PASS {count} portable matches, {exact} matching full record digests", file=sys.stderr)
