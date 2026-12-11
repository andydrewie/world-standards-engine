"""Append-only assessment incident history with effective and recorded time."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import date, datetime, timezone
from hashlib import sha256
import json
from typing import Any


Record = dict[str, Any]
Reference = tuple[str, str, str]
SCHEMA_VERSION = "1.0"
RELEASE_CHECKS = frozenset({"reproducer-regression", "independent-review", "replay-execution"})


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value: Any) -> str:
    """Fingerprint a JSON value in the journal's canonical encoding."""
    return sha256(_json(value).encode("utf-8")).hexdigest()


def _day(value: str) -> date:
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError("Business dates must use YYYY-MM-DD")
    return parsed


def _instant(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("Recorded instants require an explicit timezone")
    return parsed.astimezone(timezone.utc)


def _reference(value: Mapping[str, str]) -> Reference:
    result = (value["kind"], value["id"], value["version"])
    if any(not isinstance(part, str) or not part for part in result):
        raise ValueError("References require kind, id, and version")
    return result


def _dependencies(
    assessment: Mapping[str, Any], edges: list[Record]
) -> set[Reference]:
    parents: dict[Reference, set[Reference]] = {}
    for edge in edges:
        parents.setdefault(_reference(edge["dependent"]), set()).add(
            _reference(edge["dependsOn"])
        )
    found: set[Reference] = set()
    pending = [_reference(ref) for ref in assessment["dependencies"]]
    while pending:
        ref = pending.pop()
        if ref not in found:
            found.add(ref)
            pending.extend(parents.get(ref, ()))
    return found


def _assessment_dates(assessment: Mapping[str, Any]) -> tuple[date, date]:
    return _day(assessment["actionDate"]), _day(assessment["knowledgeDate"])


def _affected(assessment: Mapping[str, Any], change: Record, ref_key: str = "obsolete") -> bool:
    action_date, _ = _assessment_dates(assessment)
    if action_date < _day(change["effectiveFrom"]):
        return False
    if change.get("effectiveUntil") and action_date >= _day(change["effectiveUntil"]):
        return False
    return _reference(change[ref_key]) in _dependencies(
        assessment, change.get("dependencyEdges", [])
    )


def _validate_assessment(assessment: Mapping[str, Any], recorded_at: str) -> None:
    if not assessment["schemaVersion"] or not assessment["decisionId"]:
        raise ValueError("Versioned decision identity is required")
    _, knowledge_date = _assessment_dates(assessment)
    if knowledge_date > _instant(recorded_at).date():
        raise ValueError("An assessment cannot know facts from after its recording date")
    _dependencies(assessment, [])


class Journal:
    """A portable in-process event journal. Callers control storage and synchronization."""

    def __init__(self) -> None:
        self._lines: list[str] = []

    @property
    def events(self) -> tuple[Record, ...]:
        return tuple(json.loads(line) for line in self._lines)

    def export(self) -> str:
        return "".join(f"{line}\n" for line in self._lines)

    @classmethod
    def load(cls, journal: str, *, expected_head: str | None = None) -> Journal:
        """Load the journal and verify the chain, optionally against a trusted head."""
        result = cls()
        for line in journal.splitlines():
            event = json.loads(line)
            stored_hash = event.pop("hash")
            if event["schemaVersion"] != SCHEMA_VERSION:
                raise ValueError("Unsupported incident event version")
            actual = result._append(event["type"], event["recordedAt"], event["payload"])
            if actual != stored_hash or _json({**event, "hash": stored_hash}) != result._lines[-1]:
                raise ValueError("Incident journal integrity check failed")
        if expected_head is not None and result.head != expected_head:
            raise ValueError("Incident journal did not match the expected head")
        return result

    @property
    def head(self) -> str | None:
        return json.loads(self._lines[-1])["hash"] if self._lines else None

    def _append(self, event_type: str, recorded_at: str, payload: Record) -> str:
        when = _instant(recorded_at)
        if self._lines and when < _instant(json.loads(self._lines[-1])["recordedAt"]):
            raise ValueError("Events must be appended in recorded-time order")
        event = {
            "schemaVersion": SCHEMA_VERSION,
            "sequence": len(self._lines) + 1,
            "previousHash": self.head,
            "recordedAt": when.isoformat().replace("+00:00", "Z"),
            "type": event_type,
            "payload": payload,
        }
        event_hash = digest(event)
        self._lines.append(_json({**event, "hash": event_hash}))
        return event_hash

    def _through(self, as_of: str | None = None) -> tuple[Record, ...]:
        if as_of is None:
            return self.events
        cutoff = _instant(as_of)
        return tuple(event for event in self.events if _instant(event["recordedAt"]) <= cutoff)

    @staticmethod
    def _assessments(events: tuple[Record, ...]) -> dict[str, Record]:
        return {
            event["payload"]["assessmentHash"]: event["payload"]["assessment"]
            for event in events
            if event["type"] in ("assessment-issued", "assessment-replayed")
        }

    def _incident(self, incident_id: str) -> list[Record]:
        return [
            event for event in self.events
            if event["payload"].get("incidentId") == incident_id
        ]

    @staticmethod
    def _open_changes(events: tuple[Record, ...]) -> list[Record]:
        restored = {
            event["payload"]["incidentId"] for event in events
            if event["type"] == "incident-restored"
        }
        return [
            event["payload"]["change"] for event in events
            if event["type"] == "incident-detected" and event["payload"]["incidentId"] not in restored
        ]

    def record_assessment(
        self, assessment: Record, *, recorded_at: str, inputs: Record | None = None
    ) -> str:
        """Record an issued assessment and return the hash of its original content."""
        _validate_assessment(assessment, recorded_at)
        assessment_hash = digest(assessment)
        if assessment_hash in self._assessments(self.events):
            raise ValueError("Assessment already recorded")
        events = self.events
        for event in events:
            if event["type"] == "incident-detected" and _affected(
                assessment, event["payload"]["change"]
            ):
                raise ValueError("Operational issue uses a superseded dependency")
        if any(_affected(assessment, change, "replacement") for change in self._open_changes(events)):
            raise ValueError("Replacement dependency awaits release checks")
        self._append("assessment-issued", recorded_at, {
            "assessmentHash": assessment_hash,
            "assessment": assessment,
            "inputsHash": digest(inputs) if inputs is not None else None,
        })
        return assessment_hash

    def detect(
        self, incident_id: str, reproducer: Record, change: Record, *, recorded_at: str
    ) -> Record:
        """Capture the original result and exact asserted inputs before containment."""
        if not incident_id or self._incident(incident_id):
            raise ValueError("Incident identity is required and must be unique")
        effective_from = _day(change["effectiveFrom"])
        if change.get("effectiveUntil") and _day(change["effectiveUntil"]) <= effective_from:
            raise ValueError("Change effective interval must be non-empty")
        obsolete = _reference(change["obsolete"])
        if _reference(change["replacement"]) == obsolete:
            raise ValueError("Replacement must identify a different versioned dependency")
        known_on = _day(change["knownOn"])
        if known_on > _instant(recorded_at).date():
            raise ValueError("Change was not yet knowable on the detection date")
        if not reproducer["trigger"] or not reproducer["buildIdentity"]:
            raise ValueError("Reproducer requires a trigger and executable identity")
        events = self.events
        assessments = self._assessments(events)
        restored = {
            event["payload"]["incidentId"] for event in events if event["type"] == "incident-restored"
        }
        superseded = {
            event["payload"]["originalHash"] for event in events
            if event["type"] == "assessment-replayed" and event["payload"]["incidentId"] in restored
        }
        impacted = sorted(
            key for key, assessment in assessments.items()
            if key not in superseded and _affected(assessment, change)
        )
        original_hash = reproducer["assessmentHash"]
        if original_hash not in impacted:
            raise ValueError("Reproducer must identify an impacted assessment")
        recorded_build = assessments[original_hash].get("evaluator", {}).get("binarySha256")
        if recorded_build and recorded_build != reproducer["buildIdentity"]:
            raise ValueError("Reproducer executable identity differs from the original")
        inputs_hash = digest(reproducer["inputs"])
        output_event = next(
            event["payload"] for event in events
            if event["payload"].get("assessmentHash") == original_hash
        )
        if output_event.get("inputsHash") not in (None, inputs_hash):
            raise ValueError("Reproducer inputs do not match the original run")
        payload = {
            "incidentId": incident_id,
            "change": change,
            "reproducer": {**reproducer, "inputsHash": inputs_hash},
            "affected": impacted,
            "unaffected": sorted(assessments.keys() - set(impacted)),
        }
        self._append("incident-detected", recorded_at, payload)
        return json.loads(_json(payload))

    def contain(self, incident_id: str, *, reason: str, recorded_at: str) -> None:
        if [event["type"] for event in self._incident(incident_id)] != ["incident-detected"]:
            raise ValueError("Containment requires an open detection")
        if not reason:
            raise ValueError("Containment reason is required")
        self._append("incident-contained", recorded_at, {"incidentId": incident_id, "reason": reason})

    def correct(
        self, incident_id: str, *, correction: Record, recorded_at: str
    ) -> None:
        if [event["type"] for event in self._incident(incident_id)] != [
            "incident-detected", "incident-contained",
        ]:
            raise ValueError("Correction requires containment")
        if not correction["reason"] or not correction["repairArtifact"]:
            raise ValueError("Correction requires a reason and repair artifact")
        self._append("correction-recorded", recorded_at, {
            "incidentId": incident_id, "correction": correction,
        })

    def replay(
        self,
        incident_id: str,
        original_hash: str,
        evaluator: Callable[[Record], Record],
        revised_inputs: Record,
        *,
        recorded_at: str,
    ) -> str:
        incident = self._incident(incident_id)
        types = {event["type"] for event in incident}
        if "correction-recorded" not in types or "incident-restored" in types:
            raise ValueError("Replay requires a recorded correction and active containment")
        detection = incident[0]["payload"]
        if original_hash not in detection["affected"]:
            raise ValueError("Replay must refer to an affected original")
        if any(event["payload"].get("originalHash") == original_hash for event in incident):
            raise ValueError("An affected original has already been replayed")
        original = self._assessments(self.events)[original_hash]
        _json(revised_inputs)
        revised = evaluator(json.loads(_json(revised_inputs)))
        _validate_assessment(revised, recorded_at)
        action_date, knowledge_date = _assessment_dates(revised)
        source_change = detection["change"]
        if revised["decisionId"] != original["decisionId"] or action_date.isoformat() != original["actionDate"]:
            raise ValueError("Replay returned a different decision or proposed action date")
        if knowledge_date < max(_day(original["knowledgeDate"]), _day(source_change["knownOn"])):
            raise ValueError("Replay knowledge predates the original assessment or the correction")
        for event in self.events:
            if event["type"] == "incident-detected" and _affected(revised, event["payload"]["change"]):
                raise ValueError("Replay still uses a superseded dependency")
        if _reference(source_change["replacement"]) not in _dependencies(
            revised, source_change.get("dependencyEdges", [])
        ):
            raise ValueError("Replay did not use the recorded replacement")
        assessment_hash = digest(revised)
        inputs_hash = digest(revised_inputs)
        for event in self.events:
            prior = event["payload"]
            if prior.get("assessmentHash") != assessment_hash:
                continue
            if event["type"] != "assessment-replayed" or prior["inputsHash"] != inputs_hash:
                raise ValueError("Replay result already recorded against a different input snapshot")
        self._append("assessment-replayed", recorded_at, {
            "incidentId": incident_id,
            "originalHash": original_hash,
            "assessmentHash": assessment_hash,
            "inputs": revised_inputs,
            "inputsHash": inputs_hash,
            "assessment": revised,
        })
        return assessment_hash

    def restore(self, incident_id: str, *, release_checks: Record, recorded_at: str) -> None:
        incident = self._incident(incident_id)
        types = {event["type"] for event in incident}
        if "correction-recorded" not in types or "incident-restored" in types:
            raise ValueError("Restoration requires a recorded correction and active containment")
        affected = set(incident[0]["payload"]["affected"])
        replays = {
            event["payload"]["originalHash"] for event in incident if event["type"] == "assessment-replayed"
        }
        if affected != replays:
            raise ValueError("All impacted assessments must be replayed before restoration")
        if not RELEASE_CHECKS.issubset(release_checks) or any(
            entry.get("status") != "passed" or not entry.get("artifact")
            for entry in release_checks.values()
        ):
            raise ValueError("Restoration requires passing checked artifacts")
        self._append("incident-restored", recorded_at, {
            "incidentId": incident_id, "releaseChecks": release_checks,
        })

    def assessment(self, assessment_hash: str, *, as_of: str | None = None) -> Record:
        """Read the original assessment payload at a recorded-time cutoff."""
        return self._assessments(self._through(as_of))[assessment_hash]

    def current_state(self, assessment_hash: str, *, as_of: str | None = None) -> str:
        """Derive reliance status without changing an assessment's original outcome."""
        events = self._through(as_of)
        assessment = self._assessments(events)[assessment_hash]
        incidents: dict[str, str] = {}
        for event in events:
            payload = event["payload"]
            match event["type"]:
                case "incident-detected" if assessment_hash in payload["affected"]:
                    incidents[payload["incidentId"]] = "review-required"
                case "incident-contained" if payload["incidentId"] in incidents:
                    incidents[payload["incidentId"]] = "suspended"
                case "assessment-replayed" if assessment_hash == payload["assessmentHash"]:
                    incidents[payload["incidentId"]] = "held-for-release-checks"
                case "incident-restored" if payload["incidentId"] in incidents:
                    if incidents[payload["incidentId"]] == "held-for-release-checks":
                        del incidents[payload["incidentId"]]
                    else:
                        incidents[payload["incidentId"]] = "superseded"
        for state in ("superseded", "suspended", "held-for-release-checks", "review-required"):
            if state in incidents.values():
                return state
        if any(_affected(assessment, change, "replacement") for change in self._open_changes(events)):
            return "held-for-release-checks"
        return "active"
