"""Map exact assurance statements to a selected claim for Lean evaluation."""

from decimal import Decimal
import re

from .evidence import mapped_claims
from .records import ROOT, load

PACKAGE = ROOT / "cases/investigations/assurance-ethics-tw-evidence-fit"
DEFAULTS = {"period": "fy2025", "boundary": "stated", "level": "reasonable"}
FACETS = ("document-available", "direct-verification", "issuer", "metric", "unit", "amount",
          "period", "boundary", "procedure", "inventory-criteria", "level")


def _pair(en, zh):
    return {"en": en, "zh-Hant": zh}


def _display(value):
    return _pair(value, value)


def _row(identifier, en, zh, value, kind, source=None):
    row = {"id": identifier, "label": _pair(en, zh), "value": value, "kind": kind}
    if source:
        row["sourceId"] = source
    return row


def _request_inputs(parameters):
    overrides = parameters.get("inputs", {})
    if not isinstance(overrides, dict):
        raise ValueError("Assurance inputs must be a mapping of choice keys to values.")
    fields = load(PACKAGE / "workflow.json")["workflow"]["inputFields"]
    allowed = {field["id"]: {item["value"] for item in field["options"]} for field in fields}
    if any(key not in allowed or not isinstance(value, str) or value not in allowed[key]
           for key, value in overrides.items()):
        raise ValueError("Unknown assurance input or unsupported value.")
    return {**DEFAULTS, **overrides}


def _example(record, criteria, variant):
    candidate = {
        "reportId": "WSE-027-SIMULATED-OPINION-V1",
        "provider": "Illustrative verifier",
        "subject": "scope1-emissions",
        "entityId": record["issuerEntityId"],
        "period": ("2025-01-01", "2025-12-31"),
        "issuedOn": "2026-10-01",
        "knownBy": "2026-12-11",
        "boundaryId": record["claim"]["boundaryId"],
        "amount": record["claim"]["amount"],
        "unit": "tCO2e",
        "procedure": criteria["requiredProcedure"],
        "criteria": criteria["requiredInventoryCriteria"],
        "level": "reasonable",
        "direct": True,
        "basis": _pair("Illustrative signed engagement terms and conclusion.", "簽署案件條件及結論之假設範例。"),
    }
    differences = {
        "wrong-period": {"period": ("2024-01-01", "2024-12-31")},
        "wrong-boundary": {"boundaryId": "example-single-site"},
        "wrong-criteria": {"criteria": "ILLUSTRATIVE-OTHER-CRITERIA"},
        "wrong-level": {"level": "limited"},
    }
    return {**candidate, **differences.get(variant, {})}


def _select(record, criteria, variant, registry):
    if variant in {"baseline", "underlying"}:
        key = "umbrella" if variant == "baseline" else variant
        original = record.get(key)
        if original is None:
            return None
        source = registry[original["sourceId"]]
        return {**original, "period": tuple(original["period"]),
                "knownBy": source["knownBy"], "sourceVersion": source["version"]}
    if variant == "missing-evidence":
        return None
    return _example(record, criteria, variant)


def _compare(candidate, key, expected):
    observed = candidate.get(key)
    if observed is None or expected is None:
        return "unknown"
    return "yes" if expected == observed else "no"


def _fact_states(candidate, target):
    if candidate is None:
        return dict.fromkeys(FACETS, "unknown")
    return {
        "document-available": "yes",
        "direct-verification": _compare(candidate, "direct", True),
        "issuer": _compare(candidate, "entityId", target["entityId"]),
        "metric": _compare(candidate, "subject", target["subject"]),
        "unit": _compare(candidate, "unit", target["unit"]),
        "amount": _compare(candidate, "amount", target["amount"]),
        "period": _compare(candidate, "period", target["period"]),
        "boundary": _compare(candidate, "boundaryId", target["boundaryId"]),
        "procedure": _compare(candidate, "procedure", target["procedure"]),
        "inventory-criteria": _compare(candidate, "criteria", target["criteria"]),
        "level": _compare(candidate, "level", target["level"]),
    }


def _claims(states, company_id, known, action, evidence_mode, candidate=None):
    facts = {f"tw.assurance.fit.{key}": value for key, value in states.items()}
    candidate = candidate or {}
    return mapped_claims(evidence_mode, {"state": "available", "facts": facts}, companyId=company_id,
                         actionDate=action, reportedAt=candidate.get("issuedOn"), knownBy=known, sourceId=candidate.get("sourceId"),
                         sourceVersion=candidate.get("sourceVersion"),
                         statementId=candidate.get("reportId"), locator=candidate.get("locator"))


def display_quantity(value):
    """Keep the reported scale, including trailing zeroes. Never round to an integer."""
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.[0-9]+)?", str(value)):
        raise ValueError("Use a nonnegative decimal quantity.")
    return f"{Decimal(str(value)):,f}"


def _target_rows(record, target, inputs, amount_is_public):
    claim = record["claim"]
    source = claim["sourceId"] if amount_is_public else None
    if inputs["boundary"] == "expanded":
        boundary = _pair("Facilities beyond the documented population", "超出文件範圍的設施")
    elif amount_is_public:
        boundary = claim["boundary"]
    else:
        boundary = _pair("Documented population to be confirmed at this cutoff", "須確認該時間點的文件範圍")
    amount = _display(f'{display_quantity(target["amount"])} tCO2e') if target["amount"] is not None else _pair(
        "Evidence needed for this population and period", "須補充該母體及期間的資料")
    return [
        _row("metric", "Scope 1 statement", "範疇一聲明", amount, "public-evidence" if source else "missing", source),
        _row("population", "Requested population", "指定報告母體", boundary, "derived"),
        _row("claim-period", "Requested reporting period", "指定報告期間", _display(" — ".join(target["period"])), "derived"),
        _row("claim-level", "Requested level", "指定確信程度", _pair("Reasonable", "合理確信") if target["level"] == "reasonable"
             else _pair("Limited", "有限確信"), "derived"),
        _row("claim-procedure", "Requested verification procedure", "指定查證程序", _display(target["procedure"]), "derived"),
        _row("claim-criteria", "Requested inventory criteria", "指定盤查準則", _display(target["criteria"]), "derived"),
        _row("claim-basis", "Public claim source", "公開聲明來源", claim["basis"] if source else _pair(
            "Selected public claim is unresolved at these dates or scope", "所選日期或範圍的公開聲明待確認"),
             "public-evidence" if source else "missing", source),
    ]


def _statement_rows(candidate, variant):
    if candidate is None:
        description = _pair("Exact signed scoped report needed at this cutoff", "須取得該時間點適用、範圍明確的簽署意見")
        if variant == "missing-evidence":
            description = _pair("Illustrative case with missing signed engagement evidence", "缺少簽署案件證據的假設範例")
        return [_row("document", "Supporting document", "支持文件", description, "missing")]
    source = candidate.get("sourceId")
    kind = "public-evidence" if source else "hypothetical"
    description = candidate.get("limitation", candidate.get("basis"))
    level = {"reasonable": _pair("Reasonable", "合理確信"), "limited": _pair("Limited", "有限確信")}
    disclosure_labels = {
        "population": ("Opinion population and correspondence", "意見涵蓋母體及對應"),
        "complete": ("Published document completeness", "公開文件完整性"),
        "terms": ("Terms for use and reliance", "使用與信賴條款"),
    }
    return [
        _row("document", "Supporting document", "支持文件", _display(candidate["reportId"]), kind, source),
        _row("issuer", "Verifier", "查證機構", _display(candidate["provider"]), kind, source),
        _row("document-issued", "Opinion issue date", "意見出具日期", _display(candidate["issuedOn"]), kind, source),
        _row("document-known", "Evidence observation date", "證據觀察日期", _display(candidate["knownBy"]), kind, source),
        _row("engagement-procedure", "Declared engagement procedure", "明列案件程序", _display(candidate["procedure"]), kind, source),
        _row("engagement-level", "Declared assurance level", "明列確信程度",
             level.get(candidate["level"], _display(candidate["level"])), kind, source),
        _row("engagement-limit", "Scope or engagement limitation", "範圍或案件限制", description, kind, source),
        *([_row("engagement-criteria", "Declared inventory criteria", "明列盤查準則",
                _display(candidate["criteria"]), kind, source)] if "criteria" in candidate else []),
        *([_row("document-locator", "Document locator", "文件定位", _display(candidate["locator"]), kind, source)]
          if "locator" in candidate else []),
        *[_row(f"engagement-{key}", *disclosure_labels[key], value, kind, source)
          for key, value in candidate.get("disclosures", {}).items()],
    ]


def _fit_rows(states, source):
    labels = {
        "document-available": ("Dated document available", "有日期的文件已取得"),
        "direct-verification": ("Direct underlying verification", "涵蓋原始資料查證"),
        "issuer": ("Issuer match", "發行人吻合"),
        "metric": ("Exact metric match", "指標吻合"),
        "unit": ("Unit match", "單位吻合"),
        "amount": ("Amount match", "數值吻合"),
        "period": ("Subject period match", "標的期間吻合"),
        "boundary": ("Population match", "母體吻合"),
        "procedure": ("Engagement procedure match", "案件程序吻合"),
        "inventory-criteria": ("Inventory criteria match", "盤查準則吻合"),
        "level": ("Exact level match", "確信程度吻合"),
    }
    values = {"yes": _pair("Matched", "吻合"), "no": _pair("Mismatch", "不吻合"), "unknown": _pair("Unresolved", "待確認")}
    return [_row(item, *labels[item], values[states[item]], "missing" if states[item] == "unknown" else "derived",
                 source if states[item] != "unknown" else None) for item in FACETS]


def prepare(company, parameters):
    """Separate issuer evidence, authority, and synthetic terms for each alternative."""
    packet = load(PACKAGE / "evidence.json")
    sources = load(PACKAGE / "bundle.json")["sources"]
    registry = {source["id"]: source for source in (*company["sources"], *sources)}
    record = next((item for item in packet["companies"] if item["companyId"] == company["id"]), None)
    if record is None or record["issuerEntityId"] != company["taiwanIssuer"]:
        raise ValueError("No scoped assurance evidence is configured for this issuer.")
    variant = parameters["variant"]
    knowledge, action = parameters["knowledgeDate"], parameters["actionDate"]
    inputs = _request_inputs(parameters)
    period = tuple(packet["fiscalPeriod"][key] for key in ("start", "end"))
    requested_year = inputs["period"].removeprefix("fy")
    requested_period = (f"{requested_year}-01-01", f"{requested_year}-12-31")
    claim = record["claim"]
    amount_is_public = (
        requested_period == period and inputs["boundary"] == "stated"
        and registry[claim["sourceId"]]["knownBy"] <= knowledge and requested_period[1] <= action
    )
    target = {"entityId": record["issuerEntityId"], "subject": "scope1-emissions", "unit": "tCO2e",
              "amount": claim["amount"] if amount_is_public else None, "period": requested_period,
              "boundaryId": claim["boundaryId"] if inputs["boundary"] == "stated" else "requested-expanded-population",
              "procedure": packet["targetPolicy"]["requiredProcedure"], "criteria": packet["targetPolicy"]["requiredInventoryCriteria"],
              "level": inputs["level"]}
    candidate = _select(record, packet["targetPolicy"], variant, registry)
    if candidate and (candidate["knownBy"] > knowledge or candidate["issuedOn"] > action):
        candidate = None
    states = _fact_states(candidate, target)
    simulated = variant not in {"baseline", "underlying"}
    evidence_mode = "hypothetical" if simulated else "public-evidence"
    requested = _claims(states, company["id"], candidate["knownBy"] if candidate else knowledge, action,
                        evidence_mode if candidate else "missing-internal", candidate)
    collected = _claims(dict.fromkeys(FACETS, "unknown"), company["id"], knowledge, action, "missing-internal")
    decision_scope = mapped_claims("decision-request", {"facts": {"tw.assurance.requested": "yes"}},
                                   companyId=company["id"], actionDate=action)
    # Record public claim evidence separately so dependency ids stay scoped to the assessed values.
    claim_documents = mapped_claims("public-evidence", {"state": "available", "facts": {"tw.assurance.target.reported": "yes"}},
                                    sourceId=claim["sourceId"], sourceVersion="1.0.0", factId=claim["factId"], locator=claim["locator"])
    return {
        "claims": {"reuse-assurance": [decision_scope, requested, *([claim_documents] if amount_is_public else [])],
                   "collect-scoped-assurance": [decision_scope, collected]},
        "sources": [],
        "hypothetical": simulated,
        "evidenceModes": {"reuse-assurance": evidence_mode, "collect-scoped-assurance": "public-evidence"},
        "gaps": [],
        "evidence": {"title": _pair("Claim and assurance evidence", "聲明與確信證據"),
                     "sections": [
                         {"id": "target", "title": _pair("Selected Scope 1 assertion", "選定的範疇一聲明"),
                          "rows": _target_rows(record, target, inputs, amount_is_public)},
                         {"id": "statement", "title": _pair("Selected engagement evidence", "選定的案件證據"),
                          "rows": _statement_rows(candidate, variant)},
                         {"id": "match", "title": _pair("Scope matching inputs to Lean", "提供 Lean 的範圍比對資料"),
                          "rows": _fit_rows(states, candidate.get("sourceId") if candidate else None)},
                     ]},
    }
