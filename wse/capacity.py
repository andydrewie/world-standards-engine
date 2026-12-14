"""Review a fictional family's production line reservation, capped pilot or wait."""

import argparse
from copy import deepcopy
from fractions import Fraction
import json
import re
import sys

from .atlas import STATES, day, fields, input_names, require
from .board import resolve_groups
from .records import ROOT, canonical, decode_json, digest, index_unique, load
from .service import EngineUnavailable, evaluate


SCHEMA = "wse-capacity/1"
EXAMPLES = ROOT / "cases/capacity"
POLICY = {
    "id": "family-board/1", "kind": "fictional-internal-policy",
    "effectiveFrom": "2026-12-14", "knownFrom": "2026-12-14",
    "unit": "TWD millions", "reserveFloor": 20, "horizonDays": 30,
    "pilotCap": 2, "fullReservationDepositRefundable": False,
}
OPTIONS = {"reserve": "Reserve the full line", "pilot": "Capped pilot", "wait": "Wait"}
CONTEXT = ("proposalId", "entity", "site", "supplierId", "customerId", "jurisdiction",
           "policy", "unit", "preparedOn", "actionDate")
MANDATE = ("purpose", "decisionOwner", "authorityRef", "trustRef", "successionRef")
REFERENCES = ("reservationRef", "pilotRef", "orderRef")
TERM_FIELDS = (*REFERENCES, "recordedOn", "cash", "restrictedCash", "deposit",
               "reserveDays", "pilotDays", "capacityWeight")
RECORD_FIELDS = ("key", "scope", "recorded", "validFrom", "validThrough", "state", "ref", "reviewer")
ORDER_STATES = {"signed": "yes", "refused": "no", "conditional": "unknown",
                "unknown": "unknown", "conflict": "conflict", "withdrawn": "withdrawn"}

# A changed estimate or preference cannot confer or invalidate mandatory support.
# The order is reviewed for fit to the proposed reservation, including its price.
RESERVATION = ("reservationRef", "orderRef", "deposit")
DEPENDENCIES = {
    "cash": ("cash", "restrictedCash"),
    "minimum-order": RESERVATION,
    "reserve-mandate": RESERVATION,
    "reserve-restrictions": RESERVATION,
    "pilot-cap": ("pilotRef",),
    "pilot-mandate": ("pilotRef",),
    "pilot-restrictions": ("pilotRef",),
}


def _validate(packet, cutoff):
    fields(packet, ("schema", "requestedAction", "context", "terms", "records"))
    require(packet["schema"] == SCHEMA, "Unsupported capacity schema")
    input_names(packet, ("requestedAction",))
    require(packet["requestedAction"] in OPTIONS, "Choose reserve, pilot or wait")
    ctx = packet["context"]
    fields(ctx, (*CONTEXT, "mandate"))
    input_names(ctx, CONTEXT)
    fields(ctx["mandate"], MANDATE)
    input_names(ctx["mandate"], MANDATE)
    require(ctx["policy"] == POLICY["id"] and ctx["unit"] == POLICY["unit"],
            "Expected family-board/1 and TWD millions")
    start, end = day(ctx["preparedOn"]), day(ctx["actionDate"])
    require(POLICY["knownFrom"] <= start <= day(cutoff) <= end and end >= POLICY["effectiveFrom"],
            "Review outside the policy or proposal window")
    history = packet["terms"]
    require(isinstance(history, list) and 1 <= len(history) <= 256, "Expected 1–256 terms")
    previous = None
    for term in history:
        fields(term, TERM_FIELDS)
        input_names(term, REFERENCES)
        require(len({term[k].casefold() for k in REFERENCES}) == len(REFERENCES),
                "Use distinct order, reservation and pilot references")
        when = day(term["recordedOn"])
        require(when <= end and (when == start if previous is None else previous < when),
                "Start at preparation and use one ordered revision per day")
        previous = when
        for key in ("cash", "restrictedCash", "deposit"):
            require(type(term[key]) is int and 0 <= term[key] <= 10**9, "Expected whole TWD millions")
        require(term["restrictedCash"] <= term["cash"] and term["deposit"] > 0,
                "Check restrictions and deposit")
        weight = term["capacityWeight"]
        require(type(weight) is int and 0 <= weight <= 100, "Use whole percentage points")
        for key in ("reserveDays", "pilotDays"):
            days = term[key]
            require(days is None or type(days) is int and 0 <= days <= POLICY["horizonDays"],
                    "Expected protected days in the horizon or null")
    records = packet["records"]
    require(isinstance(records, list) and len(records) <= 512, "Expected up to 512 evidence records")
    for r in records:
        fields(r, RECORD_FIELDS)
        input_names(r, ("key", "scope", "ref", "reviewer"))
        require(r["key"] in DEPENDENCIES and re.fullmatch("[0-9a-f]{64}", r["scope"]),
                "Check evidence key and scope")
        states = ORDER_STATES if r["key"] == "minimum-order" else STATES
        require(isinstance(r["state"], str) and r["state"] in states, "Invalid claim")
        require(start <= day(r["recorded"]) <= end and day(r["validFrom"]) <= day(r["validThrough"]),
                "Check claim and validity dates")


def scope(packet, key, cutoff):
    """Bind an assertion to its subject and all material changes known on this date."""
    ctx = packet["context"]
    require(key in DEPENDENCIES and ctx["preparedOn"] <= day(cutoff) <= ctx["actionDate"],
            "Invalid scope request")
    subject = {k: ctx[k] for k in CONTEXT}
    if key.endswith(("-mandate", "-restrictions")):
        subject["mandate"] = ctx["mandate"]
    transitions = []
    for row in packet["terms"]:
        if row["recordedOn"] > cutoff:
            break
        values = {k: row[k] for k in DEPENDENCIES[key]}
        if not transitions or transitions[-1][1] != values:
            transitions.append([row["recordedOn"], values])
    return digest(canonical([SCHEMA, POLICY, key, subject, transitions]))


def _resolve(visible, cutoff):
    ctx = visible["context"]
    action = ctx["actionDate"]
    subject = dict(entity=ctx["entity"], site=ctx["site"], period=action)
    groups, support = [], {}
    for key in DEPENDENCIES:
        rows = [r for r in visible["records"] if r["key"] == key]
        latest = max((r["recorded"] for r in rows), default=None)
        expected = scope(visible, key, cutoff)
        current, outside, records = [], [], []
        for r in rows:
            state = ORDER_STATES[r["state"]] if key == "minimum-order" else r["state"]
            valid = r["validFrom"] <= action <= r["validThrough"]
            if not valid and state != "withdrawn":
                state = "unknown"
            # An assertion cannot anticipate a later revision's binding.
            fit = r["scope"] == scope(visible, key, r["recorded"])
            records.append(dict(**subject, recorded=r["recorded"], state=state,
                                scope=r["scope"] if fit else "unbound"))
            if r["recorded"] == latest:
                current.append(r)
                if not valid:
                    outside.append(r["ref"])
        groups.append(dict(id=key, **subject, scope=expected, records=records))
        support[key] = dict(expectedScope=expected, latest=current, outsideValidity=outside)
    evidence, receipt, _ = resolve_groups(cutoff, "none", groups, support)
    return evidence, receipt


def _fact(key):
    return {"op": "fact", "key": key}


# Rule ID -> applicability, required expression, owner, next evidence.
RULES = {
    "cash-reserve": (
        {"op": "true"}, {"op": "all", "args": [_fact("cash"), _fact("withinReserve")]},
        "Treasury", "Reconcile accessible cash, restrictions and intervening flows on the action date."),
    "minimum-order": (
        _fact("fullReservation"), _fact("minimum-order"),
        "Sales", "Obtain a signed minimum order covering the proposed reservation."),
    "pilot-cap": (
        _fact("pilot"), _fact("pilot-cap"),
        "Procurement", "Confirm the NT$2m cap, independence from the order and no later purchase duty."),
    "mandate": (
        _fact("spends"), _fact("mandate"),
        "Board secretary", "Check board delegation, trustee reserved matters and succession changes "
        "for this exact commitment. Obtain any required separate decisions."),
    "restrictions": (
        _fact("spends"), _fact("restrictions"),
        "Counsel", "Review restrictions on this supplier, contract, use of funds and route."),
}


def _plans(term, evidence):
    available = term["cash"] - term["restrictedCash"] if evidence["cash"]["state"] == "yes" else None
    plans, alternatives = {}, []
    outlays = {"reserve": term["deposit"], "pilot": POLICY["pilotCap"], "wait": 0}
    days = {"reserve": term["reserveDays"], "pilot": term["pilotDays"], "wait": 0}
    for option, label in OPTIONS.items():
        outlay = outlays[option]
        balance = None if available is None else available - outlay
        room = None if balance is None else balance - POLICY["reserveFloor"]
        # Keep evidence separate for each outlay. Wait creates no mandate or contract claim.
        keys = {"cash-reserve": "cash", "minimum-order": "minimum-order", "pilot-cap": "pilot-cap",
                "mandate": option + "-mandate", "restrictions": option + "-restrictions"}
        facts = {rule: evidence[k]["state"] for rule, k in keys.items() if k in evidence}
        facts["cash"] = facts.pop("cash-reserve")
        facts.update(fullReservation="yes" if option == "reserve" else "no",
                     pilot="yes" if option == "pilot" else "no",
                     spends="yes" if outlay else "no",
                     withinReserve="unknown" if room is None else "yes" if room >= 0 else "no")
        alternatives.append(dict(id=option, label=label, costs=[], facts=facts))
        plans[option] = dict(id=option, outlay=outlay, balance=balance, room=room,
                             shortfall=None if room is None else max(0, -room),
                             estimatedProtectedDays=days[option], keys=keys)
    return available, plans, alternatives


def _evaluate(visible, cutoff, alternatives, packet_hash):
    profile = "family-board"
    rules = [dict(id=k, interpretationId="capacity.v1." + k, profiles=[profile],
                  domains=["corporate-governance"], effect="block", applies=applies,
                  requires=requires, knownFrom=POLICY["knownFrom"], **{"from": POLICY["effectiveFrom"]})
             for k, (applies, requires, _, _) in RULES.items()]
    wire = dict(schemaVersion="1.0.0", decisionId="Capacity-" + packet_hash,
                profile=profile, actionDate=visible["context"]["actionDate"], knowledgeDate=cutoff,
                proposedAlternativeId=visible["requestedAction"], coverageGaps=[],
                rules=rules, alternatives=alternatives)
    result, receipt = evaluate(wire)
    rows = index_unique(result["alternatives"], "capacity alternative")
    eligible = result["recommendation"]["eligibleIds"]
    require(rows.keys() == OPTIONS.keys() and set(eligible) <= rows.keys()
            and result["decisionId"] == wire["decisionId"] and not result["outsideKnowledgeWindow"],
            "Unexpected capacity evaluation")
    return rows, eligible, receipt


def _unresolved(key, claim):
    label = {"cash-reserve": "usable cash", "minimum-order": "the customer's minimum order",
             "pilot-cap": "the pilot cap", "mandate": "the board mandate",
             "restrictions": "transaction restrictions"}[key]
    fit = claim["fit"]
    if fit == "wrong-scope":
        return f"The record for {label} does not cover these terms."
    if fit == "withdrawn":
        return f"The reviewer withdrew the evidence for {label}."
    if fit == "conflict":
        return f"The latest evidence for {label} conflicts."
    if claim["outsideValidity"]:
        return f"The evidence for {label} does not cover the action date."
    if fit == "missing":
        return f"No reviewer supplied evidence for {label}."
    if key == "minimum-order" and all(r["state"] == "conditional" for r in claim["latest"]):
        return "The customer's minimum order is conditional and unsigned."
    return f"The reviewer could not establish {label}."


def _explain(finding, plan, evidence):
    key = finding["ruleId"]
    _, _, owner, next_step = RULES[key]
    evaluation = finding["evaluation"]
    if evaluation == "not-applicable":
        finding.update(owner=owner, evidenceKey=None, next=None)
        return
    record_key = plan["keys"][key]
    claim = evidence[record_key]
    finding.update(owner=owner, evidenceKey=record_key, next=None)
    if evaluation == "satisfied":
        return
    if key == "cash-reserve" and evaluation == "blocked" and plan["room"] is not None:
        if plan["balance"] < 0:
            detail = (f"The outlay exceeds available cash by NT${-plan['balance']}m. "
                      f"Keeping the reserve requires NT${plan['shortfall']}m more.")
        else:
            detail = (f"NT${plan['balance']}m would remain, NT${plan['shortfall']}m below "
                      f"the NT${POLICY['reserveFloor']}m floor.")
        limit = plan["outlay"] - plan["shortfall"]
        next_step = (f"Limit the deposit to NT${limit}m or reassess funding."
                     if limit > 0 and plan["id"] == "reserve"
                     else "Reassess funding and the cash reserve before resubmission.")
    elif key == "minimum-order" and evaluation == "blocked":
        detail = "The customer declined the minimum order."
        next_step = "Renegotiate the customer commitment before resubmission."
    elif evaluation == "blocked":
        detail = {"cash-reserve": "Treasury rejected the cash basis.",
                  "pilot-cap": "The proposed pilot fails the cap or independence check.",
                  "mandate": "The reviewed mandate does not cover this commitment.",
                  "restrictions": "Counsel reported a restriction on this commitment."}[key]
    else:
        detail = _unresolved(key, claim)
    finding.update(explanation=detail, next=next_step)


STATUS = {"blocked-under-assessed-rules": "hold", "review-required": "investigate",
          "ready-within-assessed-scope": "human-review"}


def _summarize(row, plan, evidence, eligible):
    findings = row["findings"]
    require(len(findings) == len(RULES) and {f["ruleId"] for f in findings} == RULES.keys(),
            "Incomplete evaluation")
    require(row["status"] in STATUS and eligible == (STATUS[row["status"]] == "human-review"),
            "Inconsistent evaluator eligibility")
    for f in findings:
        _explain(f, plan, evidence)
    blocking = [f["ruleId"] for f in findings if f["evaluation"] == "blocked"]
    opened = [f["ruleId"] for f in findings if f["evaluation"] == "unresolved"]
    require(all(f["evaluation"] in ("satisfied", "not-applicable", "blocked", "unresolved")
                for f in findings) and eligible == (not (blocking or opened)), "Unexpected rule results")
    reasons = [f["explanation"] for f in findings if "explanation" in f]
    if eligible:
        cash = (f"NT${plan['balance']}m would remain, NT${plan['room']}m above the floor."
                if plan["room"] else f"NT${plan['balance']}m would remain, exactly at the floor.")
        basis = {"reserve": "The reviewed minimum order covers this reservation.",
                 "pilot": "The capped pilot creates no further purchase duty under the reviewed terms.",
                 "wait": "Waiting requires no payment and protects no production days."}[plan["id"]]
        reasons.extend([cash, basis, "An authorized person must decide."])
    return dict(label=row["label"], status=STATUS[row["status"]],
                eligibleForComparison=eligible, findings=findings,
                blocking=blocking, open=opened, reasons=reasons,
                **{k: v for k, v in plan.items() if k != "keys"})


def _parts(option, weight, cushion):
    """Return exact preference points only for alternatives admitted by Lean."""
    if not option["eligibleForComparison"]:
        return None
    days = option["estimatedProtectedDays"]
    if (weight and days is None) or (weight < 100 and not cushion):
        return None
    capacity = Fraction(weight * days, POLICY["horizonDays"]) if weight else Fraction(0)
    cash = Fraction((100 - weight) * option["room"], cushion) if weight < 100 else Fraction(0)
    return capacity, cash


def _compare(options, weight, available):
    cushion = None if available is None else available - POLICY["reserveFloor"]
    eligible = [o for o in options if o["eligibleForComparison"]]
    ranges, leaders = [], []
    for w in range(101):
        scores = {}
        for option in options:
            parts = _parts(option, w, cushion)
            if parts is not None:
                scores[option["id"]] = sum(parts)
            if w == weight:
                option.update(parts=None, preferenceScore=None, exactScore=None)
                if parts is not None:
                    option.update(parts=dict(capacity=float(parts[0]), cash=float(parts[1])),
                                  preferenceScore=float(sum(parts)), exactScore=str(sum(parts)))
        # Never declare a winner across an incomplete comparison.
        top = []
        if scores and len(scores) == len(eligible):
            best = max(scores.values())
            top = [key for key, score in scores.items() if score == best]
        if w == weight:
            leaders = top
        if ranges and ranges[-1]["highestPreference"] == top:
            ranges[-1]["through"] = w
        else:
            ranges.append(dict(fromWeight=w, through=w, highestPreference=top))
    status = ("no-eligible-options" if not eligible else "insufficient-basis" if not leaders
              else "tie" if len(leaders) > 1 else "ranked")
    missing = [o["id"] + " protected days" for o in eligible
               if weight and o["estimatedProtectedDays"] is None]
    if eligible and weight < 100 and not cushion:
        missing.append("positive starting cash above the reserve")
    return leaders, dict(status=status, capacityWeight=weight, cashWeight=100 - weight,
                         initialCashAboveReserve=cushion, missingBasis=missing,
                         capacityWeightSensitivity=ranges,
                         interpretation="Illustrative preferences only. A person resolves ties.")


def review(packet, cutoff):
    """Assess the selected action. Ranking a different option never changes that assessment."""
    _validate(packet, cutoff)
    terms = [t for t in packet["terms"] if t["recordedOn"] <= cutoff]
    records = [r for r in packet["records"] if r["recorded"] <= cutoff]
    visible = {**packet, "terms": terms, "records": records}
    packet_hash = digest(canonical(visible))
    term = terms[-1]
    evidence, evidence_run = _resolve(visible, cutoff)
    available, plans, alternatives = _plans(term, evidence)
    rows, eligible, runtime = _evaluate(visible, cutoff, alternatives, packet_hash)
    options = [_summarize(rows[k], plans[k], evidence, k in eligible) for k in OPTIONS]
    leaders, comparison = _compare(options, term["capacityWeight"], available)
    requested = next(o for o in options if o["id"] == packet["requestedAction"])
    later_terms = len(packet["terms"]) - len(terms)
    later_records = len(packet["records"]) - len(records)
    handoff = {"investigate": "seek-evidence", "hold": "hold-proposal",
               "human-review": "human-review"}[requested["status"]]
    report = dict(
        schema="wse-capacity-result/1", simulated=True, requestedAction=requested["id"],
        **{k: requested[k] for k in ("status", "blocking", "open", "reasons", "findings")},
        handoff="reassess" if later_terms or later_records else handoff,
        cutoff=cutoff, context=visible["context"], policy=POLICY, terms=term,
        available=available, alternatives=options, highestPreference=leaders, comparison=comparison,
        evidence=evidence, visiblePacketSha256=packet_hash, engine={**evidence_run, **runtime},
        excludedLater=later_terms + later_records, excludedLaterTerms=later_terms,
        excludedLaterRecords=later_records,
        coverage="Fictional family board policy only",
        assumptions=["No intervening cash flows through the action date.",
                     "The pilot budget uses the full cap. A separate review checks for later obligations.",
                     "Protected days are scenario estimates. The scores cannot predict profit."],
        needsSeparateReview=["contract enforceability", "utilization and capacity estimates",
                             "displaced orders", "trustee duties", "authority to commit or pay"],
        reopenOn=["cash or restrictions", "revised terms", "new customer evidence",
                  "capacity estimate", "board, trust or succession change"],
        executionAuthorized=False, permissions=dict(approve=False, execute=False, publish=False))
    return deepcopy(report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", help="reservation, reconsidered, JSON file, or - for stdin")
    parser.add_argument("--cutoff", help="Knowledge date, defaults to the preparation date")
    parser.add_argument("--scopes", action="store_true", help="Print scope IDs for new evidence")
    args = parser.parse_args()
    try:
        if args.packet in ("reservation", "reconsidered"):
            packet = load(EXAMPLES / (args.packet + ".json"))
        else:
            packet = decode_json(sys.stdin.read()) if args.packet == "-" else load(args.packet)
        cutoff = args.cutoff if args.cutoff is not None else packet["context"]["preparedOn"]
        if args.scopes:
            _validate(packet, cutoff)
            out = {k: scope(packet, k, cutoff) for k in DEPENDENCIES}
        else:
            out = review(packet, cutoff)
        print(json.dumps(out, ensure_ascii=False, indent=2))
    except (ValueError, TypeError, KeyError, OSError, RecursionError, OverflowError, EngineUnavailable):
        parser.error("Capacity review unavailable. Check terms, records, dates and Lean installation.")


if __name__ == "__main__":
    main()
