"""Keep original discrepancies and both replies, with no real participant data."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from .capture import load, save
from .continuity_score import score as score_continuity
from .score import score


def retain(path, destination):
    data = load(path)
    if data["target"] == "continuity":
        report = score_continuity(data)
        failures = report["failures"]
    else:
        report = score(data)
        failures = report["frozen"]["errors"]
    if failures:
        subset = {**data, "samples": [s for s in data["samples"] if s["id"] in failures]}
        archive = destination.with_suffix(".failures.json.gz")
        save(subset, archive)
        report["retained"] = {"file": archive.name, "sha256": sha256(archive.read_bytes()).hexdigest()}
    with destination.with_suffix(".json").open("x") as out:
        json.dump(report, out, indent=2, ensure_ascii=False)
        out.write("\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    retain(args.archive, args.destination)
