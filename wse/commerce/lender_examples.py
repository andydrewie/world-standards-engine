"""One synthetic loan file, with minute-stamped variants for matched comparisons."""
from . import borrowing_examples, draw, lender
from .wire import need

MINUTES = ("09:29","09:30","09:35","11:29","11:30","11:55","11:59","12:00","12:01","12:14","12:15","12:44",
           "12:45","12:59","13:00","13:01","13:09","13:10","17:00")

CASES = {
    "timely": ("Evidence at 11:30", "11:30 收到資料"),
    "early": ("An early wire", "提早匯款"),
    "same": ("Notice at the wire minute", "異議和匯款在同一分鐘"),
    "late": ("Evidence after the wire", "匯款後才收到"),
    "undated": ("Day only", "只有日期"),
    "private": ("Withheld objection", "異議未授權查閱"),
    "whole": ("Exact remainder", "申請全部餘額"),
    "gap": ("One cent above the balance", "超出餘額一美分"),
    "register": ("Stale statement", "舊餘額尚未更新"),
    "lesser": ("Amount agreed separately", "另行同意金額"),
    "invalid": ("Check notice", "核對通知期間"),
    "unseen": ("No settlement record", "未取得匯款紀錄"),
    "minute-before": ("One minute before", "早一分鐘"),
    "minute-after": ("One minute after", "晚一分鐘"),
}


def example(name, at="12:45"):
    need(type(name) is str and name in CASES, "unknown funding comparison")
    lender.minute(at)
    issue = name in ("timely", "early", "same", "late", "undated", "private", "minute-before", "minute-after")
    request = borrowing_examples.example("consent" if name == "lesser" else "remainder")
    remaining = next(r for r in request["statements"] if r["kind"]=="remaining")
    opening = 190_000_000
    if name == "gap":
        remaining["value"] -= 1
        opening -= 1
    if name == "register":
        remaining["value"] = opening
    if name == "lesser":
        opening = 300_000_000
    reg = dict(openingMinor=opening,cutMinor=100_000_000,notice="2026-05-29" if name=="invalid" else "2026-05-28",
               effective="2026-06-03",minute="09:35",access="review")
    rows = request["draw"]["evidence"]
    times = [dict(id=r["id"],minute="09:30") for r in rows+request["statements"] if r["known"]==draw.DAY]
    if issue:
        rows.append(dict(id="OBJECTION",field="coverage",state="no",happened=draw.DAY,known=draw.DAY,
                         access="private" if name=="private" else "review"))
        times.append(dict(id="OBJECTION",minute={
            "minute-before":"11:59","minute-after":"12:01","undated":None,"early":"12:15","same":"12:45","late":"13:01"
        }.get(name,"11:30")))
    settlement = None if name=="unseen" else dict(
        wire="12:00" if name.startswith("minute-") else "11:55" if name=="early" else "12:45",reported="13:10",access="review")
    return dict(version=lender.VERSION,at=at,request=request,receipts=times,register=reg,settlement=settlement)
