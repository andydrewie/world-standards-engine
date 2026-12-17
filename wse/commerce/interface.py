"""Local, stateless presentation boundary. All decisions are made in the reviewed modules.

Every submitted file stays text until wire.decode. This avoids the loss of duplicate
keys and large integer rounding at a JavaScript boundary. No arbitrary paths or URLs
are accepted through this interface. No operation creates a new evidence attestation.
"""
from __future__ import annotations

from copy import deepcopy

from . import (allocations, continuation, continuation_examples, desk, engine, ecosystem, epcis, facility, facility_examples, history, intake,
               library, history_review, notice, objection, objection_examples, parties, requirements, role_examples, scenarios, schema,
               service, service_examples, listings, valuation, draw, draw_examples, principal, principal_examples, borrowing, borrowing_examples, lender, lender_examples, inspection, pending_demo)
from .wire import decode, need, exact, token

SCHEMAS = {"request": schema.REQUEST, "result": schema.RESULT, "change": schema.CHANGE}
CHOICES = {"objections": objection_examples.CASES, "continuations": continuation_examples.CASES, "services": service_examples.CASES, "queues": pending_demo.CASES, "wires": lender_examples.CASES, "borrowings": borrowing_examples.CASES, "principals": principal_examples.CASES, "draws": draw_examples.CASES, "joint": facility_examples.CASES, "notice": notice.CASES, "roles": role_examples.CASES}
ENCODING = "commerce-workbench/1"
LEASE_WINDOWS = ("2026-05-05","2026-05-06","2026-07-28","2026-11-05")
LEASE_DATES = ("2029-10-30","2029-10-31","2029-11-01","unknown")
LEASE_EXCEPTIONS = ("termination","principal-change","terms-unverified","lease-set-unknown")


def calendar():
    events, _, edges = history._data()
    dates = {r["publicOn"] for r in events}
    dates.update(r["eventDate"] for r in events if r["id"] in desk.DIRECT)
    dates.update(r["known"] for r in edges if r["known"]>=history.FIRST)
    # Selected quiet days let the reader cross-test the state on either side
    # of a receipt without suggesting the event was foreseeable.
    dates.update((history.FIRST,history.LAST,"2025-01-29","2025-04-08","2025-04-13",
                  "2025-05-27","2025-12-31","2026-11-18","2026-12-03","2026-12-06"))
    return sorted(dates)


def catalog():
    return dict(version=ENCODING, cases=list(library.CATALOG.values()),
                wireMinutes=lender_examples.MINUTES, inspectionTimes=inspection.calendar(),
                valuations=[dict(id=k,en=en,zh=zh) for k,(en,zh) in valuation.SAMPLES.items()],
                balances=[dict(id=k,en=en,zh=zh) for k,(en,zh) in allocations.CHOICES.items()],
                sequences=[dict(id=k,en=en,zh=zh) for k,(en,zh) in history_review.CHOICES.items()],
                lease=dict(asOf=LEASE_WINDOWS, dates=LEASE_DATES, exceptions=LEASE_EXCEPTIONS),
                **{key: [dict(id=k, en=en, zh=zh) for k,(en,zh) in values.items()]
                   for key,values in CHOICES.items()},
                scenes=[dict(id=k, start=r[0], end=r[1], through=r[2], focus=r[3], en=r[4], zh=r[5])
                        for k,r in scenarios.SCENES.items()],
                actors={k:v[0] for k,v in desk.ROLE.items()}, modes=history.MODES,
                lanes=list(ecosystem.LANES.values()), statuses=list(ecosystem.STATUS),
                first=history.FIRST, last=history.LAST, calendar=calendar(), trace=epcis.EXAMPLES, confirmation=intake.CONFIRM)


def date_args(v):
    return {"since":v.get("since")} if v.get("since") else {}


def _case(name):
    return library.case(token(name, "case"))


def _joint(name):
    need(token(name, "facility") in facility_examples.CASES, "unknown linked example")
    return facility_examples.fixture(name)


def _review(packet, earlier=None):
    if earlier is None:
        return schema.report(engine.evaluate(packet))
    return schema.report(engine.compare(earlier, packet), comparison=True)


def _amend(before, edits):
    """Re-enter proposed terms without validating them by copying the old approvals."""
    schema.validate(before)
    need(type(edits) is dict and 0 < len(edits) <= 24, "expected one to 24 changed fields")
    allowed = {
        "asOf","actionDate","proposal.amountMinor","proposal.quantity","proposal.account",
        "proposal.roles.beneficiary","proposal.roles.seller","proposal.roles.endUser",
        "proposal.roles.consignee","proposal.roles.operator","proposal.route.destination",
        "proposal.use","proposal.site","terms.paidMinor","terms.dispute","terms.haircutBps",
        "terms.seniorMinor","terms.collateralMinor","terms.limitMinor","finance.cashMinor",
        "finance.stressMinor","finance.restoreDays","finance.committedMinor","finance.stockDays",
        "finance.outstandingMinor","finance.shareBps","regulatory.licenseThrough",
        "regulatory.licenseDenied","regulatory.knownViolation"}
    data = deepcopy(before)
    for path,value in edits.items():
        need(path in allowed, "unsupported change field")
        target = data
        *parents, key = path.split(".")
        for parent in parents:
            target = target[parent]
            need(isinstance(target, dict), "field not in this proposal")
        need(key in target, "unknown field")
        target[key] = value
    need(data != before, "no change to review")
    data["proposal"]["revision"] += 1
    return schema.validate(data)


def trace(name):
    result = epcis.project(_case("export"), epcis.demonstration(name))
    return {"trace":result["trace"], "result":_review(result["packet"])}


def run(op, **params):
    """Return plain JSON. Never silently repair a malformed supplied packet."""
    fields = {
        "list":"", "schema":"kind", "registry":"", "example":"name", "demo":"name", "pair":"name",
        "queue":"name", "inspection":"at", "wire":"name at", "wire-example":"name at", "wire-review":"packet",
        "objection":"name",
        "continuation":"name", "continuation-example":"name", "continuation-review":"packet",
        "service":"name", "service-example":"name", "service-review":"packet",
        "principal":"name", "principal-example":"name", "principal-review":"packet",
        "borrowing":"name", "borrowing-example":"name", "borrowing-review":"packet",
        "draw":"name", "draw-example":"name", "draw-review":"packet",
        "values-example":"name", "values-register":"name", "values":"name", "value-review":"packet register",
        "mentions":"date party",
        "batch-example":"name", "batch-register":"name", "batch":"name", "balance":"packet register",
        "sequence-example":"name", "sequence-register":"name", "sequence":"name", "reconcile":"packet register",
        "evaluate":"packet", "compare":"before packet", "amend":"packet edits",
        "replay":"packet report digest", "joint":"name details", "facility-example":"name",
        "role-example":"name", "roles":"name", "role-review":"packet",
        "facility":"packet details", "history":"date actor mode since", "matrix":"date",
        "map":"date lane party status since", "trial":"name date actor", "notice":"name date actor",
        "intake":"packet texts", "confirm":"packet draft resolution", "trace":"name",
        "option":"name baseline", "lease":"as_of final_commencement credits_end exception",
    }
    need(type(op) is str and op in fields, "unknown local operation")
    exact(params, fields[op].split(), "operation")
    v = params
    for k,p in v.items():
        if k == "details":
            need(type(p) is bool, "expected a Boolean details switch")
        elif k == "edits":
            need(type(p) is dict, "expected changed fields")
        elif k == "texts":
            need(type(p) is list, "expected source passages")
        elif k in ("since","lane","party","status","digest","exception") or (op=="trial" and k=="date"):
            need(p is None or (type(p) is str and p.strip()), "invalid optional argument")
        else:
            need(type(p) is str and p, "expected nonempty text")
    if op == "list":
        return catalog()
    if op == "schema":
        need(v["kind"] in SCHEMAS, "unknown schema")
        return SCHEMAS[v["kind"]]
    if op == "registry":
        return requirements.registry()
    if op=="queue":
        return pending_demo.compare(v["name"])
    if op=="inspection":
        return inspection.review(v["at"])
    if op=="wire-review":
        return lender.review(decode(v["packet"]))
    if op in ("wire","wire-example"):
        sample=lender_examples.example(v["name"],v["at"])
        return sample if op=="wire-example" else lender.review(sample)
    if op=="objection":
        return objection.review(*objection_examples.example(v["name"]))
    if op=="continuation-review":
        return continuation.review(decode(v["packet"]))
    if op in ("continuation","continuation-example"):
        sample=continuation_examples.example(v["name"])
        return sample if op=="continuation-example" else continuation.review(sample)
    if op=="service-review":
        return service.review(decode(v["packet"]))
    if op in ("service","service-example"):
        sample=service_examples.example(v["name"])
        return sample if op=="service-example" else service.review(sample)
    if op=="principal-review":
        return principal.review(decode(v["packet"]))
    if op in ("principal","principal-example"):
        sample=principal_examples.example(v["name"])
        return sample if op=="principal-example" else principal.review(sample)
    if op=="borrowing-review":
        return borrowing.review(decode(v["packet"]))
    if op in ("borrowing","borrowing-example"):
        sample=borrowing_examples.example(v["name"])
        return sample if op=="borrowing-example" else borrowing.review(sample)
    if op=="draw-review":
        return draw.review(decode(v["packet"]))
    if op in ("draw", "draw-example"):
        sample = draw_examples.example(v["name"])
        return sample if op=="draw-example" else draw.review(sample)
    if op=="mentions":
        return listings.select(v["date"],v["party"])
    if op in ("values","values-example","values-register","value-review"):
        if op=="value-review":
            return valuation.review(decode(v["packet"]),decode(v["register"]))
        sample=valuation.sample(v["name"])
        if op=="values-example":
            return sample
        if op=="values-register":
            return valuation.receipt(sample)
        return valuation.review(sample,valuation.receipt(sample))
    if op in ("batch-example","batch-register","batch","balance"):
        from .wire import sha
        if op=="balance":
            return allocations.review(decode(v["packet"]),decode(v["register"]))
        items=allocations.example(v["name"])
        register=dict(version="holder-receipt/1",digest=sha(items))
        if op=="batch-example":
            return items
        if op=="batch-register":
            return register
        return allocations.review(items,register)
    if op in ("sequence-example","sequence-register","sequence","reconcile"):
        from . import wire
        if op == "reconcile":
            return history_review.assess(decode(v["packet"]), decode(v["register"]))
        items = history_review.fixture(v["name"])
        register = [wire.sha(p) for p in items["packets"]]
        if op == "sequence-example":
            return items
        if op == "sequence-register":
            return register
        return history_review.assess(items, register)
    if op == "example":
        return _case(v["name"])
    if op == "demo":
        return _review(_case(v["name"]))
    if op == "pair":
        a, b = library.sample_pair(v["name"])
        return _review(b, a)
    if op in ("role-example","roles"):
        packet = role_examples.fixture(v["name"])
        return packet if op=="role-example" else parties.assess(packet)
    if op == "facility-example":
        return _joint(v["name"])
    if op == "joint":
        return facility.review(_joint(v["name"]), details=v["details"])
    if op == "trial":
        return scenarios.experiment(v["name"],v["date"],v["actor"])
    if op == "option":
        from . import option
        need(v["name"] in scenarios.SCENES and v["baseline"] in ("A","C"),"unknown timing comparison")
        return option.summary(v["name"],scenarios.SCENES[v["name"]][2],baseline=v["baseline"])
    if op == "lease":
        from research.commerce.lease import model
        # Explicit missing inputs are never replaced with the illustrative dates.
        return model.summary(v["as_of"],
            final_commencement=None if v["final_commencement"]=="unknown" else v["final_commencement"],
            credits_end=None if v["credits_end"]=="unknown" else v["credits_end"],
            exception=v["exception"])
    if op == "notice":
        need(v["name"] in notice.CASES, "unknown receipt example")
        return notice.demo(v["name"], on=v["date"], actor=v["actor"])
    if op == "trace":
        return trace(v["name"])
    if op == "history":
        return history.view(v["date"],v["actor"],v["mode"],**date_args(v))
    if op == "matrix":
        return history.matrix(v["date"])
    if op == "map":
        return ecosystem.index(v["date"],lane=v["lane"],party=v["party"],status=v["status"],**date_args(v))
    packet = decode(v["packet"])
    if op == "role-review":
        return parties.assess(packet)
    if op == "facility":
        return facility.review(packet, details=v["details"])
    if op == "evaluate":
        return _review(packet)
    if op == "compare":
        return _review(packet,decode(v["before"]))
    if op == "amend":
        return _amend(packet, v["edits"])
    if op == "replay":
        return engine.replay(packet, decode(v["report"]), expected_digest=v["digest"])
    if op == "intake":
        return intake.draft(packet, intake.text_sources(v["texts"]))
    if op == "confirm":
        return intake.confirm(packet, decode(v["draft"]), decode(v["resolution"]))
    raise ValueError("unknown operation")
