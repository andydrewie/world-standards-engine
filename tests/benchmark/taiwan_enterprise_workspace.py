"""Evaluate the independently frozen workspace cases and check their portable traces."""

import argparse
import json
from pathlib import Path

from wse.records import ROOT, canonical, digest, load
from wse.taiwan import assess, decision_brief

LOCK = ROOT / "research/benchmark/taiwan-enterprise-workspace-v2.json"


def score(lock=LOCK):
    frozen_digest = lock.with_suffix(".sha256").read_text().strip()
    if digest(lock.read_bytes()) != frozen_digest:
        raise ValueError("Workspace benchmark differs from its frozen inputs")
    frozen = load(lock)
    observations = []
    for case in frozen["cases"]:
        args = (case["company"], case["workflow"], case["overrides"])
        result = assess(*args)
        expected = case["expected"]
        options = {option["id"]: option for option in result["alternatives"]}
        selected = options[result["proposedAlternativeId"]]
        findings = {row["ruleId"]: row["evaluation"] for row in selected["findings"]}
        errors = []
        if result["status"] != expected["status"]:
            errors.append(f'Status {result["status"]} disagrees with {expected["status"]}')
        for key, value in expected["findings"].items():
            if findings.get(key) != value:
                errors.append(f"{key}: expected {value}, observed {findings.get(key)}")
        for identifier, status in expected.get("alternativeStatuses", {}).items():
            actual = options[identifier]["status"]
            if actual != status:
                errors.append(f"{identifier}: expected {status}, observed {actual}")
        for identifier, rules in expected.get("alternativeFindings", {}).items():
            option = options[identifier]
            actual = {row["ruleId"]: row["evaluation"] for row in option["findings"]}
            for key, value in rules.items():
                if actual.get(key) != value:
                    errors.append(f"{identifier} / {key}: expected {value}, observed {actual.get(key)}")
        if result["companyId"] != case["company"] or result["workflowId"] != case["workflow"]:
            errors.append("Company or workflow identity differs from the request")
        if not result["evidence"].get("workspace", {}).get("sections"):
            errors.append("No workspace evidence")
        sources = result["provenance"]["sources"]
        for finding in selected["findings"]:
            rule = result["provenance"]["rules"].get(finding["ruleId"])
            if not rule:
                errors.append(f'Missing rule for {finding["ruleId"]}')
                continue
            reading = result["provenance"]["interpretations"].get(rule["interpretationId"], {})
            if not any(ref["sourceId"] in sources and sources[ref["sourceId"]]["version"] == ref["sourceVersion"]
                       for ref in reading.get("sourceRefs", [])):
                errors.append(f'Missing versioned source for {finding["ruleId"]}')
        if not any(row["kind"] == "source" for row in result["dependencies"]):
            errors.append("No source dependencies on a scoped result")
        bound_sources = {row["id"] for row in result["dependencies"] if row["kind"] == "source"}
        for identifier in expected.get("boundSourceIds", []):
            if identifier not in bound_sources or sources[identifier]["decisionUse"] != "bound-evidence":
                errors.append(f"Expected bound source {identifier}")
        for identifier in expected.get("unboundSourceIds", []):
            if identifier in bound_sources or identifier in sources:
                errors.append(f"Unexpected source at the assessment cutoff {identifier}")
        sem = result["evaluator"]
        for language in ("en", "zh-Hant"):
            brief = decision_brief(result, language)
            heading = result["evidence"]["workspace"]["title"][language]
            if heading not in brief or sem["binarySha256"] not in brief or sem["inputSha256"] not in brief or "https://" not in brief:
                errors.append(f"Incomplete {language} brief trace")
            for identifier in expected.get("boundSourceIds", []):
                if identifier in sources and sources[identifier]["url"] not in brief:
                    errors.append(f"Missing {language} brief link for {identifier}")
        replay = canonical(result) == canonical(assess(*args))
        if not replay:
            errors.append("Different replay")
        observations.append({"id": case["id"], "workflow": case["workflow"], "company": case["company"],
                             "expectedStatus": expected["status"], "status": result["status"], "findings": findings,
                             "trace": sem, "assessmentSha256": digest(canonical(result)),
                             "exactReplay": replay, "errors": errors})
    false_clearances = sum(row["status"] == "ready-within-assessed-scope" and row["expectedStatus"] != row["status"]
                           for row in observations)
    return {"schemaVersion": "1.0.0", "lockSha256": frozen_digest, "adjudication": frozen["adjudication"],
            "caseCount": len(observations), "passed": sum(not row["errors"] for row in observations),
            "criticalFalseClearances": false_clearances, "observations": observations}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lock", type=Path, default=LOCK)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = score(args.lock)
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(output)
    else:
        print(output, end="")
    return 0 if result["passed"] == result["caseCount"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
