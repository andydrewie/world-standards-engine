"""Arelle-validated xBRL-JSON interoperability for the WSE taxonomy."""
from __future__ import annotations

from datetime import date
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path
import re
import shutil
import tempfile
from threading import Lock
from typing import Any
from urllib.parse import urlsplit


ARELLE_VERSION = "2.48.1"
PROFILE = "wse-xbrl-json@1.0.0"
DOCUMENT_TYPE = "https://xbrl.org/2021/xbrl-json"
TAXONOMY_NAMESPACE = "https://github.com/andydrewie/world-standards-engine/taxonomy/1.0.0"
TAXONOMY_ENTRY = "wse-1.0.0.xsd"
TAXONOMY_DIR = Path(__file__).with_name("taxonomy")
TAXONOMY_FILES = (TAXONOMY_ENTRY, "wse-1.0.0-definition.xml")
XBRL_INSTANCE = "http://www.xbrl.org/2003/instance"
XBRL_OIM = "https://xbrl.org/2021"
ISO_CURRENCY = "http://www.xbrl.org/2003/iso4217"
BLOCKING_LEVELS = {"error", "critical"}
MAX_REPORT_BYTES = 8 * 1024 * 1024
_SAFE_XSD = re.compile(r"[A-Za-z0-9_.-]+[.]xsd\Z")
_UNIT_QNAME = re.compile(r"[^:\s*/()]+:[^:\s*/()]+\Z")
_PROCESSOR_LOCK = Lock()


class XbrlValidationError(ValueError):
    """A report failed processing. Structured diagnostics are on `validation`."""

    def __init__(self, validation: dict) -> None:
        self.validation = validation
        codes = ", ".join(diagnostic["code"] for diagnostic in validation["diagnostics"])
        super().__init__(f"XBRL validation failed: {codes}")


def _digest(content: bytes) -> str:
    return sha256(content).hexdigest()


def _diagnostic(code: str, message: str, level: str = "error") -> dict[str, str]:
    return {"code": code, "severity": level, "message": message}


def _pairs(items: list[tuple[str, Any]]) -> dict:
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"Duplicate JSON key {key!r}")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ValueError(f"{value!r} is not a JSON value")


def _expand(value: str, namespaces: dict[str, str]) -> dict[str, str]:
    prefix, local = value.split(":", 1)
    return {"namespace": namespaces[prefix], "localName": local}


def _taxonomy_manifest() -> dict:
    files = {name: _digest((TAXONOMY_DIR / name).read_bytes()) for name in TAXONOMY_FILES}
    return {"namespace": TAXONOMY_NAMESPACE, "entryPoint": TAXONOMY_ENTRY, "sha256": files}


def _finish(validation: dict) -> dict:
    validation["valid"] = (
        validation["processorCompleted"]
        and validation["taxonomyResolved"]
        and not any(item["severity"] in BLOCKING_LEVELS for item in validation["diagnostics"])
    )
    return validation


def _run_arelle(content: bytes, validation: dict) -> dict[str, dict[str, str]]:
    try:
        installed = version("arelle-release")
        if installed != ARELLE_VERSION:
            raise ValueError(f"Installed Arelle version {installed}, expected {ARELLE_VERSION}")
        from arelle.api.Session import Session
        from arelle.RuntimeOptions import RuntimeOptions
    except (ImportError, PackageNotFoundError, ValueError) as error:
        validation["diagnostics"].append(_diagnostic("wse:processorUnavailable", str(error)))
        return {}

    datatypes = {}
    with tempfile.TemporaryDirectory(prefix="wse-xbrl-") as directory:
        stage = Path(directory)
        report = stage / "report.json"
        report.write_bytes(content)
        for name in TAXONOMY_FILES:
            shutil.copyfile(TAXONOMY_DIR / name, stage / name)
        options = RuntimeOptions(
            entrypointFile=str(report),
            validate=True,
            utrValidate=True,
            internetConnectivity="offline",
            disablePersistentConfig=True,
            logFile="logToBuffer",
            logLevel="INFO",
            keepOpen=True,
        )
        try:
            with _PROCESSOR_LOCK, Session() as session:
                completed = session.run(options)
                log = json.loads(session.get_logs("json"))["log"]
                # Strip temporary paths and omit the timing messages from substantive output.
                for entry in log:
                    if entry["level"] not in {"debug", "info"}:
                        message = entry["message"]["text"].replace(f"{stage}/", "")
                        validation["diagnostics"].append(
                            _diagnostic(entry["code"], message, entry["level"])
                        )
                validation["processorCompleted"] = bool(completed)
                models = session.get_models()
                if len(models) == 1:
                    model = models[0]
                    validation["taxonomyResolved"] = model.loadedFromOIM and all(
                        str(stage / name) in model.urlDocs for name in TAXONOMY_FILES
                    )
                    datatypes = {
                        fact.id: {
                            "namespace": fact.concept.typeQname.namespaceURI,
                            "localName": fact.concept.typeQname.localName,
                        }
                        for fact in model.facts
                        if fact.concept is not None
                    }
        except Exception as error:
            validation["diagnostics"].append(
                _diagnostic("wse:processorFailure", f"{type(error).__name__}: {error}".replace(f"{stage}/", ""))
            )
    if not validation["taxonomyResolved"]:
        validation["diagnostics"].append(
            _diagnostic("wse:taxonomyUnresolved", f"Required taxonomy {TAXONOMY_ENTRY} did not load")
        )
    return datatypes


def _validate(path: Path) -> tuple[dict, dict, dict]:
    with path.open("rb") as report:
        content = report.read(MAX_REPORT_BYTES + 1)
    validation = {
        "profile": PROFILE,
        "processor": {"name": "Arelle", "version": ARELLE_VERSION, "offline": True, "unitTypeRegistry": True},
        "processorCompleted": False,
        "taxonomyResolved": False,
        "diagnostics": [],
        "taxonomy": _taxonomy_manifest(),
    }
    if len(content) > MAX_REPORT_BYTES:
        validation["diagnostics"].append(_diagnostic("wse:reportTooLarge", "Report exceeds 8 MiB"))
        return _finish(validation), {}, {}
    validation["reportDigest"] = _digest(content)
    try:
        document = json.loads(
            content.decode("utf-8"), object_pairs_hook=_pairs, parse_constant=_reject_constant
        )
    except ValueError as error:
        validation["diagnostics"].append(_diagnostic("wse:invalidJson", str(error)))
        return _finish(validation), {}, {}
    info = document.get("documentInfo") if isinstance(document, dict) else None
    if not isinstance(info, dict) or info.get("documentType") != DOCUMENT_TYPE:
        validation["diagnostics"].append(_diagnostic("wse:unsupportedProfile", "Expected xBRL-JSON document type"))
        return _finish(validation), {}, {}

    selectors = info.get("taxonomy")
    if (
        not isinstance(selectors, list)
        or len(selectors) != 1
        or not isinstance(selectors[0], str)
        or not _SAFE_XSD.fullmatch(selectors[0])
    ):
        validation["diagnostics"].append(
            _diagnostic("wse:unsafeTaxonomySelector", "Expected a single local schema basename")
        )
        return _finish(validation), {}, {}
    if selectors != [TAXONOMY_ENTRY]:
        validation["diagnostics"].append(
            _diagnostic("wse:unsupportedTaxonomy", f"Expected the governed WSE entry point {TAXONOMY_ENTRY}")
        )
    if info.get("features") != {"xbrl:allowedDuplicates": "consistent"}:
        validation["diagnostics"].append(
            _diagnostic("wse:unsupportedFeatures", "Expected the consistent-duplicates feature only")
        )
    if set(info) - {"documentType", "namespaces", "taxonomy", "features"}:
        validation["diagnostics"].append(
            _diagnostic("wse:unsupportedDocumentMetadata", "Additional xBRL-JSON document metadata is outside the profile")
        )
    facts = document.get("facts")
    if not isinstance(facts, dict):
        validation["diagnostics"].append(
            _diagnostic("wse:missingFactsObject", "The profile requires an explicit facts object")
        )
    else:
        for identifier, fact in facts.items():
            if not isinstance(fact, dict):
                continue
            if set(fact) - {"dimensions", "value", "decimals"}:
                validation["diagnostics"].append(
                    _diagnostic("wse:unsupportedFactMetadata", f"Fact {identifier!r} contains unsupported metadata")
                )
            dimensions = fact.get("dimensions")
            if not isinstance(dimensions, dict):
                continue
            if not all(isinstance(dimensions.get(name), str) for name in ("entity", "period")):
                validation["diagnostics"].append(
                    _diagnostic("wse:missingFactContext", f"Fact {identifier!r} requires entity and period")
                )
            unit = dimensions.get("unit")
            if unit is not None and (not isinstance(unit, str) or not _UNIT_QNAME.fullmatch(unit)):
                validation["diagnostics"].append(
                    _diagnostic("wse:unsupportedUnit", f"Fact {identifier!r} requires a single-measure unit")
                )
    datatypes = _run_arelle(content, validation)
    if isinstance(facts, dict) and validation["taxonomyResolved"] and set(facts) != set(datatypes):
        validation["diagnostics"].append(
            _diagnostic("wse:factCorrespondence", "Submitted fact IDs differ from the processor's resolved facts")
        )
    return _finish(validation), document, datatypes


def validate_report(path: str | Path) -> dict:
    """Validate an xBRL-JSON file and return the blocking and advisory diagnostics."""
    validation, _, _ = _validate(Path(path))
    return validation


def read_report(path: str | Path) -> dict:
    """Validate and map XBRL assertions without discarding their lexical context."""
    validation, document, datatypes = _validate(Path(path))
    if not validation["valid"]:
        raise XbrlValidationError(validation)
    aliases = document["documentInfo"]["namespaces"]
    digest = validation["reportDigest"]
    assertions = []
    for fact_id, fact in sorted(document["facts"].items()):
        dimensions = fact["dimensions"]
        entity = _expand(dimensions["entity"], aliases)
        concept = _expand(dimensions["concept"], aliases)
        extra_dimensions = []
        unit = dimensions.get("unit")
        for name in sorted(dimensions):
            if ":" in name:
                extra_dimensions.append({"name": _expand(name, aliases), "value": dimensions[name]})
        assertions.append({
            "factId": fact_id,
            "assertionKind": "estimate" if concept["localName"] == "RemediationCostEstimate" else "reported",
            "concept": concept,
            "datatype": datatypes[fact_id],
            "entity": {"scheme": entity["namespace"], "identifier": entity["localName"]},
            "period": dimensions.get("period"),
            "unit": _expand(unit, aliases) if unit else None,
            "dimensions": extra_dimensions,
            "lexicalDimensions": dimensions,
            "value": fact["value"],
            "decimals": fact.get("decimals"),
            "decimalsPresent": "decimals" in fact,
            "nil": fact["value"] is None,
            "provenance": {"reportDigest": digest, "factId": fact_id, "mappingVersion": PROFILE},
        })
    return {
        "reportDigest": digest,
        "assertions": assertions,
        "validation": validation,
        "namespaces": aliases,
    }


def _result_document(assessment: dict) -> dict:
    entity = assessment["reportingEntity"]
    if not urlsplit(entity["scheme"]).scheme:
        raise ValueError("Reporting entity identification scheme must be an absolute URI")
    action_date = date.fromisoformat(assessment["actionDate"]).isoformat()
    dimensions = {
        "entity": f"company:{entity['identifier']}",
        "period": f"{action_date}T00:00:00",
        "wse:DecisionAxis": assessment["decisionId"],
    }
    rule_ids = {
        finding["ruleId"]
        for alternative in assessment["alternatives"]
        for finding in alternative["findings"]
    }
    return {
        "documentInfo": {
            "documentType": DOCUMENT_TYPE,
            "namespaces": {
                "company": entity["scheme"],
                "wse": TAXONOMY_NAMESPACE,
                "xbrl": XBRL_OIM,
            },
            "taxonomy": [TAXONOMY_ENTRY],
            "features": {"xbrl:allowedDuplicates": "consistent"},
        },
        "facts": {
            "assessmentStatus": {
                "value": assessment["status"],
                "dimensions": {**dimensions, "concept": "wse:DecisionAssessmentStatus"},
            },
            "assessedRuleCount": {
                "value": str(len(rule_ids)),
                "dimensions": {**dimensions, "concept": "wse:AssessedRuleCount"},
            },
        },
    }


def write_result(assessment: dict, path: str | Path) -> dict:
    """Validate and export scoped assessment facts and colocate their taxonomy."""
    target = Path(path)
    if target.name in TAXONOMY_FILES:
        raise ValueError("Report destination collides with a taxonomy artifact")
    target.parent.mkdir(parents=True, exist_ok=True)
    document = _result_document(assessment)
    with tempfile.TemporaryDirectory(prefix=".wse-export-", dir=target.parent) as directory:
        candidate = Path(directory) / "report.json"
        candidate.write_text(json.dumps(document, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        validation = validate_report(candidate)
        if not validation["valid"]:
            raise XbrlValidationError(validation)
        for name in TAXONOMY_FILES:
            dependency = target.parent / name
            expected = (TAXONOMY_DIR / name).read_bytes()
            if dependency.is_symlink() or (dependency.exists() and dependency.read_bytes() != expected):
                raise ValueError(f"Export taxonomy destination conflicts with {name}")
        for name in TAXONOMY_FILES:
            dependency = target.parent / name
            if not dependency.exists():
                staged_schema = Path(directory) / name
                shutil.copyfile(TAXONOMY_DIR / name, staged_schema)
                staged_schema.replace(dependency)
        candidate.replace(target)
    return validation
