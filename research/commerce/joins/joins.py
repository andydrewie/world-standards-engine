"""Read current local evaluator. Construct dated fictional packets. No calls beyond the repository."""
from copy import deepcopy
from pathlib import Path
import json,sys
from hashlib import sha256

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from wse.commerce import facility,facility_examples,examples,schema,components
from wse.commerce.wire import sha

def build():
    b=facility_examples.fixture("balanced")
    for lane,p in b["packets"].items():
        for r in p["evidence"]:
            for field in ("source","id","origin"):
                r[field] = lane + "-" + r[field]
    return b

def new(p,key,label):
    r=deepcopy(examples.observation(p,key))
    r.update(id=label,issuer=label+"-examiner",source=label+"-report",
             origin=label+"-instrument",reviewer=label+"-countersign")
    return r

def sign(b):
    b["review"]["subject"]=facility.common_basis(b["packets"],b["pool"],b["review"])
    for p in b["packets"].values():
        schema.validate(p)
    return b

def assess(b):
    r=facility.review(sign(b))
    bank=r["independentInstrument"]
    shared=r["jointReview"]["commonEvidence"]
    return dict(input=sha(b),out=r["digest"],funding=r["proposedFundingHandoff"],
            bank=bank["handoff"],deadline=bank["responseDeadline"],urgent=bank["urgent"],
            issues=shared["issues"],sale=r["tests"]["sale-status"],reserve=r["tests"]["credit-reserve"],
            maximum=r["allocation"]["maximum"],review=r["reviewState"],
            localFindings={k:{f:v[f] for f in ("open","blocking")} for k,v in r["components"].items() if v["open"] or v["blocking"]})

def move_dissent(key,lane):
    b=build()
    claim=new(b["packets"]["credit"],key,"CONTRA")
    claim["value"]=False
    b["packets"][lane]["evidence"].append(claim)
    return b

def bridge(key,lane,mode="direct"):
    b=build()
    credit=b["packets"]["credit"]
    linked=new(b["packets"][lane],"identity","DERIV")
    claim=examples.observation(credit,key,"claimant")
    verified=examples.observation(credit,key)
    if mode=="downstream":
        linked["roots"]=[claim["source"],verified["source"]]
    else:
        linked["roots"]=[claim["source"]]
        verified["roots"]=[linked["source"]]
    if mode=="private":
        linked["access"]="private"
    if mode=="late":
        linked["recordedOn"]="2026-11-21"
    b["packets"][lane]["evidence"].append(linked)
    return b

def cases():
    yield "clear",build(),"RR"
    for key in ("contract","screening"):
        for lane in ("credit","inventory"):
            yield "denial-"+key+"-in-"+lane, move_dissent(key,lane), "HH" if key=="contract" else "RH"
    for key in ("undertaking","contract","presentation"):
        for lane in ("credit","inventory"):
            yield "parent-"+key+"-in-"+lane, bridge(key,lane), "QQ" if key!="presentation" else "RQ"
    for mode in ("downstream","private","late"):
        yield "parent-"+mode, bridge("undertaking","inventory",mode), "RR"

def run(items):
    routes={"hold-proposal":"H","seek-evidence":"Q","human-review":"R"}
    print(json.dumps(dict(sources={k:sha256((ROOT/"wse/commerce"/(k+".py")).read_bytes()).hexdigest()
                  for k in ("facility","reconciliation","evidence","components","engine","profile","operations")}),sort_keys=True))
    for name,b,want in items:
        r=assess(b)
        print(json.dumps(dict(case=name,expected=want,actual=routes[r["funding"]]+routes[r["bank"]],result=r),sort_keys=True),flush=True)
if __name__=="__main__":
    run(cases())
