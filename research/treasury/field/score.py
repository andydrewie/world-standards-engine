"""Rescore public observations of two synthetic spreadsheet tests, without a spreadsheet."""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTCOMES = {"discuss", "stop", "decline", "untested", "incomplete", "invalid", "unresolved"}
# A negative challenge may require one particular outcome or only exclude discussion.
ACCEPTED = {
    "discussion": {"discuss"},
    "stop": {"stop"},
    "exclude": OUTCOMES - {"discuss"},
    "measure": OUTCOMES,
}


def read_rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def load_probes():
    questions = read_rows("observations.csv")
    readings = read_rows("measures.csv")
    if [int(q["id"]) for q in questions] != list(range(1, 57)):
        raise ValueError("Expected 40 consecutive probes and 16 additions")
    by_probe = defaultdict(dict)
    for r in readings:
        i, metric = int(r["id"]), r["measure"]
        if not 1 <= i <= 56 or metric in by_probe[i] or not r["target"]:
            raise ValueError(f"Invalid measure for probe {i}")
        by_probe[i][metric] = r
    for q in questions:
        i = int(q["id"])
        if q["target"] not in ACCEPTED or q["revised"] not in OUTCOMES:
            raise ValueError(f"Unknown outcome or target for probe {i}")
        if (i <= 40 and q["initial"] not in OUTCOMES) or (i > 40 and q["initial"]):
            raise ValueError(f"Wrong initial coverage for probe {i}")
        if not by_probe[i] and q["target"] == "measure":
            raise ValueError(f"Missing observation for probe {i}")
        for r in by_probe[i].values():
            if not r["revised"] or bool(r["initial"]) != (i <= 40):
                raise ValueError(f"Missing or unexpected reading for probe {i}")
    return questions, by_probe


def score(questions, by_probe, edition):
    """Count each probe once, even where several measurements disagree."""
    probes = [q for q in questions if q[edition]]
    targets = Counter(q["target"] for q in probes)
    negatives = [q for q in probes if q["target"] in {"stop", "exclude"}]
    wrong_outcomes, wrong_measures = [], {}
    for q in probes:
        i = int(q["id"])
        if q[edition] not in ACCEPTED[q["target"]]:
            wrong_outcomes.append(i)
        failed = [k for k, r in by_probe[i].items() if r[edition] != r["target"]]
        if failed:
            wrong_measures[i] = failed
    return {
        "probes": len(probes),
        "targets": dict(targets),
        "matching_probes": len(probes) - len(set(wrong_outcomes).union(wrong_measures)),
        "wrong_outcomes": wrong_outcomes,
        "wrong_measures": wrong_measures,
        "measures": sum(len(by_probe[int(q["id"])]) for q in probes),
        "negative_probes": len(negatives),
        "negative_probes_reaching_discussion": sum(q[edition] == "discuss" for q in negatives),
    }


def main():
    data = load_probes()
    versions = {edition: score(*data, edition) for edition in ("initial", "revised")}
    print(json.dumps(versions, indent=2))
    # A "clean" initial run would erase the timing and reporting failures.
    old, new = versions.values()
    if (old["targets"] != dict(discussion=8, stop=12, exclude=18, measure=2)
            or old["wrong_outcomes"] != [6, 7, 8]
            or set(old["wrong_measures"]) != {9, 10}
            or sum(map(len, old["wrong_measures"].values())) != 10
            or old["measures"] != 32
            or new["targets"] != dict(discussion=11, stop=15, exclude=28, measure=2)
            or new["matching_probes"] != 56 or new["measures"] != 45):
        raise SystemExit("The observations no longer reproduce the recorded comparison")


if __name__ == "__main__":
    main()
