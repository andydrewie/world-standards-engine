from wse.commerce import library,engine,examples
from copy import deepcopy

def compare(a,b):
    r=engine.compare(a,b)
    print(r["previous"]["blocking"], r["current"]["handoff"], r["handoff"], r["unresolvedHistory"],r["current"]["calculations"]["reserveCeilingMinor"])

for basis in ("committed","forecast"):
    a=library.case("advance")
    a["finance"]["ladder"]=[dict(id="rent",on="2026-12-16",recordedOn="2026-12-14",kind="outflow",basis=basis,amountMinor=700000,source="landlord")]
    examples.document(a,issue=a["asOf"])
    b=library.case("advance")
    print("drop before due",basis)
    compare(a,b)
    for p in [a,b]:
        p['actionDate']='2026-12-19'
    b["asOf"]="2026-12-17"
    print("drop after due",basis)
    compare(a,b)
    c=deepcopy(a)
    c['asOf']=b['asOf']
    print("keep past-due",basis)
    compare(a,c)
