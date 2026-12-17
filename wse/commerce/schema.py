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


@lru_cache(None)
def _validator(which):
    spec = REQUEST if which == "request" else RESULT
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
    from .profile import required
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
