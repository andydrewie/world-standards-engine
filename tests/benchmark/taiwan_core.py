"""Score frozen Taiwan engine repairs through the service and authoritative Lean evaluator."""

import argparse
from copy import deepcopy
import json
from pathlib import Path
from unittest.mock import patch

from wse import service

from .run import ROOT, canonical, read_pinned, sha256

FIXTURE = ROOT / "research/benchmark/taiwan-core-v1.json"


def _probe(case, review_fixture):
    scenario_id = case["scenarioId"]
    scenarios = deepcopy(service.list_scenarios())
    scenario = next(row for row in scenarios if row["id"] == scenario_id)
    probe = case["probe"]
    registry = service._registry

    def registry_with_revision(name, definition):
        records = registry(name, definition)
        if definition == "interpretation" and probe.endswith("under-dated-review"):
            revision = dict(review_fixture)
            identity = revision.pop("interpretationId")
            records[identity]["reviewRevisions"] = [revision]
        return records

    if probe == "opposing-native-attestation":
        proposed = next(row for row in scenario["alternatives"] if row["id"] == scenario["proposedAlternativeId"])
        template = proposed["assertions"][0]
        proposed["assertions"].append({
            **template,
            "key": "native.bom.matchesArtifactDigest",
            "state": "no",
            "origin": "synthetic-independent-opposite-inventory-attestation",
        })
    elif probe.endswith("under-dated-review"):
        for alternative in scenario["alternatives"]:
            for claim in alternative["assertions"]:
                if claim["key"] == "pdpa.article8WaiverEstablished" and claim["state"] == "no":
                    claim["state"] = "yes"
                if probe == "outside-scope-under-dated-review" and claim["key"] == "pdpa.inScopeDirectCollection":
                    claim["state"] = "no"
    elif probe != "unmodified":
        raise ValueError(f"Unknown frozen probe {probe!r}")
    with patch.object(service, "list_scenarios", return_value=scenarios), patch.object(
        service, "_registry", side_effect=registry_with_revision
    ):
        return service.run_scenario(scenario_id, case["overrides"])


def _check(result, expected):
    errors = []

    def equal(label, actual, target):
        if actual != target:
            errors.append(f"{label}: expected {target!r}; got {actual!r}.")

    equal("Decision", result["status"], expected["status"])
    proposed = result["proposedAlternativeId"]
    alternative = next(row for row in result["alternatives"] if row["id"] == proposed)
    if "ruleId" in expected:
        finding = next((row for row in alternative["findings"] if row["ruleId"] == expected["ruleId"]), {})
        for name, value in expected["finding"].items():
            equal(f"{expected['ruleId']} {name}", finding.get(name), value)
    if "resolvedFactKey" in expected:
        record = result["evidence"][proposed].get("factResolution", {}).get(expected["resolvedFactKey"], {})
        equal("Resolved evidence", record.get("state"), expected["resolvedFactState"])
        equal("Resolved input", result["evidence"][proposed]["mappedFacts"].get(expected["resolvedFactKey"]),
              expected["resolvedFactState"])
        equal("Accepted contributor states", sorted(row.get("state") for row in record.get("contributors", [])),
              expected["contributorStates"])
        if any(not row.get("source") for row in record.get("contributors", [])):
            errors.append("Evidence resolution lacks a contributor source.")
    if "visibleLocalRuleIds" in expected:
        visible = result["questionCoverage"].get("ruleCoverage", {}).get("visibleLocalRuleIds")
        equal("Visible local rules", visible, expected["visibleLocalRuleIds"])
        equal("Has coverage gap", bool(result["coverageGaps"]), expected["nonemptyCoverageGap"])
    if "requiredReviewDependency" in expected:
        equal("Relied-on review dependency", expected["requiredReviewDependency"] in result["dependencies"], True)
    if "excludedReviewDependency" in expected:
        equal("Unused review dependency", expected["excludedReviewDependency"] in result["dependencies"], False)
    return errors


def score(fixture=FIXTURE):
    digest = fixture.with_suffix(".sha256").read_text().split()[0]
    lock = read_pinned(fixture, digest)
    rows = []
    for case in lock["cases"]:
        result = {}
        replayed = False
        try:
            result = _probe(case, lock["reviewFixture"])
            discrepancies = _check(result, case["expected"])
            replayed = canonical(result) == canonical(_probe(case, lock["reviewFixture"]))
            if not replayed:
                discrepancies.append("The exact probe did not replay.")
        except (KeyError, ValueError, StopIteration, service.EngineUnavailable) as error:
            discrepancies = [f"{type(error).__name__}: {error}"]
        rows.append({
            "id": case["id"], "severity": case["severity"],
            "expectedStatus": case["expected"]["status"], "actualStatus": result.get("status"),
            "resultSha256": sha256(canonical(result)) if result else None,
            "inputSha256": result.get("evaluator", {}).get("inputSha256"),
            "binarySha256": result.get("evaluator", {}).get("binarySha256"),
            "replayed": replayed, "discrepancies": discrepancies,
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
    result = score()
    encoded = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        with args.output.open("x", encoding="utf-8") as output:
            output.write(encoded + "\n")
    else:
        print(encoded)
    return bool(result["failed"])


if __name__ == "__main__":
    raise SystemExit(main())
