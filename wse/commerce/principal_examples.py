"""Invented bases and simulated, separately stipulated export counsel readings."""
from . import examples, principal, role_examples
from .wire import need, sha

CASES = {
    "missing": ("Identity alone", "僅確認身分"),
    "beneficiary": ("Check a beneficiary named in the ownership file", "另查持股資料中的經濟受益方"),
    "cleared": ("40% with three reviews", "40%，三項均已覆核"),
    "half": ("50% and an unresolved question", "50%，仍有疑問"),
    "purchase": ("Same 40%, a purchaser finding", "同為 40%，新增採購方意見"),
    "primary": ("60% and a counsel finding", "60%，法務確認關係"),
    "restricted": ("One opinion withheld", "一份意見未授權查閱"),
    "tomorrow": ("New evidence tomorrow", "明天才收到意見"),
    "received": ("Evidence received", "已收到意見"),
    "recurring": ("Different service period", "服務期變更"),
    "unknown": ("Unconfirmed allocation", "算力分配尚待查核"),
}


def _base():
    # Reconstruct the negative control from the independent gap review.
    role=role_examples.fixture("order")
    m=role["merchant"]
    m["asOf"]="2026-12-14"
    m["entities"].append(dict(id="resource-client",kind="organization",label="Fictional compute client",
                              country="CN",group="G-C"))
    p=m["proposal"]
    p["route"]["destination"]="JP"
    p["use"]="data-center"
    for e in m["entities"]:
        if e["country"]=="SG":
            e["country"]="JP"
    identities={e["id"]:sha(e) for e in m["entities"]}
    m["regulatory"].update(destination="JP",userHQ="JP",parentHQ="JP",consigneeHQ="JP",consigneeParentHQ="JP",
        dataCenter=True,groupAccess=True,aggregateTPP=12_000_000,licenseMatches=False,licenseFrom=None,
        licenseThrough=None,licenseConditions=None)
    examples.document(m,issue="2026-12-02")
    for row in role["fields"]:
        if row["field"]=="benefit.recipient":
            row.update(party="resource-client",site="CLIENT-A")
        row.update(identity=identities[row["party"]],scope=sha(p),site=row["site"].replace("-SG","-JP"))
        for opinion in role["reviews"]:
            if opinion["target"]==row["id"]:
                opinion["binding"]=sha(row)
    return role


def example(name):
    need(type(name) is str and name in CASES,"unknown principal exercise")
    role=_base()
    if name=="beneficiary":
        role_examples.owner_file(role["merchant"],"resource-client")
    if name=="received":
        role["merchant"]["asOf"]="2026-12-15"
    use=dict(site="CAMPUS-2",agreement="STUDY-9",periodFrom="2026-12-01",periodThrough="2027-03-31",
             shareBps={"primary":6000,"half":5000,"unknown":None}.get(name,4000),source="aggregate-review")
    binding=sha(principal.context(role,use))
    rows=[]
    if name!="missing":
        for topic in principal.TOPICS:
            row=dict(id="opinion-"+topic,topic=topic,finding="excluded",origin="independent-"+topic,
                     reviewer="export-counsel",source="mandate-"+topic,binding=binding,access="review",
                     known="2026-12-12",**{"from":"2026-12-11","through":"2026-12-31"})
            if topic=="purchaser" and name=="purchase":
                row["finding"]="covered"
            if topic=="remote":
                if name=="primary":
                    row["finding"]="covered"
                if name=="restricted":
                    row["access"]="private"
                if name=="half":
                    row["finding"]="uncertain"
                if name in ("tomorrow","received"):
                    rows.append(dict(row,id="objection",known="2026-12-15",finding="covered",
                                     origin="independent-recheck",source="amended-mandate"))
            rows.append(row)
    if name=="recurring":
        use["periodThrough"]="2027-04-30"
    return dict(version=principal.VERSION,roles=role,allocation=use,opinions=rows)
