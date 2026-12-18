"""Offline evaluator for a separately provided frozen normalized check() callable."""
from argparse import ArgumentParser
from collections import Counter
from copy import deepcopy
import hashlib
import importlib
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
SEAL = "38a9e6229719dcf83ea14f9397c6eba857808f4e2388044451a374ca9bd78f5a"
LABELS = ("hold-proposal", "seek-evidence", "human-review")


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def cases():
    manifest = (HERE / "SHA256SUMS").read_bytes()
    if digest(manifest) != SEAL:
        raise ValueError("Unexpected challenge seal")
    for line in manifest.decode("utf-8").splitlines():
        expected, name = line.split("  ")
        if digest((HERE / name).read_bytes()) != expected:
            raise ValueError(f"Challenge changed in {name}")
    return json.loads((HERE / "challenge.json").read_bytes())


def run_one(check, item):
    payload = deepcopy(item["data"])
    try:
        result = check(payload)
    except Exception as exc:
        return {"id": item["id"], "outcome": "error", "error": type(exc).__name__,
                "detail": str(exc)[:250], "mutated": payload != item["data"]}
    label = result.get("handoff") if isinstance(result, dict) else None
    label = label if label in LABELS else "invalid-response"
    try:
        body = json.dumps(result, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":"))
        recorded = json.loads(body)
    except (ValueError, TypeError):
        recorded = {"type": type(result).__name__, "repr": repr(result)[:400]}
        label = "invalid-response"
    return {"id": item["id"], "outcome": label, "record": recorded, "mutated": payload != item["data"]}


def matrix(reference, actual):
    if len(reference) != len(actual):
        raise ValueError("Mismatched denominator")
    total = Counter(zip(reference, actual))
    return {label: {got: total[(label, got)] for got in (*LABELS, "error", "invalid-response")}
            for label in LABELS}


def evaluate(check):
    original = cases()
    calls = {section: [run_one(check, c) for c in pool] for section, pool in original.items()}
    gold = [c["handoff"] for c in original["core"]]
    measured = [r["outcome"] for r in calls["core"]]
    diff = {r["id"]: [g, r["outcome"]] for g, r in zip(gold, calls["core"], strict=True) if g != r["outcome"]}
    report = dict(n=len(gold), correct=len(gold)-len(diff), mismatches=diff, matrix=matrix(gold, measured))
    report["comparators"] = {
        k: matrix(gold, [r["worksheet"][k] for r in original["core"]])
        for k in ("isolated", "separate", "maintained")}
    report["calls"] = calls
    return report


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("runtime", type=Path, help="extracted frozen Python source root")
    parser.add_argument("revision", help="coordinator-verified source revision")
    parser.add_argument("--module", default="wse.commerce.balance")
    args = parser.parse_args()
    root = args.runtime.resolve()
    sys.path.insert(0, str(root))
    candidate = importlib.import_module(args.module)
    if not Path(candidate.__file__).resolve().is_relative_to(root):
        raise ValueError("Module was not loaded from supplied runtime")
    report = evaluate(candidate.check)
    report["revision"] = args.revision
    report["seal"] = SEAL
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
