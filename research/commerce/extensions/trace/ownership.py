from pairs import pair,case,deepcopy
from wse.commerce.examples import document

def owner_graph(owner="affiliate",blocked=False):
    a=case()
    a["asOf"]="2026-12-14"
    x=a["regulatory"]["ownership"]
    x["stakes"][0]["bps"]=7000
    x["stakes"].append({"owner":owner,"entity":"customer","bps":3000})
    if blocked:x["blocked"].append(owner)
    document(a,["ownership","screening","license"])
    return a

if __name__=="__main__":
    for i,target in enumerate(["affiliate","owner","other-bank","depot"],1):
        a=owner_graph() if i!=4 else owner_graph("depot",True)
        b=deepcopy(a)
        b["asOf"]="2026-12-15"
        if i!=4:
            old=next(e for e in b["entities"] if e["id"]==target)
            old.update(label="New Firm",country="CN",group="G-NEW")
        pair("B"+str(i),a,b,"human-review" if i==3 else "seek-evidence" if i!=4 else "investigate",
             ["ownership","screening","license","ofac.ownership","ofac.identity","custody"])
