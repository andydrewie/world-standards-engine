"""Synthetic commitments and independently attested operational statements."""
from . import borrowing, draw, draw_examples
from .wire import need

CASES={
    "partial": ("No ordinary amount fits", "沒有符合一般條件的金額"),
    "unconfirmed": ("Second acceptance unknown", "第二批是否驗收尚未查明"),
    "consent": ("Agreement to this smaller request", "同意本次較小金額"),
    "remainder": ("Entire smaller balance", "申請全部剩餘承諾額"),
    "cent": ("One cent remains undrawn", "仍留一美分未動用"),
    "complete": ("Both clusters accepted", "兩組叢集均已驗收"),
    "not-yet": ("Late knowledge of timely agreement", "事後得知已及時同意"),
    "clock": ("Delivered one minute late", "送件晚一分鐘"),
    "exact": ("Delivered at noon", "正午送達"),
    "contrary": ("Evidence conflicts with the certificate", "佐證與保險證明抵觸"),
    **{k:v for k,v in draw_examples.CASES.items() if k!="partial"},
}


def example(name):
    need(type(name) is str and name in CASES,"unknown borrowing exercise")
    base=draw_examples.example(name if name in draw_examples.CASES else "partial")
    withdrawn=base["drawn"]
    if name=="unconfirmed":
        base["evidence"]=[r for r in base["evidence"] if r["field"]!="acceptance.B"]
    if name=="complete":
        next(r for r in base["evidence"] if r["field"]=="acceptance.B")["state"]="yes"
        base["amountMinor"]=borrowing.FLOOR
    if name=="contrary":
        base["evidence"].append(dict(base["evidence"][0],field="coverage",state="no",id="COVERAGE"))
    if name=="not-yet":
        base["asOf"]="2026-06-12"
    binding=borrowing.scope(base)
    status=dict(remaining=200_000_000,headroom=200_000_000,received="2026-05-27T11:45",
                lesser=withdrawn or name not in ("partial","remainder","cent","complete","unconfirmed"))
    if name in ("remainder","cent"):
        status["remaining"]=90_000_000+(1 if name=="cent" else 0)
    if name in ("clock","exact"):
        status["received"]="2026-05-27T12:"+("01" if name=="clock" else "00")
    records=[dict(id="file-"+key,kind=key,value=value,known=(
        "2026-06-12" if key=="lesser" and name=="not-yet" else draw.DAY),access="review",binding=binding)
        for key,value in status.items()]
    return dict(version=borrowing.VERSION,draw=base,statements=records)
