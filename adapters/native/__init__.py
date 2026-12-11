"""Offline CycloneDX 1.6 validation and decision evidence mapping."""

from datetime import date, datetime, timezone
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
import re

from jsonschema import Draft7Validator, FormatChecker
from referencing import Registry, Resource


MAPPING_ID = "wse.native.cyclonedx.configuration@1"
CONFIGURATION_FACT = "native.bom.matchesConfiguration"
DIGEST_FACT = "native.bom.matchesArtifactDigest"

_SCHEMA_DIRECTORY = Path(__file__).parent / "vendor" / "cyclonedx-1.6"
_SCHEMA_FILES = ("bom-1.6.schema.json", "spdx.schema.json", "jsf-0.82.schema.json")
_TIMESTAMP = re.compile(
    r"\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(?:\.\d+)?"
    r"(?:[Zz]|[+-](?:[01]\d|2[0-3]):[0-5]\d)"
)
_SHA256 = re.compile(r"[0-9a-fA-F]{64}")
_FORMATS = FormatChecker()


class NativeEvidenceError(ValueError):
    """A malformed record is ineligible as decision evidence."""

    def __init__(self, code, detail):
        self.code = code
        super().__init__(detail)


@_FORMATS.checks("date-time", raises=ValueError)
def _is_timestamp(value):
    if not isinstance(value, str):
        return True
    return _parse_timestamp(value).tzinfo is not None


def _parse_timestamp(value):
    if not _TIMESTAMP.fullmatch(value):
        raise ValueError("expected an RFC 3339 timestamp with an explicit offset")
    return datetime.fromisoformat(value.upper().replace("Z", "+00:00"))


def _parse_date(value, name):
    try:
        if isinstance(value, str):
            parsed = date.fromisoformat(value)
            if parsed.isoformat() == value:
                return parsed
    except ValueError:
        pass
    raise ValueError(f"{name} must be a calendar date in YYYY-MM-DD form")


def _recorded_date(value):
    if isinstance(value, str) and _TIMESTAMP.fullmatch(value):
        return _parse_timestamp(value).astimezone(timezone.utc).date()
    return _parse_date(value, "recorded_at")


@cache
def _validator():
    schemas = [json.loads((_SCHEMA_DIRECTORY / filename).read_bytes()) for filename in _SCHEMA_FILES]
    registry = Registry().with_resources(
        (schema["$id"], Resource.from_contents(schema)) for schema in schemas
    )
    for schema in schemas:
        Draft7Validator.check_schema(schema)
    return Draft7Validator(schemas[0], registry=registry, format_checker=_FORMATS)


def _unique_members(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise NativeEvidenceError("duplicateJsonMember", f"duplicate JSON member {key!r}")
        result[key] = value
    return result


def _reject_nonfinite(token):
    raise NativeEvidenceError("invalidJson", f"non-finite number {token!r} is not JSON")


def _load_document(raw):
    try:
        document = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_members,
                              parse_constant=_reject_nonfinite)
    except (UnicodeError, json.JSONDecodeError) as error:
        raise NativeEvidenceError("invalidJson", str(error)) from error

    errors = sorted(_validator().iter_errors(document), key=lambda error: error.json_path)
    if errors:
        detail = "; ".join(f"{error.json_path}: {error.message}" for error in errors)
        raise NativeEvidenceError("cycloneDxSchema", detail)
    if document["specVersion"] != "1.6":
        raise NativeEvidenceError("unsupportedVersion", "expected CycloneDX JSON 1.6")
    return document


def _check_unique_object_refs(value, refs):
    if isinstance(value, dict):
        if (ref := value.get("bom-ref")) is not None:
            if ref in refs:
                raise NativeEvidenceError("duplicateBomRef", f"duplicate bom-ref {ref!r}")
            refs.add(ref)
        for child in value.values():
            _check_unique_object_refs(child, refs)
    elif isinstance(value, list):
        for child in value:
            _check_unique_object_refs(child, refs)


def _index_objects(items, child_field, index):
    for item in items:
        if (ref := item.get("bom-ref")) is not None:
            index[ref] = item
        _index_objects(item.get(child_field, []), child_field, index)


def _local_graph(document, subject):
    _check_unique_object_refs(document, set())
    components = {}
    _index_objects([subject] if subject else [], "components", components)
    _index_objects(document.get("components", []), "components", components)
    services = {}
    _index_objects(document.get("services", []), "services", services)
    subjects = components.keys() | services.keys()
    graph = {}
    for row in document.get("dependencies", []):
        ref = row["ref"]
        if ref in graph:
            raise NativeEvidenceError("duplicateDependencySource", f"duplicate dependency row for {ref!r}")
        direct = row.get("dependsOn", [])
        provides = row.get("provides", [])
        for linked in [ref, *direct, *provides]:
            if linked not in subjects:
                raise NativeEvidenceError("unresolvedDependencyRef", f"no local component or service matches {linked!r}")
        graph[ref] = {"dependsOn": sorted(direct), "provides": sorted(provides)}
    return components, graph


def _configuration(subject, components, graph, request):
    product_ref = request["productRef"]
    if subject.get("bom-ref") is None or subject.get("version") is None:
        return "productIdentityMissing", None
    if (subject["bom-ref"] != product_ref or subject["version"] != request["productRevision"]
            or subject["type"] != "device"):
        return "productIdentityMismatch", None
    if product_ref not in graph:
        return "productDependencyUnknown", None

    firmware = [
        components[ref] for ref in graph[product_ref]["dependsOn"]
        if ref in components and components[ref]["type"] == "firmware"
    ]
    if request["firmwareRef"] is not None:
        firmware = [component for component in firmware if component["bom-ref"] == request["firmwareRef"]]
    if not firmware:
        return "firmwareDependencyMissing", None
    if len(firmware) > 1:
        return "firmwareIdentityAmbiguous", None
    if firmware[0].get("version") != request["firmwareVersion"]:
        return "firmwareVersionMismatch", firmware[0]
    return None, firmware[0]


def _artifact_digest(firmware, expected):
    asserted = {item["content"].lower() for item in firmware.get("hashes", [])
                if item["alg"] == "SHA-256"}
    if any(not _SHA256.fullmatch(digest) for digest in asserted):
        raise NativeEvidenceError("invalidFirmwareDigest", "SHA-256 requires 64 hexadecimal characters")
    if len(asserted) > 1:
        return "conflict", "conflictingFirmwareDigests"
    if not asserted:
        return "unknown", "firmwareDigestMissing"
    if expected is None:
        return "unknown", "firmwareDigestNotSpecified"
    if expected not in asserted:
        return "no", "firmwareDigestMismatch"
    return "yes", None


def read_bom(path, *, product_ref, revision, firmware_version, action_date, knowledge_date,
             recorded_at, firmware_sha256=None, firmware_ref=None):
    """Validate one local BOM and evaluate whether its claims cover the requested configuration."""
    action = _parse_date(action_date, "action_date")
    knowledge = _parse_date(knowledge_date, "knowledge_date")
    recorded = _recorded_date(recorded_at)
    required = (product_ref, revision, firmware_version)
    if any(not isinstance(value, str) or not value.strip() for value in required):
        raise ValueError("product_ref, revision, and firmware_version must be nonempty strings")
    if firmware_ref is not None and (not isinstance(firmware_ref, str) or not firmware_ref.strip()):
        raise ValueError("firmware_ref must be a nonempty string when supplied")
    if firmware_sha256 is not None and (not isinstance(firmware_sha256, str) or not _SHA256.fullmatch(firmware_sha256)):
        raise ValueError("firmware_sha256 must be a 64-character hexadecimal digest")

    path = Path(path)
    raw = path.read_bytes()
    document = _load_document(raw)
    metadata = document.get("metadata", {})
    subject = metadata.get("component", {})
    components, graph = _local_graph(document, subject)
    timestamp = metadata.get("timestamp")
    created = _parse_timestamp(timestamp).astimezone(timezone.utc).date() if timestamp else None
    expected_digest = firmware_sha256.lower() if firmware_sha256 else None
    request = {"productRef": product_ref, "productRevision": revision, "firmwareRef": firmware_ref,
               "firmwareVersion": firmware_version, "firmwareSha256": expected_digest,
               "actionDate": action_date, "knowledgeDate": knowledge_date}
    facts = {CONFIGURATION_FACT: "unknown", DIGEST_FACT: "unknown"}
    reasons = []
    if recorded > knowledge:
        reasons.append("recordedAfterKnowledgeDate")
    if created is None:
        reasons.append("bomCreationDateMissing")
    elif created > recorded:
        reasons.append("bomCreatedAfterRecording")
    elif created > action:
        reasons.append("bomCreatedAfterAction")

    firmware = None
    if not reasons:
        mismatch, firmware = _configuration(subject, components, graph, request)
        if mismatch is not None:
            reasons.append(mismatch)
        else:
            facts[CONFIGURATION_FACT] = "yes"
            facts[DIGEST_FACT], digest_reason = _artifact_digest(firmware, expected_digest)
            if digest_reason is not None:
                reasons.append(digest_reason)

    return {
        "schemaVersion": "1.0.0",
        "mappingId": MAPPING_ID,
        "sourceName": path.name,
        "sourceSha256": sha256(raw).hexdigest(),
        "issuerClaim": metadata.get("manufacturer"),
        "nativeCreatedAt": timestamp,
        "recordedAt": recorded_at,
        "request": request,
        "matchedFirmware": firmware if facts[CONFIGURATION_FACT] == "yes" else None,
        "facts": facts,
        "reasonCodes": reasons,
        "dependencyGraph": graph,
        "nativeDocument": document,
    }
