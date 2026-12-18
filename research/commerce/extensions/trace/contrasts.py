from ownership import owner_graph,document,pair,deepcopy

if __name__=="__main__":
    for i in range(1,7):
        owner="depot" if i==6 else "affiliate"
        a=owner_graph(owner,i!=4)
        if i in (2,5):
            graph=a["regulatory"]["ownership"]["stakes"]
            graph[1]["bps"]=5000 if i==2 else 4999
            graph[0]["bps"]=10000-graph[1]["bps"]
            document(a,["ownership","screening","license"])
        b=deepcopy(a)
        b["asOf"]="2026-12-15"
        if i in (3,4,6):
            b["proposal"]["roles"]["payer"]=owner
            b["proposal"]["revision"]+=1
        expected={1:"human-review",4:"seek-evidence",5:"human-review"}.get(i,"hold-proposal")
        pair("C"+str(i),a,b,expected,["filing-scope","screening","ofac.ownership"])
