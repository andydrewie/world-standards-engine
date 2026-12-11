"""Offline validation of the 2025 SEC DEI and FASB US GAAP element schemas."""
from __future__ import annotations

from copy import deepcopy
from functools import lru_cache
from importlib.metadata import PackageNotFoundError, version
from importlib.resources import files
import json
import os
from pathlib import Path
import tempfile
from urllib.parse import urlsplit

from adapters.xbrl import (
    ARELLE_VERSION,
    DOCUMENT_TYPE,
    MAX_REPORT_BYTES,
    XbrlValidationError,
    _PROCESSOR_LOCK,
    _diagnostic,
    _digest,
    _expand,
    _finish,
)
from wse.records import decode_json, load


PROFILE = "sec-dei-fasb-us-gaap-2025-xbrl-json@1.0.0"
DEI_NAMESPACE = "http://xbrl.sec.gov/dei/2025"
GAAP_NAMESPACE = "http://fasb.org/us-gaap/2025"
SRT_NAMESPACE = "http://fasb.org/srt/2025"
ENTRY_POINTS = (
    "https://xbrl.sec.gov/dei/2025/dei-2025.xsd",
    "https://xbrl.fasb.org/us-gaap/2025/elts/us-gaap-2025.xsd",
)
MANIFEST = load(Path(__file__).with_name("taxonomy-manifest.json"))
ARTIFACTS = tuple(MANIFEST["artifacts"])
DOCUMENT_URLS = {artifact["url"] for artifact in ARTIFACTS}
CACHE_VARIABLE = "WSE_ISSUED_TAXONOMY_CACHE"


def cache_directory(configured: str | Path | None = None) -> Path:
    if configured is not None:
        return Path(configured)
    override = os.environ.get(CACHE_VARIABLE)
    if override:
        return Path(override)
    return Path(os.environ.get("XDG_CACHE_HOME") or (Path.home() / ".cache")) / "wse" / "issued-reporting-2025"


def artifact_path(root: Path, url: str) -> Path:
    parts = urlsplit(url)
    return root / parts.scheme / parts.netloc / parts.path.lstrip("/")


def matches_pin(candidate: bytes, artifact: dict) -> bool:
    return len(candidate) == artifact["size"] and _digest(candidate) == artifact["sha256"]


def _verified_sources(issued_cache: Path) -> tuple[bytes, ...]:
    builtin = Path(str(files("arelle") / "resources" / "cache"))
    snapshots = []
    for artifact in ARTIFACTS:
        url = artifact["url"]
        root = issued_cache if artifact["acquisition"] == "issuer" else builtin
        try:
            path = artifact_path(root, url)
            with path.open("rb") as source:
                candidate = source.read(artifact["size"] + 1)
        except OSError as error:
            raise ValueError(f"Pinned taxonomy dependency {url} is unavailable. Provision the taxonomy cache.") from error
        if not matches_pin(candidate, artifact):
            raise ValueError(f"Pinned taxonomy dependency {url} failed its size or SHA-256 check.")
        snapshots.append(candidate)
    return tuple(snapshots)


def _new_validation(content: bytes) -> dict:
    return {
        "profile": PROFILE,
        "processor": {"name": "Arelle", "version": ARELLE_VERSION, "offline": True, "unitTypeRegistry": True},
        "processorCompleted": False,
        "taxonomyResolved": False,
        "diagnostics": [],
        "taxonomy": {
            "namespace": GAAP_NAMESPACE,
            "namespaces": [DEI_NAMESPACE, GAAP_NAMESPACE, SRT_NAMESPACE],
            "entryPoint": ENTRY_POINTS[1],
            "entryPoints": list(ENTRY_POINTS),
            "sha256": {artifact["url"]: artifact["sha256"] for artifact in ARTIFACTS},
        },
        "reportDigest": _digest(content),
    }


def _profile_diagnostics(document: object) -> list[dict]:
    info = document.get("documentInfo") if isinstance(document, dict) else None
    if not isinstance(info, dict) or info.get("documentType") != DOCUMENT_TYPE:
        return [_diagnostic("wse:unsupportedProfile", "Expected xBRL-JSON document type")]
    selectors = info.get("taxonomy")
    if selectors not in (list(ENTRY_POINTS), list(reversed(ENTRY_POINTS))):
        return [_diagnostic("wse:unsupportedTaxonomy", "Expected the two pinned 2025 DEI and US GAAP element schema URLs")]
    issues = []
    if info.get("features") != {"xbrl:allowedDuplicates": "consistent"}:
        issues.append(_diagnostic("wse:unsupportedFeatures", "Expected the consistent-duplicates feature only"))
    if set(info) - {"documentType", "namespaces", "taxonomy", "features"}:
        issues.append(_diagnostic("wse:unsupportedDocumentMetadata", "Additional document metadata is outside this profile"))
    facts = document.get("facts")
    if not isinstance(facts, dict):
        return issues + [_diagnostic("wse:missingFactsObject", "Expected an explicit facts object")]
    for fact_id, fact in facts.items():
        if not isinstance(fact, dict) or set(fact) - {"dimensions", "value", "decimals"}:
            issues.append(_diagnostic("wse:unsupportedFactMetadata", f"Fact {fact_id!r} is outside the supported fact profile"))
            continue
        dimensions = fact.get("dimensions")
        if not isinstance(dimensions, dict) or not all(isinstance(dimensions.get(name), str) for name in ("entity", "period")):
            issues.append(_diagnostic("wse:missingFactContext", f"Fact {fact_id!r} requires entity and period"))
        unit = dimensions.get("unit") if isinstance(dimensions, dict) else None
        if unit is not None and (not isinstance(unit, str) or "/" in unit or "*" in unit or "(" in unit or ")" in unit):
            issues.append(_diagnostic("wse:unsupportedUnit", f"Fact {fact_id!r} requires a single-measure unit"))
    return issues


@lru_cache(maxsize=8)
def _process(content: bytes, sources: tuple[bytes, ...]) -> tuple[dict, dict]:
    from arelle.api.Session import Session
    from arelle.RuntimeOptions import RuntimeOptions

    validation = _new_validation(content)
    fact_metadata = {}
    with tempfile.TemporaryDirectory(prefix="wse-issued-dts-") as directory:
        stage = Path(directory)
        report = stage / "report.json"
        report.write_bytes(content)
        processor_cache = stage / "cache"
        for artifact, snapshot in zip(ARTIFACTS, sources, strict=True):
            path = artifact_path(processor_cache, artifact["url"])
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(snapshot)
        options = RuntimeOptions(
            entrypointFile=str(report),
            cacheDirectory=str(processor_cache),
            validate=True,
            utrValidate=True,
            internetConnectivity="offline",
            disablePersistentConfig=True,
            logFile="logToBuffer",
            logLevel="INFO",
            keepOpen=True,
        )
        with _PROCESSOR_LOCK, Session() as processor:
            validation["processorCompleted"] = bool(processor.run(options))
            for entry in json.loads(processor.get_logs("json"))["log"]:
                if entry["level"] not in {"debug", "info"}:
                    message = entry["message"]["text"].replace(str(stage) + os.sep, "")
                    validation["diagnostics"].append(_diagnostic(entry["code"], message, entry["level"]))
            models = processor.get_models()
            if len(models) == 1:
                model = models[0]
                validation["taxonomyResolved"] = (
                    model.loadedFromOIM
                    and model.modelDocument is not None
                    and set(model.urlDocs) - {model.modelDocument.uri} == DOCUMENT_URLS
                    and model.urlDocs[ENTRY_POINTS[0]].targetNamespace == DEI_NAMESPACE
                    and model.urlDocs[ENTRY_POINTS[1]].targetNamespace == GAAP_NAMESPACE
                )
                for fact in model.facts:
                    concept = fact.concept
                    if concept is None or fact.context is None:
                        continue
                    dimensions = {}
                    for axis, dimension in fact.context.qnameDims.items():
                        if dimension.isExplicit and dimension.memberQname is not None:
                            member = dimension.memberQname
                            dimensions[(axis.namespaceURI, axis.localName)] = {
                                "namespace": member.namespaceURI, "localName": member.localName,
                            }
                    fact_metadata[fact.id] = (
                        {"namespace": concept.typeQname.namespaceURI, "localName": concept.typeQname.localName},
                        dimensions,
                    )
    if not validation["taxonomyResolved"]:
        validation["diagnostics"].append(_diagnostic(
            "wse:taxonomyUnresolved", "Required issued taxonomy elements and pinned dependencies did not all resolve"
        ))
    return validation, fact_metadata


def _validate(report_path: str | Path, cache_dir: str | Path | None) -> tuple[dict, dict, dict]:
    with Path(report_path).open("rb") as report:
        content = report.read(MAX_REPORT_BYTES + 1)
    validation = _new_validation(content)
    if len(content) > MAX_REPORT_BYTES:
        validation.pop("reportDigest")
        validation["diagnostics"].append(_diagnostic("wse:reportTooLarge", "Report exceeds 8 MiB"))
        return _finish(validation), {}, {}
    try:
        document = decode_json(content.decode("utf-8"))
    except ValueError as error:
        validation["diagnostics"].append(_diagnostic("wse:invalidJson", str(error)))
        return _finish(validation), {}, {}
    validation["diagnostics"].extend(_profile_diagnostics(document))
    if validation["diagnostics"]:
        return _finish(validation), {}, {}
    try:
        installed = version("arelle-release")
        if installed != ARELLE_VERSION:
            raise ValueError(f"Installed Arelle version {installed}, expected {ARELLE_VERSION}")
    except (ImportError, PackageNotFoundError, ValueError) as error:
        validation["diagnostics"].append(_diagnostic("wse:processorUnavailable", str(error)))
        return _finish(validation), {}, {}
    try:
        verified = _verified_sources(cache_directory(cache_dir))
    except (ImportError, ValueError) as error:
        validation["diagnostics"].append(_diagnostic("wse:issuedTaxonomyUnavailable", str(error)))
        return _finish(validation), {}, {}
    try:
        validation, fact_metadata = deepcopy(_process(content, verified))
    except Exception as error:
        validation["diagnostics"].append(_diagnostic(
            "wse:processorFailure", f"Arelle could not complete evaluation ({type(error).__name__})"
        ))
        return _finish(validation), {}, {}
    if validation["taxonomyResolved"] and set(document["facts"]) != set(fact_metadata):
        validation["diagnostics"].append(_diagnostic(
            "wse:factCorrespondence", "Submitted facts differ from the processor's resolved facts"
        ))
    return _finish(validation), document, fact_metadata


def validate_report(report_path: str | Path, *, cache_dir: str | Path | None = None) -> dict:
    """Return processor diagnostics and byte-pinned taxonomy provenance."""
    validation, _, _ = _validate(report_path, cache_dir)
    return validation


def read_report(report_path: str | Path, *, cache_dir: str | Path | None = None) -> dict:
    """Map validated assertions with lexical context and resolved dimensional members."""
    validation, document, fact_metadata = _validate(report_path, cache_dir)
    if not validation["valid"]:
        raise XbrlValidationError(validation)
    aliases = document["documentInfo"]["namespaces"]
    digest = validation["reportDigest"]
    assertions = []
    for fact_id, fact in sorted(document["facts"].items()):
        dimensions = fact["dimensions"]
        datatype, members = fact_metadata[fact_id]
        entity = _expand(dimensions["entity"], aliases)
        extras = []
        for axis, value in sorted(dimensions.items()):
            if ":" not in axis:
                continue
            name = _expand(axis, aliases)
            item = {"name": name, "value": value}
            member = members.get((name["namespace"], name["localName"]))
            if member is not None:
                item["valueQName"] = member
            extras.append(item)
        unit = dimensions.get("unit")
        assertions.append({
            "factId": fact_id,
            "assertionKind": "reported",
            "concept": _expand(dimensions["concept"], aliases),
            "datatype": datatype,
            "entity": {"scheme": entity["namespace"], "identifier": entity["localName"]},
            "period": dimensions.get("period"),
            "unit": _expand(unit, aliases) if unit else None,
            "dimensions": extras,
            "lexicalDimensions": dimensions,
            "value": fact["value"],
            "decimals": fact.get("decimals"),
            "decimalsPresent": "decimals" in fact,
            "nil": fact["value"] is None,
            "provenance": {"reportDigest": digest, "factId": fact_id, "mappingVersion": PROFILE},
        })
    return {"reportDigest": digest, "assertions": assertions, "validation": validation, "namespaces": aliases}
