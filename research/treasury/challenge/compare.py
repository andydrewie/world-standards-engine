"""Compare raw captures across builds without conflating a release change with a same-build retry."""

import argparse
import json
from pathlib import Path

from .capture import load
from .frozen import fingerprint
from .score import rate


def differences(left, right, path=""):
    if isinstance(left, dict) and isinstance(right, dict) and left.keys() == right.keys():
        result = {}
        for key in sorted(left):
            result.update(differences(left[key], right[key], path + "/" + key))
        return result
    if isinstance(left, list) and isinstance(right, list) and len(left) == len(right):
        result = {}
        for i, (a, b) in enumerate(zip(left, right)):
            result.update(differences(a, b, f"{path}/{i}"))
        return result
    if type(left) is not type(right) or left != right:
        return {path: [left, right]}
    return {}


def compare(before, after):
    if before["target"] != after["target"] or before["lockSha256"] != after["lockSha256"]:
        raise ValueError("Select two captures of the same challenge and interface")
    changed = {}
    for old, new in zip(before["samples"], after["samples"], strict=True):
        if old["id"] != new["id"] or fingerprint(old["data"]) != fingerprint(new["data"]):
            raise ValueError("Different inputs")
        first, second = old["calls"][0], new["calls"][0]
        if first.get("result") and second.get("result"):
            # Remove only the top-level build receipt and the digest over that receipt.
            left, right = ({k: v for k, v in call["result"].items() if k not in {"execution", "digest"}}
                           for call in (first, second))
            diff = differences(left, right)
        elif first != second:
            diff = {"outcome": [call.get("result", {}).get("handoff", call.get("error", {}).get("error"))
                                for call in (first, second)]}
        else:
            diff = {}
        if diff:
            changed[old["id"]] = diff
    n = len(before["samples"])
    return {"target": before["target"], "first": fingerprint(before), "last": fingerprint(after),
            "sameExceptBuildReceipt": rate(n - len(changed), n), "changed": changed}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(load(args.before), load(args.after)), ensure_ascii=False, indent=2))
