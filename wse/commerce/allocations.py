"""Private read-only comparison of a proposed export batch to a holder schedule.

One grant and line. All commercially unrelated orders still get their complete
merchant evaluation. No support record is itself treated as a license.
"""
from __future__ import annotations

from hashlib import sha256
from hmac import compare_digest
from pathlib import Path
import re

from . import balance, engine, kernel, schema, wire
from .wire import need

VERSION = "export-batch/1"
POLICY = {
    "id":"holder-line/1", "authority":"Fictional exporter treasury and export control officers",
    "type":"internal-policy", "edition":"2026-12-15", "review":"pending-independent-specialist",
    "owner":"Licensed trade reviewer and ledger controller",
    "applicability":"One reviewed US to Singapore commercial hardware export line. One currency and unit basis.",
    "interpretation":"Apply every stipulated line ceiling to consumed, reserved and simultaneous demands. "
                     "Count shipment against its own reservation once. Never assume a return restores authority.",
    "exceptions":"No overage in the internal policy. Other treatment requires a new professional review. "
                 "No automatic application of destination-specific supporting documents.",
    "evidence":["export packets and role identity","grant and private mandate","independent ordered snapshot",
                "movement, timing, actual consumption and cancellation","separate quantity and USD license valuation"],
    "background":["15 CFR 748.4(e)","15 CFR 750.7(f)","15 CFR 750.11","15 CFR 758.4",
                  "15 CFR 30.6(b)(15)"],
    "effect":"Strict internal test only. Actual terms, valuation, amendments and legal scope require verification.",
}
CHOICES = {
    "shared": ("Two requests, one balance","兩筆需求，共用額度"),
    "alone": ("Only the larger request","只看較大一筆"),
    "quantity": ("One unit over","超過一台"),
    "value": ("One cent over","超過一美分"),
    "converted": ("A reservation becomes a shipment","預留數量轉為出貨"),
    "released": ("The unused reservation is canceled","撤銷未動用的預留量"),
    "returned": ("Goods returned, balance unchanged","已退貨，額度未回補"),
    "second-limit": ("A tighter internal mandate","公司額度較低"),
    "unconfirmed": ("A copied register entry","登錄紀錄僅有複本"),
    "unverified-value": ("Invoice only","只有發票金額"),
    "stale": ("Books need refreshing","登錄簿待更新"),
    "overlap": ("Both orders name the same unit","兩張訂單指定同一台設備"),
    "new-user": ("The compute user changes","算力使用者變更"),
    "restricted": ("No access to the end-use file","無權查閱最終用途檔案"),
    "denied": ("The license was refused","許可遭駁回"),
}


def _line(r):
    p=r["proposal"]
    orgs={e["id"]:e for e in r["entities"]}
    parties={role:wire.sha(orgs.get(p["roles"][role]))
             for role in ("seller","buyer","consignee","endUser","operator")}
    return dict(instrument=p["instrument"],product=p["product"],use=p["use"],route=p["route"],
                site=p["site"],parties=parties,unit="device",currency=p["currency"],
                classification=r["regulatory"]["eccn"])


def _batch_item(r):
    p=r["proposal"]
    return dict(move=p["shipment"],units=p["quantity"],cents=p["amountMinor"])


def example(name):
    """Generate two independent fictional orders. Never modifies supplied files."""
    from .library import case
    from .examples import document
    need(type(name) is str and name in CHOICES,"unknown export batch")
    initial=case("export")
    orders=[case({"denied":"denied","restricted":"restricted","new-user":"changed-user"}.get(name,"export"))]
    q=400
    if name in ("shared","overlap","quantity","value","converted","returned","released"):
        other=case("export")
        other["proposal"].update(id="CASE-second",shipment="MOVE-19",order="PO-801",invoice="INV-9",
                                 lot="LOT-09",quantity=1,amountMinor=500_000)
        other["terms"]["asset"]="INV-9"
        first=30900 if name=="overlap" else 30901
        other["custody"].update(serialFirst=first,serialLast=first)
        for event in other["custody"]["events"]:
            event.update(serialFirst=first,serialLast=first,lot="LOT-09",quantity=1,seal="SEAL-9")
        document(other)
        orders.append(other)
    def entry(i,move,kind,n,proof="independent"):
        day=f"2026-12-{1+i:02d}"
        return dict(id=f"EN-{i}",move=move,kind=kind,units=n,cents=500_000*n,day=day,known=day,proof=proof)
    entries=[entry(1,"MOVE-17","ship",q)]
    if name in ("converted","released"):
        entries=[entry(1,"MOVE-17","reserve",q),entry(2,"MOVE-17","ship",q-1)]
        if name=="released":
            entries.append(entry(3,"MOVE-17","cancel",1))
    if name=="returned":
        entries.append(entry(2,"MOVE-17","return",q))
    if name=="unconfirmed":
        entries[0]["proof"]="copied"
    limits=[dict(key="grant",units=1200,cents=600_000_000)]
    if name in ("value","overlap"):
        limits[0].update(units=1201,cents=600_499_999 if name=="value" else 600_500_000)
    if name=="quantity":
        limits[0]["cents"]=600_500_000
    if name=="second-limit":
        limits.append(dict(key="internal",units=1199,cents=650_000_000))
    return dict(version=VERSION, line=_line(initial), orders=orders, valuation="invoice-only"
                if name=="unverified-value" else "reviewed", unitReview="reviewed",
                holder="trade-control", examiner="independent-review", receipt="BOOK-13",
                schedule=dict(asOf=initial["asOf"],effective="2026-11-01",through="2026-12-31",
                              current=name!="stale",complete=True,limits=limits,
                              entries=entries,batch=[_batch_item(r) for r in orders]))


def _validate(data,register):
    wire.clean(data)
    need(len(wire.canonical(data))<=wire.MAX_BYTES, "batch too large")
    wire.exact(data,("version","line","orders","valuation","unitReview","holder","examiner","receipt","schedule"),
               "export batch")
    need(data["version"]==VERSION,"unknown batch version")
    wire.exact(register,("version","digest"),"external batch receipt")
    need(register["version"]=="holder-receipt/1" and type(register["digest"]) is str
         and re.fullmatch("[a-f0-9]{64}",register["digest"]) and
         compare_digest(register["digest"],wire.sha(data)), "holder receipt mismatch")
    for k in ("holder","examiner","receipt"):
        wire.token(data[k],k)
    need(data["valuation"] in ("reviewed","invoice-only","unknown")
         and data["unitReview"] in ("reviewed","unknown"),"unrecognized unit or value review")
    orders=data["orders"]
    need(type(orders) is list and 1<=len(orders)<=8,"one to eight orders")
    for r in orders:
        schema.validate(r)
        need(r["action"]=="export" and r["proposal"]["route"]==dict(leg="export",origin="US",destination="SG")
             and r["regulatory"] is not None, "outside this line profile")
    p=[r["proposal"] for r in orders]
    for key in ("id","shipment","order"):
        need(len({v[key] for v in p})==len(p), "one distinct request per order and movement")
    line=data["line"]
    wire.exact(line,_line(orders[0]).keys(),"grant scope")
    for k in ("instrument","product","site","use","classification"):
        wire.token(line[k],k)
    wire.exact(line["parties"],_line(orders[0])["parties"].keys(),"grant parties")
    need(all(type(v) is str and re.fullmatch("[0-9a-f]{64}",v) for v in line["parties"].values()),
         "invalid party reference")
    need(line["unit"]=="device" and line["currency"]=="USD" and
         line["route"]==dict(leg="export",origin="US",destination="SG"),"wrong line basis")
    s=data["schedule"]
    balance._checked(s)
    need(any(x["key"]=="grant" for x in s["limits"]),"grant missing")
    need(all(r["known"]<=s["asOf"] for r in s["entries"]),"submit the authorized cutoff snapshot only")
    need(all(r["asOf"]==r["actionDate"]==s["asOf"] for r in orders),"single current action date required")
    need([r["proposal"]["shipment"] for r in orders]==[r["move"] for r in s["batch"]],
         "unmatched batch rows")
    return orders,s


def review(data,register):
    orders,s=_validate(data,register)
    summaries=[]
    stops,questions=[],[]
    for review_key in ("unitReview","valuation"):
        if data[review_key]!="reviewed":
            questions.append(review_key)
    if data["holder"]==data["examiner"]:
        questions.append("independent-check")
    spans=[]
    for r,item in zip(orders,s["batch"],strict=True):
        current=engine.evaluate(r)
        prop=r["proposal"]
        ref=prop["shipment"]
        if _line(r)!=data["line"]:
            stops.append(ref+".scope")
        if item["units"]!=prop["quantity"]:
            stops.append(ref+".quantity")
        reg=r["regulatory"]
        for key,expected in (("licenseFrom",s["effective"]),("licenseThrough",s["through"])):
            if reg[key] is None:
                questions.append(ref+"."+key)
            elif reg[key]!=expected:
                stops.append(ref+"."+key)
        custody=r["custody"]
        if custody is None:
            questions.append(ref+".range")
        else:
            lo,hi=custody["serialFirst"],custody["serialLast"]
            for prior,start,end in spans:
                if start<=hi and lo<=end:
                    stops.append(prior+"."+ref+".serials")
            spans.append((ref,lo,hi))
        if current["handoff"]=="hold-proposal":
            stops.append(ref+".trade")
        elif current["handoff"]!="human-review":
            questions.append(ref+".trade")
        summaries.append(dict(move=ref,order=prop["order"],case=prop["id"],revision=prop["revision"],
             invoiceAmountMinor=prop["amountMinor"],allocatedValueMinor=item["cents"],
             handoff=current["handoff"],blocking=current["blocking"],open=current["open"],
             request=wire.sha(r),report=current["digest"]))
    calc=balance.check(s)
    stops.extend(calc["blocking"])
    questions.extend(calc["open"])
    route,permissions=kernel.route([dict(state="block" if stops else "open" if questions else "supported")],False)
    need(not any(permissions.values()),"unexpected grant")
    out=dict(version="export-batch-report/1",asOf=s["asOf"],policy=POLICY,line=data["line"],receipt=data["receipt"],
             orders=summaries,balance=calc,handoff=route,permissions=permissions,blocking=stops,open=questions,
             sourceReview=data["examiner"],valuation=data["valuation"],unitReview=data["unitReview"],
             holder=data["holder"],reservedByReview=False,
             internalOnly=True,legalConclusion=None,priorityAssigned=False,
             warning="Check the holder's live register immediately before a commitment. This comparison cannot reserve capacity.",
             reproducibility=dict(register=register["digest"],kernel=kernel.PIN,
                 merchant=wire.sha(engine.source_manifest()),files={f:sha256((Path(__file__).parent/f).read_bytes()).hexdigest()
                    for f in ("allocations.py","balance.py")}))
    return {**out,"digest":wire.sha(out)}
