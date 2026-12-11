"""Resolve scoped issuer and simulation evidence for WSE-024's Lean rules."""

from calendar import monthrange
from datetime import date, timedelta

from .acquisition_numbers import thresholds
from .evidence import mapped_claims
from .records import ROOT, canonical, digest, load

WORKFLOW = "related-party-acquisition"
DIRECTORY = ROOT / "cases/investigations/corporate-governance-tw-related-party"
CONTRACT = ROOT / "research/releases/taiwan-wse-024-v1.json"
PREFIX = "tw.acquire."


def _pair(english, chinese):
    return {"en": english, "zh-Hant": chinese}


def _row(identifier, label, value, kind, **details):
    return {"id": identifier, "label": _pair(*label), "value": _pair(*value), "kind": kind, **details}


def _assertions(kind, facts, **reference):
    return mapped_claims(kind, {"state": "available", "facts": facts}, **reference)


def _as_of(registry, company, parameters):
    record = next((row for row in registry["records"] if row["companyId"] == company["id"]), None)
    window = registry["selectionScope"]
    accepted = bool(
        record and record["entityId"] == company["taiwanIssuer"] and record["currency"] == "TWD"
        and record["assetBasis"] == "individual-or-separate" and str(record["parValueTwd"]) == "10"
        and record["knownBy"] <= parameters["knowledgeDate"]
        and record["periodEnd"] <= parameters["actionDate"]
        and window["actionDateFrom"] <= parameters["actionDate"] <= window["actionDateThrough"]
        and window["knowledgeDateFrom"] <= parameters["knowledgeDate"] <= window["knowledgeDateThrough"]
    )
    return record if accepted else None


def _compare_approval(left, right):
    if left["date"] != right["date"]:
        return "yes" if left["date"] < right["date"] else "no"
    if left["time"] is None or right["time"] is None:
        return "unknown"
    return "yes" if left["time"] < right["time"] else "no"


def _months_before(day, months):
    absolute = day.year * 12 + day.month - 1 - months
    year, month = divmod(absolute, 12)
    return day.replace(year=year, month=month + 1, day=min(day.day, monthrange(year, month + 1)[1]))


def _event(day, time=None):
    return {"date": day.isoformat(), "time": time}


def _controls(simulation, action, knowledge, terms_id, reviewed):
    plan = _event(action, "09:00")
    if not reviewed:
        return {"occurred": "unknown"}, {"contract": plan, "submittedTermsId": None}
    payment = _event(action + timedelta(days=2), "11:00")
    mode = simulation["controls"]
    order = None if mode == "same-day-approval" else "15:00"
    if mode in {"late-approval", "same-day-approval"}:
        board_day = action
    else:
        board_day = action - timedelta(days=2 if mode == "late-disclosure" else 1)
    board = _event(board_day, order)
    audit = _event(board_day - timedelta(days=1), "10:00")
    share = _event(board_day - timedelta(days=1), "16:00")
    appraisal = _event(board_day - timedelta(days=3))
    receipt_day = board_day + timedelta(days=2 if mode == "late-disclosure" else 0)
    receipt = _event(receipt_day, "17:00")
    original_terms = f"{terms_id}-prior-proposal" if mode == "stale" else terms_id
    available = mode not in {"missing", "stale"} and board_day <= knowledge
    actual = available and board_day <= action
    appraisal_ok = actual and _months_before(action, 3) <= date.fromisoformat(appraisal["date"]) < board_day
    def known(value):
        return value if available else "unknown"
    def prior(left, first, second):
        states = {_compare_approval(left, first), _compare_approval(left, second)}
        return "no" if "no" in states else "unknown" if "unknown" in states else "yes"
    occurrence_state = "unknown"
    if actual:
        occurrence_state = "yes"
    elif simulation.get("occurrenceAssumption") == "no-prior-trigger-in-simulation":
        occurrence_state = "no"
    leaves = {
        "reportQualified": known("yes" if appraisal_ok else "no"),
        "twoReportsQualified": known("yes" if appraisal_ok else "no"),
        "appraisalOrOpinion": known("yes" if appraisal_ok else "no"),
        "packet": known("yes"),
        "auditCommitteeBeforeBoard": known(_compare_approval(audit, board)),
        "boardBeforeAction": known(prior(board, plan, payment)),
        "shareholdersBeforeAction": known(prior(share, plan, payment)),
        "costReview": known("yes"),
        "costResponse": "unknown",
        "recordsPlan": known("yes"),
        "occurred": occurrence_state,
        "disclosurePlan": known("yes"),
        "disclosureTimely": known("yes" if receipt_day <= board_day + timedelta(days=1) else "no")
                              if actual and receipt_day <= knowledge else "unknown",
    }
    timeline = {"contract": plan, "payment": payment, "submittedTermsId": original_terms if mode != "missing" else None}
    if actual:
        timeline.update({"auditCommittee": audit, "board": board, "shareholders": share,
                         "appraisal": appraisal, "occurrence": board, "occurrenceBasis": "hypothetical-board-resolution",
                         "disclosureDue": (board_day + timedelta(days=1)).isoformat()})
        if receipt_day <= knowledge:
            timeline["disclosureReceipt"] = receipt
    return leaves, timeline


def _shown_timing(timeline):
    entries = {
        "contract": ("Proposed contract", "預計簽約"), "payment": ("Proposed payment", "預計付款"),
        "sellerContract": ("Seller's prior acquisition contract", "關係人原取得契約日期"),
        "appraisal": ("Appraisal report date", "估價報告日"), "auditCommittee": ("Audit committee record", "審計委員會紀錄"),
        "board": ("Board resolution fixes material terms", "董事會決議確定主要條件"),
        "shareholders": ("Shareholder approval record when applicable", "適用時的股東會同意紀錄"),
        "occurrence": ("Statutory earliest event", "法定最早事實發生日"),
        "disclosureDue": ("Disclosure day two, Taiwan time", "公告申報第二日（臺灣時間）"),
        "disclosureReceipt": ("Designated-site submission receipt", "指定網站公告申報收件證明"),
    }
    rows = []
    for identifier, label in entries.items():
        item = timeline.get(identifier)
        text = " ".join(value for value in item.values() if value) if isinstance(item, dict) else item
        if identifier == "occurrence" and text:
            value = (f"{text} · Board resolution", f"{text} · 董事會決議")
        else:
            value = (text, text) if text else ("Unresolved", "待確認")
        rows.append(_row(identifier, label, value, "hypothetical" if text else "missing"))
    return rows


def _issuer_rows(denominator):
    rows = []
    entries = {
        "paidInCapital": ("Issuer paid-in capital, TWD", "發行人實收資本額（新臺幣）"),
        "totalAssets": ("Separate financial-report total assets, TWD", "個體或個別財報總資產（新臺幣）"),
    }
    for identifier, label in entries.items():
        item = denominator.get(identifier)
        if item:
            value = str(item["valueTwd"])
            rows.append(_row(identifier, label, (value, value), "public-evidence", sourceId=item["sourceId"],
                             locator=item.get("locator"), periodEnd=item.get("statementDate", item.get("snapshotDate")),
                             precisionTwd=item.get("precisionTwd")))
        else:
            rows.append(_row(identifier, label, ("No verified basis for selected dates", "所選日期缺少已查核基礎"), "missing"))
    return rows


def prepare(company, parameters):
    """Assemble hypothetical facts, source-scoped amounts and displayable leaves."""
    scope = load(CONTRACT)["edition"]
    versioned = load(DIRECTORY / "scenarios.json")
    registry = load(DIRECTORY / "issuer-bases.json")
    simulation = {**versioned["default"], **versioned["variants"][parameters["variant"]]}
    action, knowledge = (date.fromisoformat(parameters[key]) for key in ("actionDate", "knowledgeDate"))
    reviewed = scope["effectiveFrom"] <= parameters["actionDate"] <= scope["reviewedThrough"]
    real_property = simulation["assetKind"] == "real-property"
    amount = simulation["amountTwd"]
    related = simulation["related"]
    terms_id = digest(canonical({"issuer": company["taiwanIssuer"], "actionDate": parameters["actionDate"],
                                 "seller": "wse-024-fictional-counterparty", "terms": simulation}))
    basis = _as_of(registry, company, parameters)
    denominator = {} if basis is None else {name: basis[name] for name in ("paidInCapital", "totalAssets")}
    controls, timeline = _controls(simulation, action, knowledge, terms_id, reviewed)
    occurrence = timeline.get("occurrence", {}).get("date", parameters["actionDate"])
    capital = denominator.get("paidInCapital")
    if capital and occurrence < capital["snapshotDate"]:
        del denominator["paidInCapital"]
    prior = simulation.get("counterpartyPrior", "0") if reviewed else None
    categories = ("appraisal", "approval", "disclosure")
    lookback_date = date.fromisoformat(occurrence)
    history = {"referenceDate": occurrence, "referenceKind": "simulated-occurrence" if "occurrence" in timeline else "proposed-date",
               "scope": "Hypothetical reviewed qualifying portions by route", "entries": [] if prior == "0" else None}
    if prior not in (None, "0"):
        history["entries"] = [{"occurrenceDate": _months_before(lookback_date, 6).isoformat(),
                               "sameCounterparty": True, "assetKind": simulation["assetKind"],
                               "amountTwd": prior, "excludedFrom": []}]
    money, comparisons = thresholds({"amountTwd": amount, "assetKind": simulation["assetKind"], "history": {
        "sameCounterpartyTwd": dict.fromkeys(categories, prior), "sameProjectTwd": dict.fromkeys(categories, "0"),
    }}, denominator)
    cost_exception = "unknown"
    if real_property and reviewed:
        seller_contract = _months_before(action, 12 * simulation.get("sellerYearsBefore", 3))
        cost_exception = "yes" if seller_contract < _months_before(action, 60) else "no"
        timeline["sellerContract"] = _event(seller_contract)
    simulated = {"proposed": "yes", "related": related, "realProperty": "yes" if real_property else "no",
                 "operatingEquipment": "no" if real_property else "yes", "groupException": "yes" if simulation.get("groupException") else "no",
                 "costException": cost_exception,
                 "costShortfall": "yes" if simulation.get("valuationShortfall") else "no" if controls.get("costReview") == "yes" or cost_exception == "yes" else "unknown"}
    context = {"entityId": company["taiwanIssuer"], "termsId": terms_id, "recordedAt": parameters["knowledgeDate"], "scenarioVersion": versioned["version"]}
    claims = [_assertions("hypothetical", {PREFIX + key: val for key, val in simulated.items()}, **context)]
    for key, value in controls.items():
        provenance = "missing-internal" if value == "unknown" else "hypothetical"
        claims.append(_assertions(provenance, {PREFIX + key: value}, **context, submittedTermsId=timeline["submittedTermsId"]))
    for key, state in money.items():
        denominator_id = {"capital20": "paidInCapital", "assets10": "totalAssets"}.get(key.rsplit(".", 1)[-1])
        source = denominator.get(denominator_id, {})
        claims.append(_assertions("derived", {key: state}, **context, sourceId=source.get("sourceId"),
                                  thresholdId=key.removeprefix(PREFIX)))
    # Deferral changes future intent. The same occurrence and its administrative evidence survive.
    surviving = {PREFIX + name for name in ("related", "realProperty", "operatingEquipment", "occurred",
                                            "disclosurePlan", "disclosureTimely", "recordsPlan")}
    deferred = [_assertions("hypothetical", {PREFIX + "proposed": "no"}, **context)]
    for group in claims:
        known = {key: items for key, items in group.items() if key in surviving or key.startswith(PREFIX + "disclosure.")}
        if known:
            deferred.append(known)
    relation = {"yes": ("Related in the simulation", "假設具有關係人身分"), "no": ("Unrelated in the simulation", "假設不具關係人身分"),
                "unknown": ("Related-party classification unresolved", "關係人分類待確認")}[related]
    kind = ("Ownership of existing real property", "現有不動產所有權") if real_property else ("Equipment for operating use", "供營業使用之設備")
    inputs = [
        _row("scenario", ("Transaction", "交易"), ("Fictional domestic cash acquisition", "虛構國內現金取得"), "hypothetical"),
        _row("asset", ("Asset", "資產"), kind, "hypothetical"),
        _row("process", ("Approval route assumed", "假設核准程序"), ("Ordinary audit committee and board route", "通常審計委員會與董事會程序"), "hypothetical"),
        _row("relationship", ("Counterparty relationship", "交易相對人關係"), relation, "missing" if related == "unknown" else "hypothetical"),
        _row("price", ("Current consideration, TWD", "本次交易金額（新臺幣）"), (amount, amount), "hypothetical"),
        _row("history", ("Eligible trailing-year same-counterparty amounts", "近一年同一相對人符合計入的金額"),
             (prior, prior) if prior is not None else ("History unresolved", "交易紀錄待確認"), "missing" if prior is None else "hypothetical"),
        *_issuer_rows(denominator),
    ]
    if simulation["controls"] in {"missing", "stale"}:
        inputs.append(_row("documents", ("Internal approvals and valuation package", "內部核准與評價資料"),
                           ("Documents needed for current terms", "需取得本次條件適用之文件"), "missing"))
    if simulation.get("occurrenceAssumption"):
        inputs.append(_row("occurrenceAssumption", ("Scenario stage", "情境階段"),
                           ("Assumes no previous statutory event in this proposal", "假設本提案尚無先前的法定事實發生"), "hypothetical"))
    gaps = []
    if not reviewed:
        gaps.append("The selected transaction date falls outside the reviewed FSC edition window.")
    return {
        "bundle": load(DIRECTORY / "bundle.json"), "sources": registry["sources"],
        "claims": {"acquire-as-proposed": claims, "defer-acquisition": deferred}, "gaps": gaps,
        "evidence": {"title": _pair("Hypothetical related-party acquisition", "關係人資產取得假設情境"),
                     "termsId": terms_id, "inputs": inputs, "thresholds": comparisons, "timing": _shown_timing(timeline),
                     "timeline": timeline, "lookback": history, "scenarioVersion": versioned["version"]},
    }
