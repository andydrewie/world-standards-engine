"""Project evaluated records for a decision maker, reviewer and agent.

Only replay() and evaluate() accept external JSON. project() consumes internal adapters.
Native Lean results remain authoritative. This is an unsigned, read-only view.
"""
from decimal import Decimal

from .records import canonical, digest, index_unique
from .portfolio import require

VERSION = "decision-brief/1"
ANSWERS = {"ready-within-assessed-scope": "yes", "blocked-under-assessed-rules": "no",
           "review-required": "open"}
BAD = "Cannot prepare a brief from this record. 請提供可重算的審查紀錄。"
HISTORICAL = ["Historical result only. Include the later records and reassess before handoff.",
              "僅供歷史回顧。提交前須納入較晚紀錄重新審查。"]
HUMAN = ["Send the evidence to the authorized reviewer. Confirm remaining obligations before acting.",
         "請將佐證提交權責人員，行動前仍須核對其餘義務。"]
LABELS = {
    "yes": ["Yes to human review", "可以提交人工審查"],
    "open": ["Open · Hold for evidence", "待確認，暫緩提交"],
    "no": ["No · Hold the proposal", "不通過，暫緩提案"],
}


# Display order only. It never changes a rule, the scoped outcome or the work list.
def _priority(row):
    return (row["state"] != "no", not row["required"],
            row["fit"] not in ("withdrawn", "conflict"), row["id"] != "terms")


def _support(checks):
    covered = [c for c in checks if c["state"] == "yes"]
    calculated = sum(c["basis"] == "calculation" for c in covered)
    return dict(supported=len(covered), total=len(checks), reviewed=len(covered)-calculated, calculated=calculated)


def _why(row):
    if not row:
        return ["Every selected check has support. Authorization remains with the decision maker.",
                "所選項目均有佐證，核准權仍屬決策者。"]
    key, fit = row["id"], row["fit"]
    en, zh = row["name"]
    if row["state"] == "no":
        if key == "consent":
            return ["The change fails the buyer’s written consent requirement.", "本次變更未符合買方書面同意要求。"]
        if key == "balance":
            return ["The reported qualifying electricity falls short of manufacturing use for this period.",
                    "所報合格電量不足以涵蓋當期製造用電。"]
        if not row["required"]:
            return [f"An additional check failed — {en}.", f"加選的「{zh}」檢查未通過。"]
        return [f"The evidence shows a required condition has failed — {en}.",
                f"佐證顯示「{zh}」的必要條件未符合。"]
    if fit == "conflict":
        return [f"Records disagree about {en.lower()}. Resolve the conflict first.",
                f"「{zh}」的紀錄互相矛盾，須先釐清。"]
    if fit == "withdrawn":
        return [f"The supporting record was withdrawn — {en}.", f"「{zh}」的佐證已撤回。"]
    if fit in ("wrong-entity", "wrong-site", "wrong-period"):
        kind = {"wrong-entity": ("entity", "主體"), "wrong-site": ("site", "廠區"),
                "wrong-period": ("period", "期間")}[fit]
        return [f"The record for {en.lower()} covers a different {kind[0]}.", f"「{zh}」的紀錄適用於另一{kind[1]}。"]
    if fit == "wrong-scope":
        if key == "consent":
            return ["The consent on file covers a different configuration.",
                    "現有同意書適用於另一組態。"]
        return [f"The record for {en.lower()} covers a different scope.", f"「{zh}」的紀錄適用範圍不同。"]
    if fit == "missing":
        return [f"No evidence is available for {en.lower()} at this cutoff.", f"截止日尚無「{zh}」的佐證。"]
    return [f"The reviewer has not established {en.lower()}.", f"審查人員尚未確認「{zh}」。"]


def _identity(context):
    return [context["workflow"], context["subject"], context["date"]]


def _tasks(context):
    rows = []
    for c in context["checks"]:
        if c["state"] == "yes":
            continue
        row = {k: c[k] for k in ("id", "name", "ask", "owner", "state", "fit", "sources",
                                  "refs", "required", "affects", "basis")}
        row["taskId"] = digest(canonical([_identity(context), c["id"]]))
        row["reason"] = _why(row)
        row["evidenceKey"] = digest(canonical([row["taskId"], c.get("scope"), row["refs"],
                                               row["state"], row["fit"], context["policyHash"]]))
        rows.append(row)
    return rows


def _transitions(context, previous, tasks):
    def by_id(entries):
        return {e["id"]: e for e in entries}
    old = by_id(_tasks(previous)) if previous else {}
    now = by_id(tasks)
    active = {c["id"] for c in context["checks"]}
    earlier = bool(previous and context["cutoff"] < previous["cutoff"])
    same = bool(previous and _identity(context) == _identity(previous))
    retained = [k for k in now if same and k in old]
    # A different decision, earlier cutoff or narrower request cannot close a task.
    vanished = [k for k in old if k not in retained]
    closed = [k for k in vanished if k in active and same and not earlier and not context["excludedCount"]]
    return dict(opened=[k for k in now if k not in retained], retained=retained,
                revised=[k for k in retained if now[k]["evidenceKey"] != old[k]["evidenceKey"]],
                closed=closed, removed=[k for k in vanished if k not in closed],
                earlierCutoff=earlier, sameDecision=same)


def project(context, previous=None):
    """One summary shared by the browser, printed brief, and headless callers."""
    answer, required = (ANSWERS[context[k]] for k in ("status", "requiredStatus"))
    checks = context["checks"]
    index_unique(checks, "brief check")
    tasks = _tasks(context)
    lead = min(tasks, key=_priority, default=None)
    require(checks and any(c["required"] for c in checks), BAD)
    require(all(c["state"] in ("yes", "no", "unknown", "conflict") for c in checks), BAD)
    # A malformed adapter cannot promote a missing finding or hide an adverse answer.
    for flag, rows in ((answer, tasks), (required, [t for t in tasks if t["required"]])):
        require((flag == "yes") == (not rows) and
                (flag == "no") == any(t["state"] == "no" for t in rows), BAD)
    historical = bool(context["excludedCount"])
    changes = _transitions(context, previous, tasks)
    headline = LABELS[answer]
    why = _why(lead)
    owner = lead["owner"] if lead else ["Decision owner", "決策負責人"]
    step = (next(c.get("nextStep", lead["ask"]) for c in checks if c["id"] == lead["id"])
            if lead else HUMAN)
    alternative, watch = context["fallback"], context["watch"]
    if lead and lead["id"] == "consent" and lead["fit"] == "wrong-scope":
        step = ["Confirm the buyer’s written consent covers this exact change before proceeding.",
                "進行前請確認買方書面同意涵蓋本次變更。"]
    if lead and lead["id"] == "consent" and lead["state"] == "no":
        step = ["Hold this change. Seek new consent for any revised proposal.",
                "暫緩本次變更。修訂提案須另行取得同意。"]
    if context["workflow"] == "supply" and lead:
        from .chain import material_hold
        choices = [context["commitments"][p]["alternative"] for p in lead["affects"]]
        alternative = next((context["commitments"][p]["alternative"]
                            for p in lead["affects"] if p != "footprint"), choices[0])
        if lead["id"] == "terms":
            alternative = ["Pause the commitment until the buyer confirms coverage.",
                           "確認買方條款的適用範圍前，暫緩承諾。"]
        # The proposed change can be unrelated to the finding that stops it.
        # Keep the compact, consent-specific wording only for a single consent gap.
        if context.get("adhesiveOnly") and lead["id"] == "consent" and len(tasks) == 1:
            alternative = ["Defer the switch. Keep the original adhesive within its approved scope.",
                           "暫緩更換，原黏著劑僅限於既有核准範圍。"]
        else:
            first = sorted(tasks, key=_priority)[:2]
            en = " and ".join(t["name"][0] for t in first)
            zh = "、".join(t["name"][1] for t in first)
            watch = [f"Reassess when the scope or evidence changes for {en}.",
                     f"「{zh}」的範圍或佐證變更時須重審。"]
            if len(tasks) > len(first):
                watch = [watch[0] + " Check the full work list for other triggers.",
                         watch[1] + "其餘重審條件請見完整工作清單。"]
            if lead["id"] == "consent":
                alternative = ["Defer the change. Resolve every open condition before reconsidering it.",
                               "暫緩變更，處理所有未決條件後再評估。"]
        # Keep the first action and its owner, even if a separate task also holds the lot.
        alternative = material_hold({t["id"] for t in tasks}) or alternative
    if historical:
        headline = ["Historical result only", "僅供歷史回顧"]
        step, owner = HISTORICAL, ["Decision owner", "決策負責人"]
        why = [f"Later records excluded — {context['excludedCount']}. {why[0]}",
               f"未納入 {context['excludedCount']} 筆較晚紀錄。{why[1]}"]
    evidence = [{k: c[k] for k in ("id", "name", "state", "fit", "required", "basis", "sources",
                                    "affects", "refs", "scope") if k in c} for c in checks]
    commitments = context.get("commitments") or {
        c["id"]: dict(name=c["name"], required=True, evaluation=c["state"]) for c in checks}
    view = {k: context[k] for k in ("workflow", "policy", "policyHash", "assessment", "cutoff",
                                      "date", "subject", "question", "status", "requiredStatus",
                                      "excludedCount", "consequence", "economics", "outside")}
    routing = {"yes": "human-review", "no": "hold-proposal", "open": "seek-evidence"}
    view.update(watch=watch, handoff="reassess" if historical else routing[answer],
                proposalDelta=context.get("proposalDelta"), version=VERSION, languages=["en", "zh-Hant"], previous=previous["assessment"] if previous else None,
                answer=answer, requiredAnswer=required, historicalOnly=historical,
                headline=headline, reason=why, owner=owner, primary=lead["id"] if lead else None, nextStep=step,
                fallback=alternative, support=_support(checks),
                requiredSupport=_support([c for c in checks if c["required"]]),
                taskCount=len(tasks), tasks=tasks, evidence=evidence, commitments=commitments, changes=changes,
                permissions=dict(execute=False, publish=False), replayable=False,
                limits=["selected-checks-only", "unsigned", "human-authorization-required",
                        "no-decision-quality-or-probability-score"])
    return dict(**view, digest=digest(canonical(view)))


def _freight(change, inputs):
    if not change:
        return None, ["Shipment costs and emissions were not assessed.", "本次未評估運費及運輸排放。"]
    figures = dict(change, currency=inputs["currency"], massKg=inputs["massKg"], boundary="transport-legs-only")
    def signed(raw):
        return "?" if raw is None else f"{Decimal(raw):+,f}"
    days = change["daysSaved"]
    cost, carbon = signed(change["deltaCost"]), signed(change["deltaKg"])
    unit = "day" if abs(days) == 1 else "days"
    direction = "fewer" if days > 0 else "more"
    when = f"{abs(days)} {direction} modeled transit {unit}" if days else "Same modeled transit time"
    zh = ("預估運輸天數" + ("減少" if days > 0 else "增加") + f" {abs(days)} 天") if days else "預估運輸天數不變"
    emissions = (f"{carbon} kg CO₂e" if carbon != "?" else "emissions change unknown")
    carbon_zh = f"{carbon} 公斤 CO₂e" if carbon != "?" else "排放變化未知"
    money = inputs["currency"] + " " + cost
    return figures, [f"{when} · {money} · {emissions} per shipment.", f"{zh} · 每批 {money} · {carbon_zh}。"]


def _order_context(report, index):
    from .chain import fallback
    packet = report["packet"]
    case, row = packet["case"], report["history"][index]
    step = packet["steps"][index]["input"]
    model = report["model"]
    definitions = index_unique(model["promises"], "promise")
    included, outside = {}, []
    for key, p in row["promises"].items():
        if p["scope"] == "outside-review":
            outside.append(key)
        else:
            included[key] = {k: p[k] for k in ("required", "evaluation", "gaps", "triggeredBy")}
            included[key].update(name=definitions[key]["name"],
                                 alternative=fallback(key, row["changes"], definitions[key], p["gaps"]))
    checks = []
    for check in model["checks"]:
        status = row["checks"][check["id"]]
        if status["affects"]:
            checks.append(dict(**check, **status, required=any(included[k]["required"] for k in status["affects"])))
    freight, consequence = _freight(row["freight"], step["freight"])
    keys = set(row["changedInputs"])
    question = ["Is this order ready for sign-off?", "這筆訂單可以送審嗎？"]
    watch = ["Reopen if the order, applicable terms or supporting records change.",
             "訂單、適用條款或佐證變更時須重審。"]
    if keys == {"adhesive"}:
        question = ["Can we submit the adhesive change for approval?", "這次黏著劑變更可以送審嗎？"]
        watch = ["Recheck if the formulation, production line or buyer consent changes.",
                 "配方、產線或買方同意範圍變動時須重審。"]
    elif keys == {"processor"}:
        question = ["Can we submit the processor switch for approval?", "更換加工廠的提案可以送審嗎？"]
    elif "lane" in keys and keys <= {"lane", "days", "factors"}:
        question = ["Is the new delivery route ready for sign-off?", "新運輸路線可以送審嗎？"]
        watch = ["Recheck the carrier, receiving window and factors if the route changes.",
                 "路線變更時須核對承運人、收貨時段及排放係數。"]
    if freight and not keys and all(freight[k] in (0, "0") for k in ("daysSaved","deltaCost","deltaKg")):
        consequence = ["The quoted freight cost, transit time and modeled emissions are unchanged.",
                       "本次運費報價、運送時間及估計排放量均未改變。"]
    if "fiber" in included and included["fiber"]["evaluation"] == "satisfied" and keys == {"adhesive"} and (
            freight is None or all(freight[k] in (0, "0") for k in ("daysSaved","deltaCost","deltaKg"))):
        consequence = ["The fiber calculation still holds. It excludes the adhesive from the measured weight.",
                       "纖維重量計算仍成立。該計算排除黏著劑重量。"]
    # Do not copy the free-text freight methodology into agent exports.
    delta = {k: v if k != "factors" else {"detailsChanged": True}
             for k, v in row["changes"].items()}
    return dict(proposalDelta=delta, workflow="supply", policy=packet["version"], policyHash=packet["policy"],
                assessment=row["digest"], cutoff=row["cutoff"], date=case["date"],
                subject={k: case[k] for k in "entity site item buyer market order example".split()},
                adhesiveOnly=keys == {"adhesive"}, question=question, status=row["status"], requiredStatus=row["requiredStatus"],
                excludedCount=len(row["excluded"]), checks=checks, outside=outside, commitments=included,
                fallback=["Retain the current configuration pending sign-off.", "核准前維持現行組態。"],
                watch=watch, consequence=consequence, economics=freight)


def supply(report):
    return project(_order_context(report, -1), _order_context(report, -2) if len(report["history"]) > 1 else None)


def decision_history(doc):
    from .decision_view import adapt
    previous = None
    views = []
    for raw, result in zip(doc["packet"]["history"], doc["results"], strict=True):
        current = adapt(raw["draft"], result, doc["packet"]["example"])
        views.append(project(current, previous))
        previous = current
    return views


def replay(workflow, data, append=None):
    """Re-evaluate the native packet. Report summaries, saved status and UI are never input facts."""
    from . import chain, decision
    require(isinstance(data, dict), BAD)
    if workflow == "supply":
        req = chain.unpack(data)
        require(isinstance(req, dict) and ("history" not in data or "checksum" in req), BAD)
        if "checksum" in req:
            req = {"packet": req}
        if append is not None:
            decision.shape(req, "packet")
            req = {"packet": req["packet"], "step": append}
        return chain.submit(req)
    require(workflow == "decision" and append is None, BAD)
    if "history" in data:
        return decision.reopen(data)
    return dict(draft=data, result=decision.assess(data))


def summarize(workflow, record):
    """Build the corresponding view from an internal, already replayed record."""
    if workflow == "supply":
        return supply(record)
    if "packet" in record:
        return decision_history(record)[-1]
    from .decision_view import adapt
    return project(adapt(record["draft"], record["result"]))


def evaluate(workflow, data, append=None):
    return summarize(workflow, replay(workflow, data, append))


if __name__ == "__main__":
    from .brief_cli import main
    main()
