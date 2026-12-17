"""Render what the terminal shows for four change reports. No new cases."""
from ownership import owner_graph,deepcopy
from pairs import assess,case
from wse.commerce.terminal import brief
for k in ("A1","A4","B1","B4"):
    a=owner_graph() if k=="B1" else owner_graph("depot",True) if k=="B4" else case()
    a["asOf"]="2026-12-14"
    b=deepcopy(a)
    b["asOf"]="2026-12-15"
    if k=="A1":a["custody"]["events"][-1]["seal"]="SEAL-91"
    if k=="A4":
        r=next(x for x in a["evidence"] if x["link"]=="end-user" and x["role"]=="verifier")
        a["evidence"].append({**r,"id":"later-objection","source":"later-objection-src","value":False,"recordedOn":"2026-12-13"})
    if k=="B1":
        found=next(e for e in b["entities"] if e["id"]=="affiliate")
        found.update(label="New Firm",country="CN",group="G-NEW")
    r=assess(a,b)
    print(k,r["digest"])
    for lang in ("en","zh"):print(*brief("compare",r,lang),sep="\n")
