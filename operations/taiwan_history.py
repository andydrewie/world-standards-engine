"""Persist and selectively replay Taiwan workbench assessments on explicit request."""

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from operations.journal import Journal
from wse.records import canonical, decode_json, load
from wse.workbench_registry import workbench_ids
from wse.taiwan import BASE, COMPANIES, assess


CHANGE_ID = "tw.fsc.electronic-reporting.2026"
ELECTRONIC_FILING = "tw.fsc.financial-reports.electronic-filing"
PROVISION_ID = "TW:FSC:FL007203:29"
JOURNAL_SCHEMA = "wse.taiwan-assessment-history/1.0"


def electronic_filing_change():
    """Identify the scoped FY2026 filing-cycle activation of FSC Article 29."""
    changes = load(BASE / "law/changes.json")["records"]
    reviewed = next(change for change in changes if change["id"] == CHANGE_ID)
    provision = next(row for row in reviewed["provisions"] if row["id"] == "29" and row["changed"])
    fiscal_year = reviewed["reviewedChange"]["effectiveFiscalYear"]
    return {
        "knownOn": reviewed["reviewedChange"]["knownFrom"],
        # The workbench assesses the first filing calendar year following the effective fiscal year.
        "effectiveFrom": f"{fiscal_year + 1}-01-01",
        "effectiveUntil": f"{fiscal_year + 2}-01-01",
        "changeId": CHANGE_ID,
        "effectiveFiscalYear": fiscal_year,
        "sourceId": reviewed["newSourceId"],
        "obsolete": {"kind": "provision-coverage", "id": PROVISION_ID, "version": "not-yet-visible"},
        "replacement": {"kind": "provision", "id": PROVISION_ID, "version": provision["newSha256"]},
    }


def _provision_dependencies(result):
    if result["workflowId"] != "regulatory-change" or result["parameters"]["variant"] != "next-cycle":
        return []
    change = electronic_filing_change()
    if (result["scope"]["reportingPeriodEnd"] != f'{change["effectiveFiscalYear"]}-12-31'
            or not change["effectiveFrom"] <= result["actionDate"] < change["effectiveUntil"]):
        return []
    coverage = result["scope"]["ruleCoverage"]["TW"]
    if (result["knowledgeDate"] < change["knownOn"]
            and ELECTRONIC_FILING in coverage["unavailableLocalRuleIds"]):
        return [change["obsolete"]]
    relies_on_rule = any(
        finding["ruleId"] == ELECTRONIC_FILING and finding["applicability"] != "not-applicable"
        for alternative in result["alternatives"] for finding in alternative["findings"]
    )
    rule = result["provenance"]["rules"].get(ELECTRONIC_FILING, {})
    interpretation = result["provenance"]["interpretations"].get(rule.get("interpretationId"), {})
    bound_source = any(
        ref["sourceId"] == change["sourceId"] and "第29條" in ref["provisions"]
        and {"kind": "source", "id": ref["sourceId"], "version": ref["sourceVersion"]} in result["dependencies"]
        for ref in interpretation.get("sourceRefs", [])
    )
    return [change["replacement"]] if relies_on_rule and bound_source else []


def _request(result):
    return {"companyId": result["companyId"], "workflowId": result["workflowId"], "parameters": result["parameters"]}


def _evaluate(request):
    return assess(request["companyId"], request["workflowId"], request["parameters"])


def _envelope(result):
    return {
        "schemaVersion": JOURNAL_SCHEMA,
        "decisionId": result["decisionId"],
        "actionDate": result["actionDate"],
        "knowledgeDate": result["knowledgeDate"],
        "evaluator": result["evaluator"],
        "dependencies": result["dependencies"] + _provision_dependencies(result),
        "request": _request(result),
        "result": result,
    }


def _recording_time(recorded_at):
    return recorded_at or datetime.now(timezone.utc).isoformat()


class TaiwanHistory:
    """File-backed Journal with atomic transactions for a single opted-in history."""

    def __init__(self, path):
        self.path = Path(path).resolve()

    def _load(self):
        try:
            content = self.path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return Journal()
        return Journal.load(content)

    @contextmanager
    def _transaction(self):
        with self.path.with_name(f"{self.path.name}.lock").open("a", encoding="utf-8") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            journal = self._load()
            yield journal
            with NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent, delete=False) as output:
                temporary = Path(output.name)
                try:
                    output.write(journal.export())
                    output.flush()
                    os.fsync(output.fileno())
                    output.close()
                    temporary.replace(self.path)
                    directory = os.open(self.path.parent, os.O_RDONLY | os.O_DIRECTORY)
                    try:
                        os.fsync(directory)
                    finally:
                        os.close(directory)
                finally:
                    temporary.unlink(missing_ok=True)

    def issue(self, company_id, workflow_id, overrides=None, *, recorded_at=None):
        result = assess(company_id, workflow_id, overrides)
        with self._transaction() as journal:
            return journal.record_assessment(
                _envelope(result), recorded_at=_recording_time(recorded_at), inputs=_request(result),
            )

    def inspect(self, assessment_hash, *, as_of=None):
        journal = self._load()
        return {
            "assessmentHash": assessment_hash,
            "state": journal.current_state(assessment_hash, as_of=as_of),
            "record": journal.assessment(assessment_hash, as_of=as_of),
        }

    def reproduce(self, assessment_hash):
        """Rerun exact stored inputs and compare canonical results using the available build."""
        original = self._load().assessment(assessment_hash)
        return canonical(_evaluate(original["request"])) == canonical(original["result"])

    def contain(self, incident_id, reproducer_hash, change, *, reason, artifact, recorded_at=None):
        """Persist impact detection, containment, and the identified correction before replay."""
        with self._transaction() as journal:
            when = _recording_time(recorded_at)
            original = journal.assessment(reproducer_hash)
            detection = journal.detect(incident_id, {
                "assessmentHash": reproducer_hash,
                "inputs": original["request"],
                "buildIdentity": original["evaluator"]["binarySha256"],
                "trigger": reason,
            }, change, recorded_at=when)
            journal.contain(incident_id, reason=reason, recorded_at=when)
            journal.correct(incident_id, correction={"reason": reason, "repairArtifact": artifact}, recorded_at=when)
            return detection

    def replay(self, incident_id, original_hash, *, knowledge_date, recorded_at=None):
        """Append a linked revised assessment and preserve the recorded proposal and original."""
        with self._transaction() as journal:
            request = journal.assessment(original_hash)["request"]
            revised = {**request, "parameters": {**request["parameters"], "knowledgeDate": knowledge_date}}
            return journal.replay(
                incident_id, original_hash, lambda inputs: _envelope(_evaluate(inputs)), revised,
                recorded_at=_recording_time(recorded_at),
            )

    def restore(self, incident_id, *, release_checks, recorded_at=None):
        """Record a release after complete replays and explicit checked artifacts."""
        with self._transaction() as journal:
            journal.restore(incident_id, release_checks=release_checks, recorded_at=_recording_time(recorded_at))
            return journal.head


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--journal", type=Path, required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    issue = commands.add_parser("issue")
    issue.add_argument("company", choices=COMPANIES)
    issue.add_argument("workflow", choices=workbench_ids())
    for name in ("variant", "action-date", "knowledge-date"):
        issue.add_argument(f"--{name}")
    issue.add_argument("--inputs", metavar="JSON", help="Explicit choice fields for the selected workflow.")
    inspect = commands.add_parser("inspect")
    inspect.add_argument("assessment_hash")
    inspect.add_argument("--as-of")
    commands.add_parser("reproduce").add_argument("assessment_hash")
    contain = commands.add_parser("contain")
    contain.add_argument("incident_id")
    contain.add_argument("assessment_hash")
    contain.add_argument("--change", type=Path, help="Journal change descriptor. Defaults to the reviewed FSC Article 29 activation.")
    contain.add_argument("--reason", required=True)
    contain.add_argument("--artifact", required=True)
    replay = commands.add_parser("replay")
    replay.add_argument("incident_id")
    replay.add_argument("assessment_hash")
    replay.add_argument("--knowledge-date", required=True)
    restore = commands.add_parser("restore")
    restore.add_argument("incident_id")
    restore.add_argument("--release-checks", type=Path, required=True, help="JSON record of verified release artifacts.")

    args = parser.parse_args()
    history = TaiwanHistory(args.journal)
    match args.command:
        case "issue":
            parameters = {key: value for key, value in {
                "variant": args.variant, "actionDate": args.action_date, "knowledgeDate": args.knowledge_date,
            }.items() if value is not None}
            if args.inputs is not None:
                try:
                    parameters["inputs"] = decode_json(args.inputs)
                except ValueError as exc:
                    parser.error(str(exc))
            result = {"assessmentHash": history.issue(args.company, args.workflow, parameters)}
        case "inspect":
            result = history.inspect(args.assessment_hash, as_of=args.as_of)
        case "reproduce":
            result = {"matches": history.reproduce(args.assessment_hash)}
        case "contain":
            change = load(args.change) if args.change else electronic_filing_change()
            result = history.contain(args.incident_id, args.assessment_hash, change,
                                     reason=args.reason, artifact=args.artifact)
        case "replay":
            result = {"assessmentHash": history.replay(args.incident_id, args.assessment_hash,
                                                       knowledge_date=args.knowledge_date)}
        case "restore":
            result = {"head": history.restore(args.incident_id, release_checks=load(args.release_checks))}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if args.command == "reproduce" and not result["matches"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
