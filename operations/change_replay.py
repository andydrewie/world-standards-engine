"""Replay the ECO-17 evidence timeline, then challenge the package in isolation.

All event times describe a simulation. New evidence creates a new research
assessment. A malformed package must produce no assessment at all.
"""

import argparse
import json
from pathlib import Path
from unittest.mock import patch

from wse import change
from wse.records import ROOT, canonical, digest, index_unique, load, validate
from .journal import Journal

BEFORE = ROOT / "runs/2026-12-12-change/omission-before.json"
CONTROLLER = "internal.change.controller"
# Expected changes for this fixture only. Other evidence updates could affect
# dependencies without changing the outcome (e.g. a redundant operand).
TIMELINE = (
    ("2026-12-12", "review-required", "retain", set()),
    ("2026-12-15", "ready-within-assessed-scope", "switch", {"tw.change.sheet", "contract.change.consent"}),
    ("2026-12-18", "blocked-under-assessed-rules", "retain", {CONTROLLER}),
)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sha(record):
    return digest(canonical(record))


def envelope(result):
    dependencies = []
    for option, record in result["options"].items():
        for key, history in record["history"].items():
            dependencies.append({"kind": "observation", "id": f"{option}.{key}", "version": sha(history[-1])})
        for item in record["evidence"]:
            dependencies.append({"kind": "evidence", "id": f"{option}.{item['id']}", "version": item["sha256"]})
    for kind in ("rules", "interpretations", "sources"):
        for key, record in sorted(result["provenance"][kind].items()):
            dependencies.append({"kind": kind, "id": key, "version": sha(record)})
    return {
        **{k: result[k] for k in ("schemaVersion", "decisionId", "actionDate", "knowledgeDate")},
        "dependencies": dependencies, "evaluator": result["provenance"]["execution"], "result": result,
    }


def impact(old, new, expected):
    """Compare dependency selection to actual changes in the full Lean findings."""
    rules = old["provenance"]["rules"]
    check(rules == new["provenance"]["rules"], "Rule drift during an evidence-only replay")
    prior = index_unique(old["alternatives"], "prior option")
    after = index_unique(new["alternatives"], "revised option")
    check(prior.keys() == after.keys() == {"switch", "retain", "backup"}, "Inconsistent plans")
    changes, controls = {}, {}
    for option in sorted(prior):
        a, b = old["options"][option], new["options"][option]
        changed = {k for k in a["facts"] if a["facts"][k] != b["facts"][k]}
        predicted = {key for key, rule in rules.items() if changed.intersection(rule["factKeys"])}
        left = {row["ruleId"]: row for row in prior[option]["findings"]}
        right = {row["ruleId"]: row for row in after[option]["findings"]}
        check(left.keys() == right.keys() == rules.keys(), "Missing finding in evidence replay")
        observed = {k for k in left if left[k] != right[k]}
        check(predicted == observed == (expected if option == "switch" else set()),
              f"Unexpected impact on {option}: selected {predicted}, observed {observed}")
        if not observed:
            check(not changed and prior[option] == after[option], f"Control drift on {option}")
            controls[option] = sha(after[option])
            continue
        changes[option] = {
            "observations": {key: rows[-1] for key, rows in b["history"].items() if rows != a["history"][key]},
            "findings": {
                key: {"facts": sorted(changed.intersection(rules[key]["factKeys"])),
                      "before": left[key]["evaluation"], "after": right[key]["evaluation"]}
                for key in sorted(observed)
            },
        }
    return {"affected": changes, "unchangedAlternativeSha256": controls}


def omission_drill():
    """Temporarily substitute malformed data in this process. Never rewrite an input."""
    original = load(BEFORE)
    cases = {row["mutatedField"]: row["request"] for row in original["cases"]}
    check(cases.keys() == {"events", "scopeGaps"}, "Both archived omissions are required")
    cases["rules"] = {"company": "umc", "knowledge": "2026-12-18"}
    cases["expression"] = cases["rules"]
    prior = {row["mutatedField"]: row["substitutedCanonicalSha256"] for row in original["cases"]}
    checks = []
    for field, request in cases.items():
        path = change.BASE / ("rules.json" if field in {"rules", "expression"} else "pilot.json")
        intact = change.assess(request)
        mutated = load(path)
        if field == "rules":
            mutated = [rule for rule in mutated if rule["id"] != CONTROLLER]
        elif field == "expression":
            # A schema-valid edit that retains all rule IDs, but removes the digest prerequisite.
            rule = index_unique(mutated, "rule")[CONTROLLER]
            rule["requires"] = {"op": "fact", "key": "configuration"}
            validate("rule", rule)
        elif field == "events":
            check(mutated[field].pop()["id"] == "replacement", "Expected the replacement inventory event")
        else:
            mutated[field] = []
        if field in prior:
            check(sha(mutated) == prior[field], "Mutation differs from the historical reproducer")
        supplied = False

        def substitute(filename):
            nonlocal supplied
            if filename == path:
                supplied = True
                return mutated
            return load(filename)

        with patch.object(change, "load", substitute):
            try:
                change.assess(request)
            except ValueError as error:
                check(supplied, "Package rejected before the fault injection ran")
                reason = str(error)
                check("Suspended ECO-17 package" in reason and path.name in reason,
                      f"Unexpected rejection of {field}: {reason}")
            else:
                raise ValueError(f"An incomplete {field} package produced an assessment")
        restored = change.assess(request)
        check(canonical(intact) == canonical(restored), f"Unstable {field} recovery")
        status = "review-required" if field == "scopeGaps" else "blocked-under-assessed-rules"
        check(restored["status"] == status, f"Wrong restored outcome for {field}")
        checks.append({
            "mutation": field, "request": request,
            "artifact": str(path.relative_to(ROOT)), "substitutedCanonicalSha256": sha(mutated),
            "rejection": reason, "restoredStatus": status, "restoredResultSha256": sha(restored),
        })
    return {"baseline": str(BEFORE.relative_to(ROOT)), "baselineSha256": digest(BEFORE.read_bytes()),
            "initialScore": original["before"], "rejectedAndRecovered": checks}


def run(journal_path=None):
    journal = Journal()
    previous, timeline = {}, []
    for day, status, winner, expected in TIMELINE:
        for company in ("umc", "tsmc"):
            request = {"company": company, "knowledge": day}
            result = change.assess(request)
            check(result["actionDate"] == "2027-01-15" and result["knowledgeDate"] == day, "Wrong cutoff")
            check((result["status"], result["recommendation"]["alternativeId"]) == (status, winner),
                  f"Unexpected pilot result for {company} on {day}")
            summary = {
                **request, "status": result["status"], "recommendation": result["recommendation"]["alternativeId"],
                "resultSha256": sha(result), "inputSha256": result["provenance"]["execution"]["inputSha256"],
            }
            if company in previous:
                summary["impact"] = impact(previous[company], result, expected)
            previous[company] = result
            journal.record_assessment(envelope(result), recorded_at=day + "T12:00:00Z", inputs=request)
            timeline.append(summary)

    archive = journal.export()
    faults = omission_drill()
    verified = Journal.load(archive, expected_head=journal.head)
    check(len(verified.events) == len(timeline) == 6, "Expected two profiles at each of three cutoffs")
    for row, event in zip(timeline, verified.events, strict=True):
        original = verified.assessment(event["payload"]["assessmentHash"], as_of=event["recordedAt"])["result"]
        replay = change.assess(original["request"])
        check(sha(original) == row["resultSha256"] == sha(replay), "Historical result failed to reproduce")
        row["replaySha256"] = sha(replay)
    if journal_path:
        with journal_path.open("x", encoding="utf-8") as output:
            output.write(archive)
    return {
        "schemaVersion": "1.0.0", "decision": "ECO-17", "actionDate": "2027-01-15",
        "scope": "Synthetic pilot, simulated journal timestamps. No operational approval.",
        "binarySha256": previous["umc"]["provenance"]["execution"]["binarySha256"],
        "timeline": timeline, "journalHead": verified.head, "journalSha256": digest(archive.encode()),
        "faultInjection": faults,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Save the summary to a new JSON file")
    parser.add_argument("--journal", type=Path, help="Save complete historical assessments to a new JSONL file")
    args = parser.parse_args()
    if args.output and (args.output.exists() or args.output == args.journal):
        parser.error("Choose a new report path distinct from the journal")
    report = run(args.journal)
    if args.output:
        with args.output.open("x", encoding="utf-8") as output:
            json.dump(report, output, ensure_ascii=False, indent=2)
            output.write("\n")
    for row in report["timeline"]:
        print(row["company"], row["knowledge"], row["status"], "→", row["recommendation"], row["resultSha256"])
    print("All historical hashes reproduced. All four package mutations rejected and recovered.")


if __name__ == "__main__":
    main()
