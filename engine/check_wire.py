"""Regression checks at the raw Lean CLI boundary and for the bounded compatibility mode."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess

EXECUTABLE = Path(__file__).resolve().parents[1] / ".lake/build/bin/wse-eval"
REQUEST = {
    "schemaVersion": "1.0.0",
    "decisionId": "synthetic-wire-check",
    "actionDate": "2030-01-01",
    "knowledgeDate": "2030-01-01",
    "profile": "synthetic",
    "coverageGaps": [],
    "alternatives": [{"id": "a", "label": 'Proof "候選"', "facts": {"p": "unknown"}, "costs": []}],
    "rules": [{
        "id": "require-p",
        "interpretationId": "synthetic",
        "profiles": ["synthetic"],
        "domains": ["synthetic"],
        "applies": {"op": "true"},
        "requires": {"op": "fact", "key": "p"},
        "effect": "block",
    }],
}


def call(payload: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([str(EXECUTABLE)], input=payload, text=True, capture_output=True, check=False)


def rejected(payload: str, diagnostic: str) -> None:
    result = call(payload)
    if result.returncode == 0 or result.stdout or diagnostic not in result.stderr:
        raise ValueError(f"invalid wire request did not fail closed: {result}")
    print(f"REJECTED {diagnostic}")


def accepted(request: dict) -> dict:
    result = call(json.dumps(request, ensure_ascii=False))
    result.check_returncode()
    return json.loads(result.stdout)


def check_scoped_ranking() -> None:
    # Instantiate the ChangeTargets premises and inspect the unproved serialization boundary.
    def plan(name: str, evidence: str, amount: int) -> dict:
        return {"id": name, "label": name, "facts": {"p": evidence, "active": "yes"},
                "costs": [{"id": "price", "category": "price", "currency": "TWD", "minorUnits": amount}]}

    cheap = plan("a", "conflict", 100)
    ready = plan("b", "yes", 200)
    request = {
        **REQUEST,
        "alternatives": [cheap, ready],
        "policy": {"objective": "lowest-total-cost", "currency": "TWD", "categories": ["price"]},
    }
    rejected(json.dumps({**request, "alternatives": [cheap, {**ready, "id": "a"}]}),
             "alternative IDs must be unique")
    reviewed = {**REQUEST["rules"][0], "applicabilityReviewBasis": {"op": "fact", "key": "active"}}
    scoped = {**request, "rules": [reviewed]}
    for payload in (request, scoped):
        result = accepted(payload)
        finding = result["alternatives"][0]["findings"][0]
        ranking = result["recommendation"]
        if (result["status"] != "review-required" or finding["evaluation"] != "unresolved"
                or finding["evidence"] != "conflicting" or ranking["eligibleIds"] != ["b"]
                or ranking["alternativeId"] != "b"
                or ranking["scores"] != [{"alternativeId": "b", "currency": "TWD", "minorUnits": 200}]):
            raise ValueError(f"conflict lost or cheaper unresolved candidate scored: {result}")
    exempt = {**cheap, "facts": {"p": "conflict", "active": "no"}}
    result = accepted({**scoped, "alternatives": [exempt, ready]})
    if (result["alternatives"][0]["findings"][0]["evaluation"] != "not-applicable"
            or result["recommendation"]["alternativeId"] != "a"):
        raise ValueError(f"irrelevant conflict suppressed an eligible option: {result}")
    result = accepted({**scoped, "coverageGaps": ["unmodeled"], "alternatives": [exempt, ready]})
    if (any(a["status"] != "review-required" for a in result["alternatives"])
            or result["recommendation"]["eligibleIds"] or result["recommendation"]["scores"]):
        raise ValueError(f"cost ranking survived a material scope gap: {result}")
    print("PASS active conflict, independent exclusion, material gaps and pre-cost ranking")


def main() -> None:
    check_scoped_ranking()
    rendered = json.dumps(REQUEST)
    rejected(rendered.replace('"profile": "synthetic"', '"profile": "other", "profile": "synthetic"'),
             "duplicate JSON object key 'profile'")
    rejected(rendered.replace('"p": "unknown"', '"p": "conflict", "p": "yes"'),
             "duplicate JSON object key 'p'")
    rejected(rendered.replace('"p": "unknown"', '"p": "conflict", "\\u0070": "yes"'),
             "duplicate JSON object key 'p'")
    result = accepted(REQUEST)
    if result["status"] != "review-required" or result["alternatives"][0]["label"] != 'Proof "候選"':
        raise ValueError(f"explicit unknown or Unicode string was changed: {result}")
    print("PASS explicit unknown with Unicode and escaped quotes")
    compatible = {**REQUEST, "compatibility": {"factKeys": ["p"]}}
    witness = accepted(compatible)["compatibility"]
    if witness["status"] != "compatible" or witness["valuationCount"] != 2 or witness["witness"] != {"p": True}:
        raise ValueError(f"failed to return the only compatible valuation: {witness}")
    print("PASS compatible synthetic constraints have the expected witness")
    reject_p = {
        **REQUEST["rules"][0],
        "id": "forbid-p",
        "requires": {"op": "not", "arg": {"op": "fact", "key": "p"}},
    }
    incompatible = accepted({**compatible, "rules": [*REQUEST["rules"], reject_p]})["compatibility"]
    if incompatible["status"] != "no-eligible-valuation" or incompatible["valuationCount"] != 2 or incompatible["witness"] is not None:
        raise ValueError(f"failed to exhaust the incompatible Boolean domain: {incompatible}")
    print("PASS incompatible synthetic constraints have no eligible valuation")
    rejected(json.dumps({**compatible, "compatibility": {"factKeys": []}}),
             "compatibility fact keys omit variables in rule")


if __name__ == "__main__":
    main()
