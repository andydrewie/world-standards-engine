"""Score the frozen WSE-027 matrix through the company workbench."""

import hashlib
import json
from pathlib import Path

from wse.taiwan import assess, decision_brief


def main():
    folder = Path(__file__).resolve().parent
    raw = (folder / "expected-cases-v2.json").read_bytes()
    expected_digest = (folder / "expected-cases-v2.sha256").read_text().strip()
    if hashlib.sha256(raw).hexdigest() != expected_digest:
        raise ValueError("WSE-027 frozen expectation digest disagrees with its lock")
    cases = json.loads(raw)["cases"]
    builds = set()
    for case in cases:
        overrides = {key: case[key] for key in ("variant", "inputs", "knowledgeDate", "actionDate") if key in case}
        context = (case["companyId"], overrides)
        result = assess(case["companyId"], "assurance-evidence-fit", overrides)
        build = result["evaluator"]
        builds.add(build["binarySha256"])
        alternatives = {option["id"]: option for option in result["alternatives"]}
        reuse = alternatives["reuse-assurance"]
        collected = alternatives["collect-scoped-assurance"]
        assert result["status"] == reuse["status"] == case["expectedStatus"], context
        assert collected["status"] == case["collectionStatus"], context
        expected = case["finding"]
        finding = next(row for row in reuse["findings"] if row["ruleId"] == expected["ruleId"])
        assert finding["evaluation"] == expected["evaluation"], context
        expected_mode = "public-evidence" if case["variant"] in {"baseline", "underlying"} else "hypothetical"
        assert reuse["evidenceMode"] == expected_mode, context
        assert collected["evidenceMode"] == "public-evidence", context
        for language in ("en", "zh-Hant"):
            brief = decision_brief(result, language)
            assert build["inputSha256"] in brief and build["binarySha256"] in brief, context
            assert result["evidence"]["workspace"]["title"][language] in brief, context
            if case["variant"] == "underlying" and reuse["status"] == "ready-within-assessed-scope":
                source_id = "wse.src.tw.assurance.tsmc-2025-ghg-statement"
                assert "C882931-2025-AG-TWN-DNV-Rev.1" in brief, context
                assert result["provenance"]["sources"][source_id]["url"] in brief, context
                assert source_id in {row["id"] for row in result["dependencies"]}, context
    assert len(builds) == 1, builds
    print(f"{len(cases)} frozen WSE-027 cases and bilingual briefs passed. Lean SHA-256 {builds.pop()}")


if __name__ == "__main__":
    main()
