"""Demonstrate detection of one omitted exception in a temporary benchmark input."""
import json

if __package__:
    from .run import ROOT, canonical, compare, invoke, load_suites, make_input, sha256
else:
    from run import ROOT, canonical, compare, invoke, load_suites, make_input, sha256


CASE_ID = "P-09-fcc-exempt-equipment"
RULE_ID = "us.fcc.15.101.class-a-authorization"


def frozen_inputs():
    lock, suites = load_suites(ROOT / "research/benchmark/critical-lock-v1.json")
    suite, rules = next((suite, rules) for suite, rules in suites
                        if suite["suiteId"] == "scoped-investigations-v1")
    case = next(case for case in suite["cases"] if case["id"] == CASE_ID)
    baseline = make_input(suite["defaults"], case["input"], rules)
    omitted_exception = {"op": "not", "arg": {"op": "fact", "key": "fcc.authorizationExemption"}}
    rule = rules[RULE_ID]
    conditions = rule["applies"]["args"]
    if conditions.count(omitted_exception) != 1:
        raise ValueError("Expected exactly one authorization exception in the frozen definition.")
    changed_condition = {**rule["applies"], "args": [
        condition for condition in conditions if condition != omitted_exception
    ]}
    mutation = {**baseline, "rules": [{**rule, "applies": changed_condition}]}
    return lock, suite, rules, case, baseline, mutation


def main():
    lock, _, _, case, baseline, mutation = frozen_inputs()
    command = [str(ROOT / ".lake/build/bin/wse-eval")]
    results = []
    for name, payload in (("baseline", baseline), ("exception-omitted", mutation)):
        input_bytes = canonical(payload)
        output = invoke(command, input_bytes)
        results.append({
            "name": name,
            "inputSha256": sha256(input_bytes),
            "status": (output["result"] or {}).get("status"),
            "discrepancies": compare(case["expected"], output, payload["proposedAlternativeId"]),
        })

    baseline_result, changed = results
    detected = (not baseline_result["discrepancies"]
                and changed["status"] == "blocked-under-assessed-rules"
                and bool(changed["discrepancies"]))
    print(json.dumps({
        "benchmarkLockId": lock["lockId"],
        "caseId": CASE_ID,
        "defect": "Omitted independently established authorization exemption in pinned FCC gate.",
        "source": case["rationale"],
        "detected": detected,
        "observations": results,
    }, indent=2))
    return not detected


if __name__ == "__main__":
    raise SystemExit(main())
