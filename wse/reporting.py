"""Map evidence for the scoped RY2025 U.S. annual reporting decision."""

from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction

from .records import ROOT

MAPPING = "us-annual-reporting-evidence@1.0.0"
GAAP = "http://fasb.org/us-gaap/2025"
DEI = "http://xbrl.sec.gov/dei/2025"
DOLLARS = {"namespace": "http://www.xbrl.org/2003/iso4217", "localName": "USD"}
FINANCIAL = (
    "sec.balanceSheet.mostRecentYearEndIncluded",
    "sec.balanceSheet.previousYearEndIncluded",
    "sec.balanceSheet.auditCoversBothConsolidatedStatements",
)
ENVIRONMENTAL = (
    "ghgrp.aggregateHeatInputAtLeast30MmbtuPerHour",
    "ghgrp.annualStationaryCombustionAtLeast25000MetricTonsCO2e",
    "ghgrp.stationaryCombustionReportReady",
    "ghgrp.plannedSubmissionBy20261030",
)
LINEAGE = "reporting.internal.facilityLineageReviewed"


def _same_concept(fact, namespace, concept):
    return fact["concept"] == {"namespace": namespace, "localName": concept}


def _next_midnight(last_day):
    return f"{date.fromisoformat(last_day) + timedelta(days=1)}T00:00:00"


def _report_matches(assertions, scope):
    fiscal_period = f'{_next_midnight(scope["priorYearEnd"])}/{_next_midnight(scope["fiscalYearEnd"])}'
    eligible = [
        fact for fact in assertions
        if fact["entity"] == scope["entity"] and not fact["dimensions"] and fact["value"] is not None
        and fact.get("period") == fiscal_period
    ]
    expected = {
        "DocumentType": "10-K",
        "DocumentPeriodEndDate": scope["fiscalYearEnd"],
        "EntityCentralIndexKey": scope["entity"]["identifier"],
    }
    for concept, value in expected.items():
        values = {f["value"] for f in eligible if _same_concept(f, DEI, concept)}
        if values != {value}:
            return False
    return True


def _anchor(assertions, scope, year_end):
    selected = [
        fact for fact in assertions
        if fact["entity"] == scope["entity"] and not fact["dimensions"]
        and fact["period"] == _next_midnight(year_end) and fact["unit"] == DOLLARS
        and fact["value"] is not None
    ]
    bounds = []
    mapped = []
    for concept in ("Assets", "LiabilitiesAndStockholdersEquity"):
        rows = [fact for fact in selected if _same_concept(fact, GAAP, concept)]
        if not rows:
            return "unknown", []
        for row in rows:
            amount = Fraction(Decimal(row["value"]))
            accuracy = row.get("decimals")
            if accuracy in (None, "INF"):
                margin = Fraction(0)
            elif -24 <= int(accuracy) <= 24:
                margin = Fraction(10) ** -int(accuracy) / 2
            else:
                return "unknown", []
            bounds.append((amount - margin, amount + margin))
            mapped.append(row["factId"])
    if max(lower for lower, _ in bounds) > min(upper for _, upper in bounds):
        return "conflict", []
    return "yes", mapped


def _report_record(alternative, scope, knowledge_date):
    entry = alternative["annualReporting"]["financial"]
    result = {"state": "missing", "facts": dict.fromkeys(FINANCIAL, "unknown"), "assertions": []}
    path = alternative.get("reportPath")
    if not path or not entry:
        return result
    if entry["recordedAt"] > knowledge_date:
        return {**result, "state": "outside-knowledge-window"}

    from adapters.issued_reporting import read_report

    try:
        report = read_report(ROOT / path)
    except OSError as exc:
        return {**result, "state": "unavailable", "detail": str(exc)}
    except ValueError as exc:
        return {**result, "state": "rejected", "detail": str(exc), "validation": getattr(exc, "validation", {})}
    result.update({
        "state": "accepted", "path": path, "assertions": report["assertions"],
        "profile": report["validation"].get("profile"),
        "digest": report["reportDigest"], "validation": report["validation"], "mappedFactIds": [],
        "limitations": "Issued XBRL identifies reported values and context. The accompanying fictional review supplies statement presentation and audit scope.",
    })
    if (entry["entity"] != scope["entity"] or entry["reportSha256"] != report["reportDigest"]
            or not _report_matches(report["assertions"], scope)):
        return {**result, "detail": "The issued report, statement review, and evaluated issuer or period could not be matched."}
    result["financialStatementReview"] = entry
    years = (scope["fiscalYearEnd"], scope["priorYearEnd"])
    for key, year_end in zip(FINANCIAL, years):
        presented = entry["presentedStatements"].get(year_end, "unknown")
        anchor, ids = _anchor(report["assertions"], scope, year_end)
        if presented == "no" and anchor == "yes":
            result["facts"][key] = "conflict"
        elif presented == "no":
            result["facts"][key] = "no"
        elif presented == "yes":
            result["facts"][key] = anchor
            result["mappedFactIds"].extend(ids)
    result["facts"][FINANCIAL[2]] = entry["auditScopeState"]
    return result


def _facility_record(alternative, scope, knowledge_date, bom):
    record = alternative["annualReporting"]["facility"]
    result = {"state": "missing", "facts": dict.fromkeys((*ENVIRONMENTAL, LINEAGE), "unknown")}
    if not record:
        return result
    if record["recordedAt"] > knowledge_date:
        return {**result, "state": "outside-knowledge-window"}
    if (record["facilityId"] != scope["facilityId"] or record["operator"] != scope["entity"]
            or record["reportingYear"] != scope["reportingYear"]):
        return {**result, "state": "scope-mismatch", "record": record}

    facts = result["facts"]
    for field, unit, threshold, key in (
        ("aggregateMaximumRatedHeatInput", "MMBtu/h", Decimal(30), ENVIRONMENTAL[0]),
        ("annualStationaryCombustion", "tCO2e", Decimal(25000), ENVIRONMENTAL[1]),
    ):
        measurement = record.get(field)
        if measurement and measurement["unit"] == unit:
            if measurement["scopeReviewState"] == "conflict":
                facts[key] = "conflict"
                continue
            if measurement["scopeReviewState"] != "yes":
                continue
            lower, value, upper = (Decimal(measurement[name]) for name in ("lower", "value", "upper"))
            if lower <= value <= upper:
                if lower >= threshold:
                    facts[key] = "yes"
                elif upper < threshold:
                    facts[key] = "no"
    facts[ENVIRONMENTAL[2]] = record["reportReviewState"]
    filing_date = record.get("plannedSubmissionDate")
    if filing_date and filing_date >= scope["actionDate"]:
        facts[ENVIRONMENTAL[3]] = "yes" if filing_date <= "2026-10-30" else "no"
    if (record.get("inventorySha256") == bom.get("sourceSha256")
            and bom["facts"].get("native.bom.matchesArtifactDigest") == "yes"):
        facts[LINEAGE] = record["lineageReviewState"]
    return {
        "state": "accepted", "record": record, "facts": facts, "mapping": MAPPING,
        "limitations": "Fictional facility-owner review supplies the quantified emissions and scope judgment. The BOM supports only the internal configuration lineage check.",
    }


def map_annual_reporting(alternative, scope, knowledge_date, bom):
    return (
        _report_record(alternative, scope, knowledge_date),
        _facility_record(alternative, scope, knowledge_date, bom),
    )
