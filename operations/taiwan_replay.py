"""Verify Taiwan historical replay and the scoped activation of known amendments."""

import json

from wse.records import canonical, digest
from wse.taiwan import COMPANIES, assess

ELECTRONIC = "tw.fsc.financial-reports.electronic-filing"
FINANCIAL = "tw.sea.article36.annual-financial-filing"
CHAPTER = "tw.fsc.annual-report.issb-chapter"


def proposed(result):
    option = next(entry for entry in result["alternatives"] if entry["id"] == result["proposedAlternativeId"])
    return {finding["ruleId"]: finding for finding in option["findings"]}


def run():
    proof = []
    for company in COMPANIES:
        historical_inputs = {"variant": "next-cycle", "knowledgeDate": "2026-02-05"}
        historic = assess(company, "regulatory-change", historical_inputs)
        current = assess(company, "regulatory-change", {"variant": "next-cycle"})
        review_basis = assess(company, "regulatory-change")
        unrelated = assess(company, "fact-reuse")
        assert historic["status"] == "review-required"
        assert ELECTRONIC not in proposed(historic)
        assert proposed(current)[ELECTRONIC]["applicability"] == "applicable"
        assert proposed(current)[CHAPTER]["applicability"] == "applicable"
        assert proposed(review_basis)[ELECTRONIC]["applicability"] == "not-applicable"
        assert proposed(review_basis)[FINANCIAL]["evaluation"] == proposed(current)[FINANCIAL]["evaluation"]
        assert [record for record in unrelated["dependencies"] if record["id"] == ELECTRONIC] == []
        historic_replayed = assess(company, "regulatory-change", historical_inputs)
        assert canonical(historic) == canonical(historic_replayed)
        assert canonical(unrelated) == canonical(assess(company, "fact-reuse"))
        proof.append({
            "companyId": company,
            "historicalInputs": historical_inputs,
            "historicalAssessmentSha256": digest(canonical(historic)),
            "replayedHistoricalAssessmentSha256": digest(canonical(historic_replayed)),
            "currentPreparationSha256": digest(canonical(current)),
            "independentFactReuseSha256": digest(canonical(unrelated)),
            "newlyVisible": ELECTRONIC,
            "newCycleRules": [ELECTRONIC, CHAPTER],
            "currentActions": current["actions"],
            "impacts": [{"id": change["id"], "actor": change["actor"], "rules": change["affectedRuleIds"],
                         "changedProvisions": change["changedProvisions"]} for change in current["changeImpact"]],
        })
    return {"schemaVersion": "1.0.0", "result": "passed", "cases": proof}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
