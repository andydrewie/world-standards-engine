"""Read back nine fictional reviews and two receiver comparisons using the local evaluator."""
import json
from copy import deepcopy

from wse import treasury, treasury_examples, treasury_recheck
from wse.records import ROOT, canonical, load

# Example, December 2026 cutoff, register condition, dated finding, submission handoff,
# later records and reason to reassess. Expectations were specified independently of this run.
CASES = (
    ("limit",   16, "matched",  "hold",         "hold-proposal", 0, None),
    ("change",  15, "matched",  "investigate",  "seek-evidence", 0, None),
    ("initial", 14, "matched",  "human-review", "human-review",  0, None),
    ("limit",   14, "matched",  "human-review", "reassess",      2, "later-in-file"),
    ("initial", 14, "newer",    "human-review", "reassess",      0, "register-newer"),
    ("limit",   15, "matched",  "investigate",  "reassess",      1, "later-in-file"),
    ("limit",   19, "matched",  "hold",         "reassess",      0, "past-action"),
    ("initial", 14, "unknown",  "human-review", "reassess",      0, "register-unknown"),
    ("initial", 14, "mismatch", "human-review", "reassess",      0, "file-mismatch"),
)
DENIED = {"approve": False, "execute": False, "publish": False}


def check_fields(result, expected):
    for key, value in expected.items():
        if key not in result or canonical(result[key]) != canonical(value):
            raise ValueError(f"Unexpected field {key}")


def review(name, day, state, status, handoff, later, reason):
    packet = treasury_examples.example(name)
    cutoff = f"2026-12-{day:02}"
    packet["request"]["cutoff"] = cutoff
    if state == "mismatch":
        packet["register"]["expectedSha256"] = "0" * 64
    else:
        packet["register"]["state"] = state
    result = treasury.evaluate(packet)
    expected = dict(cutoff=cutoff, actionDate="2026-12-18", status=status, handoff=handoff,
                    historicalOnly=bool(reason), excludedLater=later, staleReasons=[reason] if reason else [])
    check_fields(result, dict(expected, version="treasury-result/1", permissions=DENIED))
    if treasury.verify(packet, result) != handoff:
        raise ValueError("Rerun changed the handoff")
    return {key: result[key] for key in expected}


def compare():
    folder = ROOT / "cases/treasury"
    packet, statement = load(folder / "limit.json"), load(folder / "register.json")
    result = treasury.evaluate(packet)
    saved = deepcopy(result)
    observed = {}
    for day, handoff in (("2026-12-16", "hold-proposal"), ("2026-12-17", "reassess")):
        receipt = treasury_recheck.recheck(packet, result, day, statement)
        check_fields(receipt, dict(version="treasury-recheck/1", handoff=handoff, permissions=DENIED,
                                   savedStatus="hold", savedHandoff="hold-proposal",
                                   savedResultSha256=saved["digest"], blocking=saved["blocking"]))
        if canonical(result) != canonical(saved) or {"status", "excludedLater"}.intersection(receipt):
            raise ValueError("A comparison must stay separate from the dated result")
        observed[day] = receipt["handoff"]
    return observed


if __name__ == "__main__":
    print(json.dumps({"synthetic_reviews": [review(*c) for c in CASES], "receiver": compare()}, indent=2))
