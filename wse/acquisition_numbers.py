"""Derive scoped acquisition threshold facts from exact TWD evidence."""

import re


_SOURCE_URL = "https://law.fsc.gov.tw/LawContent.aspx?id=FL021987"
_CATEGORIES = {
    "appraisal": ("Appraisal", "鑑價", "12"),
    "approval": ("Approval", "核准", "15(6)"),
    "disclosure": ("Disclosure", "公告申報", "31(3)"),
}
_THRESHOLD_LABELS = {
    "capital20": ("20% of paid-in capital", "實收資本額百分之二十"),
    "fixed300m": ("NT$300 million", "新臺幣三億元"),
    "fixed1b": ("NT$1 billion", "新臺幣十億元"),
    "assets10": ("10% of total assets", "總資產百分之十"),
}
_LANES = {
    "sameCounterpartyTwd": ("Same counterparty and asset type", "同一交易相對人及同一性質標的"),
    "sameProjectTwd": ("Same real-property development project", "同一不動產開發計畫"),
}
_TRIGGER_ARTICLES = {
    "appraisal": {"capital20": "9(1)", "fixed300m": "9(1)", "fixed1b": "9(1)", "assets10": "14(1)"},
    "approval": {"capital20": "15(1)", "fixed300m": "15(1)", "assets10": "15(1), 15(5)"},
    "disclosure": {"capital20": "31(1)(1)", "fixed300m": "31(1)(1)", "assets10": "31(1)(1)"},
}


def _amount(value, field, *, allow_zero=False):
    if not isinstance(value, str) or not re.fullmatch(r"0|[1-9][0-9]*", value):
        raise ValueError(f"{field} must be a canonical TWD integer string")
    parsed = int(value)
    if not allow_zero and parsed == 0:
        raise ValueError(f"{field} must be positive")
    return parsed


def _precision(record):
    value = record.get("precisionTwd", 0)
    if type(value) is int and value >= 0:
        return value
    return _amount(value, "denominator.precisionTwd", allow_zero=True)


def _history_basis(current, asset_kind, history, category):
    lanes = ["sameCounterpartyTwd"]
    if asset_kind == "real-property":
        lanes.append("sameProjectTwd")

    known_totals = [current]
    complete = True
    records = []
    for lane in lanes:
        evidence = history.get(lane)
        if evidence is not None and not isinstance(evidence, dict):
            raise ValueError(f"history.{lane} must be an object or null")
        raw = evidence.get(category) if evidence is not None else None
        english, chinese = _LANES[lane]
        if raw is None:
            complete = False
            records.append({
                "id": lane, "label": {"en": english, "zh-Hant": chinese},
                "netPriorTwd": None, "includingCurrentTwd": None,
            })
            continue
        prior = _amount(raw, f"history.{lane}.{category}", allow_zero=True)
        total = current + prior
        known_totals.append(total)
        records.append({
            "id": lane, "label": {"en": english, "zh-Hant": chinese},
            "netPriorTwd": str(prior), "includingCurrentTwd": str(total),
        })

    lower = max(known_totals)
    upper = lower if complete else None
    return lower, upper, {
        "currentAmountTwd": str(current),
        "historyCategory": category,
        "aggregationMethod": "maximum-of-separate-qualifying-amounts",
        "historyLanes": records,
        "minimumAmountTwd": str(lower),
        "maximumAmountTwd": str(upper) if upper is not None else None,
    }


def _decision(lower_cross, upper_cross, minimum_threshold, maximum_threshold):
    if lower_cross >= maximum_threshold:
        return "yes", "minimum-reaches-threshold"
    if upper_cross is None:
        return "unknown", "incomplete-qualifying-history"
    if upper_cross < minimum_threshold:
        return "no", "maximum-below-threshold"
    return "unknown", "reported-precision-straddles-threshold"


def _compare_fixed(lower, upper, threshold):
    state, reason = _decision(lower, upper, threshold, threshold)
    return state, reason, {
        "operation": "at-least", "thresholdTwd": str(threshold),
        "minimumTest": {"left": str(lower), "right": str(threshold)},
        "maximumTest": {"left": str(upper), "right": str(threshold)} if upper is not None else None,
    }


def _compare_ratio(lower, upper, ratio, denominator_id, record):
    numerator, divisor = ratio
    comparison = {
        "operation": "at-least",
        "ratio": {"numerator": numerator, "denominator": divisor},
        "denominatorId": denominator_id,
        "denominator": record,
    }
    if record is None:
        return "unknown", "scoped-denominator-unavailable", comparison
    if not isinstance(record, dict):
        raise ValueError(f"{denominator_id} must be an object or null")

    value = _amount(record.get("valueTwd"), f"{denominator_id}.valueTwd")
    precision = _precision(record)
    # Keep twice the TWD values so half-dollar endpoints stay exact.
    denominator_lower = max(0, value * 2 - precision)
    denominator_upper = value * 2 + precision
    comparison["denominatorInterval"] = {
        "minimumNumeratorTwd": str(denominator_lower),
        "maximumNumeratorTwd": str(denominator_upper),
        "denominator": 2,
    }
    if denominator_lower == 0:
        return "unknown", "denominator-interval-not-strictly-positive", comparison

    lower_cross = lower * 2 * divisor
    upper_cross = upper * 2 * divisor if upper is not None else None
    minimum_threshold = denominator_lower * numerator
    maximum_threshold = denominator_upper * numerator
    state, reason = _decision(lower_cross, upper_cross, minimum_threshold, maximum_threshold)
    comparison["minimumTest"] = {"left": str(lower_cross), "right": str(maximum_threshold)}
    comparison["maximumTest"] = (
        {"left": str(upper_cross), "right": str(minimum_threshold)} if upper_cross is not None else None
    )
    return state, reason, comparison


def _evidence_value(lower, upper):
    amount = f"NT${lower:,}"
    if upper is None:
        return {"en": f"At least {amount}. Lookback incomplete.", "zh-Hant": f"至少 {amount}。回溯資料未齊。"}
    return {"en": amount, "zh-Hant": amount}


def thresholds(transaction, denominator):
    """Return four-valued leaf facts and provenance rows for normalized inputs."""
    current = _amount(transaction["amountTwd"], "transaction.amountTwd")
    asset_kind = transaction["assetKind"]
    if asset_kind not in ("real-property", "operating-equipment"):
        raise ValueError("unsupported acquisition asset kind")
    history = transaction["history"]
    if not isinstance(history, dict):
        raise ValueError("transaction.history must be an object")
    if not isinstance(denominator, dict):
        raise ValueError("acquisition denominators must be an object")

    facts, rows = {}, []
    for category, (english, chinese, history_article) in _CATEGORIES.items():
        lower, upper, basis = _history_basis(current, asset_kind, history, category)
        checks = {
            "capital20": _compare_ratio(lower, upper, (1, 5), "paidInCapital", denominator.get("paidInCapital")),
            "fixed300m": _compare_fixed(lower, upper, 300_000_000),
            "assets10": _compare_ratio(lower, upper, (1, 10), "totalAssets", denominator.get("totalAssets")),
        }
        if category == "appraisal":
            checks["fixed1b"] = _compare_fixed(lower, upper, 1_000_000_000)
        for key, (state, reason, comparison) in checks.items():
            threshold_english, threshold_chinese = _THRESHOLD_LABELS[key]
            identifier = f"tw.acquire.{category}.{key}"
            articles = [*_TRIGGER_ARTICLES[category][key].split(", "), history_article, "31(2)"]
            if key in ("capital20", "assets10"):
                articles.append("35(2)" if key == "capital20" else "35(1)")
            facts[identifier] = state
            rows.append({
                "id": identifier,
                "label": {"en": f"{english} · {threshold_english}", "zh-Hant": f"{chinese}・{threshold_chinese}"},
                "value": _evidence_value(lower, upper),
                "kind": "derived",
                "state": state,
                "reason": reason,
                "basis": basis,
                "comparison": comparison,
                "source": {"url": _SOURCE_URL, "articles": articles},
            })
    return facts, rows
