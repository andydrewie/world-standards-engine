"""Portable schemas plus semantic preconditions. Required unknowns are explicit nulls."""
from functools import lru_cache

from jsonschema import Draft202012Validator, FormatChecker

from .wire import (ACTIONS, KINDS, MAX_BYTES, POLICY, PROTOCOL, ROLES, STATES,
                   canonical, clean, need, unique)

DRAFT = "https://json-schema.org/draft/2020-12/schema"
ID = {"type": "string", "pattern": "^[A-Za-z0-9][A-Za-z0-9_.-]{0,95}$"}
DATE = {"type": "string", "format": "date", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"}
COUNTRY = {"type": "string", "pattern": "^[A-Z]{2}$"}
DIGEST = {"type": "string", "pattern": "^[0-9a-f]{64}$"}
TEXT = {"type": "string", "minLength": 1, "maxLength": 600}
BOOL = {"type": "boolean"}
NO = {"const": False}


def integer(maximum=10**12, minimum=0):
    return {"type": "integer", "minimum": minimum, "maximum": maximum}


def obj(fields, required=None, closed=True):
    return {"type": "object", "properties": fields, "additionalProperties": not closed,
            "required": sorted(fields) if required is None else list(required)}


def enum(*values):
    return {"enum": list(values)}


def items(item, maximum=256):
    return {"type": "array", "items": item, "maxItems": maximum}


def nullable(spec):
    return {"anyOf": [spec, {"type": "null"}]}


def constant(value):
    return {"const": value}


def _stamp():
    return {"recordedOn": DATE, "validFrom": DATE, "validThrough": DATE,
            "withdrawnOn": nullable(DATE)}


MONEY = integer()
MAYBE_MONEY = nullable(MONEY)
BPS = integer(10_000)
DAY_COUNT = integer(36_500)
LINK = obj({
    "id": ID, "from": nullable(ID), "relation": ID, "to": nullable(ID),
    "scope": {"type": "object", "maxProperties": 20},
})
EVIDENCE = obj({
    "id": ID, "link": ID, "issuer": ID, "origin": ID, "source": ID,
    "role": enum("claimant", "verifier"), "kind": enum(*KINDS), "reviewer": nullable(ID),
    "method": ID, "scope": {"type": "object", "maxProperties": 20},
    "access": enum("review", "private"), "disclose": enum("none", "buyer"),
    **_stamp(), "supersedes": {**items(ID, 16), "uniqueItems": True},
    "value": nullable(BOOL), "limit": TEXT,
})
# Optional upstream dependence classes. "origin" alone is a single complete
# class only when the institution takes responsibility for that assertion.
EVIDENCE["properties"]["roots"] = {**items(ID, 32), "minItems": 1, "uniqueItems": True}
DIRECTIVE = obj({
    "id": ID, "action": enum(*ACTIONS), "mode": enum("require", "forbid"), "source": ID,
    "owner": ID, **_stamp(),
})
CLAIM = obj({
    "id": ID, "asset": ID, "creditor": ID, "facility": ID, "amountMinor": integer(10**12, 1),
    "state": enum("active", "disputed", "filed", "released", "subordinated"),
    "source": ID, "recordedOn": DATE, "effective": DATE, "verified": BOOL,
})
CASH_FLOW = obj({
    "id": ID, "on": DATE, "recordedOn": DATE, "kind": enum("outflow", "receipt"),
    "amountMinor": MAYBE_MONEY, "basis": enum("committed", "forecast"), "source": ID,
})
EVENT = obj({
    "id": ID, "step": enum("commission", "dispatch", "receive"), "source": ID,
    "recipient": ID, "observedOn": DATE, "recordedOn": DATE, "site": ID, "seal": nullable(ID),
    "quantity": integer(10**8, 1), "lot": ID, "product": ID, "serialFirst": MONEY,
    "serialLast": MONEY, "access": enum("review", "private"),
})
CUSTODY = obj({"current": nullable(ID), "serialFirst": MONEY, "serialLast": MONEY,
               "events": items(EVENT, 64)})
PROPOSAL = obj({
    "id": ID, "revision": integer(10**7, 1),
    **{k: ID for k in ("order", "contract", "product", "site", "lot", "shipment", "invoice",
                       "account", "facility", "instrument", "intent", "use")},
    "roles": obj({k: nullable(ID) for k in ROLES}),
    "quantity": integer(10**8, 1), "amountMinor": integer(10**12, 1), "currency": constant("USD"),
    "route": obj({"origin": nullable(COUNTRY), "destination": nullable(COUNTRY),
                  "leg": nullable(enum("export", "reexport", "in-country", "domestic"))}),
})
TERMS = obj({
    "maker": nullable(ID), "checker": nullable(ID), "performance": nullable(enum(
        "supply", "suspended", "cancelled", "nonrefundable")),
    "limitMinor": MAYBE_MONEY, "faceMinor": MAYBE_MONEY, "paidMinor": MAYBE_MONEY,
    "collectionBasis": nullable(enum("direct", "mandate", "assignment", "denied")),
    "restriction": nullable(enum("clear", "barred", "unresolved")), "directives": items(DIRECTIVE, 32),
    "security": nullable(enum("first", "junior", "none", "disputed")), "asset": ID,
    "claims": items(CLAIM, 64), "collateralMinor": MAYBE_MONEY, "haircutBps": nullable(BPS),
    "seniorMinor": MAYBE_MONEY, "notice": nullable(enum("effective", "ineffective", "contested")),
    "dispute": nullable(BOOL), "cancellable": nullable(BOOL), "refund": nullable(enum(
        "escrow", "unsecured", "none")),
    "instrumentType": nullable(enum("documentary-credit", "demand-guarantee", "standby")),
    "law": nullable(ID), "bankRole": nullable(enum("issuer", "confirmer", "adviser", "applicant")),
    "independent": nullable(BOOL), "documents": nullable(enum("complying", "discrepant")),
    "expiry": nullable(DATE), "presentedOn": nullable(DATE), "bankDeadline": nullable(DATE),
    **{k: nullable(BOOL) for k in ("fraudConcern", "injunction", "changeConsent", "clearances", "title")},
    "integrateMinor": MAYBE_MONEY,
})
METRICS = obj({
    "days": nullable(integer(3660, 1)),
    **{k: MAYBE_MONEY for k in (
        "avgAR", "avgStock", "avgAP", "sales", "costSales", "purchases", "undrawnMinor",
        "floatingMinor", "foreignMinor", "energyMinor", "downtimeDayMinor", "replaceMinor",
        "stockCostMinor", "purchaseCommitmentMinor")},
    **{k: nullable(BPS) for k in ("pdBps", "lgdBps", "drawBps", "resaleBps", "cancelBps")},
    "valuationDays": nullable(integer(3660, 1)),
    "creditBasis": enum("illustration", "unavailable"),
    **{k: nullable(integer(50_000, -10_000)) for k in (
        "yieldBps", "benchmarkBps", "rateMoveBps", "fxMoveBps", "commodityMoveBps",
        "energyMoveBps", "alternativeBps", "projectBps", "carryBps")},
    "carryDays": nullable(DAY_COUNT),
})
FINANCE = obj({
    **{k: MAYBE_MONEY for k in ("cashMinor", "committedMinor", "stressMinor", "outstandingMinor")},
    "restoreDays": nullable(DAY_COUNT), "stockDays": nullable(DAY_COUNT),
    "shareBps": nullable(BPS), "alternate": nullable(ID),
    "distress": nullable(enum("current", "watch", "default", "insolvent")),
    "ladder": items(CASH_FLOW, 64), "metrics": METRICS,
})
ENTITY = obj({"id": ID, "kind": constant("organization"), "country": COUNTRY,
              "group": ID, "label": TEXT})
ALIAS = {"type": "string", "pattern": "^[a-z][a-z0-9_-]{0,62}$"}
REGULATORY = obj({
    **{k: nullable(COUNTRY) for k in (
        "origin", "destination", "userHQ", "parentHQ", "consigneeHQ", "consigneeParentHQ")},
    "leg": nullable(enum("export", "reexport", "in-country")), "eccn": nullable(ID),
    "licenseFrom": nullable(DATE), "licenseThrough": nullable(DATE), "aggregateTPP": nullable(integer()),
    **{k: nullable(BOOL) for k in (
        "subjectEAR", "consigneeVerified", "endUserVerified", "endUseVerified", "partiesScreened",
        "flagsResolved", "licenseMatches", "licenseConditions", "licenseDenied", "exceptionClaimed",
        "savingsClaimed", "reportPlan", "dataCenter", "groupAccess", "kycVerified", "noticeGiven",
        "recommenderClaimed", "knownViolation", "listedRestriction", "ofacNexus", "ofacScreened",
        "ofacDirect", "ofacControl", "ofacAuthorization")},
    "ownership": nullable(obj({"target": ALIAS, "complete": BOOL, "blocked": items(ALIAS, 512),
                                "stakes": items(obj({"owner": ALIAS, "entity": ALIAS, "bps": integer(10_000, 1)}), 512)})),
}, required=[])
REQUEST = {"$schema": DRAFT, "title": "WSE commerce request v1", **obj({
    "version": constant(PROTOCOL), "action": enum(*ACTIONS), "policyId": constant(POLICY),
    "asOf": DATE, "actionDate": DATE, "proposal": PROPOSAL, "entities": items(ENTITY, 128),
    "links": items(LINK, 64), "evidence": items(EVIDENCE, 384), "terms": TERMS, "finance": FINANCE,
    "regulatory": nullable(REGULATORY), "custody": nullable(CUSTODY),
    "operations": nullable(obj({
        "version": constant("operations/1"), "id": ID, "issuer": ID, "control": ID,
        "subject": {"type": "object"}, "effective": DATE, "records": items({"type": "object"}),
        "sensitivity": {},
    })),
})}


_PART = enum("DIE", "STACK")
_COMPONENT_ASSERTION = {
    "id": ID, "issuer": ID, "source": ID, "roots": {**items(ID, 32), "minItems": 1, "uniqueItems": True},
    "access": enum("review", "private"), **_stamp(),
}
_COMPONENT_COUNT = nullable(obj({
    **_COMPONENT_ASSERTION, "received": integer(), "rejected": integer(), "priorAllocation": integer(),
    "scope": obj({"part": _PART, "inputLot": ID, "sourceSite": ID, "outputLot": ID, "order": ID}),
}))
_COMPONENT_CERT = nullable(obj({**_COMPONENT_ASSERTION, "part": _PART, "site": ID, "qualified": nullable(BOOL)}))
REQUEST["properties"]["components"] = nullable(obj({
    "version": constant("board-sourcing/1"),
    "subject": obj({"product": ID, "order": ID, "lot": ID, "site": ID, "quantity": integer(10**8, 1)}),
    "producedOn": DATE, "lots": items(obj({"id": ID, "part": _PART, "site": ID,
                                            "declaration": _COMPONENT_COUNT, "count": _COMPONENT_COUNT,
                                            "certificate": _COMPONENT_CERT}), 32),
}))


@lru_cache(None)
def _validator(which):
    spec = {"request": REQUEST, "result": RESULT, "change": CHANGE}[which]
    Draft202012Validator.check_schema(spec)
    return Draft202012Validator(spec, format_checker=FormatChecker())


def validate(r):
    clean(r)
    need(len(canonical(r)) <= MAX_BYTES, "packet too large")
    error = next(_validator("request").iter_errors(r), None)
    if error:
        # Locations, never raw values, are suitable for reporting to a reviewer.
        raise ValueError(f"Invalid {error.json_path} ({error.validator})")
    for field, cap in (("entities", 128), ("links", 64), ("evidence", 384)):
        unique(r[field], field, cap)
    for field, cap in (("claims", 64), ("directives", 32)):
        unique(r["terms"][field], field, cap)
    unique(r["finance"]["ladder"], "ladder", 64)
    if r["custody"] is not None:
        unique(r["custody"]["events"], "custody events", 64)
    need(r["action"] == "export" or r["regulatory"] is None, "regulatory extension requires export review")
    from .profile import required, PHYSICAL
    need(r["action"] in PHYSICAL or r["custody"] is None, "custody requires export, warehouse or production review")
    required_keys = required(r["action"]).keys()
    need(all(row["id"] in required_keys for row in r["links"]), "unexpected link for action")
    recs = {e["id"]: e for e in r["evidence"]}
    for record in r["evidence"] + r["terms"]["directives"]:
        need(record["validFrom"] <= record["validThrough"], "reversed validity interval")
        need(not record["withdrawnOn"] or record["recordedOn"] <= record["withdrawnOn"],
             "withdrawal precedes admission")
    for e in recs.values():
        need(e["link"] in required_keys, "unexpected evidence reference")
        for old in e["supersedes"]:
            need(old in recs and old != e["id"], "dangling supersession")
            target = recs[old]
            need(target["recordedOn"] < e["recordedOn"], "use a strictly later day for a correction")
            need(all(target[f] == e[f] for f in ("issuer", "role", "link")) and
                 canonical(target["scope"]) == canonical(e["scope"]), "unrelated supersession")
    return r

# Internal advisory report. JSON Schema constrains the wire. Verification of
# references, field dependencies and calculations requires an independent replay.
SHORT = {"type": "string", "minLength": 1, "maxLength": 2048}
INTEGER = integer(2**53 - 1, -(2**53 - 1))
N = nullable(INTEGER)
STATE = enum(*STATES)
HANDOFF = enum("hold-proposal", "seek-evidence", "human-review", "reassess")
PERMISSIONS = obj(dict(approve=NO, authorize=NO, execute=NO, publish=NO))
REVIEW = obj(dict(condition=nullable(ID), owner=TEXT, action=SHORT))
WORK = obj({**REVIEW["properties"], "alsoRecheck": items(ID)})
CHECK = obj({
    "id": ID, "state": STATE, "reason": ID, "rule": ID, "owner": TEXT,
    "question": TEXT, "zh": TEXT, "explanation": SHORT, "next": SHORT,
    "kind": enum(*KINDS), "refs": items(TEXT, 512), "inputs": items(TEXT), "sources": items(TEXT),
    "scopeSha256": DIGEST, "basisSha256": DIGEST,
    "requirement": obj({
        "authority": TEXT, "edition": nullable(TEXT), "review": constant("pending-independent-specialist"),
        "referenceIds": items(TEXT), "reading": TEXT, "contextOnly": BOOL, "registerVersion": TEXT,
    }),
})
CHECK["properties"].update({
    "authorityType": ID, "edition": nullable(TEXT), "conditionalState": STATE, "unresolvedPremises": items(ID),
    "method": ID, "excluded": items(obj({"id": ID, "reason": ID}, required=["reason"]), 384),
    "changedTerms": items(TEXT), "issues": items(ID), "observation": STATE,
})
RELATION = obj({**LINK["properties"], "state": STATE, "assertion": TEXT, "review": ID,
                "limit": TEXT, "observations": items(ID, 384), "decision": ID})
OBSERVATION = obj({
    **{k: v for k,v in EVIDENCE["properties"].items() if k not in ("access", "scope")},
    "scopeSha256": DIGEST, "status": ID,
})
MODEL_NODE = obj({"id": TEXT, "kind": ID, "key": TEXT, "action": enum(*ACTIONS),
                  "revision": MONEY, "product": ID, "identified": BOOL}, required=["id", "kind", "key"])
MODEL_EDGE = obj({
    "id": ID, "from": TEXT, "relation": ID, "to": TEXT, "kind": enum(*KINDS),
    "assertedBy": items(TEXT, 384), "source": TEXT, "observations": items(ID, 384), "asOf": DATE,
    "firstJointKnowledge": nullable(DATE), "effectiveFrom": nullable(DATE), "effectiveThrough": nullable(DATE),
    "scope": obj(dict(decision=TEXT, order=ID, contract=ID, action=enum(*ACTIONS))),
    "checkedBy": items(ID), "states": {"type": "object", "additionalProperties": STATE},
    "conflicts": items(ID), "corrections": items(ID, 384), "expiresBeforeCommonStart": BOOL,
    "inspection": constant("internal-review"), "disclosure": constant("none"),
    "facts": {"type": "object"}, "limit": SHORT,
    "corroboration": items(obj(dict(id=ID, issuer=ID, method=ID, recordedOn=DATE, status=ID)), 384),
})
RATIO = nullable(obj({"numerator": {"type": "string", "pattern": "^-?[0-9]+$"},
                      "denominator": {"type": "string", "pattern": "^[1-9][0-9]*$"}}))
SCENARIO = nullable(obj({
    "kind": constant("assumption"), **{k: N for k in (
        "stockMinor", "assumedAlternativeProceedsMinor", "strandedStockMinor", "carryMinor",
        "purchaseCommitmentMinor", "negotiatedExitCostMinor", "exitWithCarryMinor",
        "grossCashIfPerformanceRequiredMinor")}, "caveat": SHORT,
}))
CALCULATIONS = obj({
    "currency": constant("USD"), "requestMinor": MONEY, "grossMinor": N, "reserveCeilingMinor": N,
    "maximumMinor": N, "uncoveredDays": N, "strandingScenario": SCENARIO, "basis": SHORT,
})
CALCULATIONS["properties"].update({
    **{k: N for k in ("aboveToleranceDays", "afterMinor", "afterNoRecoveryMinor", "allowedDays",
                     "capRoomMinor", "floorMinor", "freeAfterMinor", "gapAtLeastMinor", "grossCapMinor",
                     "grossLowerBoundMinor", "netIfRecoveredMinor", "protectedCostLowerBoundMinor",
                     "recoverableIfTermsHoldMinor", "reserveUpperBoundMinor", "upperBoundMinor")},
    "reserveSatisfiedAtZero": nullable(BOOL), "bindingLimits": items(ID), "outsideHorizon": items(ID),
    "unresolvedOutsideAmount": items(ID),
    "ladder": items(obj(dict(day=integer(29, -3652058), knownCostMinor=INTEGER, complete=BOOL, atMostAfterMinor=N,
                            exactAfterMinor=N, ifPriorReceiptsSettleMinor=N, excludedReceiptsMinor=N,
                            refs=items(ID, 64))), 65),
    "waterfall": obj(dict(asset=ID, valueMinor=N, afterHaircutMinor=N, seniorMinor=N, residualMinor=N,
                          upperBoundMinor=N, acceptedInScenarioMinor=N, claimIds=items(ID),
                          competingClaimIds=items(ID))),
    "ceilingComponents": {"type": "object", "additionalProperties": N},
    "bank": obj(dict(separateUndertaking=nullable(BOOL), issuerReview=STATE, presentation=STATE,
                     saleDisputed=nullable(BOOL), remainingMinor=N, responseDeadline=nullable(DATE),
                     deadlineReached=nullable(BOOL), advice=SHORT, honorDetermination=constant(None),
                     applicantReimbursement=constant("separate review"))),
    "sensitivity": obj({
        "kind": constant("assumption"), "currency": constant("USD"),
        "creditBasis": enum("illustration", "unavailable"), "limitations": items(SHORT),
        **{k: N for k in ("valuationDays", "workingCapitalMinor", "eadMinor", "pdBps", "lgdBps",
                          "expectedLossMinor", "spreadBps", "fxAndCommodityDeltaMinor", "floatingCostDeltaMinor",
                          "energyDeltaMinor", "opportunityCostMinor",
                          "assumedProjectBenefitMinor", "incrementalBeforeRiskMinor", "incrementalLossMinor",
                          "afterIllustrativeLossMinor")},
        "interruptionWithReplacementMinor": {"oneOf": [N, {"type": "string", "pattern": "^[1-9][0-9]{15,16}$"}]},
        **{k: RATIO for k in ("daysSalesOutstanding", "daysInventory", "daysPayable", "cashConversionDays",
                              "eadExact", "expectedLossExact")},
    }),
})
QUESTION_KEYS = ("purpose", "exchange", "participants", "obligations", "representations", "independentSupport",
                 "requirements", "lossMechanisms", "lossBearer", "alternatives", "reconsider", "authority")
RESULT = {"$schema": DRAFT, "title": "WSE internal commerce report v1", **obj({
    "version": constant(PROTOCOL), "engine": constant("commerce-review/1"), "policyId": constant(POLICY),
    "action": enum(*ACTIONS), "asOf": DATE, "actionDate": DATE, "proposal": PROPOSAL,
    "institutionalIntent": obj(dict(purpose=ID, policy=constant(POLICY), limits={"type": "object"},
                                    authority=constant("external-human"))),
    "relationships": items(RELATION, 64), "entities": items(ENTITY, 128),
    "observations": items(OBSERVATION, 384), "checks": {**items(CHECK), "minItems": 1},
    "blocking": items(ID), "open": items(ID), "review": {**items(REVIEW), "minItems": 1},
    "calculations": CALCULATIONS,
    "regulation": nullable(obj(dict(version=TEXT, action=DATE, knowledge=DATE, edition=nullable(DATE),
                                     ownership={"type": "object"}, residual=items(SHORT), authorized=NO, executed=NO,
                                     conditionalStatus=STATE, additionalReview=items(SHORT)))),
    "operations": nullable(obj(dict(version=constant("operations/1"), effective=DATE, known=DATE,
                                     advisoryOnly=constant(True), status=STATE, permissions=PERMISSIONS,
                                     signals={"type": "object"}, reason=SHORT, evidence=items(TEXT,512),
                                     ablations={"type": "object"}), closed=False)),
    "components": nullable(obj(dict(version=constant("board-sourcing/1"), producedOn=DATE,
                                   balances={"type": "object"}, claims=items({"type": "object"}),
                                   sources=items({"type": "object"}), scope=TEXT, basisSha256=DIGEST))),
    "model": obj(dict(version=constant("wse.relationships/1"), nodes=items(MODEL_NODE, 2048),
                      edges=items(MODEL_EDGE, 2048), convention=SHORT)),
    "questions": {"type": "array", "minItems": 12, "maxItems": 12, "prefixItems": [
        obj(dict(id=constant(key), kind=enum(*KINDS), answer={})) for key in QUESTION_KEYS]},
    "worklist": {**items(WORK), "minItems": 1},
    "status": enum("hold", "investigate", "human-review", "reassess"),
    "handoff": HANDOFF, "instruction": SHORT, "permissions": PERMISSIONS,
    "disclosure": obj(dict(audience=constant("internal-review"), default=constant("withhold"), scope=SHORT)),
    "reproducibility": obj(dict(protocol=constant(PROTOCOL), kernelLock=DIGEST, implementationSha256=DIGEST,
                               basis=SHORT, wallClock=NO)), "requestSha256": DIGEST, "retrospective": BOOL,
    "historical": nullable(obj(dict(asOf=DATE, handoff=HANDOFF, blocking=items(ID), open=items(ID), basis=SHORT))),
    "limits": items(SHORT), "digest": DIGEST,
})}

CHANGE = {"$schema": DRAFT, "title": "WSE commerce comparison v1", "$defs": {"report": RESULT}, **obj({
    "version": constant("wse.commerce-change/1"), "handoff":HANDOFF, "unresolvedHistory":items(ID),
    "previous": {"$ref": "#/$defs/report"}, "current": {"$ref": "#/$defs/report"},
    "unchanged": items(ID), "retainedSupport": items(ID), "added": items(ID), "removed": items(ID),
    "reconsidered": items(obj(dict(id=ID, before=STATE, after=STATE, scopeChanged=BOOL, basisChanged=BOOL,
                                   historical=BOOL, changedTerms=items(TEXT)))),
    "method": SHORT, "permissions": PERMISSIONS, "digest": DIGEST,
})}


def report(value, comparison=False):
    """Shape and self-consistency only. For evidence and program identity use replay."""
    from .wire import sha
    clean(value)
    error = next(_validator("change" if comparison else "result").iter_errors(value), None)
    if error:
        raise ValueError(f"Invalid report {error.json_path} ({error.validator})")
    for result in (value, value["previous"], value["current"]) if comparison else (value,):
        need(result["digest"] == sha({k: v for k, v in result.items() if k != "digest"}),
             "inconsistent report checksum")
        if result.get("version") == PROTOCOL:
            unique(result["checks"], "check", 256)
            stop = [c["id"] for c in result["checks"] if c["state"] in ("block", "conflict")]
            gaps = [c["id"] for c in result["checks"] if c["state"] == "open"]
            need(stop == result["blocking"] and gaps == result["open"], "inconsistent issue list")
            handoff = ("hold-proposal" if stop else "reassess" if result["retrospective"] else
                       "seek-evidence" if gaps else "human-review")
            need(handoff == result["handoff"], "inconsistent handoff")
    if comparison:
        keys = {k["id"]:k["state"] for k in value["previous"]["checks"]}
        current = value["current"]
        pending = value["unresolvedHistory"]
        need(set(pending)<=keys.keys() and sorted(set(pending))==pending,"unknown or duplicate unsettled check")
        from .continuity import stop_keys
        hold = stop_keys(value["previous"],current,pending)
        expected = ("hold-proposal" if hold or current["blocking"] else
                    "seek-evidence" if pending and not current["retrospective"] else current["handoff"])
        need(expected==value["handoff"],"inconsistent revision handoff")
    return value
