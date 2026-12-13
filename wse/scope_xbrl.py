"""Bounded WSE Scope 1 xBRL-JSON exchange. The caller evaluates the native packet."""
from datetime import date, timedelta
from io import BytesIO
import re
from urllib.parse import urlsplit
from zipfile import ZipFile, ZipInfo

from arelle.oim.Load import NSReservedURIAlias

from adapters.board_xbrl import _process
from adapters.xbrl import (
    ARELLE_VERSION, DOCUMENT_TYPE, XBRL_OIM, XbrlValidationError, _diagnostic, _finish,
)
from .records import ROOT, canonical, decode_json, digest
from .review_errors import ReviewError

PROFILE = "wse-scope1@1.0.0"
NS = "https://github.com/andydrewie/world-standards-engine/scope1/1.0.0"
UTR = "http://www.xbrl.org/2009/utr"
UNITS = {"tCO2e": "utr:tCO2e", "kgCO2e": "wse:kgCO2e"}
ENTRY = "scope-1.0.0.xsd"
PINS = {
    ENTRY: "f9e42a7d4082d4846b938f88d6bc6440b84db9f7383012a1876520145952a345",
    "scope-1.0.0-definition.xml": "46f589d78df863e79a646f0a6b747635ef12c5fe7534481c08821d224f21d533",
}
TAXONOMY = ROOT / "adapters/scope_xbrl"
DAY = timedelta(days=1)


class _Failure(XbrlValidationError):
    def __str__(self):
        explanation = next((d["message"] for d in self.validation["diagnostics"]
                            if d["code"] in {"scope:profile", "scope:mapping"}), "")
        return f"{super().__str__()} / XBRL 驗證失敗。 {explanation}".strip()


def _taxonomy():
    files = {name: (TAXONOMY / name).read_bytes() for name in PINS}
    if {k: digest(v) for k, v in files.items()} != PINS:
        raise ReviewError("Restore the pinned Scope 1 taxonomy.", "請還原範疇一分類標準的指定版本。")
    return files


def _date(value):
    if isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    raise ReviewError("Use a calendar date YYYY-MM-DD.", "請輸入有效日期 YYYY-MM-DD。")


def _scheme(value):
    if not isinstance(value, str) or len(value) > 256 or value in (NS, XBRL_OIM, UTR):
        return False
    # The profile uses the entity alias for this namespace. Refuse reserved
    # URIs before a manual review could succeed with an unexportable claim.
    if value in NSReservedURIAlias or value in ("http://www.w3.org/XML/1998/namespace", "http://www.w3.org/2000/xmlns/"):
        return False
    if re.fullmatch(r"urn:[A-Za-z0-9-]+:[A-Za-z0-9:_.-]+", value):
        return True
    # Entity schemes identify namespaces. Never dereference them.
    return bool(re.fullmatch(r"https?://[A-Za-z0-9.-]+(?:/[A-Za-z0-9._~/-]*)?", value)
                and urlsplit(value).hostname)


def validate_fields(target):
    """Check only the eight fields in the reporting profile. Request validation is separate."""
    if not _scheme(target.get("scheme")):
        raise ReviewError("Use a non-reserved HTTP(S) or URN namespace.", "請輸入非保留的 HTTP(S) 或 URN 識別碼命名空間。")
    code = target.get("identifier")
    if not isinstance(code, str) or not re.fullmatch(r"[A-Za-z0-9._-]{1,128}", code):
        raise ReviewError("Use 1–128 letters A–Z, a–z, digits or ._- for the ID.", "識別碼限 1–128 個英數字或 ._-。")
    if target.get("metric") != "Scope1" or target.get("unit") not in tuple(UNITS):
        raise ReviewError("Use Scope1 and tCO2e or kgCO2e.", "僅接受 Scope1 與 tCO2e 或 kgCO2e。")
    amount = target.get("amount")
    if (not isinstance(amount, str) or len(amount.replace(".", "")) > 40
            or not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.[0-9]+)?", amount)):
        raise ReviewError("Enter an unsigned decimal, up to 40 digits.", "請輸入非負數值，最多 40 位數。")
    population = target.get("population")
    if (not isinstance(population, str) or not 0 < len(population) <= 1000
            or population != population.strip() or not population.isprintable()):
        raise ReviewError("Give one exact population on a single line, up to 1000 characters.", "請用單行明列母體，最多 1000 字。")
    if population.startswith("!"):
        raise ReviewError("The leading ! is reserved for a rejected crosswalk.", "母體開頭不可使用 !，此符號保留給不相符的對應。")
    if not _date(target.get("start")) <= _date(target.get("end")) < date.max:
        raise ReviewError("Check the order of dates and end before 9999-12-31.", "請核對起訖日期，迄日須早於 9999-12-31。")


def _info(scheme):
    return {
        "documentType": DOCUMENT_TYPE,
        "namespaces": {"entity": scheme, "wse": NS, "xbrl": XBRL_OIM, "utr": UTR},
        "taxonomy": [ENTRY],
        "features": {"xbrl:allowedDuplicates": "none"},
    }


def _assertion(target):
    validate_fields(target)
    stop = _date(target["end"]) + DAY
    dims = {
        "concept": "wse:Scope1", "unit": UNITS[target["unit"]],
        "period": f'{target["start"]}T00:00:00/{stop}T00:00:00',
        "entity": "entity:" + target["identifier"], "wse:PopulationAxis": target["population"],
    }
    value = target["amount"]
    fact = {"value": value, "decimals": len(value.partition(".")[2]), "dimensions": dims}
    return {"documentInfo": _info(target["scheme"]), "facts": {"scope1": fact}}


def _extract(doc):
    # One coherent assertion. OIM allows other reports, including facts with
    # omitted decimals. This profile requires the submitted lexical scale.
    if set(doc["facts"]) != {"scope1"}:
        raise ReviewError("Supply just one fact named scope1.", "僅接受一筆名為 scope1 的事實。")
    fact = doc["facts"]["scope1"]
    value = fact.get("value")
    if value is None:
        raise ReviewError("No reported quantity.", "缺少申報數值。")
    if type(fact.get("decimals")) is not int or fact["decimals"] != len(value.partition(".")[2]):
        raise ReviewError("Keep decimals equal to the number of fractional digits.", "decimals 須等於小數位數。")
    d = fact["dimensions"]
    period = re.fullmatch(r"(.{10})T00:00:00/(.{10})T00:00:00", d.get("period", ""))
    if not period or _date(period[2]) <= _date(period[1]):
        raise ReviewError("Use a midnight-to-midnight duration.", "請用起訖日午夜界定期間。")
    fields = {
        "metric": "Scope1", "amount": value,
        "unit": next((k for k, u in UNITS.items() if u == d.get("unit")), None),
        "scheme": doc["documentInfo"]["namespaces"]["entity"],
        "identifier": d.get("entity", "").removeprefix("entity:"),
        "population": d.get("wse:PopulationAxis"), "start": period[1],
        "end": (_date(period[2]) - DAY).isoformat(),
    }
    # Reject any context, metadata or accuracy that would be lost in the mapping.
    if canonical(_assertion(fields)) != canonical(doc):
        raise ReviewError("Unexpected fact or context.", "請核對事實與報導脈絡。")
    return fields


def _load(content, files, *, expected=None):
    issues = []
    receipt = {
        "profile": PROFILE, "issuerFiling": False, "reportDigest": digest(content),
        "processor": {"name": "Arelle", "version": ARELLE_VERSION, "offline": True, "unitTypeRegistry": True},
        "taxonomy": {"entryPoint": ENTRY, "namespace": NS, "sha256": dict(PINS)},
        "diagnostics": issues, "processorCompleted": False, "taxonomyResolved": False, "mappingMatched": False,
    }
    # Bound external input before Arelle. Never load external taxonomy selectors,
    # links or alternate metadata. Keep negative concept/context tests visible to Arelle.
    try:
        if not content or len(content) > (65536 if expected is None else 1048576):
            raise ValueError
        doc = decode_json(content.decode("utf-8"))
        info = doc["documentInfo"]
        scheme = info["namespaces"]["entity"]
        facts = doc["facts"]
        if (set(doc) != {"documentInfo", "facts"} or not _scheme(scheme) or info != _info(scheme)
                or not isinstance(facts, dict) or (expected is None and len(facts) > 32)):
            raise ValueError
        for f in facts.values():
            if (not isinstance(f, dict) or set(f) - {"value", "dimensions", "decimals"}
                    or (f.get("value") is not None and not isinstance(f["value"], str))
                    or not isinstance(f.get("dimensions"), dict)
                    or any(not isinstance(v, str) for v in f["dimensions"].values())
                    or ("decimals" in f and (type(f["decimals"]) is not int or abs(f["decimals"]) > 40))):
                raise ValueError
            if expected is None and isinstance(f.get("value"), str):
                # Keep outsize and exponent payloads away from processor arithmetic.
                if len(f["value"]) > 64 or re.search("[eE][+-]?[0-9]+", f["value"]):
                    raise ValueError
        canonical(doc)
    except (ValueError, TypeError, KeyError, RecursionError):
        issues.append(_diagnostic("scope:profile", "Use the pinned UTF-8 WSE Scope 1 profile. 請使用指定範疇一格式。"))
        raise _Failure(_finish(receipt)) from None

    _process(content, files, receipt)
    if receipt.get("loadedFacts") != len(facts):
        issues.append(_diagnostic("scope:factCount", "Arelle did not load all facts. Arelle 未讀取全部事實。"))
    fields = None
    try:
        if expected is None:
            fields = _extract(doc)
            receipt["originalFact"] = facts["scope1"]
            receipt["factId"] = "scope1"
        elif canonical(expected) != canonical(doc):
            raise ReviewError("Projection differs from the reviewed facts.", "投影與審查結果不符。")
        receipt["mappingMatched"] = True
    except ValueError as exc:
        issues.append(_diagnostic("scope:mapping", str(exc)))
    if not _finish(receipt)["valid"]:
        raise _Failure(receipt)
    return {"fields": fields, "receipt": receipt}


def import_claim(content: bytes) -> dict:
    """Validate a one-fact xBRL-JSON document and preserve its original context."""
    return _load(content, _taxonomy())


def assertion_bytes(target) -> bytes:
    report = canonical(_assertion(target)) + b"\n"
    import_claim(report)
    return report


def _projection(target, result):
    """Project a just-evaluated result. Raw evidence and history stay in the native packet."""
    report = _assertion(target)
    facts = report["facts"]
    base = {k: v for k, v in facts["scope1"]["dimensions"].items() if k not in ("concept", "unit")}

    def put(key, concept, value, cid=None):
        dims = dict(base, concept="wse:" + concept)
        if cid is not None:
            dims["wse:CandidateAxis"] = cid
        facts[key] = {"value": value, "dimensions": dims}

    if result["policy"] != "scope1-fit/1":
        raise ReviewError("Unsupported review policy.", "不支援此審查政策。")
    put("policy", "Policy", result["policy"])
    put("cutoff", "Cutoff", target["cutoff"])
    put("level", "RequestedLevel", target["level"])
    put("purpose", "IntendedUse", target["purpose"])
    put("party", "RelyingParty", target["party"])
    seen = set()
    for index, row in enumerate(result["candidates"], 1):
        cid = row["id"]
        if (cid in seen or not cid or row["technical"] not in ("match", "mismatch", "unknown", "conflict", "withdrawn")
                or row["reliance"] not in ("unresolved", "restricted")):
            raise ReviewError("Invalid candidate identity or finding.", "候選文件編號或判定無效。")
        seen.add(cid)
        put(f"technical-{index}", "TechnicalFit", row["technical"], cid)
        put(f"reliance-{index}", "Reliance", row["reliance"], cid)
    return report


def validate_report(content: bytes, target: dict, result: dict) -> dict:
    """Require both processor validity and exact agreement with the supplied assessed scope."""
    return _load(content, _taxonomy(), expected=_projection(target, result))["receipt"]


def review_zip(target: dict, result: dict, *, version: str | None = None) -> bytes:
    """Serialize a reviewed version after native packet validation by the caller."""
    files = _taxonomy()
    assertion = canonical(_assertion(target)) + b"\n"
    claim = _load(assertion, files)["receipt"]
    expected = _projection(target, result)
    output = canonical(expected) + b"\n"
    receipt = _load(output, files, expected=expected)["receipt"]
    mapping = {
        "profile": PROFILE, "issuerFiling": False, "executionAuthorized": False,
        "basis": ["WSE transformation of a review request. No assurance or authority to rely.",
                  "WSE 依據審查請求轉換，無確信或授權信賴效力。"],
        "input": "assertion.json", "inputSha256": claim["reportDigest"],
        "packetVersionSha256": version,
        "targetSha256": digest(canonical(target)), "resultSha256": digest(canonical(result)),
        "originalReportSha256": (result.get("inputXbrl") or {}).get("reportDigest"),
        "interpretation": result.get("interpretation"), "bundleSha256": result.get("bundleSha256"),
        "reportingEntity": target["name"], "policy": result["policy"], "cutoff": target["cutoff"],
        "population": target["population"], "purpose": target["purpose"], "party": target["party"],
        "candidates": [{k: c.get(k) for k in ("id", "technical", "reliance", "sourceSha256")}
                       for c in result["candidates"]],
    }
    members = {"assertion.json": assertion, "review.json": output, **files,
               "mapping.json": canonical(mapping) + b"\n"}
    receipt.update(mappingSha256=digest(members["mapping.json"]), assertion=claim)
    members["validation.json"] = canonical(receipt) + b"\n"
    data = BytesIO()
    with ZipFile(data, "w") as archive:
        for name, content in members.items():
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content)
    return data.getvalue()
