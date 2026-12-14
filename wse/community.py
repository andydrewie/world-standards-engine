"""Replay the fictional family reading grant using the existing source review."""

import argparse
import json

from . import atlas
from .records import ROOT, canonical, digest, load

CASE = ROOT / "cases/community/reading.json"
FIXTURE = "f3f66032a9507c7e63132ff1e913cf14f5a8485c83175e209a89cbe13a96190f"
DATES = ("2027-01-04", "2027-01-05", "2027-01-06")


def example():
    case = load(CASE)
    if digest(canonical(case)) != FIXTURE:
        raise ValueError("Unexpected public community example")
    return case


def review(case, cutoff):
    """Keep the fund's policy local to this exercise. Each application stands alone."""
    source = case["source"]
    directory = {source["id"]: source}
    # Attendance figures are context for people. They never enter the evaluator.
    return [atlas.review(project["packet"], directory, cutoff) for project in case["projects"]]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", choices=DATES, default=DATES[0])
    print(json.dumps(review(example(), parser.parse_args().date), ensure_ascii=False, indent=2))
