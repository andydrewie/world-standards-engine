"""Same authorized institution, same source/ID and date. New files only."""
from joins import *

def corrected(case):
    b=build()
    po,wh=b["packets"]["po"],b["packets"]["inventory"]
    original=new(po,"account","DEN")
    original.update(recordedOn="2026-11-18",value=False)
    amended=deepcopy(original)
    amended.update(id="AMEND",source="REPORT-CORRECT",origin="CALL-2",
                   value=True,recordedOn="2026-11-19",supersedes=["DEN"])
    destination=wh if case=="reverse" else po
    destination["evidence"].extend((original,amended))
    if case!="simple":
        extra=deepcopy(original)
        if case=="fresh":
            extra.update(id="DEN2",source="NEWREPORT",origin="OTHER-RECHECK",
                         recordedOn="2026-11-20")
        if case=="private":
            extra["access"]="private"
        if case=="unavailable":
            amended["access"]="private"
        (po if case=="reverse" else wh)["evidence"].append(extra)
    return b

def grant(case):
    b=build()
    po,wh=b["packets"]["po"],b["packets"]["inventory"]
    private=deepcopy(examples.observation(po,"account"))
    private.update(id="SAME-GRANT",access="private")
    if case=="different":
        private["source"]="OTHER-INSTRUMENT"
    if case=="future":
        private["recordedOn"]="2026-11-21"
    if case=="opposite":
        private["value"]=False
    (po if case=="local" else wh)["evidence"].append(private)
    return b

def declaration(case):
    b=build()
    po=b["packets"]["po"]
    c=examples.observation(po,"account","claimant")
    c["value"]=False
    other=examples.observation(po,"account")
    if case=="none":
        po["evidence"].remove(other)
    if case=="private":
        other["access"]="private"
    if case=="wrong":
        other["scope"]["terms"]["account"]="DIFFERENT"
    if case=="future":
        other["recordedOn"]="2026-11-21"
    return b

def cases():
    for case in ("simple","same","reverse","fresh","private","unavailable"):
        yield "copy-"+case, corrected(case), "HR" if case in ("fresh","unavailable") else "RR"
    for case in ("local","other","opposite","different","future"):
        yield "grant-"+case, grant(case), "RR" if case in ("different","future") else "QR"
    for case in ("none","private","wrong","future","affirmative"):
        yield "declaration-"+case, declaration(case), "HR" if case=="affirmative" else "QR"

if __name__=="__main__":
    run(cases())
