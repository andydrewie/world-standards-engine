"""Fictional buyer's USD high-yield note screen. All cash amounts are USD millions."""

from datetime import date, timedelta
from itertools import combinations

from .atlas import day, fields, input_names, require


EVIDENCE = {
    "debtSchedule": (
        "Credit analyst", "信用分析師",
        "Does the 12-month schedule count principal, cash interest including draw costs, "
        "and other mandatory payments once each, on the dates due?",
        "未來十二個月的還款表是否依到期日列出本金、現金利息（含動撥成本）及其他必要支出，且未重複計算？"),
    "cashAccess": (
        "Treasury analyst", "資金分析師",
        "Do bank confirmations show the issuer can use the cash left after restrictions?",
        "銀行函證是否證實發行人可動用扣除受限款項後的現金？"),
    "revolverDraw": (
        "Treasury analyst", "資金分析師",
        "Does the bank confirm the undrawn revolver is committed and available for these "
        "payments throughout the period, net of prior draws and letters of credit?",
        "銀行是否確認循環額度已有承諾，扣除已動撥款項及信用狀占用額後，剩餘額度全期均可用於這些付款？"),
    "facilityDraw": (
        "Refinancing lead", "再融資主管",
        "Has the lender signed a separate commitment and confirmed all draw conditions are met "
        "so the full additional amount is available now and through the period?",
        "貸方是否另簽融資承諾，並確認已符合全部動撥條件，從現在至期末均可動用整筆新增額度？"),
    "indentureReview": (
        "Credit counsel", "債券法務",
        "Has counsel checked the signed indenture and amendments for ranking, liens and guarantees, "
        "and confirmed the covenants permit the refinancing?",
        "法務是否已依簽署的債券契約及修訂文件查核清償順位、擔保物權與保證，並確認契約條款允許再融資？"),
}

_AMOUNTS = ("cash", "restrictedCash", "revolver", "proposedFacility",
            "principal", "cashInterest", "otherUses")
_REFS = ("noteRef", "revolverRef", "facilityRef")


def validate(ctx):
    fields(ctx, ("buyerId", "subjectId", "dealRef", "period", "actionDate", "preparedOn",
                 "unit", "maturity", "couponBps", "quotedYieldBps", *_REFS, *_AMOUNTS))
    input_names(ctx, _REFS)
    require(len({ctx[k].casefold() for k in _REFS}) == len(_REFS),
            "Use distinct references for the notes and both facilities")
    require(ctx["unit"] == "USD millions", "Use USD millions")
    for key in (*_AMOUNTS, "couponBps", "quotedYieldBps"):
        require(type(ctx[key]) is int and ctx[key] >= 0, f"Invalid nonnegative integer for {key}")
    require(ctx["principal"] and ctx["couponBps"] and ctx["cashInterest"],
            "Expected principal and cash interest on coupon-bearing notes")
    require(ctx["restrictedCash"] <= ctx["cash"], "Restricted cash exceeds total cash")

    start = date.fromisoformat(ctx["preparedOn"])
    require(start.year < date.max.year, "Expected a representable 12-month horizon")
    # For a leap-day start the inclusive final day is 28 February next year.
    if (start.month, start.day) == (2, 29):
        end = date(start.year + 1, 2, 28)
    else:
        end = start.replace(year=start.year + 1) - timedelta(days=1)
    require(ctx["period"] == f"{start}/{end}", "Expected 12 months from preparation")
    require(ctx["actionDate"] < day(ctx["maturity"]) <= end.isoformat(),
            "Notes must mature after review and within 12 months of preparation")


# A source may be missing yet unnecessary. Pass each distinct combination and its
# arithmetic threshold to Lean so it can resolve uncertainty and conflicts.
_SOURCES = ("cashAccess", "revolverDraw", "facilityDraw")
_COMBINATIONS = {
    "covers." + ".".join(keys): keys
    for size in range(1, len(_SOURCES) + 1)
    for keys in combinations(_SOURCES, size)
}


def _fact(key):
    return {"op": "fact", "key": key}


RULES = {
    "funding": (
        "Confirmed funding covers 12 months of payments", "已確認的資金足以支付未來十二個月的款項",
        {"op": "all", "args": [_fact("debtSchedule"), {"op": "any", "args": [
            {"op": "all", "args": [_fact(k) for k in (threshold, *keys)]}
            for threshold, keys in _COMBINATIONS.items()
        ]}]}),
    "indenture": (
        "Counsel checked priority and refinancing covenants", "法務已查核清償順位及再融資條款",
        _fact("indentureReview")),
}


def analyze(ctx, states):
    """Quote and coupon are context. The schedule already includes cash interest."""
    amounts = {
        "cashAccess": ctx["cash"] - ctx["restrictedCash"],
        "revolverDraw": ctx["revolver"],
        "facilityDraw": ctx["proposedFacility"],
    }
    uses = ctx["principal"] + ctx["cashInterest"] + ctx["otherUses"]
    scheduled = states["debtSchedule"] == "yes"
    derived = {}
    for threshold, keys in _COMBINATIONS.items():
        enough = sum(amounts[key] for key in keys) >= uses
        derived[threshold] = ("yes" if enough else "no") if scheduled else "unknown"

    # Only supported sources receive credit, including for a pending review.
    firm = {k: amount if states[k] == "yes" else 0 for k, amount in amounts.items()}
    total = sum(firm.values())
    return derived, {
        "accessibleCash": firm["cashAccess"],
        "drawableRevolver": firm["revolverDraw"],
        "drawableFacility": firm["facilityDraw"],
        "firmSources": total,
        "totalUses": uses if scheduled else None,
        "gap": max(0, uses - total) if scheduled else None,
        "headroom": max(0, total - uses) if scheduled else None,
    }
