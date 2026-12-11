"""ECO-17. Map evidence to the same Wse.Wire input used by the other workspaces."""

import argparse
from datetime import date
from pathlib import Path

from .change_inputs import ACTION, RECORDED, REVISIONS, read_inputs
from .records import ROOT, canonical, decode_json, digest, index_unique, load
from .service import evaluate, list_domains
from .workbench_registry import validate_bundle

BASE = ROOT / "cases/change"
RESEARCH = ROOT / "research/enterprise"
VERSION = "1.0.0"
PROOFS = ["Wse.ChangeProofs." + name for name in (
    "eligibleRequiresCompleteAssessment", "unsettledRequirementExcludesOption", "rankingRequiresReadyId",
)]
STATES = ("yes", "no", "unknown")
CHOICES = {
    "company": ("umc", "tsmc"), "scope": ("pilot", "site"),
    "sheet": ("dated", "exact", "shared", "omitted-name", "different-hazard", "old", "missing"),
    "access": STATES, "consent": ("dated", *STATES, "conflict"), "quality": (*STATES, "conflict"),
    "firmware": ("dated", "current", "changed", "conflict", "missing"),
    "approval": ("current", "old", "denied", "missing"),
    "composition": ("clear", "long", "short", "disclosed", "unknown", "conflict"),
    "acknowledgment": STATES, "esh": STATES, "lab": STATES,
}
DEFAULTS = {**{k: v[0] for k, v in CHOICES.items()}, "knowledge": RECORDED, "days": 10, "premium": 0}
# This is a completeness contract. A partial installation must not clear an option.
REQUIRED = {
    "tw.change.sheet", "tw.change.access", "contract.change.consent", "internal.change.quality",
    "internal.change.controller", "internal.change.continuity", "tsmc.change.pfas",
    "tsmc.change.disclosure", "tsmc.change.esh", "tsmc.change.lab", "umc.change.pfas", "umc.change.ack",
}
# Two independent classifications supplied by the fictional reviewers. No conversion
# between molecular carbon count and either issuer vocabulary.
COMPOSITION = {
    # TSMC confirmation, UMC screen, TSMC short only, declaration on file
    "clear": ("yes", "yes", "no", "unknown"),
    "long": ("no", "no", "no", "unknown"),
    "short": ("yes", "yes", "yes", "no"),
    "disclosed": ("yes", "yes", "yes", "yes"),
    "unknown": ("unknown",) * 4,
    "conflict": ("conflict",) * 4,
}


PIN_SHA256 = "70fb52addcd32b09cfada6302aa7c9b9ac6a9b8f010329b7aa5a6a88a05baf78"


def _pins():
    manifest = load(BASE / "pins.json")
    if digest(canonical(manifest)) != PIN_SHA256:
        raise ValueError("Unreviewed pilot manifest")
    return manifest


def _pinned(path):
    record = load(path)
    if digest(canonical(record)) != _pins()["canonical"][path.relative_to(ROOT).as_posix()]:
        raise ValueError(f"Suspended ECO-17 package. Unreviewed change in {path.name}")
    return record


def _check_used_evidence(records):
    # A damaged alternative must not silently win or disappear from the comparison.
    locked = _pins()["bytes"]
    for row in records:
        details = row["details"]
        for item in (row, details.get("reference"), details.get("scope")):
            if item and item["path"] and locked.get(item["path"]) != item["sha256"]:
                raise ValueError("Suspended ECO-17 evidence. Digest differs from the reviewed snapshot")
        validation = details.get("validation")
        if validation:
            for name, observed in validation["taxonomy"]["sha256"].items():
                if locked.get("adapters/xbrl/taxonomy/" + name) != observed:
                    raise ValueError("Suspended ECO-17 taxonomy")


def normalize(request):
    if not isinstance(request, dict) or request.keys() - DEFAULTS.keys():
        raise ValueError("Unsupported ECO-17 request or field")
    result = {**DEFAULTS, **request}
    for key, choices in CHOICES.items():
        if result[key] not in choices:
            raise ValueError(f"Unsupported {key} selection")
    for key, limit in (("days", 30), ("premium", 500000)):
        if type(result[key]) is not int or not 0 <= result[key] <= limit:
            raise ValueError(f"{key} must be a whole number from 0 to {limit}")
    day = result["knowledge"]
    if not isinstance(day, str) or not RECORDED <= day <= ACTION or date.fromisoformat(day).isoformat() != day:
        raise ValueError(f"Use a knowledge date between {RECORDED} and {ACTION}")
    return result


def bundle():
    """Resolve pinned interpretations and validate citations, including both issuer languages."""
    sources, readings = [], []
    for name in ("safety", "buyers"):
        record = _pinned(RESEARCH / f"{name}.json")
        for source in record["sources"]:
            if "company" in source:
                company = load(ROOT / "cases/taiwan/companies" / source["company"] / "company.json")
                public = index_unique(company["sources"], "issuer source")[source["id"]]
                if (public["content"]["sha256"], public["url"], public["version"]) != (
                    source["sha256"], source["url"], source["version"]
                ):
                    raise ValueError("Issuer evidence differs from the reviewed profile")
            else:
                for article in source["provisions"]:
                    if digest(article["text"].encode()) != article["sha256"]:
                        raise ValueError(f"Changed source passage for {source['id']}")
            sources.append({**source, "content": {"sha256": source["sha256"]}})
        for reading in record["interpretations"]:
            if reading.get("kind") != "context-only":
                readings.append(reading)
    terms = _pinned(BASE / "terms.json")
    sources.append(terms)
    rules = _pinned(BASE / "rules.json")
    if set(index_unique(rules, "ECO-17 rule")) != REQUIRED:
        raise ValueError("Incomplete or incompatible ECO-17 rule package")
    for provision in terms["provisions"]:
        identifier = "trial." + provision["article"]
        rule = next(r for r in rules if r["interpretationId"] == identifier)
        readings.append({
            "id": identifier, "version": VERSION, "sourceIds": [terms["id"]],
            "locator": provision["article"], "proposition": provision["text"], "propositionZh": provision["textZh"],
            "review": {"status": "hypothetical", "practitioner": "pending"},
            "conditions": ["Applies only within the declared simulation."], "exceptions": [],
        })
    by_id = index_unique(sources, "ECO-17 source")
    for reading in readings:
        reading["sourceRefs"] = [{"sourceId": k, "sourceVersion": by_id[k]["version"]} for k in reading["sourceIds"]]
    package = {"rules": rules, "interpretations": readings, "sources": sources}
    validate_bundle(package, {"TW"}, {d["id"] for d in list_domains()})
    return package


def _sheet(mode):
    # Claims about a submitted document. Article 14's alternative is evaluated in Lean.
    shared = "unknown" if mode in ("old", "exact", "missing") else "yes"
    return {
        "covered": "yes", "language": "yes", "workerLanguage": "yes",
        "provided": "no" if mode == "missing" else "yes",
        "exact": "yes" if mode == "exact" else "no",
        "sameType": shared, "differentConcentration": shared, "sameConstituents": shared, "sameUse": shared,
        "sameHazards": "no" if mode == "different-hazard" else shared,
        "names": "no" if mode == "omitted-name" else shared,
    }


def _selected(request, option, events):
    """Materialize only observations available at the cutoff, tracking replacements by field."""
    if option["id"] != "switch":
        return {**DEFAULTS, **{key: request[key] for key in ("company", "days", "knowledge", "scope")},
                "sheet": "exact", "consent": "unknown", "firmware": "current"}, {}
    selected = dict(request)
    history = {}
    for field in ("sheet", "consent", "firmware"):
        if selected[field] == "dated":
            claims = [e for e in events if e["revision"] == option["revision"]
                      and e["recorded"] <= request["knowledge"] and field in e]
            if not claims:
                raise ValueError(f"No observation for {field}")
            history[field] = [{"id": e["id"], "recorded": e["recorded"], "value": e[field]} for e in claims]
            selected[field] = claims[-1][field]
    return selected, history


def _option(request, option, events):
    selected, history = _selected(request, option, events)
    identity = option["id"]
    if REVISIONS[identity] != option["revision"]:
        raise ValueError("Unexpected material revision")
    inventory_date = history["firmware"][-1]["recorded"] if "firmware" in history else RECORDED
    mapped = read_inputs(request["company"], identity, request["knowledge"], selected["firmware"],
                         selected["approval"], controller_recorded=inventory_date)
    _check_used_evidence(mapped["evidence"])
    ts, um, short, disclosed = COMPOSITION[selected["composition"]]
    facts = {
        **mapped["facts"], **_sheet(selected["sheet"]),
        **{key: selected[key] for key in ("access", "consent", "quality", "acknowledgment", "esh", "lab")},
        **{name: "yes" if name == request["company"] else "no" for name in CHOICES["company"]},
        "new": option["new"], "received": option["new"], "short": short, "disclosed": disclosed,
        "tsmcScreen": ts, "umcScreen": um,
        "coversLead": "yes" if request["days"] >= option["leadDays"] else "no",
    }
    costs = [
        {"id": key, "category": category, "currency": "TWD", "minorUnits": amount * 100, "basis": basis,
         "priceDate": RECORDED, "horizon": "2027-02-15", "modelVersion": VERSION, "calibrationStatus": "unavailable",
         "uncertainty": "Illustrative whole TWD. No calibrated range, downtime loss or yield forecast."}
        for key, category, amount, basis in (
            ("estimate", "remediation-cost", mapped["costTwd"], "Synthetic first-month xBRL-JSON estimate"),
            ("premium", "commercial-cost", selected["premium"], "Assumed one-time R2 surcharge, zero on R1 and B1"),
        )
    ]
    return {**option, **mapped, "costTwd": mapped["costTwd"] + selected["premium"], "facts": facts,
            "costs": costs, "selected": selected, "history": history}


def _keys(expr):
    if expr["op"] == "fact":
        return [expr["key"]]
    return [key for part in expr.get("args", []) for key in _keys(part)]


def assess(request):
    request = normalize(request)
    pilot = _pinned(BASE / "pilot.json")
    options = index_unique((_option(request, o, pilot["events"]) for o in pilot["options"]), "option")
    if (pilot["action"] != ACTION or options.keys() != REVISIONS.keys()
            or [e["recorded"] for e in pilot["events"]] != sorted({e["recorded"] for e in pilot["events"]})):
        raise ValueError("Inconsistent pilot horizon, options or change history")
    package = bundle()
    gaps = list(pilot["scopeGaps"]) if request["scope"] == "site" else []
    for rule in package["rules"]:
        if not (rule["knownFrom"] <= request["knowledge"]
                and rule.get("from", "") <= ACTION < rule.get("until", "9999-12-31")):
            gaps.append("Outside supported snapshot for " + rule["id"])
        rule["factKeys"] = _keys(rule["applies"]) + _keys(rule["requires"])
    # Bind the XBRL decision dimension to the entire scenario, evidence, and interpretation snapshot.
    basis = {"request": request, "options": options, "package": package, "omissions": pilot["scopeGaps"],
             "assumptions": pilot["assumptions"], "mappingVersion": VERSION, "facility": pilot["facility"],
             "assumptionsZh": pilot["assumptionsZh"], "omissionsZh": pilot["scopeGapsZh"]}
    snapshot = digest(canonical(basis))
    payload = {
        "schemaVersion": VERSION, "decisionId": "ECO-17-" + snapshot, "profile": "TW",
        "actionDate": ACTION, "knowledgeDate": request["knowledge"], "coverageGaps": gaps,
        "rules": package["rules"], "proposedAlternativeId": "switch",
        "alternatives": [{k: option[k] for k in ("id", "label", "facts", "costs")} for option in options.values()],
        "policy": {"objective": "lowest-total-cost", "currency": "TWD", "categories": ["remediation-cost", "commercial-cost"]},
    }
    result, execution = evaluate(payload)
    provenance = {key: index_unique(rows, key) for key, rows in package.items()}
    return {**result, **{k: v for k, v in basis.items() if k != "package"},
            "reportingEntity": options["switch"]["reportingEntity"],
            "provenance": {**provenance, "execution": execution, "proofs": PROOFS, "snapshotSha256": snapshot},
            "authorization": "Hypothetical decision. No operational authorization or practitioner sign-off."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", default="{}", help="ECO-17 JSON object. Omitted inputs use the intake snapshot.")
    parser.add_argument("--brief", type=Path)
    parser.add_argument("--language", default="en", choices=["en", "zh-Hant"])
    parser.add_argument("--xbrl", type=Path, help="Export a validated report and colocated taxonomy")
    args = parser.parse_args()
    result = assess(decode_json(args.request))
    if args.brief:
        from .change_export import brief
        args.brief.write_text(brief(result, args.language), encoding="utf-8")
    if args.xbrl:
        from .change_inputs import export_result
        export_result(result, args.xbrl)
    print(canonical(result).decode())


if __name__ == "__main__":
    main()
