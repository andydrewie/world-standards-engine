"""Reconstruct the historical workbench assessments and append scoped replays.

Run from the repository root with the current runtime and a detached worktree at
the prior release. Keep the generated journal and report together. The journal
contains research reproductions. It does not issue real business decisions.
"""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from operations.journal import Journal
from operations.taiwan_history import TaiwanHistory, _envelope, _request
from wse.records import ROOT, canonical, digest, load
from wse.service import _lean_path
from wse.taiwan import assess


BASELINE = "2e1dc25885d466223055b7eb8049c9e4cbb7f098"
WORKFLOW = "assurance-evidence-fit"
AS_OF = "2026-12-11"
INCIDENT = "wse-027-umc-ghg-protocol-source-discovery"
REPLAY_SELECTION = {
    "kind": "audit-evidence-selection", "id": "umc-assurance-evidence-fit-underlying",
    "version": "prior-release-missing-document",
}
REPLACEMENT = {
    "kind": "source", "id": "wse.src.tw.assurance.umc-2025-ghg-protocol-statement",
    "version": "1.0.0",
}
DEFAULT_CASE = "ASS-umc-underlying-ghg-protocol"
CASES = (
    DEFAULT_CASE, "ASS-umc-ghg-protocol-expanded-boundary", "ASS-umc-ghg-protocol-changed-period",
    "ASS-umc-ghg-protocol-changed-level", "ASS-umc-umbrella", "ASS-tsmc-signed-direct-scope",
    "ASS-umc-ghg-protocol-before-observation", "ASS-umc-ghg-protocol-before-issue",
)
BASELINE_ASSESSMENT = """
import json
import sys
from wse.taiwan import assess
scenarios = json.load(sys.stdin)
results = {key: assess(company, "assurance-evidence-fit", overrides)
           for key, (company, overrides) in scenarios.items()}
print(json.dumps(results, ensure_ascii=False, allow_nan=False))
"""


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def findings(result):
    return {
        option["id"]: {"status": option["status"], "rules": {
            row["ruleId"]: row["evaluation"] for row in option["findings"]
        }} for option in result["alternatives"]
    }


def baseline_results(path, scenarios):
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=path, text=True).strip()
    changed = subprocess.check_output(["git", "status", "--porcelain"], cwd=path, text=True).strip()
    if commit != BASELINE or changed:
        raise ValueError(f"Provide a clean worktree at the archived release {BASELINE}")
    env = {**os.environ, "PYTHONPATH": str(path), "WSE_LEAN_BIN": str(_lean_path())}
    evaluated = subprocess.run([sys.executable, "-c", BASELINE_ASSESSMENT], cwd=path, env=env,
                               input=json.dumps(scenarios), capture_output=True, check=True, text=True)
    return json.loads(evaluated.stdout)


def matching_selection(result, issued_on):
    parameters = result["parameters"]
    return (result["companyId"] == "umc" and result["workflowId"] == WORKFLOW
            and parameters["variant"] == "underlying" and issued_on <= parameters["actionDate"]
            and AS_OF <= parameters["knowledgeDate"])


def require(condition, message):
    if not condition:
        raise ValueError(message)


def replay(baseline, regression, independent):
    require(independent.is_file(), "Pass the recorded independent review artifact")
    regression_digest = digest(regression.read_bytes())
    require(regression_digest == regression.with_suffix(".sha256").read_text(encoding="utf-8").strip(),
            "The regression evidence must match its frozen digest")
    by_id = {row["id"]: row for row in load(regression)["cases"]}
    scenarios = {key: (by_id[key]["company"], by_id[key]["overrides"]) for key in CASES}
    original = baseline_results(baseline, scenarios)
    archived_benchmark = load(baseline / "runs/2026-12-11-taiwan-enterprise/workspace-final-score.json")
    historical = next(row for row in archived_benchmark["observations"] if row["id"] == "ASS-umc-missing-direct-scope")
    require(digest(canonical(original[DEFAULT_CASE])) == historical["assessmentSha256"],
            "Historical UMC assessment must match its previously published benchmark digest")
    current = {key: assess(company, WORKFLOW, overrides) for key, (company, overrides) in scenarios.items()}
    current_default = current[DEFAULT_CASE]
    source_record = current_default["provenance"]["sources"][REPLACEMENT["id"]]
    packet = load(ROOT / "cases/investigations/assurance-ethics-tw-evidence-fit/evidence.json")
    issuer = next(row for row in packet["companies"] if row["companyId"] == "umc")
    issued_on = issuer["underlying"]["issuedOn"]
    require(source_record["knownBy"] == AS_OF, "Replay knowledge date differs from source observation date")

    change = {"knownOn": AS_OF, "effectiveFrom": issued_on,
              "obsolete": REPLAY_SELECTION, "replacement": REPLACEMENT}
    journal = Journal()
    recorded_at = utc_now()
    issued = {}
    for key, result in original.items():
        envelope = _envelope(result)
        if matching_selection(result, issued_on):
            envelope["dependencies"].append(REPLAY_SELECTION)
        issued[key] = journal.record_assessment(envelope, recorded_at=recorded_at, inputs=_request(result))

    with TemporaryDirectory(prefix="wse-umc-closure-") as temporary:
        path = Path(temporary) / "journal.jsonl"
        path.write_text(journal.export(), encoding="utf-8")
        history = TaiwanHistory(path)
        detection = history.contain(
            INCIDENT, issued[DEFAULT_CASE], change,
            reason="The official UMC certificate is newly acquired. Re-evaluate direct evidence fit and preserve the prior assessment.",
            artifact=str(regression.relative_to(ROOT)),
        )
        affected = {key for key in CASES if REPLACEMENT["id"] in by_id[key]["expected"].get("boundSourceIds", ())}
        require(set(detection["affected"]) == {issued[key] for key in affected}, "Impact selection drifted")
        require(set(detection["unaffected"]) == {issued[key] for key in issued.keys() - affected},
                "Unaffected controls drifted")
        revision_ids = {}
        checks = {}
        for key, identifier in issued.items():
            prior = history.inspect(identifier)
            require(canonical(prior["record"]["result"]) == canonical(original[key]), f"Original assessment changed: {key}")
            replacement = current[key]
            expected = by_id[key]["expected"]
            options = findings(replacement)
            require(replacement["status"] == expected["status"], f"Frozen status disagrees with current assessment: {key}")
            require(all(options["reuse-assurance"]["rules"].get(rule) == status
                        for rule, status in expected["findings"].items()), f"Frozen rule outcomes disagree: {key}")
            require(all(options[option]["status"] == status for option, status in expected.get("alternativeStatuses", {}).items()),
                    f"Frozen alternative status disagrees: {key}")
            row = {
                "originalHash": identifier, "originalResultSha256": digest(canonical(original[key])),
                "originalStatus": original[key]["status"], "originalFindings": findings(original[key]),
                "currentResultSha256": digest(canonical(replacement)), "currentStatus": replacement["status"],
                "currentFindings": findings(replacement), "affected": key in affected,
            }
            if key in affected:
                require(prior["state"] == "suspended", f"Affected decision was not contained: {key}")
                revised = history.replay(INCIDENT, identifier, knowledge_date=AS_OF)
                revision_ids[key] = revised
                revised_state = history.inspect(revised)
                require(revised_state["state"] == "held-for-release-checks", f"Revision was not held: {key}")
                require(history.reproduce(revised), f"Revised Lean evaluation is not deterministic: {key}")
                require(canonical(revised_state["record"]["result"]) == canonical(replacement),
                        f"Replay and direct evaluation differ: {key}")
                require(REPLACEMENT in replacement["dependencies"], f"Official evidence is unbound: {key}")
                row.update(revisionHash=revised, stateBeforeRelease=revised_state["state"])
            else:
                require(prior["state"] == "active" and REPLACEMENT not in replacement["dependencies"],
                        f"Unrelated evidence selection changed: {key}")
                require(original[key]["status"] == replacement["status"] and findings(original[key]) == findings(replacement),
                        f"Control outcomes changed: {key}")
                row["semanticOutcomesUnchanged"] = True
                row["canonicalOutputUnchanged"] = row["originalResultSha256"] == row["currentResultSha256"]
            checks[key] = row

        pre_restore_sha256 = digest(path.read_bytes())
        release_checks = {
            "reproducer-regression": {"status": "passed", "artifact": str(regression.relative_to(ROOT)),
                                      "sha256": regression_digest},
            "independent-review": {"status": "passed", "artifact": str(independent.relative_to(ROOT)),
                                   "sha256": digest(independent.read_bytes())},
            "replay-execution": {"status": "passed", "artifact": "umc-assurance-journal.jsonl"},
        }
        restored_at = utc_now()
        head = history.restore(INCIDENT, release_checks=release_checks, recorded_at=restored_at)
        for key, row in checks.items():
            row["originalStateAfterRelease"] = history.inspect(issued[key])["state"]
            if key in affected:
                row["revisionStateAfterRelease"] = history.inspect(revision_ids[key])["state"]
                require(row["originalStateAfterRelease"] == "superseded" and row["revisionStateAfterRelease"] == "active",
                        f"Restoration state drifted: {key}")
            else:
                require(row["originalStateAfterRelease"] == "active", f"Control no longer active: {key}")
        archive = path.read_bytes()
        Journal.load(archive.decode("utf-8"), expected_head=head)

    report = {
        "schemaVersion": "1.0.0", "incidentId": INCIDENT, "baselineCommit": BASELINE,
        "scope": "Eight locally reproduced research assessments in an opt-in isolated journal.",
        "impactBasis": "The old workbench had no distinct dependency for a missing certificate. The audit-only journal envelope adds an explicit UMC underlying selection for requests whose action and knowledge dates admit the new opinion. Complete original evaluator outputs are preserved inside the envelope. The revised result must bind the official source as an ordinary runtime dependency.",
        "priorBenchmark": {"id": historical["id"], "assessmentSha256": historical["assessmentSha256"]},
        "detection": detection, "assessments": checks, "releaseChecks": release_checks,
        "restoredAt": restored_at, "archiveBeforeRestorationSha256": pre_restore_sha256,
        "journalHead": head, "journalSha256": digest(archive),
        "affected": len(affected), "unaffected": len(issued) - len(affected),
    }
    return report, archive


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--regression", required=True, type=Path)
    parser.add_argument("--independent", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    report, archive = replay(args.baseline.resolve(), args.regression.resolve(), args.independent.resolve())
    args.output.mkdir(parents=True, exist_ok=True)
    output = args.output / "umc-assurance-replay.json"
    journal = args.output / "umc-assurance-journal.jsonl"
    if output.exists() or journal.exists():
        raise FileExistsError("Choose a new output directory to preserve existing replay evidence")
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    journal.write_bytes(archive)
    print(f"UMC certificate closure replayed {report['affected']} assessments and preserved {report['unaffected']} controls")


if __name__ == "__main__":
    main()
