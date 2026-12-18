"""One independently maintained line, many demands, no power to reserve or execute.

Amounts here are stipulated allocation amounts in USD cents for one unit basis.
Proof classes and grant terms are inputs from an authorized reviewer. No document
authentication or automatic legal interpretation takes place at this boundary.
"""
from __future__ import annotations

from itertools import groupby

from . import kernel, wire
from .wire import need

COLUMNS = ("units", "cents")
KEYS = ("asOf", "effective", "through", "complete", "current", "limits", "batch", "entries")
EVIDENCE = ("independent", "copied", "withheld", "conflict")
KINDS = ("reserve", "ship", "cancel", "return")


def _id(val):
    need(len(wire.token(val,"line item"))<=48, "identifier too long")


def _checked(data):
    wire.clean(data)
    wire.exact(data,KEYS,"holder schedule")
    cutoff=wire.day(data["asOf"])
    need(wire.day(data["effective"])<=wire.day(data["through"]), "reversed interval")
    need(all(type(data[k]) is bool for k in ("complete","current")), "book status required")
    for field,key,bound,other in (
        ("limits","key",4,()),("batch","move",16,()),
        ("entries","id",128,("move","kind","day","known","proof"))):
        rows=wire.unique(data[field],field,bound,key)
        need(rows or field=="entries","empty current limits or requests")
        for ident,r in rows.items():
            wire.exact(r,(key,*COLUMNS,*other),field)
            _id(ident)
            for k in COLUMNS:
                wire.integer(r[k],k,lower=1)
            if field=="entries":
                _id(r["move"])
                need(wire.day(r["day"])<=wire.day(r["known"]),"event known before occurrence")
                need(r["kind"] in KINDS and r["proof"] in EVIDENCE,"unrecognized event or proof")
    return sorted((r for r in data["entries"] if r["known"]<=cutoff),key=lambda r:(r["move"],r["day"]))


def _amount(units=0,cents=0):
    return dict(units=units,cents=cents)


def _add(dst,src,scale=1):
    for k in COLUMNS:
        dst[k]+=scale*src[k]


def _move(rows):
    """One commitment per move. Shipped units replace reserved units exactly.

    No negative credits, release of sent goods, silent value re-pricing or
    reuse of closed identifiers. A separate move is needed after cancellation.
    """
    booked,shipped,returned=_amount(),_amount(),_amount()
    start=None
    errors=[]
    for r in rows:
        u,v=r["units"],r["cents"]
        kind=r["kind"]
        if start is not None and start["units"]*v!=start["cents"]*u:
            errors.append(r["id"])
            continue
        if start is None and kind in ("reserve","ship"):
            start=r
            _add(booked if kind=="reserve" else shipped,r)
        elif kind=="ship" and u<=booked["units"]:
            _add(booked,r,-1)
            _add(shipped,r)
        elif kind=="cancel" and u==booked["units"]:
            _add(booked,r,-1)
        elif kind=="return" and u+returned["units"]<=shipped["units"]:
            _add(returned,r)
        else:
            errors.append(r["id"])
    return dict(reserved=booked,shipped=shipped,returned=returned,errors=errors)


def check(data):
    """Read the normalized, scoped entries available at the stated date.

    A positive means eligible for a separate human decision on this condition.
    Malformed data fails before the first disposition. No ignored future event
    enters the receipt. Later data are not a confidential store.
    """
    visible=_checked(data)
    requested=_amount()
    for r in data["batch"]:
        _add(requested,r)
    movements=[]
    prior=_amount()
    stops,questions=[],[]
    if not data["effective"]<=data["asOf"]<=data["through"]:
        stops.append("outside-term")
    if not data["current"]:
        questions.append("stale-register")
    if not data["complete"]:
        questions.append("incomplete-register")
    candidates={x["move"] for x in data["batch"]}
    for movement,entries in groupby(visible,key=lambda r:r["move"]):
        records=list(entries)
        trusted=[r for r in records if r["proof"]=="independent"]
        uncertain=[r for r in records if r["proof"] in ("withheld","copied")]
        # A shipment attributed to this *same* line outside its term is
        # inconsistent. An independently booked reservation may predate use.
        # If a prior grant carried the load, obtain a separate reconciliation.
        for r in trusted:
            if r["kind"]=="ship" and not data["effective"]<=r["day"]<=data["through"]:
                stops.append("shipment-outside-term."+r["id"])
        for r in records:
            if r["proof"]=="conflict":
                stops.append("conflict."+r["id"])
        for r in uncertain:
            questions.append("verify."+r["id"])
        if movement in candidates and trusted:
            stops.append("prior-movement."+movement)
        item=_move(trusted)
        for ident in item["errors"]:
            # An unseen predecessor can explain a missing reservation. An
            # affirmative contradiction survives a gap on the same movement.
            ev=next(r for r in trusted if r["id"]==ident)
            uncertain_parent=(ev["kind"] in ("cancel","return")
                              and not any(r["day"]<=ev["day"] and
                                          r["kind"]==("reserve" if ev["kind"]=="cancel" else "ship")
                                          for r in trusted)
                              and any(r["day"]<=ev["day"] for r in uncertain))
            (questions if uncertain_parent else stops).append("reconcile."+ident)
        for state in ("reserved","shipped"):
            _add(prior,item[state])
        movements.append(dict(move=movement,independent=[r["id"] for r in trusted],**item))

    rows=[]
    for lim in data["limits"]:
        checks={}
        for k in COLUMNS:
            room=lim[k]-prior[k]
            excess=max(0,requested[k]-room)
            if excess:
                stops.append("limit."+lim["key"]+"."+k)
            checks[k]=dict(limit=lim[k],before=room,after=room-requested[k],over=excess)
        rows.append(dict(key=lim["key"],**checks))
    # Keep conditional arithmetic even on an incomplete or inconsistent book.
    narrow={k:min(r[k]["before"] for r in rows) for k in COLUMNS}
    binding={k:[r["key"] for r in rows if r[k]["before"]==narrow[k]] for k in COLUMNS}
    single=[dict(move=r["move"],fitsBoth=all(r[k]<=narrow[k] for k in COLUMNS)) for r in data["batch"]]
    reliable=(not questions and not any(not k.startswith("limit.") for k in stops))
    route,permissions=kernel.route([dict(state="block" if stops else "open" if questions else "supported")],False)
    out=dict(version="balance-result/1",asOf=data["asOf"],policy="two-ceilings/2",
             basis=wire.sha({**data,"entries":visible}),movements=movements,used=prior,
             requested=requested,limits=rows,binding=binding,individually=single,
             supportedRemaining=narrow if reliable and all(v>=0 for v in narrow.values()) else None,
             blocking=stops,open=questions,handoff=route,permissions=permissions,
             recordedReservation=False,returnRestoresBalance=False)
    return {**out,"digest":wire.sha(out)}
