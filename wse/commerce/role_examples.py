"""Fictional authorized source extracts for the role review. No real list data."""
from . import examples, library, parties
from .wire import need, sha

CASES = {
    "order": ("Ten documented roles","十個角色均有查核紀錄"),
    "minority": ("The processor also owns one percent","這家加工廠也持股百分之一"),
    "tier": ("The processor is in a covered tier","加工廠位於須核對的持股層級"),
    "below": ("A different holding in the processor","加工廠的股權比重不同"),
    "address": ("The delivery address is the only clue","僅有送貨地址"),
    "processor": ("A processor has no separate review","加工廠未另行審查"),
    "alert": ("Credit reports a stop for that processor","授信部門通報加工廠須暫停"),
    "shared": ("The check repeats the processor’s own record","審查沿用工廠自己的說明"),
    "tenant": ("The access roster names a different user","權限名冊另列使用者"),
    "group": ("Separate billing and economic beneficiaries","帳單受方與受益方不同"),
    "new-site": ("The delivery site changes after screening","審查後更換交貨場址"),
    "future": ("The objection is received tomorrow","異議隔天才收到"),
    "correction": ("An independent check is still disputed","已有獨立查核，仍有異議"),
    "expired": ("A valid role file and an expired license","角色清楚，但許可已過期"),
}

# Parties outside the order's ten merchant fields are separate assertions.
MORE = {
    "invoice.billTo": ("reseller","BILL-SG"),
    "move.deliverTo": ("intake","WH-SG"),
    "work.processor": ("package","LINE-US"),
    "benefit.recipient": ("customer","COST-SG"),
}


def owner_file(m, participant, stake=None):
    """Separate simulated snapshots. No real designation or party is involved."""
    owner = participant if stake is None else "minority-fund"
    stakes = [{"owner":participant,"entity":"customer","bps":100},
              {"owner":"owner","entity":"customer","bps":9900}]
    if stake is not None:
        m["entities"].extend(dict(id=alias,kind="organization",label="Fictional "+alias,
                                  group="G-"+alias,country="US") for alias in (owner,"unrelated"))
        stakes.extend([{"owner":owner,"entity":participant,"bps":stake},
                       {"owner":"unrelated","entity":participant,"bps":10000-stake}])
    m["regulatory"]["ownership"]=dict(target="customer",complete=True,blocked=[owner],stakes=stakes)
    examples.document(m,issue="2026-12-02")


def fixture(name):
    need(type(name) is str and name in CASES,"unknown role example")
    m=library.case("expired" if name=="expired" else "export")
    for ident,label,country in (("package","Clay Assembly","US"),
                                ("intake","Fern Logistics","SG")):
        m["entities"].append(dict(id=ident,kind="organization",label=label,
                                 group="G-"+ident,country=country))
    if name in ("minority","tier","below"):
        owner_file(m, "package", {"tier":5000, "below":4999}.get(name))
    records={e["id"]:sha(e) for e in m["entities"]}
    p=m["proposal"]
    fields=[]
    reviews=[]
    period={"from":"2026-12-01","through":"2026-12-31"}
    for key,(bind,*_) in parties.FIELDS.items():
        if bind:
            party=p["roles"][bind]
            site="NODE-"+party
        else:
            party,site=MORE[key]
        if key=="account.user" and name=="tenant":
            party="owner"
        if key=="invoice.billTo" and name=="group":
            party="buyer"
        if key=="benefit.recipient" and name=="group":
            party="owner"
        if key=="move.deliverTo" and name=="address":
            party=None
        row=dict(id="field-"+key,field=key,known="2026-12-01",scope=sha(p),
                 origin="source-"+key,party=party,identity=records.get(party),site=site,**period)
        fields.append(row)
        if not party or key=="work.processor" and name=="processor":
            continue
        reviews.append(dict(id="opinion-"+key,target=row["id"],binding=sha(row),
                           known="2026-12-02",origin="validation-"+key,
                           reviewer="desk-"+key,result="clear",**period))
        if key=="move.deliverTo" and name=="new-site":
            row["site"]="WH-SG-2"
        if key=="work.processor":
            if name=="shared":
                reviews[-1]["origin"]=row["origin"]
            if name in ("alert","future","correction"):
                reviews.append(dict(id="credit-objection",target=row["id"],binding=sha(row),
                                   known="2026-12-16" if name=="future" else "2026-12-15",
                                   origin="credit-control",reviewer="credit-officer",
                                   result="question" if name=="correction" else "stop",**period))
    return dict(version=parties.VERSION,merchant=m,fields=fields,reviews=reviews)
