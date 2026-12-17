"""Recheck the locked synthetic amendment exercise using only this checkout."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
from hashlib import sha256
import json
import lzma
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCK = "2bf9c3d5d6c6a682981771c5c41dee7b55cba1bed8852775aac3672369f690fd"
FIRST = HERE / "first.json"
FIRST_HASH = "4a0f0fdced28a68acccada0e59a3e5770c1bc42d93e27ceeb0d7fcf26342d3ad"
sys.path.insert(0, str(ROOT))


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def data():
    path = HERE / "lock.json"
    check(digest(path) == LOCK, "changed challenge lock")
    header = json.loads(path.read_bytes())
    for name, expected in header["files"].items():
        check(digest(ROOT / name) == expected, "changed " + name)
    with (HERE / "challenge.tsv").open(encoding="utf8", newline="") as stream:
        table = list(csv.DictReader(stream, delimiter="\t"))
    check(len(table) == len({row["id"] for row in table}) == header["rows"], "row count or identity")
    return table


def expected(name, val):
    if val == "-":
        return None
    if name in ("status", "breakEvenRule"):
        return val
    if name in ("baselineTimely", "candidateTimely"):
        check(val in ("0", "1"), "bad expected boolean")
        return val == "1"
    return int(val)


def evaluate():
    table = data()
    from wse.commerce import option

    rows = {}
    fields = list(table[0])[10:]
    for row in table:
        wanted = {name: expected(name, row[name]) for name in fields}
        try:
            payload = option.summary(
                row["scene"], row["asOf"], baseline=row["baseline"], candidate=row["candidate"],
                review_days=int(row["reviewDays"]), baseline_days=int(row["baselineDays"]),
                extra_fee_minor=int(row["extraFeeMinor"]), daily_cost_minor=int(row["dailyCostMinor"]),
                stake_minor=int(row["stakeMinor"]),
            )
            actual = {k: payload["comparison"][k] for k in fields}
            differences = {k: {"expected": v, "actual": actual[k]} for k, v in wanted.items()
                           if type(v) is not type(actual[k]) or v != actual[k]}
            rows[row["id"]] = {"observed": actual, "differences": differences}
        except Exception as exc:  # Record every unavailable result on a failed baseline.
            rows[row["id"]] = {"failure": f"{type(exc).__name__} {exc}"}
    failures = [k for k,v in rows.items() if v.get("failure") or v.get("differences")]
    return dict(lockSha256=LOCK, cases=len(rows), fieldsPerRow=len(fields), failed=failures, rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--capture", action="store_true", help="one use only, refuses to overwrite first results")
    modes.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.capture:
        check(not FIRST.exists(), "first results already exist")
    result = evaluate()
    if args.capture:
        evidence = dict(implementationSha256=digest(ROOT / "wse/commerce/option.py"),
                        recordedUtc=datetime.now(timezone.utc).isoformat(timespec="seconds"), result=result)
        with FIRST.open("xb") as stream:
            stream.write((json.dumps(evidence, indent=2, sort_keys=True) + "\n").encode())
    else:
        check(digest(FIRST) == FIRST_HASH, "first result bytes changed")
        evidence = json.loads(FIRST.read_bytes())
        source = lzma.decompress((HERE / "first-source.py.xz").read_bytes())
        check(sha256(source).hexdigest() == evidence["implementationSha256"], "first implementation changed")
        original = evidence["result"]
        check(original["lockSha256"] == LOCK and original["cases"] == result["cases"], "wrong study")
        check(original == result, "replay differs from archived result")
    print(f"{result['cases']} cases × {result['fieldsPerRow']} fields, failed {result['failed']}")
    for k in result["failed"]:
        print(k, result["rows"][k])
    return int(bool(result["failed"]))


if __name__ == "__main__":
    raise SystemExit(main())
