"""Replay the frozen WSE-039 benchmark with the shared evaluation stack."""

from pathlib import Path

from wse.records import digest, load
from wse.taiwan import assess, decision_brief


WORKFLOW = "facility-change-of-use"
CASE_DIR = Path(__file__).resolve().parent


def verify():
    fixture_path = CASE_DIR / "expected-cases.json"
    if digest(fixture_path.read_bytes()) != fixture_path.with_suffix(".sha256").read_text().strip():
        raise ValueError("WSE-039 frozen expectation digest disagrees with its lock")
    fixture = load(fixture_path)
    required_sources = {source["id"] for source in load(CASE_DIR / "bundle.json")["sources"]}
    for case in fixture["cases"]:
        parameters = {name: case.get(name, fixture[name]) for name in ("actionDate", "knowledgeDate")}
        parameters.update(variant=case["variant"], inputs=case["inputs"])
        assessment = assess(case["companyId"], WORKFLOW, parameters)
        alternatives = {row["id"]: row for row in assessment["alternatives"]}
        routes = (("proceed-with-change", "expectedProposed", "expectedRule"),
                  ("defer-change", "expectedDeferred", "expectedDeferredRule"))
        for alternative_id, expected_status, expected_rule in routes:
            alternative = alternatives[alternative_id]
            assert alternative["status"] == case[expected_status], (case["id"], alternative)
            if expected_rule in case:
                finding = next(row for row in alternative["findings"] if row["ruleId"] == case["ruleId"])
                assert finding["evaluation"] == case[expected_rule], (case["id"], finding)
        for language in ("en", "zh-Hant"):
            brief = decision_brief(assessment, language)
            assert all(source in brief for source in required_sources), (case["id"], language)
        print(f"PASS {case['id']}")
    print(f"WSE-039 {len(fixture['cases'])} cases verified against Lean {assessment['evaluator']['binarySha256']}")


if __name__ == "__main__":
    verify()
