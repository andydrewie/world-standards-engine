"""Read the report as supplied with no evaluator internals."""
from pairs import assess,case,deepcopy,json,interface
import subprocess

def outputs():
    b=case()
    a=deepcopy(b)
    a["asOf"]="2026-12-14"
    v=next(x for x in a["evidence"] if x["link"]=="end-user" and x["role"]=="verifier")
    a["evidence"].append({**v,"id":"later-objection","source":"later-objection-src","value":False,"recordedOn":"2026-12-13"})
    yield "B5",assess(a,b)
    for priv in [True,False]:
        p=case()
        v=next(x for x in p["evidence"] if x["link"]=="end-user" and x["role"]=="verifier")
        c=next(x for x in p["evidence"] if x["link"]=="end-user" and x["role"]=="claimant")
        update={**v,"id":"new-review","source":"later-review-src","recordedOn":"2026-12-10","supersedes":[v["id"]]}
        if priv:update["access"]="private"
        else:
            v["value"]=False
            update["origin"]=c["origin"]
        p["evidence"].append(update)
        yield "B6" if priv else "B7",interface.run("evaluate",packet=json.dumps(p))
    a=case("advance")
    a["asOf"]="2026-12-16"
    b=deepcopy(a)
    b["proposal"]["revision"]+=1
    b["actionDate"]="2026-12-17"
    yield "B8",assess(a,b)

def verify():
    for k,r in outputs():
        p=subprocess.run(["node","research/commerce/consumer/check.mjs","-"],input=json.dumps(r).encode(),capture_output=True)
        now=r.get("current",r)
        print(json.dumps(dict(id=k,route=r["handoff"],current=now["handoff"],historical=r.get("unresolvedHistory"),
              holds=now["blocking"],implementation=now["reproducibility"]["implementationSha256"],
              digest=r["digest"],consumer=p.returncode,reason=p.stderr.decode().strip())),flush=True)

if __name__=="__main__":verify()
