"""Checked WSE decision projections. Source filings keep their own namespaces and scope."""
from importlib.metadata import version
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

from adapters.xbrl import (
    ARELLE_VERSION, DOCUMENT_TYPE, ISO_CURRENCY, XBRL_OIM, XbrlValidationError,
    _PROCESSOR_LOCK, _diagnostic, _finish,
)
from wse.records import canonical, decode_json, digest

PROFILE = "board-xbrl-json@1.0.0"
NAMESPACE = "https://github.com/andydrewie/world-standards-engine/board/1.0.0"
TAXONOMY = Path(__file__).with_name("taxonomy")
ENTRY = "board-1.0.0.xsd"
PINS = {
    ENTRY: "bbf7f2639432a036bcd07d5fd550f1e1b3c52251b0c198ed90b902c5a05d9dd3",
    "board-1.0.0-definition.xml": "8235b2c4414c3020ea5f8925222e506c6fd6827e35b9b7ef1b5de0b10d6b64ef",
}


def _taxonomy():
    files = {name: (TAXONOMY / name).read_bytes() for name in PINS}
    if {name: digest(data) for name, data in files.items()} != PINS:
        raise ValueError("The board taxonomy differs from its reviewed checksum")
    return files


def _replay(proposal, supplied):
    from wse.board import assess

    # An already assessed history may retain records for retired plans.
    # The full proposal digest below must agree before those rows can be accepted.
    current = assess(proposal, _inherited=len(proposal["records"]))
    return _checked(current, supplied)


def _replay_commitment(proposal, supplied):
    # The caller chooses the workflow. Never dispatch on a supplied model label
    # or derive the joint status from one component assessment.
    from wse.commitment import assess

    current = assess(proposal)
    if current["executionAuthorized"] is not False or current["simulated"] is not True:
        raise ValueError("Only simulated assessments can use this report profile")
    return _checked(current, supplied)


def _checked(current, supplied):
    # History verifies host receipts and vote-specific evidence digests. The
    # exported projections depend on neither. Recompute the full assessment.
    def semantic(record):
        return canonical({key: value for key, value in record.items() if key != "execution"})

    if semantic(current) != semantic(supplied):
        raise ValueError("Assessment differs from a fresh evaluation of this proposal")
    return current


def _document(p, a):
    entity = a["reportingEntity"]
    info = {
        "documentType": DOCUMENT_TYPE,
        "namespaces": {"company": entity["scheme"], "board": NAMESPACE,
                       "xbrl": XBRL_OIM, "iso4217": ISO_CURRENCY},
        "taxonomy": [ENTRY], "features": {"xbrl:allowedDuplicates": "none"},
    }
    base = {"entity": "company:" + entity["identifier"], "period": a["actionDate"] + "T00:00:00",
            "board:DecisionAxis": a["decisionId"]}
    facts = {}

    def put(key, concept, value, plan=None, money=False):
        if value is None:
            return
        dims = {**base, "concept": "board:" + concept}
        if plan is not None:
            dims["board:PlanAxis"] = plan
        facts[key] = {"value": str(value), "dimensions": dims}
        if money:
            dims["unit"] = "iso4217:TWD"
            facts[key]["decimals"] = 0

    recommendations = a["recommendation"]
    finance = a["finance"]
    rules = {f["ruleId"] for option in a["alternatives"] for f in option["findings"]}
    put("proposal", "ProposalIdentifier", p["id"])
    put("cutoff", "KnowledgeDate", a["knowledgeDate"])
    put("priceDate", "EstimateAsOf", finance["asOf"])
    put("proposed", "ProposedPlan", a["proposedAlternativeId"])
    put("assessmentStatus", "DecisionAssessmentStatus", a["status"])
    put("assessedRuleCount", "AssessedRuleCount", len(rules))
    put("preferenceLimit", "PreferenceLimit", finance["capTWD"], money=True)
    put("comparison", "RecommendationStatus", recommendations["status"])
    put("selected", "RecommendedPlan", recommendations["alternativeId"])
    estimates = {row["id"]: row for row in finance["estimates"]}
    for option in a["alternatives"]:
        plan = option["id"]
        row = estimates[plan]
        put("status-" + plan, "PlanAssessmentStatus", option["status"], plan)
        put("budget-" + plan, "BudgetComparison", row["capFit"], plan)
        put("low-" + plan, "CommitmentLowEstimate", row["low"], plan, money=True)
        put("high-" + plan, "CommitmentHighEstimate", row["high"], plan, money=True)
    return {"documentInfo": info, "facts": facts}


def _process(content, files, receipt):
    diagnostics = receipt["diagnostics"]
    try:
        if version("arelle-release") != ARELLE_VERSION:
            raise ValueError("Expected Arelle " + ARELLE_VERSION)
        from arelle.api.Session import Session
        from arelle.RuntimeOptions import RuntimeOptions

        with TemporaryDirectory(prefix="board-") as root:
            path = Path(root)
            for name, data in files.items():
                (path / name).write_bytes(data)
            report = path / "assessment.json"
            report.write_bytes(content)
            options = RuntimeOptions(entrypointFile=str(report), validate=True, utrValidate=True,
                                     internetConnectivity="offline", disablePersistentConfig=True,
                                     keepOpen=True, logFile="logToBuffer", logLevel="INFO")
            with _PROCESSOR_LOCK, Session() as processor:
                receipt["processorCompleted"] = bool(processor.run(options))
                for entry in decode_json(processor.get_logs("json"))["log"]:
                    if entry["level"] not in {"info", "debug"}:
                        message = entry["message"]["text"].replace(root + "/", "")
                        diagnostics.append(_diagnostic(entry["code"], message, entry["level"]))
                models = processor.get_models()
                if len(models) == 1:
                    model = models[0]
                    receipt["taxonomyResolved"] = bool(model.loadedFromOIM) and all(
                        str(path / name) in model.urlDocs for name in files)
                    receipt["loadedFacts"] = len(model.facts)
    except Exception as exc:
        diagnostics.append(_diagnostic("board:processorFailure", str(exc)))
    if not receipt["taxonomyResolved"]:
        diagnostics.append(_diagnostic("board:taxonomyUnresolved", "Board schema or definition linkbase missing"))


def _validate(content, expected, files, a):
    diagnostics = []
    receipt = {
        "profile": PROFILE,
        "reportDigest": digest(content),
        "decisionId": a["decisionId"],
        "processor": {"name": "Arelle", "version": ARELLE_VERSION, "offline": True, "unitTypeRegistry": True},
        "processorCompleted": False, "taxonomyResolved": False, "mappingMatched": False,
        "taxonomy": {"entryPoint": ENTRY, "namespace": NAMESPACE, "sha256": PINS},
        "diagnostics": diagnostics, "simulated": True, "assurance": "none",
    }
    try:
        document = decode_json(content)
        # Only the reviewed entry point may resolve. Reject additional selectors
        # and document links before sending any candidate to the processor.
        if (not isinstance(document, dict) or set(document) != {"documentInfo", "facts"}
                or document["documentInfo"] != expected["documentInfo"]
                or not isinstance(document["facts"], dict)):
            raise ValueError("Expected the pinned board xBRL-JSON profile")
        facts = document["facts"]
        if any(not isinstance(v, dict) or set(v) - {"value", "dimensions", "decimals"} for v in facts.values()):
            raise ValueError("Unsupported fact metadata")
    except ValueError as exc:
        diagnostics.append(_diagnostic("board:profile", str(exc)))
        return _finish(receipt)
    _process(content, files, receipt)
    if receipt.get("loadedFacts") != len(facts):
        diagnostics.append(_diagnostic("board:factCount", "Processor did not load every submitted fact"))
    receipt["mappingMatched"] = canonical(facts) == canonical(expected["facts"])
    if not receipt["mappingMatched"]:
        diagnostics.append(_diagnostic("board:factMismatch", "Report differs from the scoped plan facts"))
    return _finish(receipt)


def validate_report(content: bytes, proposal: dict, assessment: dict) -> dict:
    """Check the processor result and the exact WSE mapping independently."""
    a = _replay(proposal, assessment)
    return _validate(content, _document(proposal, a), _taxonomy(), a)


def validate_commitment_report(content: bytes, proposal: dict, assessment: dict) -> dict:
    """Check an expansion report against the whole reassessed proposal."""
    a = _replay_commitment(proposal, assessment)
    return _validate(content, _document(proposal, a), _taxonomy(), a)


def zip_bytes(p, assessment):
    """Produce a reproducible interchange ZIP with the exact files checked offline."""
    return _archive(p, _replay(p, assessment))


def commitment_zip(p, assessment):
    """Project the joint decision once, with one commitment range per plan."""
    return _archive(p, _replay_commitment(p, assessment))


def _archive(p, a):
    expected = _document(p, a)
    report = canonical(expected) + b"\n"
    files = _taxonomy()
    receipt = _validate(report, expected, files, a)
    if not receipt["valid"]:
        raise XbrlValidationError(receipt)
    finance = a["finance"]
    mapping = {
        "profile": PROFILE, "decisionId": a["decisionId"], "model": a["model"],
        "status": "simulated WSE assessment", "executionAuthorized": False,
        "commitments": {k: finance[k] for k in ("basis", "currency", "asOf", "model", "assurance")},
        "missingEstimateFor": [row["id"] for row in finance["estimates"] if row["high"] is None],
        "budgetPreferenceBps": finance["capBps"],
        "issuerSourceForPreference": finance["assets"] if finance["capTWD"] is not None else None,
    }
    members = {"assessment.json": report, **files, "mapping.json": canonical(mapping) + b"\n"}
    receipt["mappingSha256"] = digest(members["mapping.json"])
    members["validation.json"] = canonical(receipt) + b"\n"
    data = BytesIO()
    with ZipFile(data, "w") as archive:
        for name, content in members.items():
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content)
    return data.getvalue()
