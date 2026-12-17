"""Conditioning of the reviewed security ceiling under matched denial and dependency."""
from joins import *

def trial(target,key,location,mode):
    b=build()
    doc=b["packets"][target]
    file=b["packets"][location]
    if mode=="objection":
        v=new(doc,key,"DOUBT")
        v["value"]=False
        file["evidence"].append(v)
    else:
        v=new(file,"contract","REG")
        v["roots"]=[examples.observation(doc,key,"claimant")["source"]]
        examples.observation(doc,key)["roots"]=[v["source"]]
        file["evidence"].append(v)
    return b

def cases():
    for target,key in (("inventory","priority"),("po","priority"),("inventory","custody"),
                       ("inventory","warehouse"),("po","purchase"),("po","account")):
        for location in (target, "po" if target=="inventory" else "inventory"):
            for mode in ("objection","correlation"):
                if mode=="objection" and key in ("warehouse","purchase"):
                    continue
                b=trial(target,key,location,mode)
                expected=3500000 if key=="account" else None
                row=assess(b)
                print(json.dumps(dict(case=".".join((target,key,location,mode)),
                                      expected=expected,actual=row["maximum"],result=row),sort_keys=True),flush=True)
if __name__=="__main__":
    cases()
