"""Deterministic order comparison over the same two fictional applications.

This used to require loading all applications simultaneously. Compare both
serial histories, the individual answers, and an illustrative priority choice.
Applications compete for the same room. Their priority is outside the model.
"""
from pathlib import Path
from tempfile import TemporaryDirectory

from . import allocations, pending, wire

CASES={
    "shared": ("One unit short","欠一台"),
    "released": ("One prior unit released","前次撤銷一台預留"),
    "quantity": ("Only quantity binds","只有數量超限"),
    "value": ("One cent short","差一美分"),
    "returned": ("A return restores nothing","退貨未回補額度"),
    "overlap": ("The serial overlaps","序號重疊"),
    "copied": ("One source still open","其中一筆缺佐證"),
    "duplicate": ("A second submission for the same goods","同一批貨再次送件"),
}
PAYOFFS={
    "routine":dict(A=2_000_000,B=150_000),
    "outage":dict(A=2_000_000,B=5_000_000),
}


def example(name):
    wire.need(type(name) is str and name in CASES,"unknown pending case")
    opening=allocations.example("shared" if name in ("copied","duplicate") else name)
    packets=[]
    for i,key in enumerate(("A","B")):
        index=0 if name=="duplicate" else i
        schedule=opening["schedule"]
        packet=dict(opening, orders=[opening["orders"][index]],
                    schedule=dict(schedule,batch=[schedule["batch"][index]]))
        if name=="copied" and i==0:
            packet["valuation"]="unknown"
        receipt=dict(version="holder-receipt/1",digest=wire.sha(packet))
        packets.append(dict(key=key,packet=packet,receipt=receipt))
    return packets


def compare(name):
    items=example(name)
    # These are independent runs, each using the same manifest and cutoff.
    paths=[]
    anchors=set()
    with TemporaryDirectory(prefix="wse-review-") as folder:
        for order in (items,items[::-1]):
            label="".join(i["key"] for i in order)
            db=Path(folder)/(label+".sqlite3")
            anchor=pending.create(db,items)
            anchors.add(anchor)
            first=pending.submit(db,anchor,order[0])
            second=pending.submit(db,anchor,order[1])
            repeated=pending.submit(db,anchor,order[0])
            record=pending.audit(db,anchor,expected_head=second["digest"])
            wire.need(first==repeated and record["entries"]==[first,second],"queue replay mismatch")
            admitted=[v["key"] for v in record["entries"] if v["admittedForReview"]]
            paths.append(dict(order=label,admitted=admitted,entries=record["entries"],
                              pending=record["pending"],head=record["head"],retryChanged=False))
    wire.need(len(anchors)==1,"different opening")
    schedule=items[0]["packet"]["schedule"]
    # Both original reports are each desk's first look at the same opening.
    selected=[p["entries"][0] for p in paths]
    stale={k:sum(r["debit"][k] for r in selected) for k in pending.EMPTY}
    limits=[dict(key=lim["key"],before=lim["available"],excess={
        k:max(0,stale[k]-lim["available"][k]) for k in pending.EMPTY})
        for lim in selected[0]["limits"]]
    pricing=[]
    # A duplicate is one economic opportunity and cannot earn two margins.
    if name not in ("duplicate","overlap","copied"):
        for key,margin in PAYOFFS.items():
            nets={p["order"]:sum(margin[k] for k in p["admitted"]) for p in paths}
            best=max(nets.values())
            pricing.append(dict(assumption=key,netBenefitMinor=margin,byOrderMinor=nets,
                                shortfallMinor={k:best-v for k,v in nets.items()}))
    out=dict(version="pending-comparison/1",example=name,anchor=next(iter(anchors)),
             policy=pending.POLICY,currency="USD",asOf=schedule["asOf"],serial=paths,
             stale=dict(isolated=[v["individualHandoff"] for v in selected],sum=stale,limits=limits),
             sensitivity=pricing,operationalReservation=False,selection=None,permissions=dict(pending.RIGHTS),
             limits=["Synthetic pending files only. No priority is assigned.",
                     "Benefits in minor units are invented, incremental, certain and additive for distinct orders.",
                     "The price of a displaced opportunity requires its own evidence.",
                     "The arithmetic relies on independent grant and valuation checks."])
    return wire.clean(dict(out,digest=wire.sha(out)))
