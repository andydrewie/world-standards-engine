"""Project a fresh decision assessment into the common brief without changing its digest."""

from decimal import Decimal

from . import decision
from .records import canonical, digest


QUESTIONS = {
    "equipment": ["Is the plan to connect this tool to production ready for review?",
                  "將這台設備接入生產網路的提案，可以送審了嗎？"],
    "design": ["Can we submit the proposed use of these design inputs for review?",
               "使用這批外部設計資料的提案，可以送審了嗎？"],
    "milestone": ["Can we submit a plan that relies on the later trial date for review?",
                  "採用新試運轉期限的計畫，可以送審了嗎？"],
    "buyer": ["Can we submit the full renewable electricity claim for internal review?",
              "再生電力全額匹配的聲明，可以送交內部審查了嗎？"],
}

WATCH = {
    "equipment": ["Recheck if the installed build, production network or test results change.",
                  "若安裝版本、生產網路或測試結果有變動，請重新審查。"],
    "design": ["Recheck if the draft, recipient, intended use or permissions change.",
               "若草稿、接收方、用途或授權有變動，請重新審查。"],
    "milestone": ["Recheck if written approvals change or deliveries slip.",
                  "若書面核准有變動或交貨延誤，請重新審查。"],
    "buyer": ["Recheck if buyer terms, electricity use or supply records change.",
              "若買方條款、用電量或供電憑證有變動，請重新審查。"],
}

# These prompts point to the full evidence questions retained on the tasks.
NEXT = {
    "isolate": ["Test this configuration outside production and record the result.",
                "請在生產環境外測試這套組態，並記錄結果。"],
    "integrity": ["Check the installed software and firmware against the trusted baseline for this tool.",
                  "請依這台設備的可信基準核對已安裝的軟韌體。"],
    "recovery": ["Demonstrate safe recovery for this exact configuration and record the test.",
                 "請以這套組態實測安全復原程序，並記錄結果。"],
    "origin": ["Trace each input to its owner and document how the team acquired it.",
               "請追查每份資料的原權利人，並記錄團隊取得資料的方式。"],
    "rights": ["Check permission to use each input for this draft, purpose and recipient.",
               "請逐項確認授權是否涵蓋這份草稿、用途和接收方。"],
    "release": ["Review the draft history for material the team lacks permission to use.",
                "請檢查草稿歷程，確認是否含有團隊未獲授權使用的資料。"],
    "terms": ["Verify the developer, trial obligation and current deadline in the signed instrument.",
              "請依簽署文件核對開發單位、試運轉義務和現行期限。"],
    "trial": ["Verify that all written approvals for the new trial date are in effect.",
              "請確認新試運轉期限所需的書面核准均已生效。"],
    "backstop": ["Check deliveries, safe trial sequencing and interim supply against the effective deadlines.",
                 "請依有效期限核對交貨、安全試運轉順序和過渡供應。"],
    "mandate": ["Confirm the buyer’s terms, claim wording, reporting period and global manufacturing scope.",
                "請確認買方條款、聲明措辭、申報期間和全球製造範圍。"],
    "boundary": ["Reconcile the reported electricity use with site records and the allocation to Apple production.",
                 "請依各廠紀錄及 Apple 生產分攤方式，核對申報用電量。"],
    "power": ["Enter the qualifying supply and obtain records under Apple’s clean energy specification.",
              "請填寫合格供電量，並依 Apple 潔淨能源規格取得有效憑證。"],
    "progress": ["Document the facility plans, target date, annual progress and independent validation.",
                 "請記錄各廠計畫、目標日期、年度進度和獨立查證結果。"],
}


def number(value):
    """Keep the evaluator's decimal precision, including amounts beyond JS safe integers."""
    text = format(Decimal(value), ",f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def prevention(currency, money):
    if money["total"] is None:
        return ["Total cost is unknown. Enter the extra review cost and the cost of delay.",
                "總成本未知。請填寫額外審查費用和延誤成本。"]
    cost = f'{currency} {number(money["total"])}'
    if money["feasibility"] == "impossible":
        return [f"Even avoiding the entire loss would not cover the estimated cost of {cost}.",
                f"即使避免全部損失，仍無法抵銷 {cost} 的預估成本。"]
    if money["feasibility"] == "no-cost":
        return [f"Assumed extra cost including delay is {cost}. Actual savings are unknown.",
                f"假設額外成本含延誤共 {cost}，實際節省金額未知。"]
    if money["breakEvenPct"] is None:
        return [f"Review and delay would cost {cost}. Enter the avoidable loss to find the break-even point.",
                f"審查和延誤預計花費 {cost}。請填寫可避免的損失，才能計算損益平衡點。"]
    drop = number(money["breakEvenPct"])
    unit = "percentage point" if drop == "1" else "percentage points"
    return [f"To cover the estimated {cost} including delay, risk would have to fall by {drop} {unit}.",
            f"若要抵銷含延誤在內的預估成本 {cost}，事件發生機率須降低 {drop} 個百分點。"]


def offer(currency, inputs, bid):
    if bid["parityNet"] is None:
        if bid["ifLost"] is not None:
            cost = f'{currency} {number(inputs["investment"])}'
            return [f"The expected return is unknown. If the order is lost, the assumed cost is {cost}.",
                    f"預期收益未知。若未接單，仍須負擔前期投入 {cost}。"]
        return ["The expected return is unknown. Enter prices, costs and the chance of winning each offer.",
                "預期收益未知。請填寫兩方案的價格、成本和接單機率。"]

    base, proposed = (number(Decimal(inputs[k]) / 100) for k in ("baseBps", "offerBps"))
    if base == proposed:
        en = f"Assuming a {proposed}% chance of winning under either offer"
        zh = f"假設兩方案的接單機率均為 {proposed}%"
    else:
        en = f"Assuming a {base}% chance of winning on current terms and {proposed}% on this offer"
        zh = f"假設原方案接單機率為 {base}%，新方案為 {proposed}%"
    parity = f'{currency} {number(bid["parityNet"])}'
    if bid["incrementalNet"] is None:
        return [f"The proposed premium is unknown. {en}, the expected net change with no premium is {parity}.",
                f"尚未填寫加價金額。{zh}，不加價時的預期淨差額為 {parity}。"]
    if Decimal(inputs["premium"]) == 0:
        return [f"{en}, the expected net change with no premium is {parity}.",
                f"{zh}，不加價時的預期淨差額為 {parity}。"]
    premium = f'{currency} {number(inputs["premium"])}'
    net = f'{currency} {number(bid["incrementalNet"])}'
    return [f"{en}, the expected net change is "
            f"{net} if we charge {premium} more per unit, or {parity} with no premium.",
            f"{zh}，每件加價 {premium} 時，預期淨差額為 {net}，不加價則為 {parity}。"]


def balance(energy, questions):
    """The quantity comparison is separate from the review of the supply instruments."""
    name = ["Renewable electricity match", "再生電力匹配"]
    ask = ["Does qualifying renewable electricity cover all reported use for this period?",
           "合格再生電力是否足以涵蓋本期所有申報用電量？"]
    step = ask
    if energy["fit"] == "shortfall":
        gap = number(energy["gapKwh"])
        name = [f"Renewable electricity shortfall of {gap} kWh", f"再生電力缺口 {gap} kWh"]
        step = [f"Document how to cover the remaining {gap} kWh and update the supply evidence.",
                f"請記錄如何補足 {gap} kWh 的缺口，並更新供電憑證。"]
    elif energy["fit"] == "unknown":
        step = ["Enter positive electricity use and the qualifying supply for the same period.",
                "請填寫大於零的用電量及同期的合格供電量。"]
    lead = "power" if energy["coveredKwh"] else "boundary"
    return dict(name=name, owner=questions[lead]["owner"], ask=ask, nextStep=step)


def checks(draft, profile, result):
    questions = {c["id"]: dict(name=c["label"], owner=c["owner"], ask=c["ask"], nextStep=NEXT[c["id"]])
                 for c in profile["checks"]}
    if "energy" in result:
        questions["balance"] = balance(result["energy"], questions)
        if result["energy"]["qualifiedKwh"] is not None:
            quantity = number(result["energy"]["qualifiedKwh"])
            questions["power"]["nextStep"] = [
                f"Obtain current records for {quantity} kWh under Apple’s clean energy specification.",
                f"請依 Apple 潔淨能源規格取得涵蓋 {quantity} kWh 的有效憑證。"]
    standards = [s["url"] for s in profile["standards"]]
    interpretations = {f["ruleId"]: f["interpretationId"] for f in result["outcome"]["findings"]}
    for check in result["checks"]:
        key = check["id"]
        # Extra WSE safeguards are not obligations imposed by the external source.
        if key in ("recovery", "release", "backstop"):
            sources = [interpretations[key]]
        elif key == "integrity":
            # The 2020 window uses SP 800-53 SI-7. The other two use the contemporary CSF.
            sources = [standards[-1]]
        else:
            sources = [standards[0]]
        # Resolve locators to opaque IDs by the same visible batch as decision.assess.
        # A locator may recur on another date, or on both sides of a conflict.
        visible = [r for r in draft["records"] if r["key"] == key and r["recorded"] <= draft["cutoff"]]
        latest = max((r["recorded"] for r in visible), default=None)
        refs = [r["id"] for r in visible if r["recorded"] == latest]
        scope = (digest(canonical(draft["energy"])) if key == "balance" else
                 decision.binding(draft, profile, key)["scope"])
        yield dict(id=key, **questions[key], state=check["state"], fit=check["fit"], scope=scope,
                   basis="calculation" if key == "balance" else "review",
                   sources=sources, refs=refs, affects=[key], required=True)


def adapt(draft, result, example=False):
    """Use the assessment made by decision.assess or decision.reopen, never an imported summary."""
    key, cutoff, currency = draft["profile"], draft["cutoff"], draft["currency"]
    profile = decision.select(key, cutoff)
    if key == "buyer":
        # The evidence locators and private source of estimates remain in the full review.
        inputs = {k: v for k, v in draft["bid"].items() if k != "basis"}
        economics = dict(currency=currency, inputs=inputs, bid=result["bid"], energy=result["energy"])
        consequence = offer(currency, inputs, result["bid"])
    else:
        inputs = {k: draft[k] for k in decision.FINANCE.split()}
        economics = dict(currency=currency, inputs=inputs, money=result["money"])
        consequence = prevention(currency, result["money"])
    return dict(workflow=f"decision.{key}", policy=result["version"], policyHash=digest(canonical(profile)),
                assessment=result["digest"], cutoff=cutoff, date=draft["date"],
                subject=dict(entity=draft["entity"], site=draft["site"], item=draft["object"],
                             owner=draft["owner"], example=example),
                question=QUESTIONS[key], status=result["status"], requiredStatus=result["status"],
                excludedCount=len(result["excluded"]), checks=list(checks(draft, profile, result)),
                outside=[], fallback=profile["available"], consequence=consequence,
                economics=economics, watch=WATCH[key])
