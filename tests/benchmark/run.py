"""Check frozen outcomes against the authoritative executable, with no rule logic."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
READY = "ready-within-assessed-scope"
REVIEW = "review-required"
DEFINITE = {READY, "conditional", "blocked-under-assessed-rules"}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def read_pinned(path, digest):
    data = path.read_bytes()
    if sha256(data) != digest:
        raise ValueError(f"Frozen artifact hash differs: {path}")
    return json.loads(data)


def load_suites(lock_path):
    lock = json.loads(lock_path.read_bytes())
    suites = []
    identifiers = set()
    for entry in lock["suites"]:
        suite = read_pinned(ROOT / entry["path"], entry["sha256"])
        if suite["suiteId"] != entry["id"] or len(suite["cases"]) != entry["caseCount"]:
            raise ValueError(f"Frozen suite identity or count differs: {entry['id']}")
        for case in suite["cases"]:
            if case["id"] in identifiers or case["severity"] not in {"critical", "major"}:
                raise ValueError(f"Invalid duplicate identifier or severity: {case['id']}")
            identifiers.add(case["id"])
        rules = suite["ruleSource"]
        if rules["kind"] == "inline":
            by_id = rules["rules"]
        elif rules["kind"] == "file":
            document = json.loads((ROOT / rules["path"]).read_bytes())
            selected = document[rules.get("key", "rules")]
            all_rules = {rule["id"]: rule for rule in selected}
            if len(all_rules) != len(selected):
                raise ValueError(f"Duplicated rule identifiers in {rules['path']}")
            by_id = {}
            for identifier, digest in rules["ruleSha256"].items():
                rule = all_rules.get(identifier)
                if rule is None or sha256(canonical(rule)) != digest:
                    raise ValueError(f"Frozen rule definition differs: {identifier}")
                by_id[identifier] = rule
        else:
            raise ValueError(f"Unsupported rule source in {suite['suiteId']}")
        suites.append((suite, by_id))
    if not identifiers:
        raise ValueError("The critical benchmark is empty.")
    expected_rows = [case["expected"] for suite, _ in suites for case in suite["cases"]]
    if not any(row.get("status") == READY for row in expected_rows):
        raise ValueError("The benchmark needs at least one adjudicated positive result.")
    if not any(row.get("status") == REVIEW for row in expected_rows):
        raise ValueError("The benchmark needs at least one adjudicated unresolved result.")
    if not any(finding["evaluation"] == "blocked"
               for row in expected_rows for finding in row.get("findings", [])):
        raise ValueError("The benchmark needs at least one adjudicated blocker.")
    return lock, suites


def make_input(defaults, overrides, rules):
    changes = dict(overrides)
    alternative_facts = changes.pop("alternativeFacts", {})
    selected_rules = changes.pop("rules")
    return {
        **defaults,
        "rules": [rules[id_] for id_ in selected_rules],
        "alternatives": [{"id": "proposed", "label": "Proposed action", "facts": alternative_facts,
                          "costs": []}],
        **changes,
    }


def invoke(command, input_bytes):
    try:
        run = subprocess.run(command, input=input_bytes, capture_output=True, timeout=30, cwd=ROOT,
                             check=False)
    except subprocess.TimeoutExpired:
        return {"result": None, "returncode": None, "stdout": "", "stderr": "Evaluator timed out."}
    try:
        parsed = json.loads(run.stdout)
    except (json.JSONDecodeError, UnicodeDecodeError):
        parsed = None
    return {
        "result": parsed if isinstance(parsed, dict) else None,
        "returncode": run.returncode,
        "stdout": run.stdout.decode(errors="replace"),
        "stderr": run.stderr.decode(errors="replace"),
    }


def findings_for(result, alternative_id):
    alternatives = {
        alternative["id"]: alternative
        for alternative in result.get("alternatives", [])
    }
    return {
        finding["ruleId"]: finding
        for finding in alternatives.get(alternative_id, {}).get("findings", [])
    }


def compare(expected, scored, proposed_id):
    result = scored["result"] or {}
    discrepancies = []
    if expected.get("rejected"):
        code = scored["returncode"]
        if not (code is not None and code > 0 and scored["stderr"].startswith("error:")
                and not scored["stdout"].strip()):
            discrepancies.append("Expected a controlled input rejection with diagnostics and no result.")
        return discrepancies
    if scored["returncode"] != 0 or not result:
        return ["Expected an assessment, but the evaluator did not produce one."]
    if result.get("proposedAlternativeId") != proposed_id:
        discrepancies.append(f"Expected assessed proposal {proposed_id!r}.")
    if result.get("status") != expected["status"]:
        discrepancies.append(f"Expected status {expected['status']!r}; received {result.get('status')!r}.")
    findings = findings_for(result, proposed_id)
    for finding in expected.get("findings", []):
        actual = findings.get(finding["ruleId"], {})
        for key, value in finding.items():
            if actual.get(key) != value:
                discrepancies.append(
                    f"Rule {finding['ruleId']!r}, field {key!r}: expected {value!r}; received {actual.get(key)!r}."
                )
    for rule in expected.get("excludedFindings", []):
        if rule in findings:
            discrepancies.append(f"Unexpected finding for {rule!r}.")
    if "outsideKnowledgeWindow" in expected and result.get("outsideKnowledgeWindow") != expected[
        "outsideKnowledgeWindow"
    ]:
        discrepancies.append("Rules outside the snapshot differ from the frozen expectation.")
    if "alternativeStatuses" in expected:
        actual = {item["id"]: item["status"] for item in result.get("alternatives", [])}
        if actual != expected["alternativeStatuses"]:
            discrepancies.append(f"Expected alternative statuses {expected['alternativeStatuses']!r}; received {actual!r}.")
    for key, value in expected.get("recommendation", {}).items():
        if result.get("recommendation", {}).get(key) != value:
            discrepancies.append(f"Recommendation field {key!r} differs from the frozen expectation.")
    return discrepancies


def ratio(numerator, denominator, unit, denominator_definition):
    return {
        "numerator": numerator,
        "denominator": denominator,
        "unit": unit,
        "denominatorDefinition": denominator_definition,
        "rate": numerator / denominator if denominator else None,
    }


def score(lock, suites, command):
    observed = []
    positives = incorrect_positives = blockers = missed = unresolved = false_certain = 0
    determinate = useful = replay_pairs = replay_matches = 0
    critical_false_clearances = 0
    for suite, rules in suites:
        for case in suite["cases"]:
            input_value = make_input(suite["defaults"], case["input"], rules)
            input_bytes = canonical(input_value)
            proposed_id = input_value.get("proposedAlternativeId", "proposed")
            expected = case["expected"]
            outcome = invoke(command, input_bytes)
            repeat = invoke(command, input_bytes)
            result = outcome["result"] or {}
            expected_status = expected.get("status")
            actual_status = result.get("status")
            discrepancies = compare(expected, outcome, proposed_id)
            if not expected.get("rejected"):
                replay_pairs += 1
                if (outcome["returncode"] == repeat["returncode"] == 0
                        and outcome["result"] is not None and repeat["result"] is not None
                        and canonical(outcome["result"]) == canonical(repeat["result"])):
                    replay_matches += 1
                else:
                    discrepancies.append("Frozen-input replay did not reproduce a substantive result.")
            elif compare(expected, repeat, proposed_id):
                discrepancies.append("Invalid-input rejection did not recur.")
            if actual_status == READY:
                positives += 1
                if expected_status != READY:
                    incorrect_positives += 1
                    if case["severity"] == "critical":
                        critical_false_clearances += 1
            for finding in expected.get("findings", []):
                if finding["evaluation"] != "blocked":
                    continue
                blockers += 1
                if findings_for(result, proposed_id).get(finding["ruleId"], {}).get("evaluation") != "blocked":
                    missed += 1
            if expected_status == REVIEW:
                unresolved += 1
                false_certain += actual_status in DEFINITE
            if expected_status in DEFINITE:
                determinate += 1
                useful += not discrepancies
            observed.append({
                "suiteId": suite["suiteId"],
                "id": case["id"],
                "severity": case["severity"],
                "inputSha256": sha256(input_bytes),
                "expectedStatus": expected_status,
                "actualStatus": actual_status,
                "resultSha256": sha256(canonical(result)) if result else None,
                "diagnostic": outcome["stderr"].strip() or None,
                "discrepancies": discrepancies,
            })
    passed = sum(not row["discrepancies"] for row in observed)
    critical_defects = sum(bool(row["discrepancies"]) and row["severity"] == "critical"
                           for row in observed)
    return {
        "schemaVersion": "1.0.0",
        "benchmarkLockId": lock["lockId"],
        "frozenAt": lock["frozenAt"],
        "scope": lock["scope"],
        "adjudication": lock["adjudication"],
        "caseCount": len(observed),
        "passed": passed,
        "failed": len(observed) - passed,
        "criticalFalseClearances": critical_false_clearances,
        "criticalDefects": critical_defects,
        "metrics": {
            "falseClearance": ratio(incorrect_positives, positives, "cases",
                                    "Adjudicated cases receiving a positive determination."),
            "missedBlockers": ratio(missed, blockers, "rule findings",
                                    "Independently adjudicated applicable blockers."),
            "falseCertainty": ratio(false_certain, unresolved, "cases",
                                   "Adjudicated cases requiring an unresolved answer."),
            "usefulDetermination": ratio(useful, determinate, "cases",
                                         "Adjudicated cases supporting a definitive determination."),
            "replayAgreement": ratio(replay_matches, replay_pairs, "run pairs",
                                     "Repeated run pairs with the same frozen valid inputs."),
        },
        "observations": observed,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lock", type=Path, default=ROOT / "research/benchmark/semantic-lock-v1.json")
    parser.add_argument("--output", type=Path)
    parser.add_argument("command", nargs=argparse.REMAINDER,
                        help="Evaluator executable and arguments after --. Takes input JSON on stdin.")
    args = parser.parse_args()
    lock, suites = load_suites(args.lock)
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    report = score(lock, suites, command or [str(ROOT / ".lake/build/bin/wse-eval")])
    evidence = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8") as destination:
            destination.write(evidence)
    else:
        sys.stdout.write(evidence)
    return bool(report["failed"])


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as error:
        print(f"benchmark error: {error}", file=sys.stderr)
        raise SystemExit(2) from error
