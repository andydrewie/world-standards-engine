"""Regenerate the buyer decision history from a fictional manufacturing request."""
from pathlib import Path
import argparse
import json

from wse.decision import POLICY, assess, linked, record, reopen
from wse.records import ROOT, canonical, digest

OUTPUT = ROOT/"runs/decision"


def scenario():
    bid = dict(units=10000,price="100",unitCost="80",extraCost="2",premium="0",investment="10000",
               baseBps=4000,offerBps=4000,basis="Illustration only. No customer quote or estimated award probability.")
    return dict(profile="buyer",entity="Example Components (fictional)",site="All covered sites · TW-A and TW-B",
                object="Illustration RFQ 24 · housing assembly · global Apple production · FY2026",
                owner="Account lead · Lin (fictional)", date="2026-12-15",cutoff="2026-12-01",currency="USD",
                energy=dict(coveredKwh=1200000, qualifiedKwh=900000),bid=bid,records=[],
                cost=None,delayDays=None,dailyCost=None,exposure=None,lowBps=None,highBps=None)


def add(d,key,state,ref):
    event = record(dict(draft=d, key=key, state=state, ref="Fictional · "+ref, recorded=d["cutoff"]))
    return dict(d,records=d["records"]+[event["record"]])


def history():
    d = scenario()
    for key,ref in (("mandate","RFQ 24 §3"),("boundary","Energy allocation v1, all sites, row 12"),
                    ("power","Eligible supply schedule v1, row 5"),("progress","Facility plan validation 6")):
        d = add(d,key,"yes",ref)
    yield d
    # Same consumption. The supplier claims more qualifying electricity.
    d = dict(d,cutoff="2026-12-03",energy=dict(d["energy"],qualifiedKwh=1200000))
    yield d
    d = add(d,"power","yes","Eligible supply schedule v2, row 5")
    yield d
    d = dict(d, bid=dict(d["bid"],offerBps=5000))
    yield d
    d = dict(d, bid=dict(d["bid"],offerBps=4000,premium="5"))
    yield d
    d = add(dict(d,cutoff="2026-12-08"),"power","withdrawn","Supplier notice 17 withdraws schedule v2")
    yield d


def packet():
    """Reproduce the original decision/1.0 fixture without changing its identity."""
    revisions = [dict(draft=d, digest=assess(d)["digest"]) for d in history()]
    data = dict(version=POLICY["version"],example=True,history=revisions)
    return dict(**data,checksum=digest(canonical(data)))


def generate():
    legacy = packet()
    data = linked(legacy["history"], legacy["example"])
    trace = reopen(data)["results"]
    rows = [dict(revision=n, status=r["status"], gapKwh=r["energy"]["gapKwh"],
                 evidence={c["id"]:c["fit"] for c in r["checks"]}, offer=r["bid"],
                 disclosure=r["accountability"],executionAuthorized=r["executionAuthorized"],
                 digest=r["digest"]) for n,r in enumerate(trace,1)]
    return {"offer.json":legacy, "offer-v2.json":data, "offer-results.json":rows}


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--check",action="store_true")
    check=cli.parse_args().check
    for name,value in generate().items():
        path = OUTPUT/name
        rendered = json.dumps(value,ensure_ascii=False,indent=2)+"\n"
        if check:
            if path.read_text()!=rendered:
                raise SystemExit("Buyer review changed: "+name)
        else:
            path.write_text(rendered)
