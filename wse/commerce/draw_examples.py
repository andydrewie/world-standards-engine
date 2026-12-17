"""Invented desk cases. Amounts and dates describe no real loan or equipment."""
from .draw import DAY, VERSION, DIRECT, COMMON
from .wire import need

CASES = {
    "partial": ("Only one cluster was accepted", "只有一組叢集通過驗收"),
    "excess": ("One cent over the limit", "超出上限一美分"),
    "unread": ("Second record unavailable", "無權查看第二份資料"),
    "lien": ("Separate lien check", "擔保順位須另查"),
    "power": ("Ordinary route, power unconfirmed", "一般程序尚未確認供電"),
    "insurance": ("Missing insurance evidence", "缺少保險文件"),
    "conflict": ("Acceptance disputed later", "事後對驗收提出異議"),
    "due": ("The first deadline rolls forward", "第一個期限順延"),
    "missing": ("Rack list still has time", "機櫃序號尚未到期"),
    "confirmed": ("Timely, learned later", "按時送達，事後才得知"),
    "late": ("Receipt one day late", "收件遲了一天"),
    "ordinary": ("Complete ordinary record", "一般程序資料齊備"),
}


def example(name):
    need(type(name) is str and name in CASES,"unknown draw")
    cutoffs = {"due":"2026-07-06","missing":"2026-07-07","late":"2026-07-08",
               "confirmed":"2026-08-03","conflict":"2026-06-10","ordinary":"2026-08-04"}
    ordinary = name in ("power","ordinary")
    rows = []

    def entry(field, state="yes", happened=DAY, known=None, access="review"):
        rows.append(dict(id="F"+str(len(rows)+1), field=field, state=state,
                         happened=happened, known=known or happened, access=access))

    for key in COMMON:
        if not (key=="insurance-file" and name=="insurance"):
            entry(key)
    if ordinary:
        for field in DIRECT:
            if not (name=="power" and field=="power"):
                entry(field)
    else:
        entry("testing-certificate")
        entry("acceptance.A")
        entry("acceptance.B","no",access="private" if name=="unread" else "review")
        if name=="conflict":
            entry("acceptance.A","no",known="2026-06-10")
    if name in ("due","missing","late","confirmed"):
        entry("completion",happened="2026-07-02")
    if name=="late":
        entry("report",happened="2026-07-07")
    if name=="confirmed":
        entry("report",happened="2026-07-06",known="2026-07-08")
        entry("rack",happened="2026-08-03")
    if name=="ordinary":
        entry("rack",happened="2026-08-04")
    amount = (144_000_000 if ordinary else 90_000_000 + (1 if name in ("excess","unread") else 0))
    return dict(version=VERSION, asOf=cutoffs.get(name,DAY), route="ordinary" if ordinary else "accepted",
                title="tax-holder" if name=="lien" else "credit-party",amountMinor=amount,
                clusters=[dict(id="A",priceMinor=100_000_000),dict(id="B",priceMinor=60_000_000)],
                drawn=name in ("due","missing","late","confirmed","ordinary"),evidence=rows)
