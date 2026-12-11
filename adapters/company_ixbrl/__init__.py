"""Pinned SEC Form 20-F Inline XBRL validation and public evidence snapshots."""

from decimal import Decimal
from importlib.metadata import PackageNotFoundError, version
from importlib.resources import files
import json
import os
from pathlib import Path
import tempfile
from urllib.parse import urlsplit

from adapters.xbrl import ARELLE_VERSION, XbrlValidationError, _PROCESSOR_LOCK, _diagnostic, _digest, _finish
from wse.records import canonical, decode_json, load

DIRECTORY = Path(__file__).resolve().parent
MANIFEST = load(DIRECTORY / "manifest.json")
PROFILE = MANIFEST["id"]
COMPANY_ENTRIES = MANIFEST["companies"]
ARTIFACTS = {artifact["url"]: artifact for artifact in MANIFEST["artifacts"]}
PLUGIN_FILES = tuple(MANIFEST["transformFiles"])
ENTITY_SCHEME = "http://www.sec.gov/CIK"
DEI_NAMESPACE = "http://xbrl.sec.gov/dei/2025"
IFRS_NAMESPACE = "https://xbrl.ifrs.org/taxonomy/2025-03-27/ifrs-full"
CACHE_VARIABLE = "WSE_COMPANY_IXBRL_CACHE"


def cache_directory(configured=None):
    if configured is not None:
        return Path(configured)
    existing = os.environ.get(CACHE_VARIABLE)
    if existing:
        return Path(existing)
    root = Path(os.environ.get("XDG_CACHE_HOME") or (Path.home() / ".cache"))
    return root / "wse" / "company-ixbrl"


def artifact_path(root, url):
    """Return the standard Arelle cache location of a catalog-pinned URL."""
    parts = urlsplit(url)
    segments = parts.path.removeprefix("/").split("/")
    if (parts.scheme not in ("http", "https") or not parts.hostname
            or parts.netloc != parts.hostname or parts.fragment or parts.query
            or any(part in {"", ".", ".."} for part in segments)):
        raise ValueError(f"Unsupported pinned artifact location: {url}")
    return Path(root).joinpath(parts.scheme, parts.hostname, *segments)


def matches_pin(content, expected):
    return len(content) == expected["size"] and _digest(content) == expected["sha256"]


def _read_pinned(path, expected):
    with Path(path).open("rb") as handle:
        content = handle.read(expected["size"] + 1)
    if not matches_pin(content, expected):
        raise ValueError(f"Size or SHA-256 differs for {expected['url']}")
    return content


def _definition(company_id):
    try:
        return COMPANY_ENTRIES[company_id]
    except (KeyError, TypeError) as error:
        raise ValueError(f"Unknown company filing profile: {company_id!r}") from error


def _document(company_id):
    company = _definition(company_id)
    return {
        "companyId": company_id,
        "issuer": company["name"],
        "entity": {"scheme": ENTITY_SCHEME, "identifier": company["cik"]},
        "cik": company["cik"],
        "accession": company["accession"],
        "form": company["form"],
        "filedOn": company["filedOn"],
        "fiscalYearEnd": company["fiscalYearEnd"],
        "reportingPeriod": company["reportingPeriod"],
        "entryPoint": company["entryPoint"],
    }


def _new_validation(company):
    hashes = {url: ARTIFACTS[url]["sha256"] for url in company["taxonomyDocuments"]}
    return {
        "profile": PROFILE,
        "processor": {
            "name": "Arelle", "version": ARELLE_VERSION, "offline": True,
            "unitTypeRegistry": True, "duplicateValidation": "inconsistent",
            "secTransformCommit": MANIFEST["processor"]["pluginCommit"],
        },
        "processorCompleted": False,
        "taxonomyResolved": False,
        "identityVerified": False,
        "diagnostics": [],
        "taxonomy": {
            "namespace": IFRS_NAMESPACE, "entryPoint": company["entryPoint"],
            "sha256": hashes,
            "graphSha256": _digest(canonical(hashes)),
        },
        "reportDigest": ARTIFACTS[company["entryPoint"]]["sha256"],
    }


def _stage(company, original_cache, stage):
    processor_cache = stage / "cache"
    builtin = Path(str(files("arelle") / "resources" / "cache"))
    for url in company["taxonomyDocuments"]:
        record = ARTIFACTS[url]
        source = builtin if record["acquisition"] == "arelle" else original_cache / "documents"
        content = _read_pinned(artifact_path(source, url), record)
        path = artifact_path(processor_cache, url)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    plugin = stage / "sec_transform"
    plugin.mkdir()
    for record in PLUGIN_FILES:
        name = record["filename"]
        content = _read_pinned(original_cache / "sec_transform" / name, record)
        (plugin / name).write_bytes(content)
    return processor_cache, plugin


def _name(qname):
    return {"namespace": qname.namespaceURI, "localName": qname.localName}


def _scalar(value):
    if isinstance(value, Decimal):
        return format(value, "f")
    if isinstance(value, bool):
        return "true" if value else "false"
    if getattr(value, "dateOnly", False):
        return value.date().isoformat()
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value)


def _period(context):
    if context.isInstantPeriod:
        return context.instantDatetime.isoformat()
    if context.isStartEndPeriod:
        return f"{context.startDatetime.isoformat()}/{context.endDatetime.isoformat()}"
    if context.isForeverPeriod:
        return "forever"
    raise ValueError("Unsupported XBRL period")


def _dimensions(context):
    dimensions = []
    for axis, dimension in sorted(context.qnameDims.items(), key=lambda item: (item[0].namespaceURI, item[0].localName)):
        if not dimension.isExplicit or dimension.memberQname is None:
            raise ValueError("Selected evidence includes a typed or unresolved dimension")
        dimensions.append({
            "axis": _name(axis), "kind": "explicit", "member": _name(dimension.memberQname),
        })
    return dimensions


def _unit(unit):
    if unit is None:
        return None
    numerators, denominators = unit.measures
    if len(numerators) == 1 and not denominators:
        return _name(numerators[0])
    return {"numerators": [_name(qname) for qname in numerators],
            "denominators": [_name(qname) for qname in denominators]}


def _assertion(fact, document, report_digest):
    context = fact.context
    scheme, identifier = context.entityIdentifier
    return {
        "factId": fact.id, "concept": _name(fact.qname),
        "datatype": _name(fact.concept.typeQname),
        "entity": {"scheme": scheme, "identifier": identifier},
        "period": _period(context), "contextId": context.id,
        "dimensions": _dimensions(context), "unit": _unit(fact.unit),
        "decimals": fact.decimals, "scale": fact.get("scale"),
        "value": None if fact.isNil else _scalar(fact.xValue),
        "valueState": "nil" if fact.isNil else "reported-value",
        "provenance": {
            "category": "issuer-public-disclosure", "entryPoint": document["entryPoint"],
            "accession": document["accession"], "sourceFactId": fact.id,
            "documentSha256": report_digest, "knownFrom": document["filedOn"],
        },
    }


def _select(model, company, document, validation):
    from arelle.XmlValidateConst import VALID

    by_id = {}
    for fact in model.facts:
        if fact.id in company["factIds"]:
            if fact.id in by_id:
                raise ValueError(f"Duplicate pinned Inline fact ID {fact.id}")
            if (fact.concept is None or fact.context is None or fact.xValid < VALID
                    or fact.context.entityIdentifier != (ENTITY_SCHEME, company["cik"])):
                raise ValueError(f"Unusable scoped issuer fact {fact.id}")
            by_id[fact.id] = _assertion(fact, document, validation["reportDigest"])
    if set(by_id) != set(company["factIds"]):
        raise ValueError("Pinned issuer fact IDs did not all resolve")

    cover_expected = {
        "DocumentType": company["form"],
        "DocumentPeriodEndDate": company["fiscalYearEnd"],
        "EntityCentralIndexKey": company["cik"],
    }
    for concept, expected in cover_expected.items():
        row = by_id[company["coverFactIds"][concept]]
        if (row["concept"] != {"namespace": DEI_NAMESPACE, "localName": concept}
                or row["value"] != expected or row["period"] != company["reportingPeriod"]
                or row["dimensions"] or row["unit"] is not None):
            raise ValueError(f"Pinned annual report identity mismatch: {concept}")
    validation["identityVerified"] = True
    return [by_id[identifier] for identifier in company["factIds"]]


def _process(company_id, cache_dir):
    company = _definition(company_id)
    document = _document(company_id)
    validation = _new_validation(company)
    result = {"document": document, "reportDigest": validation["reportDigest"],
              "validation": validation, "assertions": []}
    try:
        if version("arelle-release") != ARELLE_VERSION:
            raise ValueError(f"Arelle {ARELLE_VERSION} is required")
    except (PackageNotFoundError, ValueError) as error:
        validation["diagnostics"].append(_diagnostic("wse:companyProcessorUnavailable", str(error)))
        return result

    from arelle.api.Session import Session
    from arelle.ModelDocumentType import ModelDocumentType
    from arelle.RuntimeOptions import RuntimeOptions

    with tempfile.TemporaryDirectory(prefix="wse-company-ixbrl-") as temporary:
        stage = Path(temporary)
        try:
            processor_cache, plugin = _stage(company, cache_directory(cache_dir), stage)
        except (OSError, ValueError) as error:
            validation["diagnostics"].append(_diagnostic(
                "wse:companyArtifactUnavailable", str(error).replace(str(cache_directory(cache_dir)) + os.sep, ""),
            ))
            return result
        options = RuntimeOptions(
            entrypointFile=company["entryPoint"], cacheDirectory=str(processor_cache),
            internetConnectivity="offline", disablePersistentConfig=True, logFile="logToBuffer",
            logLevel="INFO", keepOpen=True, requireInlineXbrl=True,
            validate=True, utrValidate=True, validateDuplicateFacts="inconsistent", plugins=str(plugin),
        )
        try:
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
                        model.modelDocument is not None
                        and model.modelDocument.type == ModelDocumentType.INLINEXBRL
                        and set(model.urlDocs) == set(company["taxonomyDocuments"])
                        and IFRS_NAMESPACE in {doc.targetNamespace for doc in model.urlDocs.values()}
                    )
                    if validation["taxonomyResolved"]:
                        validation["processedFactCount"] = len(model.facts)
                        result["assertions"] = _select(model, company, document, validation)
        except ValueError as error:
            validation["diagnostics"].append(_diagnostic("wse:companyEvidenceMismatch", str(error)))
        except Exception as error:
            validation["diagnostics"].append(_diagnostic(
                "wse:companyProcessorFailure", f"Arelle did not complete ({type(error).__name__})",
            ))
    if not validation["taxonomyResolved"]:
        validation["diagnostics"].append(_diagnostic(
            "wse:companyTaxonomyUnresolved", "The exact Inline filing and taxonomy graph did not resolve",
        ))
    return result


def _finish_report(report):
    report["validation"] = _finish(report["validation"])
    semantic = report["validation"]["valid"] and report["validation"]["identityVerified"]
    report["validation"]["valid"] = semantic
    if not semantic:
        report["assertions"] = []
    return report


def validate_report(company_id, *, cache_dir=None):
    """Return scoped, diagnostic-rich validation of a pinned original filing."""
    return _finish_report(_process(company_id, cache_dir))["validation"]


def read_report(company_id, *, cache_dir=None):
    """Revalidate the original Inline filing offline and select pinned public facts."""
    result = _finish_report(_process(company_id, cache_dir))
    if not result["validation"]["valid"]:
        raise XbrlValidationError(result["validation"])
    result["validation"]["evidenceMode"] = "local-processor-run"
    return result


def read_snapshot(company_id):
    """Read the pinned public fact extract without rerunning Arelle or loading taxonomy bytes."""
    company = _definition(company_id)
    snapshot = company["snapshot"]
    path = DIRECTORY / "snapshots" / f"{company_id}.json"
    content = path.read_bytes()
    if _digest(content) != snapshot["sha256"]:
        raise ValueError("Frozen company fact snapshot failed SHA-256 verification")
    record = decode_json(content.decode("utf-8"))
    if (record["document"] != _document(company_id)
            or record["reportDigest"] != ARTIFACTS[company["entryPoint"]]["sha256"]
            or record["validation"]["taxonomy"] != _new_validation(company)["taxonomy"]
            or not record["validation"]["valid"] or not record["validation"]["identityVerified"]
            or [f["factId"] for f in record["assertions"]] != company["factIds"]):
        raise ValueError("Frozen company fact snapshot does not match the pinned report")
    record["validation"]["evidenceMode"] = "frozen-processor-run"
    record["validation"]["validatedOn"] = snapshot["validatedOn"]
    return record
