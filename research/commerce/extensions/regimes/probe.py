"""Local tests using synthetic files, without touching repository cases."""
from copy import deepcopy
from wse.commerce import examples as e, engine, profile
from hashlib import sha256
import json

DAY='2026-12-15'

def run(name, old, preserve, mutation):
    new=deepcopy(old)
    new["proposal"]["revision"]+=1
    mutation(new)
    specs=profile.required("export")
    changed={k for k in specs if profile.relationship(old,specs[k])!=profile.relationship(new,specs[k])}
    if preserve in changed:
        print(name,preserve,"already covered")
        return
    e.document(new,keys=changed,issue=DAY)
    before=engine.evaluate(old)
    after=engine.evaluate(new)
    evidence=lambda x:[r for r in x["evidence"] if r["link"]==preserve]
    assert evidence(old)==evidence(new)
    assert not any(after['permissions'].values())
    print(name,preserve,sorted(changed),before['handoff'],after['handoff'],after['open'],after['blocking'])
    if after['handoff']=='human-review':
        print([(r['id'],r['state'],r['basisSha256']==next(q['basisSha256'] for q in before['checks'] if q['id']==r['id'])) for r in after['checks'] if r['id'] in ('ear.rs','ear.gp10','ear.list','ear.cloud','ear.notice','ofac.identity','ofac.ownership',preserve)])

def build(**r):
    x=e.base("export")
    x['regulatory'].update(r)
    x['proposal']['route']['destination']=x['regulatory']['destination']
    return e.document(x,issue=DAY)
def product(x):
    x["proposal"]["product"]="AC-9"
    for event in x['custody']['events']:
        event['product']="AC-9"
def use(x):
    x["proposal"]["use"]="commercial-render"
def buyer(x):
    x["proposal"]["roles"]["payer"]="bank"
def cloud(x):
    x['regulatory'].update(dataCenter=True,aggregateTPP=12_000_001,groupAccess=True)
    x["proposal"]["use"]="commercial-cloud"
def amount(x):
    x["proposal"]["amountMinor"]=31_000_000
def origin(x):
    x["regulatory"].update(leg="reexport",origin="TW")
    x["proposal"]["route"].update(leg="reexport",origin="TW")
def shipment(x):
    x["proposal"]["shipment"]="MOVE-25"
if __name__=='__main__':
    for fn in (product,use,cloud,amount):
        run(fn.__name__,build(ofacDirect=True,ofacAuthorization=True),'screening',fn)
    for fn in (buyer,amount):
        run(fn.__name__,build(listedRestriction=True),'license',fn)
    for fn in (origin,shipment):
        run(fn.__name__,build(destination='JP',licenseMatches=False,licenseFrom=None,licenseThrough=None,licenseConditions=None),'end-use',fn)
