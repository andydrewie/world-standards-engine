"""Role-specific review of an institution's authorized order and service records.

This is an internal reconciliation. No external search. A field is an attributed
claim, a review is a scoped professional opinion and an objection is a reason
to pause. None is proof of real-world identity, wrongdoing or legal coverage.
See research/commerce/record/party-study.md for the closed-world assumptions.
"""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import re

from . import engine, kernel, wire
from .wire import day, exact, need, sha, token, unique

VERSION = "role-file/1"
FIELDS = {
    # Only the declared bindings impose equality. A billing party is not a
    # proxy for consignee, receiving facility, compute user or economic benefit.
    "sale.buyer": ("buyer", "Sales", "Contractual buyer", "簽約買方"),
    "invoice.billTo": (None, "Receivables", "Billed party", "帳單受方"),
    "cash.remitter": ("payer", "Treasury", "Payer", "匯款人"),
    "move.consignee": ("consignee", "Logistics", "Named consignee", "指定受貨人"),
    "move.deliverTo": (None, "Logistics", "Physical recipient", "實際收貨人"),
    "work.processor": (None, "Production", "Assembly or test provider", "封裝或測試廠"),
    "title.owner": ("owner", "Legal", "Equipment owner", "設備所有人"),
    "site.operator": ("operator", "Operations", "Facility operator", "場地營運商"),
    "account.user": ("endUser", "Access control", "Authorized user", "獲授權使用者"),
    "benefit.recipient": (None, "Compliance", "Economic beneficiary", "最終經濟受益方"),
}
_DATES = ("known","from","through")
_FIELD = ("id","field","scope","origin","party","identity","site",*_DATES)
_OPINION = ("id","target","binding","origin","reviewer","result",*_DATES)
SHA = re.compile(r"[a-f0-9]{64}")
ROUTE = {"supported":"human-review", "open":"seek-evidence", "block":"hold-proposal"}
MANDATE = Path(__file__).resolve().parents[2] / "research/commerce/record/party-study.md"
RECONCILIATION = MANDATE.with_name("role-reconciliation.md")


def _stamp(row, key):
    need(type(row[key]) is str and SHA.fullmatch(row[key]), "expected a SHA-256 digest for "+key)


def _common(row):
    token(row["origin"], "source family")
    for k in _DATES:
        day(row[k], k)
    need(row["from"] <= row["through"], "inverted record dates")


def _read(case):
    wire.clean(case)
    need(len(wire.canonical(case)) <= wire.MAX_BYTES, "role register exceeds input limit")
    exact(case,("version","merchant","fields","reviews"), "role register")
    need(case["version"] == VERSION, "unsupported role register")
    base = case["merchant"]
    need(type(base) is dict and base.get("action")=="export", "expected one export file")
    entities = unique(base.get("entities"),"merchant entity",128)
    members = unique(case["fields"],"source field",100)
    opinions = unique(case["reviews"],"professional check",200)
    for row in members.values():
        exact(row, _FIELD, "source field")
        _common(row)
        need(token(row["field"], "source column") in FIELDS, "column mapping required")
        token(row["site"], "site")
        _stamp(row,"scope")
        if row["party"] is not None:
            # Validate local references before projecting cutoff dates.
            # The unknown-party representation is a pair of explicit nulls.
            need(token(row["party"],"party") in entities, "unregistered party reference")
            _stamp(row,"identity")
        else:
            need(row["identity"] is None,"identity without party")
    for row in opinions.values():
        exact(row,_OPINION,"check of role")
        _common(row)
        need(token(row["target"], "target") in members,"unknown field id")
        token(row["reviewer"],"responsible reviewer")
        _stamp(row,"binding")
        need(row["result"] in ("clear","stop","question"),"unknown outcome")
    for ids in (members, opinions):
        for k in list(ids):
            # Do not expose a later field's role or facts to the current decision.
            if ids[k]["known"]>day(base.get("asOf"), "cutoff"):
                del ids[k]
    return base, members, opinions


def _current(row, on):
    return row["from"] <= on <= row["through"]


def _separate_parties(merchant, report):
    """Positive local IDs, never inferred from addresses or similar names.

    The end user keeps its own dated assessment. Coverage of the filed
    transaction needs reconciliation against each additional role.
    Each tier derives from the input graph, even if its share of the target
    is small. This is an internal precaution, not a designation.
    """
    owner = (merchant.get("regulatory") or {}).get("ownership") or {}
    findings = {alias: 0 for alias in owner.get("blocked", ())}
    verified = (report.get("regulation") or {}).get("ownership", {})
    for depth, tier in enumerate(verified.get("tiers", ()), 1):
        for alias in tier:
            findings[alias] = depth
    target = merchant["proposal"]["roles"]["endUser"]
    if owner.get("target") == target:
        findings.pop(target, None)
    return findings


def _slot(key, merchant, sources, by_target, orgs, separate):
    expected, owner, en, zh = FIELDS[key]
    proposal = merchant["proposal"]
    original = proposal["roles"].get(expected)
    on = merchant["actionDate"]
    scope = sha(proposal)
    positions, active, inactive, holds, asks = set(), [], [], [], []
    for field in sorted(sources, key=lambda v:v["id"]):
        ref = field["id"]
        opinions = sorted(by_target.get(ref,[]), key=lambda v:v["id"])
        admitted = [r for r in opinions if _current(r,on)]
        if not _current(field,on):
            inactive.append(ref)
            if admitted:
                asks.append(dict(code="inactive-target", field=ref,
                                 reviews=[r["id"] for r in admitted]))
            continue
        item = dict(record=field, opinions=admitted,
                    inactive=[r["id"] for r in opinions if not _current(r,on)])
        active.append(item)
        binding = sha(field)
        scoped = field["scope"] == scope
        party = field["party"]
        identity = bool(party in orgs and field["identity"]==orgs[party])
        if not scoped:
            asks.append(dict(code="proposal-mismatch",field=ref))
        if not identity:
            asks.append(dict(code="confirm-identity",field=ref))
        if expected and original is None:
            asks.append(dict(code="proposal-party-missing",field=ref))
        if identity and scoped:
            positions.add((party,field["site"]))
            if party in separate:
                # A field reviewer can confirm who the processor is without
                # resolving the separate question of that party's participation.
                holds.append(dict(code="separate-party-review",field=ref,alias=party,
                                  tier=separate[party],owner="Sanctions counsel"))
            if expected and original and original != party:
                holds.append(dict(code="role-disagreement",field=ref))

        positives = []
        for check in admitted:
            reasons = dict(field=ref,review=check["id"])
            if check["binding"] != binding or check["known"]<field["known"]:
                asks.append(dict(code="opinion-mismatch", **reasons))
            elif check["result"]=="stop":
                # Do not require the subject to be resolved to respect a
                # current internal stop on the correct record.
                holds.append(dict(code="internal-stop", **reasons))
            elif check["result"]=="question":
                asks.append(dict(code="inquiry", **reasons))
            elif check["origin"] != field["origin"]:
                positives.append(check["id"])
        item["independentClear"] = positives
        if not positives:
            asks.append(dict(code="missing-review",field=ref))
    if not active:
        asks.append(dict(code="missing-source"))
    if len(positions)>1:
        holds.append(dict(code="conflicting-assignments"))
    state = "block" if holds else "open" if asks else "supported"
    return dict(en=en,zh=zh,field=key,owner=owner,proposalRole=expected,expected=original,
                active=active,inactive=inactive,blocking=holds,open=asks,
                state=state,handoff=ROUTE[state])


def assess(file):
    """Recompute the merchant and all ten slots. The result is internal only."""
    base,members,opinions = _read(file)
    decision = engine.evaluate(base)
    orgs = {o["id"]:sha(o) for o in base["entities"] if o["kind"]=="organization"}
    columns,checks = defaultdict(list),defaultdict(list)
    unanswered = []
    for row in members.values():
        columns[row["field"]].append(row)
    for check in opinions.values():
        if check["target"] in members:
            checks[check["target"]].append(check)
        elif _current(check,base["actionDate"]):
            # An early opinion is itself present. Reveal no field metadata.
            unanswered.append(check["id"])
    separate = _separate_parties(base, decision)
    slots = {k:_slot(k,base,columns[k],checks,orgs,separate) for k in FIELDS}
    new = [dict(state=r["state"]) for r in slots.values()]
    if unanswered:
        new.append(dict(state="open"))
    handoff, permissions = kernel.route(decision["checks"]+new,decision["retrospective"])
    need(not any(permissions.values()) and not any(decision["permissions"].values()),
         "unexpected permissions")
    result = dict(
        version=VERSION,asOf=base["asOf"],actionDate=base["actionDate"],
        scopeSha256=sha(base["proposal"]),merchant=decision,merchantHandoff=decision["handoff"],
        slots=slots,unplacedReviews=sorted(unanswered),
        blocking=[key for key,row in slots.items() if row["blocking"]],
        open=[key for key,row in slots.items() if row["open"]],
        handoff=handoff,permissions=permissions,
        disclosure=dict(audience="internal-review",publish=False,default="withhold"),
        limitations=["Review the mapped fields, completeness of the source extracts and every unresolved objection.",
                     "A positive screen is specific to one role, site, party and proposal. It cannot authorize a transfer.",
                     "No automated identity resolution, live list query, withdrawal service or grant verification.",
                     "A separate-party-review marks a reported owner (tier 0) or positive modeled tier. Check the "
                     "participant, nexus, authority and program with sanctions counsel. No legal status is inferred.",
                     "Full input digests can distinguish files that differ only in later entries. Keep them private."],
        reproducibility=dict(application="role-review/1.1",
                             reconciliationSha256=sha256(RECONCILIATION.read_bytes()).hexdigest(),
                             rulesSha256=sha256(MANDATE.read_bytes()).hexdigest(),
                             implementationSha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                             requestSha256=sha(file),kernelLock=kernel.PIN))
    result["digest"] = sha(result)
    return wire.clean(result)
