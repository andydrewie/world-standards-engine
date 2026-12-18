"""Join a private, domestic commercial inspection to an exact holder snapshot.

The caller supplies authorized synthetic business evidence. This module has
no access to government data. Never use real filings or identifiers.
"""
from __future__ import annotations

from hashlib import file_digest
from hmac import compare_digest
from pathlib import Path
import re

from . import allocations, basis, examples, kernel, wire
from .wire import need

VERSION = "allocation-inspection/1"
SAMPLES = {
    "offset": ("Two errors, unchanged total", "兩筆差額互抵"),
    "matched": ("Every movement agrees", "每批都相符"),
    "invoice": ("Invoice used as a draw", "把發票金額當成動用額度"),
    "port": ("Port value used as a draw", "把出口地價值當成動用額度"),
    "under": ("A one-cent shortfall", "少計一美分"),
    "copied": ("Copied price evidence", "計價資料只有副本"),
    "unverified": ("Missing second invoice link", "第二張發票缺少關聯憑證"),
    "overdue": ("Proof arrives one minute late", "交付證明晚一分鐘"),
    "disputed": ("Known objection at planning", "規劃時已知有爭議"),
    "after-term": ("Last part after expiry", "末批超過有效期"),
    "fresh": ("Unconfirmed cancellation", "尚未核實的取消紀錄"),
    "timed": ("Release verified at the cutoff", "取消紀錄在截止時核實"),
    "plan": ("Terms only, before dispatch", "規劃階段，尚未交運"),
    "missing": ("Dispatch evidence unavailable", "交運時缺少證明"),
}


def receipt(payload):
    # Used only to construct examples. The CLI never issues a receipt against a submitted file.
    return dict(version="allocation-sources/1", holder=wire.sha(payload["orders"]),
                inspection=wire.sha(payload["inspection"]))


def _order(r, count):
    r["proposal"].update(quantity=count, amountMinor=count*104_200)
    r["terms"].update(limitMinor=count*104_200, faceMinor=count*104_200)
    c=r["custody"]
    c["serialLast"]=c["serialFirst"]+count-1
    for step in c["events"]:
        step.update(quantity=count,serialLast=c["serialLast"])
    examples.document(r)


def sample(name):
    need(name in SAMPLES, "unrecognized source comparison")
    orders=allocations.example("shared")
    stamp="2026-12-15T14:20Z"
    parts=[]
    references=[]
    s=orders["schedule"]
    s["limits"]=[dict(key="grant",units=100,cents=10_000_000)]
    s["entries"][0].update(units=90,cents=9_000_000)
    clock={}
    for r,row,q,depart in zip(orders["orders"],s["batch"],(6,4),("2026-12-15","2026-12-16"),strict=True):
        _order(r,q)
        row.update(units=q, cents=q*100_000)
        p=r["proposal"]
        parts.append(dict(move=row["move"],units=q,drawCents=q*100_000,carrier="Carrier-X",port="Port-X",
                          depart=depart+"T16:00Z"))
        references.append(dict(ref="Booking-A",move=p["shipment"],invoice=p["invoice"],
                               amount=p["amountMinor"],boundTo=wire.sha(r)))
    g=dict(ref="Booking-A",proof="independent",known="2026-12-14T15:00Z",invoiceCents=1_042_000,
           currency="USD",unit="device",goodsCents=1_000_000,inlandCents=25_000,overseasCents=17_000,
           exportDollars=10_250,licensedCents=1_000_000,parts=parts,mode="air",split=True,
           due="2026-12-15T14:00Z",receipt=dict(itn="Citation-A",accepted="2026-12-15T13:58Z",
           given="2026-12-15T14:00Z",known="2026-12-15T14:05Z",proof="independent"))
    if name=="offset":
        parts[0]["drawCents"]+=100
        parts[1]["drawCents"]-=100
    if name in ("invoice","port"):
        for r in s["batch"]:
            r["cents"]=r["units"]*(104_200 if name=="invoice" else 102_500)
    if name=="under":
        parts[1]["drawCents"]+=1
        g["licensedCents"]+=1
    if name=="copied":
        g["proof"]="copied"
    if name=="unverified":
        references=references[:1]
    if name=="overdue":
        g["receipt"]["given"]="2026-12-15T14:01Z"
    if name=="disputed":
        g["receipt"]["proof"]="conflict"
    if name=="after-term":
        g["parts"][0]["depart"]="2026-12-31T18:00Z"
        g["parts"][1]["depart"]="2027-01-01T04:00Z"
        g["due"]="2026-12-31T16:00Z"
        g["receipt"]=None
    if name in ("fresh","timed"):
        for i,(kind,day) in enumerate((("reserve","12"),("cancel","15"))):
            s["entries"].append(dict(id="Extra-"+str(i),move="Earlier",kind=kind,units=1,
                              cents=100_000,day="2026-12-"+day,known="2026-12-"+day,proof="independent"))
        if name=="timed":
            clock["Extra-1"]=stamp
    if name in ("plan","missing"):
        g["receipt"]=None
    return dict(version=VERSION, orders=orders, inspection=dict(
        scope=wire.sha(orders),purpose="domestic-business-reconciliation",lines=references,
        at=stamp,entryMinutes=clock,priorRefs=["Booking-Old"],groups=[g],
        stage="plan" if name in ("after-term","plan","disputed") else "dispatch"))


def _validate(data, record):
    wire.clean(data)
    need(len(wire.canonical(data))<=wire.MAX_BYTES,"source file too large")
    wire.exact(data,("version","orders","inspection"),"allocation inspection")
    need(data["version"]==VERSION,"unsupported allocation profile")
    wire.exact(record,("version","holder","inspection"),"inspection receipt")
    expected=receipt(data)
    need(record["version"]==expected["version"],"unsupported registration")
    for k in ("holder","inspection"):
        need(type(record[k]) is str and re.fullmatch("[0-9a-f]{64}",record[k])
             and compare_digest(record[k],expected[k]),"independently retained reference differs")
    v=data["inspection"]
    wire.exact(v,("scope","purpose","lines","at","entryMinutes","priorRefs","groups","stage"),"source review")
    need(v["purpose"]=="domestic-business-reconciliation", "unrecognized purpose")
    need(type(v["scope"]) is str and re.fullmatch("[0-9a-f]{64}",v["scope"]),"invalid case binding")
    for x in wire.unique(v["lines"],"invoice references",8,index="move").values():
        wire.exact(x,("ref","move","invoice","amount","boundTo"),"invoice allocation")
        wire.token(x["invoice"],"invoice")
        wire.token(x["ref"],"source group")
        wire.integer(x["amount"],"invoice cents",lower=1)
        need(type(x["boundTo"]) is str and re.fullmatch("[0-9a-f]{64}",x["boundTo"]),"invalid request binding")
    return v


def review(data, record):
    # The two digests must be retained independently of the submitted packet.
    # They do not establish the truth or independence of any commercial record.
    v=_validate(data, record)
    body=data["orders"]
    merchant=allocations.review(body,dict(version="holder-receipt/1",digest=record["holder"]))
    scan={k:v[k] for k in ("at","stage","entryMinutes","groups","priorRefs")}
    scan["schedule"]=body["schedule"]
    sourced=basis.check(scan)
    need(all(g["known"]<=v["at"] and (not g["receipt"] or g["receipt"]["known"]<=v["at"])
             for g in v["groups"]) and all(x<=v["at"] for x in v["entryMinutes"].values()),
         "submit only the available and authorized snapshot")
    stops,asks=[],[]
    for k,r in (("batch",merchant),("source",sourced)):
        stops.extend(k+"."+issue for issue in r["blocking"])
        asks.extend(k+"."+issue for issue in r["open"])
    if v["scope"]!=record["holder"]:
        stops.append("books.scope")
    invoices={item["move"]:item for item in v["lines"]}
    orders={row["move"]:row for row in merchant["orders"]}
    if len({r["proposal"]["invoice"] for r in body["orders"]})!=len(orders):
        stops.append("books.invoice-reused")
    joins=[]
    for g in v["groups"]:
        if g["proof"]!="independent":
            continue
        complete=True
        amount=0
        for part in g["parts"]:
            move=part["move"]
            observed=invoices.get(move)
            ordered=orders.get(move)
            if not ordered:
                continue  # the source comparison already holds this movement
            r=next(x for x in body["orders"] if x["proposal"]["shipment"]==move)
            if not observed:
                asks.append(move+".invoice-link")
                complete=False
            else:
                if (observed["boundTo"]!=ordered["request"] or observed["ref"]!=g["ref"]
                    or observed["invoice"]!=r["proposal"]["invoice"]):
                    stops.append(move+".invoice-scope")
                if g["currency"]=="USD" and observed["amount"]!=ordered["invoiceAmountMinor"]:
                    stops.append(move+".invoice-value")
                amount+=observed["amount"]
            joins.append(dict(move=move, part=part["units"], unit=g["unit"],
                              invoiceLinked=observed is not None and not any(
                              x.startswith(move+".invoice-") for x in stops),
                              sourceCents=part["drawCents"] if g["currency"]=="USD" else None,
                              ledgerCents=ordered["allocatedValueMinor"]))
        if complete and g["currency"]=="USD" and amount!=g["invoiceCents"]:
            stops.append("books.invoice-total")
    if set(invoices)-set(orders):
        stops.append("books.unassigned")
    # A positive nested result cannot supersede a question or hold at the outer desk.
    route,permissions=kernel.route([dict(state="block" if stops else "open" if asks else "supported")],False)
    need(not any(permissions.values()),"unexpected authority")
    out=dict(version="allocation-inspection-report/1",policy=basis.POLICY,at=v["at"],stage=v["stage"],
             booking=merchant, comparison=sourced, matches=joins, handoff=route, blocking=stops, open=asks,
             permissions=permissions, finalDraw=sourced["reviewedDraw"] if route=="human-review" else None,
             legalConclusion=None, filingPermission=False, executionAuthority=False, internalOnly=True,
             reproducibility=dict(register=record,kernel=kernel.PIN,implementation=_files()))
    return {**out,"digest":wire.sha(out)}


def _files():
    result={}
    for name in ("valuation.py","basis.py"):
        with Path(__file__).with_name(name).open("rb") as stream:
            result[name]=file_digest(stream,"sha256").hexdigest()
    return result
