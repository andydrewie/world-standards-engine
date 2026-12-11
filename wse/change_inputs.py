"""Map synthetic trial evidence to Lean inputs, preserving the original records."""

from copy import deepcopy
from datetime import date
from decimal import Decimal
from functools import lru_cache

from adapters import native, xbrl
from .records import ROOT, decode_json, digest

DIRECTORY = ROOT / "cases/change/evidence"
ACTION = "2027-01-15"
RECORDED = "2026-12-12"
HORIZON = ACTION + "T00:00:00/2027-02-15T00:00:00"
REVISIONS = {"switch": "R2", "retain": "R1", "backup": "B1"}
MAPPING = "wse.trial.material-inputs@1"


def _record(key, label, path=None, sha=None, reasons=(), *, recorded=RECORDED, **details):
    return {
        "id": key, "label": label, "synthetic": True, "mappingId": MAPPING,
        "path": path.relative_to(ROOT).as_posix() if path else None, "sha256": sha,
        "recordedAt": recorded if path else None, "reasonCodes": list(reasons), "details": details,
    }


def _reference(name):
    path = DIRECTORY / name
    data = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": digest(data), "record": decode_json(data)}


@lru_cache(maxsize=12)
def _validated(path, report_sha, taxonomy):
    report = xbrl.read_report(path)
    if report["reportDigest"] != report_sha or report["validation"]["taxonomy"]["sha256"] != dict(taxonomy):
        raise ValueError("XBRL inputs changed during validation")
    return report


def _report(path, entity, concept):
    # A process may serve many reruns. Invalidate both the report and taxonomy
    # on byte changes, and never expose a cached object to a mutable caller.
    taxonomy = tuple((name, digest((xbrl.TAXONOMY_DIR / name).read_bytes())) for name in xbrl.TAXONOMY_FILES)
    report = _validated(path, digest(path.read_bytes()), taxonomy)
    assertions = [
        fact for fact in report["assertions"] if fact["entity"] == entity
        and fact["concept"] == {"namespace": xbrl.TAXONOMY_NAMESPACE, "localName": concept}
    ]
    return deepcopy(report["validation"]), deepcopy(assertions)


def _approval(entity, revision, mode):
    label = "Supplier approval · xBRL-JSON"
    if mode == "missing":
        return "unknown", _record("approval", label, reasons=["approvalMissing"])
    path = DIRECTORY / f"approval-{mode}.json"
    validation, assertions = _report(path, entity, "SupplierApprovalPresent")
    dimension = {"name": {"namespace": xbrl.TAXONOMY_NAMESPACE, "localName": "RevisionAxis"}, "value": revision}
    matches = [
        fact for fact in assertions
        if fact["dimensions"] == [dimension] and fact["period"] == RECORDED + "T00:00:00"
    ]
    state = "unknown"
    if len(matches) == 1:
        state = {"true": "yes", "false": "no", "1": "yes", "0": "no"}.get(matches[0]["value"], "unknown")
    reasons = ["approvalUnavailableForScope"] if state == "unknown" else []
    return state, _record(
        "approval", label, path, validation["reportDigest"], reasons,
        entity=entity, revision=revision, validation=validation, assertions=assertions,
        matchedFactIds=[fact["factId"] for fact in matches],
    )


def _estimate(entity, option, revision):
    # The taxonomy's monetary concept has no revision dimension. The scope
    # sidecar binds the exact report digest to the proposed alternative.
    path = DIRECTORY / f"estimate-{option}.json"
    validation, facts = _report(path, entity, "RemediationCostEstimate")
    scope = _reference("estimate-scope.json")
    binding = scope["record"]["options"][option]
    if binding != {"revision": revision, "reportSha256": validation["reportDigest"]}:
        raise ValueError("Estimate report or material revision differs from the option binding")
    if len(facts) != 1:
        raise ValueError("Expected one scoped remediation estimate")
    fact = facts[0]
    if (fact["nil"] or fact["dimensions"] or fact["period"] != HORIZON or fact["decimals"] != 0
            or fact["unit"] != {"namespace": xbrl.ISO_CURRENCY, "localName": "TWD"}):
        raise ValueError("Expected a whole TWD estimate for the trial month")
    amount = Decimal(fact["value"])
    if amount < 0 or amount != amount.to_integral_value():
        raise ValueError("Estimated expenditure must be nonnegative and integral in TWD")
    return int(amount), _record(
        "estimate", "Remediation estimate · xBRL-JSON", path, validation["reportDigest"],
        validation=validation, assertion=fact, scope=scope,
    )


def _controller(knowledge, firmware, controller_recorded):
    label = "DC-7 dosing controller · CycloneDX 1.6"
    reference = _reference("qualified-controller.json")
    target = reference["record"]
    if target["recordedAt"] > knowledge:
        return "unknown", "unknown", _record("controller", label, reasons=["referenceAfterKnowledgeDate"])
    if firmware == "missing" or controller_recorded > knowledge:
        reason = "inventoryMissing" if firmware == "missing" else "recordedAfterKnowledgeDate"
        return "unknown", "unknown", _record("controller", label, reasons=[reason], reference=reference)
    path = DIRECTORY / f"controller-{firmware}.cdx.json"
    bom = native.read_bom(
        path, product_ref=target["productRef"], revision=target["revision"],
        firmware_ref=target["firmwareRef"], firmware_version=target["firmwareVersion"],
        firmware_sha256=target["firmwareSha256"], action_date=ACTION, knowledge_date=knowledge,
        recorded_at=controller_recorded,
    )
    evidence = _record(
        "controller", label, path, bom["sourceSha256"], bom["reasonCodes"],
        recorded=controller_recorded, reference=reference, inventory=bom,
    )
    return bom["facts"][native.CONFIGURATION_FACT], bom["facts"][native.DIGEST_FACT], evidence


def read_inputs(company, option, knowledge, firmware, approval, *, controller_recorded=RECORDED):
    """Select a supported hypothetical revision, trial entity and evidence snapshot."""
    if company not in ("tsmc", "umc") or option not in REVISIONS:
        raise ValueError("Unsupported trial configuration")
    if firmware not in ("current", "changed", "conflict", "missing"):
        raise ValueError("Unsupported controller snapshot")
    if approval not in ("current", "old", "denied", "missing"):
        raise ValueError("Unsupported approval snapshot")
    for name, value in (("Knowledge", knowledge), ("Controller", controller_recorded)):
        if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value or value < RECORDED:
            raise ValueError(f"{name} date precedes trial evidence or has an invalid format")
    entity = {"scheme": "https://example.org/wse/trial", "identifier": f"{company}-trial"}
    revision = REVISIONS[option]
    try:
        state, approval_record = _approval(entity, revision, approval)
        amount, estimate_record = _estimate(entity, option, revision)
        configuration, artifact, controller_record = _controller(knowledge, firmware, controller_recorded)
    except OSError as error:
        raise ValueError("Trial evidence package is incomplete or unreadable") from error
    # The selected plan binds the proposed controller to this material trial.
    # The inventory itself asserts neither site deployment nor material fit.
    controller_record["details"]["trial"] = {"entity": entity, "option": option, "materialRevision": revision}
    return {
        "facts": {"supplierApproved": state, "configuration": configuration, "digest": artifact},
        "costTwd": amount, "reportingEntity": entity,
        "evidence": [approval_record, estimate_record, controller_record],
    }


def export_result(result, path):
    """Export the decision status and distinct rule count under the WSE taxonomy."""
    return xbrl.write_result(result, path)
