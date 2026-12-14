"""Check reviewed evidence for one proposed action under a fictional internal policy."""

from copy import deepcopy
import re

from .atlas import STATES, day, fields, input_names, require
from .board import resolve_groups
from .records import ROOT, canonical, digest, index_unique
from .service import evaluate


SCHEMA = "wse-scope-match/1"
EXAMPLES = ROOT / "cases/match"
POLICY = dict(id="scope-review/1", kind="fictional-internal-policy",
              knownFrom="2026-12-14", effectiveFrom="2026-12-14")
EVENT = ("key", "ref", "reviewer", "recorded", "validFrom", "validThrough", "state", "scope")
VALUES = {"balance": ("gross", "restricted"), "availability": ("availableOn",)}
LOT = ("entity", "site", "tool", "supplier", "part", "revision", "lot", "buyer")
PURPOSE = ("entity", "processor", "dataset", "purpose", "destination", "clause")
POOL = ("entity", "pool", "account", "currency", "amount")
SUBJECT = {"lot": LOT, "purpose": PURPOSE, "pool": POOL}

# Each key is one replacement stream. A certificate can follow a lot across
# tools. A technical qualification cannot follow a change in the tool itself.
BINDINGS = {
    "lot": {
        "qualification": ("entity", "site", "tool", "supplier", "part", "revision"),
        "coa": ("entity", "site", "supplier", "part", "revision", "lot"),
        "buyer": LOT,
    },
    "purpose": {
        "clause": PURPOSE,
        "controller": PURPOSE,
        "processor": ("entity", "processor", "dataset", "clause"),
        "destination": PURPOSE,
    },
    "pool": {
        "balance": ("entity", "pool", "account", "currency"),
        "authority": POOL,
        "availability": POOL,
    },
}

# Domain, display label, owner and evidence to request, in review order above.
CHECKS = {
    "qualification": (
        "product-safety-quality", ["Tool qualification", "設備適用性驗證"], ["Equipment engineering", "設備工程部"],
        ["Verify this supplier's part and revision on the named tool at this site.",
         "請核對此供應商的零件和版次是否已在指定廠區與機台通過驗證。"]),
    "coa": (
        "product-safety-quality", ["Certificate of analysis", "批次分析證明"], ["Quality assurance", "品保部"],
        ["Obtain the supplier's analysis certificate for this lot, part revision and receiving site.",
         "請向供應商索取符合本批號、零件版次及收貨廠區的分析證明。"]),
    "buyer": (
        "contracts-ip-competition", ["Buyer approval", "買方核准"], ["Account lead", "客戶主管"],
        ["Obtain written buyer approval for this lot, revision, site and tool before installation.",
         "安裝前，請取得買方對本批號、版次、廠區及機台的書面核准。"]),
    "clause": (
        "contracts-ip-competition", ["Clause applicability", "條款適用性"], ["Contract counsel", "合約法務"],
        ["Record whether the named processing clause applies to this proposed use and destination.",
         "請確認並記錄指定的資料處理條款是否適用於本次用途及目的地。"]),
    "controller": (
        "privacy-data", ["Controller consent", "資料控管者同意"], ["Data steward", "資料管理人"],
        ["Obtain written controller consent for model training on these records by this vendor at this destination.",
         "請取得資料控管者書面同意，允許此供應商在指定地點用這批資料訓練模型。"]),
    "processor": (
        "privacy-data", ["Processor appointment", "受託處理者資格"], ["Vendor risk team", "供應商風險團隊"],
        ["Confirm the appointment of this processor for the named records and agreement.",
         "請核對合約與資料範圍，確認指定供應商已受託處理這批資料。"]),
    "destination": (
        "privacy-data", ["Processing destination", "資料處理地點"], ["Information security", "資訊安全部"],
        ["Verify the processing location for this vendor, dataset and training purpose.",
         "請重新確認此供應商為訓練模型處理這批資料的地點。"]),
    "balance": (
        "corporate-governance", ["Unrestricted balance", "可動用餘額"], ["Subsidiary finance", "子公司財務部"],
        ["Reconcile the subsidiary's own balance and restrictions through the draw date.",
         "請核對提取日子公司本身的餘額及受限制金額。"]),
    "authority": (
        "corporate-governance", ["Draw authority", "提取授權"], ["Company secretary", "公司秘書"],
        ["Confirm the subsidiary's mandate for this amount, pool, account and date.",
         "請確認子公司的授權涵蓋本次金額、資金池、帳戶及日期。"]),
    "availability": (
        "corporate-governance", ["Bank confirmation", "銀行到款確認"], ["Treasury", "資金調度部"],
        ["Obtain bank confirmation that the subsidiary can access the requested amount by the draw date.",
         "請取得銀行確認，證明子公司最晚於提取日可動用所需金額。"]),
}
REFERRAL = {
    "lot": (["Fab manager", "廠長"],
            ["Refer the part change for human review. Confirm installation safety separately.",
             "請將零件變更送交人工審查，並另行確認安裝安全。"]),
    "purpose": (["Privacy lead", "隱私主管"],
                ["Refer this use for human review. Check the legal basis and individual rights separately.",
                 "請將本次用途送交人工審查，並另行核對法律依據及當事人權利。"]),
    "pool": (["Subsidiary treasurer", "子公司財務主管"],
             ["Refer the proposed draw for human review. Check current cash movements before any instruction.",
              "請將提取計畫送交人工審查，並在發出任何指示前核對最新資金異動。"]),
}
STATUS = {"blocked-under-assessed-rules": "hold", "review-required": "investigate",
          "ready-within-assessed-scope": "human-review"}
HANDOFF = {"hold": "hold-proposal", "investigate": "seek-evidence", "human-review": "human-review"}


def _question(case, subject):
    if case == "lot":
        return [f"Can the fab install lot {subject['lot']} on {subject['tool']}?",
                f"晶圓廠能將 {subject['lot']} 批次的零件裝上 {subject['tool']} 嗎？"]
    if case == "pool":
        amount = f"{subject['amount']:,}"
        return [f"Can the subsidiary draw NT${amount} from the pool?", f"子公司能從資金池提取新臺幣 {amount} 元嗎？"]
    return ["Can the vendor train a model on support tickets?", "供應商能用客服工單訓練模型嗎？"]


def _identifiers(obj, keys):
    input_names(obj, keys)
    for k in keys:
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", obj[k]), "Use short opaque identifiers")


def _money(value, minimum=0):
    require(type(value) is int and minimum <= value <= 10**15, "Expected whole currency units")


def _dimensions(obj, keys):
    fields(obj, keys)
    _identifiers(obj, set(keys) - {"amount", "actionDate"})
    if "actionDate" in obj:
        day(obj["actionDate"])
    if "amount" in obj:
        _money(obj["amount"], 1)
    if "currency" in obj:
        require(re.fullmatch("[A-Z]{3}", obj["currency"]), "Expected a currency code")


def _validate(packet, cutoff):
    fields(packet, ("schema", "case", "context", "subject", "records"))
    case, ctx, subject = packet["case"], packet["context"], packet["subject"]
    require(packet["schema"] == SCHEMA and isinstance(case, str) and case in SUBJECT, "Unknown scope review")
    fields(ctx, ("proposalId", "policy", "preparedOn", "actionDate"))
    _identifiers(ctx, ("proposalId",))
    start, action = day(ctx["preparedOn"]), day(ctx["actionDate"])
    require(ctx["policy"] == POLICY["id"] and POLICY["knownFrom"] <= start <= day(cutoff)
            and start <= action and POLICY["effectiveFrom"] <= action, "Check the policy and proposal dates")
    _dimensions(subject, SUBJECT[case])
    if case == "pool":
        require(subject["currency"] == "TWD", "This policy uses TWD")
    if case == "purpose":
        require(subject["purpose"] == "model-training", "Expected a proposed training use")
    rows = packet["records"]
    require(isinstance(rows, list) and len(rows) <= 512, "Supply at most 512 evidence records")
    refs = set()
    for row in rows:
        require(isinstance(row, dict) and set(EVENT) <= row.keys(), "Incomplete evidence record")
        key, state = row["key"], row["state"]
        require(isinstance(key, str) and key in BINDINGS[case] and state in STATES, "Unknown stream or state")
        quantities = VALUES.get(key, ()) if state == "yes" else ()
        fields(row, (*EVENT, *quantities))
        _identifiers(row, ("ref", "reviewer"))
        ref = row["ref"].casefold()
        require(ref not in refs, "Each event needs a distinct reference")
        refs.add(ref)
        require(start <= day(row["recorded"]) <= action and day(row["validFrom"]) <= day(row["validThrough"]),
                "Check recording and validity dates")
        _dimensions(row["scope"], ("proposalId", "actionDate", *BINDINGS[case][key]))
        if state == "yes" and key == "balance":
            _money(row["gross"])
            _money(row["restricted"])
            require(row["restricted"] <= row["gross"], "Restrictions exceed gross balance")
        if state == "yes" and key == "availability":
            day(row["availableOn"])


def _binding(case, key, scope):
    return dict(entity=scope["entity"], site=scope.get("site", "no-site"),
                period=scope["actionDate"], scope=digest(canonical([SCHEMA, POLICY, case, key, scope])))


def _resolve(visible, cutoff):
    case, ctx = visible["case"], visible["context"]
    groups, support = [], {}
    for key, dimensions in BINDINGS[case].items():
        expected = {k: ctx[k] for k in ("proposalId", "actionDate")}
        expected.update({k: visible["subject"][k] for k in dimensions})
        records = sorted((r for r in visible["records"] if r["key"] == key),
                         key=lambda r: (r["recorded"], r["ref"]))
        history, wire = [], []
        for row in records:
            valid = row["validFrom"] <= ctx["actionDate"] <= row["validThrough"]
            state = row["state"] if valid or row["state"] == "withdrawn" else "unknown"
            # Keep every replacement in the Lean stream, including expired and off-scope records.
            wire.append(dict(**_binding(case, key, row["scope"]), recorded=row["recorded"], state=state))
            history.append(dict(**row, validOnAction=valid,
                                differences=[k for k in expected if expected[k] != row["scope"][k]],
                                disposition="current" if row["recorded"] == records[-1]["recorded"] else "superseded"))
        groups.append(dict(id=key, **_binding(case, key, expected), records=wire))
        support[key] = dict(expected=expected, records=history)
    resolved, receipt, permission = resolve_groups(cutoff, "none", groups, support)
    require(permission is False and resolved.keys() == BINDINGS[case].keys(), "Invalid evidence result")
    for group in resolved.values():
        fields(group, ("expected", "records", "state", "fit"))
        # Guard the translation boundary before using an amount or reporting a refusal.
        if group["state"] in ("yes", "no"):
            current = _current(group)
            require(group["fit"] == "matched" and current and all(
                r["state"] == group["state"] and r["validOnAction"] and not r["differences"]
                for r in current), "Unsupported evidence result")
    return resolved, receipt


def _current(support):
    return [r for r in support["records"] if r["disposition"] == "current"]


def _funds(packet, evidence, facts):
    # A batch of identical endorsements may still disagree on amounts or dates.
    # Supply that conflict to Lean instead of choosing an arbitrary value.
    funds = dict(gross=None, restricted=None, net=None, shortfall=None, availableOn=None)
    for key, names in VALUES.items():
        predicate = key + "-test"
        facts[predicate] = "unknown"
        if evidence[key]["state"] != "yes":
            continue
        values = {tuple(r[k] for k in names) for r in _current(evidence[key])}
        if len(values) != 1:
            facts[predicate] = "conflict"
            continue
        funds.update(zip(names, values.pop()))
        if key == "balance":
            net = funds["gross"] - funds["restricted"]
            funds.update(net=net, shortfall=max(0, packet["subject"]["amount"] - net))
            passed = funds["shortfall"] == 0
        else:
            passed = funds["availableOn"] <= packet["context"]["actionDate"]
        facts[predicate] = "yes" if passed else "no"
    return funds


def _fact(key):
    return dict(op="fact", key=key)


def _rule(case, key):
    # The named clause asks an applicability question. A separate internal
    # policy requires affirmative controller consent even when the clause is out.
    applies = _fact("clause") if key == "clause" else {"op": "true"}
    requires = {"op": "true"} if key == "clause" else _fact(key)
    if key in VALUES:
        requires = dict(op="all", args=[_fact(key), _fact(key + "-test")])
    return dict(id=key, interpretationId=f"scope-match.v1.{case}.{key}", profiles=[case],
                domains=[CHECKS[key][0]], effect="block", applies=applies, requires=requires,
                knownFrom=POLICY["knownFrom"], **{"from": POLICY["effectiveFrom"]})


def _evaluate(case, action, cutoff, packet_hash, facts):
    rules = [_rule(case, k) for k in BINDINGS[case]]
    wire = dict(schemaVersion="1.0.0", decisionId="ScopeMatch-" + packet_hash, profile=case,
                actionDate=action, knowledgeDate=cutoff, proposedAlternativeId=case, coverageGaps=[],
                rules=rules, alternatives=[dict(id=case, label="Proposed action", costs=[], facts=facts)])
    result, receipt = evaluate(wire)
    rows = index_unique(result["alternatives"], "scope review")
    require(rows.keys() == {case} and all(result[k] == wire[k] for k in
            ("schemaVersion", "decisionId", "profile", "actionDate", "knowledgeDate", "proposedAlternativeId"))
            and result["outsideKnowledgeWindow"] == [] and result["coverageGaps"] == [],
            "Unexpected scope evaluation")
    row = rows[case]
    findings = {f["ruleId"]: f for f in row["findings"]}
    require(len(findings) == len(row["findings"]) and findings.keys() == BINDINGS[case].keys()
            and row["status"] in STATUS and result["status"] == row["status"], "Incomplete evaluation")
    for rule in rules:
        key = rule["id"]
        finding = findings[key]
        fields(finding, ("ruleId", "interpretationId", "interpretationReview", "domains", "applicability",
                         "applicabilityEvidence", "evidence", "evaluation", "reason"))
        require(finding["interpretationId"] == rule["interpretationId"] and finding["domains"] == rule["domains"]
                and finding["interpretationReview"] == "research", "Unexpected interpretation")
        if finding["evaluation"] == "satisfied":
            require(finding["applicability"] == "applicable" and finding["evidence"] == "sufficient"
                    and facts[key] == "yes" and (key not in VALUES or facts[key + "-test"] == "yes"),
                    "Unsupported positive finding")
    status = STATUS[row["status"]]
    require(result["recommendation"]["eligibleIds"] == ([case] if status == "human-review" else []),
            "Inconsistent eligibility")
    return status, findings, receipt


def _reason(key, result, evidence):
    evaluation = result["evaluation"]
    if evaluation == "not-applicable":
        require(key == "clause" and evidence["state"] == "no", "Unsupported exemption")
        return evaluation
    if evaluation == "satisfied":
        return "matched"
    if evaluation == "blocked":
        if evidence["state"] == "no":
            return "rejected"
        return {"balance": "shortfall", "availability": "late"}[key]
    require(evaluation == "unresolved", "Unexpected evaluation")
    if result["evidence"] == "conflicting":
        return "conflict"
    fit = evidence["fit"]
    if fit.startswith("wrong-"):
        return "wrong-scope"
    if fit == "unknown" and any(not r["validOnAction"] for r in _current(evidence)):
        return "outside-validity"
    require(fit in ("missing", "withdrawn", "unknown", "conflict"), "Unexpected evidence fit")
    return fit


def _finding(key, result, evidence):
    _, label, owner, request = CHECKS[key]
    reason = _reason(key, result, evidence)
    if reason == "shortfall":
        request = ["Reduce the proposed draw or document additional unrestricted funds for the subsidiary.",
                   "請降低提取金額，或提供子公司有額外可動用資金的證明。"]
    if reason == "late":
        request = ["Confirm an earlier value date with the bank or resubmit for a later draw.",
                   "請向銀行確認能否提早到款，或改期提取並重新送審。"]
    if reason == "rejected":
        request = ["Keep the proposal on hold. " + request[0], "請暫緩提案。" + request[1]]
    if reason == "conflict":
        request = ["Reconcile the conflicting records. " + request[0], "請先釐清相互矛盾的紀錄。" + request[1]]
    if reason in ("matched", "not-applicable"):
        request = ["Retain the review and recheck any change in scope.", "請保存審查紀錄，範圍變更時重新核對。"]
    return dict(result, id=key, label=label, owner=owner, nextStep=request, reason=reason,
                ruleReason=result["reason"], **evidence)


def review(packet, cutoff):
    """Assess a fixed proposal using only records in hand by the inclusive cutoff."""
    _validate(packet, cutoff)
    case, ctx, subject = packet["case"], packet["context"], packet["subject"]
    rows = [r for r in packet["records"] if r["recorded"] <= cutoff]
    excluded = len(packet["records"]) - len(rows)
    visible = dict(packet, records=rows)
    packet_hash = digest(canonical(visible))
    evidence, evidence_run = _resolve(visible, cutoff)
    facts = {key: support["state"] for key, support in evidence.items()}
    funds = _funds(visible, evidence, facts) if case == "pool" else None
    status, results, runtime = _evaluate(case, ctx["actionDate"], cutoff, packet_hash, facts)
    findings = [_finding(k, results[k], evidence[k]) for k in BINDINGS[case]]
    blocked = [f["id"] for f in findings if f["evaluation"] == "blocked"]
    opened = [f["id"] for f in findings if f["evaluation"] == "unresolved"]
    require((status == "hold") == bool(blocked) and (status == "human-review") == (not (opened or blocked)),
            "Inconsistent assessment status")
    owner, step = REFERRAL[case]
    if blocked or opened:
        first = next(f for f in findings if f["id"] == (blocked or opened)[0])
        owner, step = first["owner"], first["nextStep"]
    historical = bool(excluded) or cutoff > ctx["actionDate"]
    return deepcopy(dict(schema="wse-scope-match-result/1", simulated=True, case=case, context=ctx,
                         subject=subject, question=_question(case, subject), cutoff=cutoff, policy=POLICY,
                         status=status, blocking=blocked, open=opened, owner=owner, nextStep=step,
                         findings=findings, facts=facts, funds=funds, excludedLater=excluded,
                         historicalOnly=historical, handoff="reassess" if historical else HANDOFF[status],
                         visiblePacketSha256=packet_hash, engine={**evidence_run, **runtime},
                         coverage="Fictional evidence checks only. Independent professional review required.",
                         executionAuthorized=False, permissions=dict(approve=False, execute=False, publish=False)))
