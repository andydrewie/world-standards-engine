"""Score independently frozen reporting cases through the normal CLI."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from .run import ROOT, canonical, findings_for, read_pinned, sha256

FIXTURE = ROOT / "research/benchmark/reporting-workflow-v1.json"


def assess(arguments):
    run = subprocess.run(
        [sys.executable, "-m", "wse", *arguments],
        cwd=ROOT, capture_output=True, text=True, check=True, timeout=90,
    )
    return json.loads(run.stdout)


def discrepancies(expected, result, proposed, baseline):
    failures = []
    if result.get("status") != expected["status"]:
        failures.append(f"Expected decision {expected['status']}; received {result.get('status')}.")
    if result.get("proposedAlternativeId") != proposed:
        failures.append(f"Expected proposed alternative {proposed}.")
    actual_findings = findings_for(result, proposed)
    for rule_id, fields in expected["proposedFindings"].items():
        finding = actual_findings.get(rule_id, {})
        for key, value in fields.items():
            if finding.get(key) != value:
                failures.append(f"{rule_id} {key}: expected {value!r}; received {finding.get(key)!r}.")
    if "alternativeStatuses" in expected:
        actual_statuses = {item["id"]: item["status"] for item in result.get("alternatives", [])}
        if actual_statuses != expected["alternativeStatuses"]:
            failures.append(f"Alternative statuses differ from the frozen expectations: {actual_statuses}.")
    if "recommendation" in expected:
        recommendation = result.get("recommendation", {}).get("alternativeId")
        if recommendation != expected["recommendation"]:
            failures.append(f"Expected recommendation {expected['recommendation']}; received {recommendation}.")
    report = result.get("evidence", {}).get(proposed, {}).get("xbrl", {})
    if "reportingState" in expected and report.get("state") != expected["reportingState"]:
        failures.append(f"Expected report state {expected['reportingState']}; received {report.get('state')}.")
    if "issuedNamespaces" in expected:
        reported_namespaces = {fact["concept"]["namespace"] for fact in report.get("assertions", [])}
        if not set(expected["issuedNamespaces"]).issubset(reported_namespaces):
            failures.append("The accepted evidence does not contain both pinned issued namespaces.")
    baseline_findings = findings_for(baseline, proposed)
    for rule_id in expected.get("unchangedComparedToBaseline", []):
        if rule_id not in actual_findings or actual_findings[rule_id] != baseline_findings.get(rule_id):
            failures.append(f"Unrelated finding {rule_id} was not preserved.")
    return failures


def score(fixture):
    digest = fixture.with_suffix(".sha256").read_text().split()[0]
    lock = read_pinned(fixture, digest)
    rows = []
    baseline = {}
    for index, case in enumerate(lock["cases"]):
        arguments = lock["defaultArguments"] + case["arguments"]
        try:
            result = assess(arguments)
            if index == 0:
                baseline = result
            failures = discrepancies(case["expected"], result, lock["proposedAlternativeId"], baseline)
            replayed = canonical(result) == canonical(assess(arguments))
            if not replayed:
                failures.append("The same CLI assessment did not replay to an equivalent record.")
        except (ValueError, subprocess.SubprocessError) as error:
            result = {}
            replayed = False
            diagnostic = getattr(error, "stderr", None) or str(error)
            failures = [f"The normal CLI did not return a valid assessment: {diagnostic.strip()}"]
        rows.append({
            "id": case["id"], "severity": case["severity"],
            "expectedStatus": case["expected"]["status"], "actualStatus": result.get("status"),
            "resultSha256": sha256(canonical(result)) if result else None,
            "inputSha256": result.get("evaluator", {}).get("inputSha256"),
            "binarySha256": result.get("evaluator", {}).get("binarySha256"),
            "replayed": replayed, "discrepancies": failures,
        })
    failed = sum(bool(row["discrepancies"]) for row in rows)
    return {
        "schemaVersion": "1.0.0", "lockId": lock["lockId"], "lockSha256": digest,
        "frozenAt": lock["frozenAt"], "adjudication": lock["adjudication"],
        "caseCount": len(rows), "passed": len(rows) - failed, "failed": failed,
        "observations": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = score(FIXTURE)
    encoded = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(encoded)
    else:
        sys.stdout.write(encoded)
    return bool(result["failed"])


if __name__ == "__main__":
    raise SystemExit(main())
