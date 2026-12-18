"""Synthetic service warranties on a repeat order at an existing site."""
from . import principal_examples, service
from .wire import need

CASES = {
    "idle-right": ("An unused right for another customer","另一客戶有權但未使用"),
    "permitted": ("Both records agree","兩項均有獨立佐證"),
    "activity": ("Activity report alone","只有設備活動報告"),
    "use-only": ("Complete use review, missing rights","服務已查，權利待查"),
    "off-contract": ("Outside service despite exclusive terms","約定專屬，仍對外服務"),
    "gap": ("A missing day in the register","清冊少了一天"),
    "echo": ("The two checks share one source","兩次查核出自同一來源"),
    "amendment": ("A conflicting rights report","使用權紀錄有衝突"),
    "late": ("An expired review","覆核已到期"),
    "withheld": ("No access to the independent opinion","未獲准查閱獨立意見"),
    "premature": ("The period had not ended","出具時觀察期尚未結束"),
    "other-slice": ("The agreement names another slice","合約另指定其他容量"),
    "interested": ("The customer reviews its own right","客戶自行覆核使用權"),
    "separate": ("Evidence fits, the principal does not","佐證齊全，委託關係待處理"),
    "holder": ("The processor also appears in the ownership file","加工廠也出現在持股資料"),
}


def example(name):
    need(isinstance(name,str) and name in CASES, "unknown service case")
    p = principal_examples.example({"separate":"purchase","holder":"beneficiary"}.get(name,"cleared"))
    start, end = "2026-12-01", "2026-12-08"
    m = dict(pool="SLICE-8", user="customer", operator="operator", agreement="STUDY-9",
             site="CAMPUS-2",start=start,end=end)
    stamp = service.binding(m, p)
    rows = []

    def add(key, topic, role, since=start, until=end, *, value="confirmed",
            roots=None, expires="2026-12-31", known="2026-12-10", access="review"):
        rows.append({"id":key,"binding":stamp,"topic":topic,"role":role,
                     "issuer":m["operator"] if role=="operator" else "assurance-office",
                     "roots":roots or [f"{topic}-{role}-record"],"from":since,"through":until,
                     "finding":value,"known":known,"expires":expires,"access":access})

    # An aggregate observation for the earlier pool. The same statement can
    # accompany contradictory assignments and is never converted to a right.
    add("inventory","device","operator")
    if name not in ("activity","use-only"):
        add("grant","rights","operator")
        if name=="idle-right":
            add("unused","rights","reviewer","2026-12-02","2026-12-05",value="exception")
        elif name=="gap":
            add("first","rights","reviewer",until="2026-12-03")
            add("second","rights","reviewer",since="2026-12-05")
        else:
            add("counterpart","rights","reviewer",
                roots=["rights-operator-record"] if name=="echo" else None,
                expires="2026-12-14" if name=="late" else "2026-12-31",
                known=end if name=="premature" else "2026-12-10",
                access="private" if name=="withheld" else "review")
        if name=="amendment":
            add("amended","rights","operator","2026-12-04","2026-12-07",value="exception")
    if name=="interested":
        rows[-1]["issuer"]=m["user"]
    if name!="activity":
        add("delivery","service","operator")
        add("assurance","service","reviewer",value="exception" if name=="off-contract" else "confirmed")
    if name=="other-slice":
        m["pool"]="SLICE-7"
    return dict(version=service.VERSION, principal=p, mandate=m, attestations=rows)
