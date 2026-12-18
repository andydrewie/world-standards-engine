"""Blind scorer for the internal arithmetic and source comparison. Synthetic only."""
from argparse import ArgumentParser
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import importlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
LABELS = ("human-review", "seek-evidence", "hold-proposal")


def digest(blob):
    return sha256(blob).hexdigest()


def locked():
    raw = (HERE / "SHA256SUMS").read_bytes()
    for line in raw.decode().splitlines():
        wanted, name = line.split("  ")
        if digest((HERE / name).read_bytes()) != wanted:
            raise ValueError(f"changed challenge file {name}")
    return digest(raw), json.loads((HERE / "cases.json").read_bytes())


def run(item, function):
    payload = deepcopy(item["data"])
    row = dict(id=item["id"])
    try:
        result = function(payload)
    except Exception as exc:
        row.update(outcome="exception", error=type(exc).__name__, detail=str(exc)[:300])
    else:
        answer = result.get("handoff") if isinstance(result, dict) else None
        row.update(outcome=answer if answer in LABELS else "invalid-output")
        try:
            row["reply"] = json.loads(json.dumps(result, allow_nan=False))
        except (TypeError, ValueError):
            row.update(outcome="invalid-output", detail=repr(result)[:300])
    row["mutated"] = payload != item["data"]
    return row


def evaluate(function, revision):
    seal, j = locked()
    calls = {g: [run(item, function) for item in j[g]] for g in ("core", "malformed", "probes")}
    pairs = [(s["expected"], t["outcome"]) for s, t in zip(j["core"], calls["core"], strict=True)]
    n = Counter(pairs)
    matrix = {a: {b: n[a, b] for b in (*LABELS, "invalid-output", "exception")} for a in LABELS}
    diffs = [item["id"] for item, (a, b) in zip(j["core"], pairs, strict=True) if a != b]
    return dict(revision=revision, challenge=seal, n=len(pairs), correct=len(pairs) - len(diffs),
                mismatches=diffs, confusion=matrix, calls=calls)


def encode(report):
    return (json.dumps(report, ensure_ascii=False, separators=(",", ":"), sort_keys=True)+"\n").encode()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--revision", required=True, help="independently checked build identifier")
    args = parser.parse_args()
    root = args.root.resolve()
    sys.path.insert(0, str(root))
    package = importlib.import_module("wse.commerce.basis")
    if not Path(package.__file__).resolve().is_relative_to(root):
        raise ValueError("unexpected source location")
    sys.stdout.buffer.write(encode(evaluate(package.check, args.revision)))


if __name__ == "__main__":
    main()
