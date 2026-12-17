"""Direct and mediated raw-material source references for the same approved operating period."""
from joins import *
from wse.commerce import operations

def stream(lane,mode):
    b=build()
    for p in b["packets"].values():
        p.update(asOf=operations.DAY,actionDate=operations.DAY)
        if p["action"]=="credit":
            p["terms"].update(presentedOn="2026-12-12",expiry="2026-12-19",bankDeadline="2026-12-17")
        examples.document(p,issue=operations.DAY)
        for r in p["evidence"]:
            for field in ("source","origin","id"):
                r[field] = p["action"] + "-" + r[field]
    b["review"].update(issued=operations.DAY,expires="2026-12-31")
    po=b["packets"]["po"]
    po["components"]=components.sample()
    stack=po["components"]["lots"][1]
    stack["count"]["roots"]=["OBS-MATERIALS"]
    stack["declaration"]["roots"]=[{"raw":"RAW-MATERIALS","simple":"MATERIALS","other":"MATERIALS-2"}[mode]]
    b["packets"][lane]["operations"]=operations.example()
    return b

def cases():
    for lane in ("po","inventory"):
        for mode in ("raw","simple","other"):
            yield lane+"-"+mode,stream(lane,mode),"QR" if mode!="other" else "RR"

if __name__=="__main__":
    run(cases())
