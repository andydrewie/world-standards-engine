"""Plain synthetic paired inputs. No amendments to any deposited case."""
import json
from copy import deepcopy
from wse.commerce import interface

def case(n="export"):
    return interface.run("example",name=n)

def assess(a,b):
    return interface.run("compare",before=json.dumps(a),packet=json.dumps(b))

def pair(label,old,new,expected,focus=None):
    try:
        c=assess(old,new)
    except ValueError as err:
        print(json.dumps(dict(id=label,expected=expected,invalid=str(err))),flush=True)
        return
    a,b=c["previous"],c["current"]
    assert not any(c["permissions"].values()) and not any(a["permissions"].values()) and not any(b["permissions"].values())
    x=dict(id=label,expected=expected,route=c["handoff"],before=a["handoff"],now=b["handoff"],
           oldHolds=a["blocking"],newHolds=b["blocking"],history=c["unresolvedHistory"],newOpen=b["open"][:6],
           implementation=b["reproducibility"]["implementationSha256"],pairDigest=c["digest"])
    if focus:
        x["focus"]={k:("retained" if k in c["retainedSupport"] else "unchanged" if k in c["unchanged"] else
                      next((r for r in c["reconsidered"] if r["id"]==k),None)) for k in focus}
    print(json.dumps(x,ensure_ascii=False),flush=True)

def first():
    for i in range(1,10):
        b=case()
        a=deepcopy(b)
        a["asOf"]="2026-12-14"
        expected={3:"human-review",8:"seek-evidence"}.get(i,"hold-proposal")
        focus=[]
        ev=a["custody"]["events"][-1]
        if i in (1,2,9):
            if i==2:ev["serialLast"]+=1
            else:ev["seal"]="SEAL-91"
            if i==9:
                a,b=b,a
                a["asOf"]="2026-12-14"
                b["asOf"]="2026-12-15"
            focus=["custody","custody-chain"]
        if i==4:
            r=next(x for x in a["evidence"] if x["link"]=="end-user" and x["role"]=="verifier")
            a["evidence"].append({**r,"id":"later-objection","source":"later-objection-src","value":False,"recordedOn":"2026-12-13"})
            focus=["end-user"]
        if i==5:
            a["regulatory"]["ofacDirect"]=True
            focus=["screening","ofac.identity"]
        if i==6:
            a["regulatory"]["licenseDenied"]=True
            focus=["license","ear.permission"]
        if i==7:
            a["terms"]["directives"]=[{**case("directives")["terms"]["directives"][1],"action":"export"}]
            a["asOf"]=b["asOf"]
            focus=["policy-conflict"]
        if i==8:
            r=next(x for x in b["evidence"] if x["link"]=="end-user" and x["role"]=="verifier")
            r["origin"]=next(x["origin"] for x in b["evidence"] if x["link"]=="end-user" and x["role"]=="claimant")
            focus=["end-user"]
        pair("A"+str(i),a,b,expected,focus)

if __name__=="__main__":first()
