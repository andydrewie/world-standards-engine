"""Standing conditions for the fictional buyer in docs/TREASURY-CAPITAL.md."""

import re
from datetime import date

from .atlas import input_names
from .atlas_advance import validate_history


POLICY = "buyer-capital/1"
START, END = "2026-12-14", "2026-12-31"
# Minimum unrestricted cents, maximum sourcing share (basis points), outage days.
PROFILES = {"balanced": (3_000_000, 6000, 2), "guarded": (6_000_000, 4500, 1)}
CEILINGS = {"controller-1": 5_000_000, "controller-2": 5_000_000, "manager-3": 2_000_000}
MAX_SAFE = 2**53 - 1


def _snapshot(snapshot, action_date):
    try:
        validate_history({"advances": [snapshot], "actionDate": action_date})
    except ValueError:
        raise ValueError("Invalid advance snapshot") from None
    _require(snapshot["exposure"]["advanceMinor"] <= MAX_SAFE)


def example(snapshot):
    """The buyer's records stand independently of the proposed terms."""
    _snapshot(snapshot, "9999-12-31")

    def entry(ref, **facts):
        return dict(ref=ref, recordedOn=START, validFrom=START, validThrough=END, state="current", **facts)

    return {
        "policy": POLICY,
        "intent": entry("mandate-7-v1", supplierId="vendor-17", contractRef="contract-42-v1",
                        owner="operations-director", purpose="line-7", appetite="balanced"),
        "cash": entry("treasury-cash-v1", availableMinor=15_000_000),
        "operating": entry("outflows-30d-v1", committedMinor=4_000_000, stressMinor=2_500_000),
        "delegation": entry("buyer-roster-v1", maker="controller-1", checker="controller-2"),
        "supply": entry("line-7-source-v1", supplierId="vendor-17", operationsRef="sites-v1",
                        shareBps=5500, site="fab-07", stockDays=8),
        "recovery": entry("line-7-drill-v1", operationsRef="sites-v1", supplierId="vendor-21",
                          site="fab-08", qualified=True, tested=True, restoreDays=10),
    }


def _require(condition):
    if not condition:
        raise ValueError("Invalid capital review input")


def _date(value):
    try:
        _require(type(value) is str and date.fromisoformat(value).isoformat() == value)
    except ValueError:
        raise ValueError("Invalid capital review date") from None


def _token(value):
    input_names({"id": value}, ("id",))
    return (type(value) is str and len(value) <= 64 and re.fullmatch("[a-z][a-z0-9]*(-[a-z0-9]+)*", value)
            and value != "na")


# Every fact can be explicitly unknown. An absent field is a malformed packet.
FIELDS = {
    "intent": dict(supplierId=str, contractRef=str, owner=("operations-director", "sales-director"),
                   purpose=("line-7", "discount"), appetite=tuple(PROFILES)),
    "cash": dict(availableMinor=MAX_SAFE),
    "operating": dict(committedMinor=MAX_SAFE, stressMinor=MAX_SAFE),
    "delegation": dict(maker=tuple(CEILINGS), checker=tuple(CEILINGS)),
    "supply": dict(supplierId=str, operationsRef=str, shareBps=10_000, site=str, stockDays=365),
    "recovery": dict(supplierId=str, operationsRef=str, site=str, qualified=bool,
                     tested=bool, restoreDays=365),
}


def _validate(data):
    _require(type(data) is dict and data.keys() == {"policy", *FIELDS} and data["policy"] == POLICY)
    refs = set()
    for key, fields in FIELDS.items():
        row = data[key]
        stamp = {"ref", "recordedOn", "validFrom", "validThrough", "state"}
        _require(type(row) is dict and row.keys() == stamp | fields.keys())
        _require(_token(row["ref"]) and row["ref"] not in refs)
        refs.add(row["ref"])
        _date(row["recordedOn"])
        _date(row["validFrom"])
        _date(row["validThrough"])
        _require(row["validFrom"] <= row["validThrough"])
        _require(row["state"] in ("current", "missing", "conflict", "withdrawn"))
        for field, kind in fields.items():
            value = row[field]
            if value is None:
                continue
            if kind is str:
                _require(_token(value))
            elif kind is bool:
                _require(type(value) is bool)
            elif type(kind) is int:
                _require(type(value) is int and 0 <= value <= kind)
            else:
                _require(type(value) is str and value in kind)


def _usd(cents):
    sign = "-" if cents < 0 else ""
    return f"USD {sign}{abs(cents) // 100:,}.{abs(cents) % 100:02}"


def _share(bps):
    return f"{bps // 100}.{bps % 100:02}%"


def controls(data):
    _validate(data)
    result = []

    def select(group, key, en, zh, choices):
        result.append(dict(path=[group, key], label=[en, zh],
                           options=[*choices, [None, "Unknown", "不明"]]))

    def numeric(group, key, en, zh, values, display):
        chosen = data[group][key]
        values = sorted(set(values) | ({chosen} if chosen is not None else set()))
        select(group, key, en, zh, [[n, *display(n)] for n in values])

    def money(n):
        return _usd(n), _usd(n).replace("USD ", "") + " 美元"

    select("intent", "purpose", "Purpose of advance", "預付款用途", [
        ["line-7", "Secure Line 7 materials", "確保七號線供料"],
        ["discount", "Obtain a discount only", "僅為取得折扣"]])
    select("intent", "appetite", "Board risk limits", "董事會風險限額", [
        ["balanced", "Balanced", "均衡"], ["guarded", "Guarded", "審慎"]])
    numeric("cash", "availableMinor", "Unrestricted cash (USD)", "可動用現金（美元）",
            [5_000_000, 11_000_000, 12_000_000, 15_000_000], money)
    numeric("operating", "stressMinor", "Extra 30-day outflow estimate (USD)", "30 天額外支出估計（美元）",
            [0, 2_500_000, 6_000_000], money)
    select("delegation", "checker", "Assigned checker", "指定覆核人", [
        ["controller-2", "Controller 2", "財務主管 2"],
        ["controller-1", "Controller 1", "財務主管 1"],
        ["manager-3", "Manager 3", "經理 3"]])
    numeric("supply", "shareBps", "Critical supplier share", "關鍵供應商供貨占比",
            [4500, 5500, 6000, 7500], lambda n: (f"{_share(n)} of units", f"供貨 {_share(n)}"))
    numeric("recovery", "restoreDays", "Tested recovery time (days)", "演練復原時間（天）",
            [8, 10, 11, 15], lambda n: (f"{n} days", f"{n} 天"))
    return result


# Clause, finding name, evidence dependencies, question, owner, follow-up.
CHECKS = (
    ("C1", "intent", ("intent",),
     ["Purpose and risk mandate", "用途與風險授權"], ["Operations director", "營運總監"],
     ["Verify the Line 7 mandate and limits with the board.", "向董事會核對七號線的授權與限額。"]),
    ("C2", "liquidity", ("intent", "cash"),
     ["Cash after the advance", "預付後的現金"], ["Treasurer", "資金主管"],
     ["Confirm unrestricted cash and preserve the reserve.", "核對可動用現金並保留準備金。"]),
    ("C3", "stress", ("intent", "cash", "operating"),
     ["30-day cash stress estimate", "30 天現金壓力估計"], ["Cash planning lead", "資金規劃主管"],
     ["Check obligations and emergency spending before fixing the amount.", "決定金額前核對到期款項與緊急支出。"]),
    ("C4", "delegation", ("delegation",),
     ["Delegate ceiling", "授權金額上限"], ["Company secretary", "公司秘書"],
     ["Match this amount to a checker's current delegation.", "核對覆核人的有效授權是否涵蓋本次金額。"]),
    ("C5", "independence", ("delegation",),
     ["Separate preparer and checker", "製單與覆核分工"], ["Financial controller", "財務主管"],
     ["Confirm two distinct staff IDs before any review.", "審查前確認製單人與覆核人為不同員工。"]),
    ("C6", "concentration", ("intent", "supply"),
     ["Critical supplier share", "關鍵供應商供貨占比"], ["Sourcing lead", "採購主管"],
     ["Reconcile the Line 7 allocation and redistribute any excess.", "核對七號線的採購分配，調整超額部分。"]),
    ("C7", "recovery", ("supply", "recovery", "intent"),
     ["Recovery after a site outage", "廠區停工後的復原"], ["Continuity lead", "營運持續主管"],
     ["Verify a qualified independent backup and compare its drill with stock cover.",
      "確認備援廠商具備資格且獨立，並比對演練結果與庫存可用天數。"]),
)


def _result(condition, en, zh):
    return ("supported" if condition else "block"), [en, zh]


def _open(en, zh):
    return "open", [en, zh]


def _issue(group, record, snapshot, cutoff, action_date):
    if record["recordedOn"] > cutoff:
        return _open("A required record arrived after the cutoff.", "必要紀錄在審查截止日後才收到。")
    if record["state"] != "current":
        state = record["state"]
        label = {"missing": "缺漏", "conflict": "有爭議", "withdrawn": "已撤回"}[state]
        return _open(f'{record["ref"]} is marked {state}.', f'{record["ref"]} 的狀態為「{label}」。')
    if record["validFrom"] > min(cutoff, action_date):
        return _open("The record is not yet effective on both dates.", "該紀錄的生效日期未涵蓋兩個日期。")
    through = max(cutoff, action_date)
    if record["validThrough"] < through:
        return _open(f'{record["ref"]} expired before {through}.', f'{record["ref"]} 無法涵蓋至 {through}。')
    scope = {"intent": ("supplierId", "contractRef"), "supply": ("supplierId", "operationsRef"),
             "recovery": ("operationsRef",)}
    if any(record[k] != snapshot[k] for k in scope.get(group, ())):
        return _open("The record does not cover these terms or sites.", "該紀錄未涵蓋本次條件或廠區。")


def _cash(kind, data, advance, floor):
    cash = data["cash"]["availableMinor"]
    if cash is None:
        return _open("Unrestricted cash is unknown.", "可動用現金不明。")
    remaining = cash - advance
    if kind == "liquidity":
        return _result(remaining >= floor,
                       f"{_usd(remaining)} remains after the advance. Reserve floor {_usd(floor)}.",
                       f"預付後餘額為 {_usd(remaining)}，準備金下限為 {_usd(floor)}。")
    committed, extra = (data["operating"][k] for k in ("committedMinor", "stressMinor"))
    # Both outflows are nonnegative. With a missing term this is an upper bound.
    remaining -= sum(n for n in (committed, extra) if n is not None)
    if None in (committed, extra):
        if remaining >= floor:
            return _open("The 30-day outflow estimate is incomplete.", "30 天支出估計不完整。")
        return _result(False, f"At most {_usd(remaining)} remains before unknown outflows. Floor {_usd(floor)}.",
                       f"未知支出尚未扣除，餘額最多 {_usd(remaining)}，已低於下限 {_usd(floor)}。")
    return _result(remaining >= floor,
                   f"After {_usd(committed)} due and an estimated {_usd(extra)} extra, "
                   f"the 30-day estimate is {_usd(remaining)}. Floor {_usd(floor)}.",
                   f"扣除到期款 {_usd(committed)} 及預估額外支出 {_usd(extra)}，"
                   f"30 天後估計餘額為 {_usd(remaining)}，下限為 {_usd(floor)}。")


def _recovery(data, supplier_id, profile, issues):
    # Independence, qualification and a completed drill apply under both mandates.
    supply, backup = data["supply"], data["recovery"]
    if issues["recovery"]:
        return issues["recovery"]
    if backup["supplierId"] == supplier_id:
        return _result(False, "The backup relies on the same supplier.", "備援仍依賴同一供應商。")
    if backup["qualified"] is False or backup["tested"] is False:
        return _result(False, "The backup lacks qualification or a completed drill.", "備援供應商尚未通過資格審查或完成演練。")
    if issues["supply"]:
        return issues["supply"]
    if supply["site"] is not None and supply["site"] == backup["site"]:
        return _result(False, "The backup relies on the same site.", "備援仍依賴同一廠區。")
    if issues["intent"]:
        return issues["intent"]
    days, stock = backup["restoreDays"], supply["stockDays"]
    if None in (days, stock, profile):
        return _open("Check stock cover, recovery time and outage tolerance.", "請確認庫存天數、復原時間與可容忍停工天數。")
    tolerance = profile[2]
    gap = max(0, days - stock)
    if gap <= tolerance and None in (supply["site"], backup["supplierId"], backup["site"],
                                     backup["qualified"], backup["tested"]):
        return _open("Backup independence or qualification is unconfirmed.", "備援的獨立性或資格尚未確認。")
    return _result(gap <= tolerance,
                   f"The drill took {days} days against {stock} days of stock. Gap {gap} days, maximum {tolerance}.",
                   f"演練時復原需 {days} 天，庫存可用 {stock} 天。缺口為 {gap} 天，上限為 {tolerance} 天。")


def _assess(kind, data, exposure, profile):
    intent, roles, supply = data["intent"], data["delegation"], data["supply"]
    advance = exposure["advanceMinor"]
    if kind in ("liquidity", "stress", "delegation") and exposure["currency"] != "USD":
        return _open("These monetary limits cover USD only.", "這些金額限制僅適用於美元。")
    if kind == "intent":
        if intent["purpose"] == "discount":
            return _result(False, "A discount alone falls outside the Line 7 supply mandate.",
                           "僅為取得折扣而預付，超出確保七號線供料的授權範圍。")
        if intent["owner"] == "sales-director":
            return _result(False, "The sales director lacks the operations director's mandate.",
                           "業務總監未獲授權代替營運總監提出本案。")
        if None in (intent["purpose"], intent["owner"], profile):
            return _open("Confirm the purpose, accountable owner and risk limits.", "請確認用途、負責人與風險限額。")
        en, zh = ("balanced", "均衡") if intent["appetite"] == "balanced" else ("guarded", "審慎")
        return _result(True, f"The operations director seeks Line 7 supplies under {en} risk limits.",
                       f"營運總監以確保七號線供料為目的，採用{zh}風險限額。")
    if kind in ("delegation", "independence"):
        maker, checker = roles["maker"], roles["checker"]
        if checker is None or (kind == "independence" and maker is None):
            return _open("A required staff ID is unknown.", "缺少必要的員工代碼。")
        if kind == "delegation":
            cap = CEILINGS[checker]
            return _result(advance <= cap, f"Advance {_usd(advance)}. Recorded checker ceiling {_usd(cap)}.",
                           f"本次預付款為 {_usd(advance)}，覆核人的審查上限為 {_usd(cap)}。")
        return _result(maker != checker,
                       "Two different staff IDs." if maker != checker else "One person holds both roles.",
                       "兩名員工分工。" if maker != checker else "製單與覆核由同一人負責。")
    if profile is None:
        return _open("The board's risk limits are unknown.", "董事會的風險限額不明。")
    if kind == "concentration":
        share, cap = supply["shareBps"], profile[1]
        if share is None:
            return _open("The supplier's share of critical inputs is unknown.", "關鍵材料的供貨占比不明。")
        return _result(share <= cap, f"This supplier provides {_share(share)} of critical inputs. Limit {_share(cap)}.",
                       f"該供應商提供 {_share(share)} 的關鍵材料，上限為 {_share(cap)}。")
    return _cash(kind, data, advance, profile[0])


def findings(snapshot, data, cutoff, action_date):
    """Return evidence-scoped observations. Routing belongs to the caller."""
    _date(cutoff)
    _date(action_date)
    _snapshot(snapshot, action_date)
    _validate(data)
    issues = {k: _issue(k, data[k], snapshot, cutoff, action_date) for k in FIELDS}
    profile = None if issues["intent"] else PROFILES.get(data["intent"]["appetite"])
    result = []
    for clause, kind, groups, title, owner, task in CHECKS:
        refs = [data[k]["ref"] for k in groups if data[k]["recordedOn"] <= cutoff]
        if cutoff < START or not START <= action_date <= END or snapshot["recordedOn"] > cutoff:
            state, reason = _open("The policy or proposal is outside the review dates.", "政策或提案不在本次審查日期範圍內。")
        elif kind == "recovery":
            state, reason = _recovery(data, snapshot["supplierId"], profile, issues)
        elif (kind == "stress" and issues["operating"] and profile and not issues["cash"]
              and snapshot["exposure"]["currency"] == "USD"):
            # Unusable schedule. Neither outflow may be counted as a receipt.
            bound = {**data, "operating": dict(committedMinor=None, stressMinor=None)}
            state, reason = _cash(kind, bound, snapshot["exposure"]["advanceMinor"], profile[0])
            if state == "open":
                state, reason = issues["operating"]
            else:
                reason = [" ".join(pair) for pair in zip(reason, issues["operating"][1])]
        elif problem := next((issues[k] for k in groups if issues[k]), None):
            state, reason = problem
        else:
            state, reason = _assess(kind, data, snapshot["exposure"], profile)
        result.append(dict(id=f"capital-{kind}", state=state, title=title.copy(), reason=reason,
                           owner=owner.copy(), nextStep=task.copy(), refs=refs, clause=f"{POLICY} {clause}"))
    return result
