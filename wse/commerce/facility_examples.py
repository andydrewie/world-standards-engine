"""Synthetic original records for a linked review. No user case is ever re-signed."""
from __future__ import annotations

from copy import deepcopy

from . import components, examples, facility
from .wire import need

CASES = {
    "balanced":("At the shared cash limit", "合併後恰好符合現金上限"),
    "overlap":("Two proposals spend the same headroom", "兩筆申請重複使用同一筆餘額"),
    "cent":("One cent over the shared floor", "合併後超出一美分"),
    "trapped":("An order and the goods share one recovery", "訂單與貨物僅有一筆回收來源"),
    "separate":("Two independently verified recoveries", "兩筆另經查驗的獨立回收來源"),
    "unknown":("Priority between the two loans is untested", "兩筆貸款的權利關係未釐清"),
    "other-claim":("Another lender files on the lot", "另一貸方就該批貨物主張權利"),
    "before":("18 Nov · Authority remains unresolved", "11 月 18 日｜許可問題未解"),
    "change":("19 Nov · Regulation, resale and credit", "11 月 19 日｜法規、轉售與授信"),
    "amendment":("A license arrives but collateral is still short", "取得許可，擔保仍不足"),
    "dispute":("A dispute affects the sale", "基礎買賣發生爭議"),
    "restrained":("The bank receives its own court direction", "銀行另收到法院指示"),
    "contingent":("The credit is outside the cash forecast", "信用狀未列入現金預測"),
    "late":("A favorable review arrives after the cutoff", "有利審查在截止日後才送達"),
    "cash-gap":("A missing cost estimate and a known cash breach", "缺少成本估計，但已確定現金不足"),
    "repriced":("Reissued documents for the smaller draw", "調降金額並重新取得文件"),
    "restored":("A new review and an alternative for stock", "重新審查並評估存貨替代方案"),
    "misfiled":("The warehouse holds a payment objection", "倉庫檔案內有收款異議"),
    "sale-objection":("The challenged sale also underpins the credit", "遭異議的合約也是信用狀覆核的依據"),
    "priority-gap":("Two security checks share a source", "兩份擔保權查核來自同一來源"),
    "acknowledged":("The responsible desk receives the correction", "承辦單位收到更正紀錄"),
    "unacknowledged":("The correction is still at the other desk", "更正紀錄仍在其他單位"),
    "bank-alert":("A bank alert in the shipping file", "出貨檔案內的銀行警訊"),
    "one-source":("Both checks came from the same ledger", "兩份查核來自同一本帳"),
    "same-net":("Same net count, different rejects", "淨數量相同，報廢數不同"),
}


def fixture(name):
    need(type(name) is str and name in CASES,"unknown facility test")
    shock=name in ("change","amendment","restrained","repriced","restored")
    unresolved=name in ("before","change","restrained")
    date_="2026-11-18" if name=="before" else "2026-11-19" if name in ("change","restrained") else "2026-11-20"
    packets={k:examples.base(k) for k in facility.ACTIONS}
    exp=packets["export"]
    if unresolved:
        exp["regulatory"].update(licenseMatches=False,licenseFrom=None,licenseThrough=None,licenseConditions=None)
    if shock:
        exp["finance"]["metrics"].update(resaleBps=2500,carryDays=120)
    for key,x in packets.items():
        x.update(asOf=date_,actionDate=date_,entities=deepcopy(exp["entities"]))
        x["terms"]["dispute"]=name in ("dispute","change","restrained")
        p=x["proposal"]
        p["revision"]=(1 if date_=="2026-11-18" else 2 if date_=="2026-11-19" else 3)
        p["route"]=exp["proposal"]["route"].copy()
        p["roles"]=exp["proposal"]["roles"].copy()
        if key!="export":
            p["roles"]["payer"]="bank"
        if key in facility.LINES:
            # Different proposed draws, not two invoices from two ultimate buyers.
            p["invoice"]="INV-W" if key=="inventory" else "INV-P"
            p["instrument"]="WH-4" if key=="inventory" else "PO-4"
            p["amountMinor"]=2_000_000 if key=="inventory" else {
                "overlap":2_000_000,"cent":1_500_001,"repriced":500_000,"restored":500_000,
            }.get(name,1_500_000)
            if name=="cash-gap":
                x["finance"].update(cashMinor=9_500_000, stressMinor=None)
            if name=="other-claim" and key=="inventory":
                x["terms"]["claims"]=[dict(id="CLAIM-31",creditor="other-bank",facility="L-2",
                    asset=p["lot"],amountMinor=2_000_000,state="filed",recordedOn=date_,
                    effective=date_,verified=True,source="statement-113")]
        if key=="credit":
            # The underlying order may be disputed. The response clock still runs.
            x["terms"].update(presentedOn="2026-11-17",expiry="2026-11-23",bankDeadline="2026-11-24",
                              faceMinor=4_000_000,injunction=name=="restrained")
        examples.document(x,issue=date_)
        if unresolved and key=="export":
            x["evidence"]=[r for r in x["evidence"] if r["link"]!="license"]
    relation={"unknown":"unknown","separate":"independent"}.get(name,"shared")
    reduced=shock or name=="trapped"
    pool=(dict(origin="net-proceeds",valueMinor=5_000_000,
               haircutBps=5000 if reduced else 1500,seniorMinor=0) if relation=="shared" else None)
    proof=dict(party="declarant",origin="credit-file",front="lawyer-search",verifier="lawyer",
               method="mandate-check",access="review",issued="2026-11-21" if name=="late" else date_,
               expires="2026-11-24",withdrawn=None,creditReserved=name!="contingent",stockScope=True,
               relation=relation,exitRight=name=="restored",
               warehouseRight="liquidation-proceeds",
               productionRight="insurance-escrow" if relation=="independent" else
                      None if relation=="unknown" else "liquidation-proceeds")
    if name in ("misfiled","bank-alert","sale-objection"):
        action,link,lane={"bank-alert":("credit","screening","export"),
                          "sale-objection":("credit","contract","inventory"),
                          "misfiled":("po","account","inventory")}[name]
        alert=deepcopy(examples.observation(packets[action],link))
        alert.update(id="objection-27",issuer="separate-checker",reviewer="independent-review",
                     source="objection-27-src",origin="dispatch-ledger",value=False)
        packets[lane]["evidence"].append(alert)
    if name in ("unacknowledged","acknowledged"):
        holder=packets["po"]
        objection=deepcopy(examples.observation(holder,"account"))
        objection.update(id="query-1",source="call-117",origin="recording-117",issuer="callback-team",
                         reviewer="reviewer-11",recordedOn="2026-11-18",value=False)
        amendment={**objection, "id":"correction-1","source":"call-132","origin":"recording-132",
                   "recordedOn":"2026-11-19","value":True,"supersedes":["query-1"]}
        packets["inventory"]["evidence"].extend([deepcopy(objection),deepcopy(amendment)])
        holder["evidence"].append(objection)
        if name=="acknowledged":
            holder["evidence"].append(amendment)
    if name in ("one-source","priority-gap"):
        # A third desk has the index that ties the two purportedly separate sources together.
        topic="account" if name=="one-source" else "priority"
        target=packets["po"]
        reviewer=examples.observation(target,topic)
        claimant=examples.observation(target,topic,"claimant")
        index=deepcopy(examples.observation(packets["export"],"contract"))
        index.update(id="register-91",source="transcript",issuer="compiler",
                     origin="recording",roots=[claimant["source"]])
        packets["export"]["evidence"].append(index)
        reviewer.update(source="production-call",roots=["transcript"])
    if name=="same-net":
        for action in ("inventory","po"):
            packets[action]["components"]=components.sample()
        for role in ("count","declaration"):
            obs=packets["po"]["components"]["lots"][1][role]
            obs["received"]+=1
            obs["rejected"]+=1
    proof["subject"]=facility.common_basis(packets,pool,proof)
    return {"version":facility.VERSION,"packets":packets,"pool":pool,"review":proof}
