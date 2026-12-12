"""Preference screens on eligible plans only. Never a statutory or signing authority."""
from datetime import date

from adapters.company_ixbrl import read_snapshot
from .portfolio import require

# Deliberately two context-specific mappings. Amounts are normalized TWD and
# already reflect the Inline XBRL scale. Compare published figures, not precision
# intervals. A threshold on audited availability would need different evidence.
ASSETS = {
    "22099131": ("tsmc", "0001046179", "0001628280-26-025362", "f-132", "c-3", "6", "-5"),
    "47217677": ("umc", "0001033767", "0001193125-26-193757", "ixv-56975", "PAsOn12_31_2025", "3", "-3"),
}


def map_balance(entity, report):
    name, cik, accession, identifier, context, scale, decimals = ASSETS[entity]
    d = report["document"]
    require(d["companyId"] == name and d["accession"] == accession and d["fiscalYearEnd"] == "2025-12-31"
            and d["cik"] == cik and report["validation"]["valid"] and report["validation"]["identityVerified"],
            "Unverified reporting entity or period")
    facts = [f for f in report["assertions"] if f["factId"] == identifier]
    require(len(facts)==1, "Missing or duplicate assets mapping")
    f = facts[0]
    require(f["entity"] == d["entity"] == {"scheme":"http://www.sec.gov/CIK","identifier":cik}
            and f["contextId"] == context and f["dimensions"] == [] and f["scale"] == scale
            and f["period"] == "2026-01-01T00:00:00" and f["decimals"] == decimals
            and f["unit"] == {"namespace":"http://www.xbrl.org/2003/iso4217","localName":"TWD"}
            and f["concept"] == {"namespace":"https://xbrl.ifrs.org/taxonomy/2025-03-27/ifrs-full","localName":"Assets"}
            and f["valueState"] == "reported-value" and f["value"].isdigit()
            and f["provenance"]["documentSha256"]==report["reportDigest"]
            and f["provenance"]["sourceFactId"]==identifier and f["provenance"]["accession"]==accession,
            "Incompatible consolidated FY2025 assets fact")
    return {**f,"boundary":"FY2025 consolidated group","validation":report["validation"]["evidenceMode"]}


def compare_money(p, eligible):
    # All integers are whole TWD. Multiply before comparing so fractional
    # thresholds are retained. Display the greatest whole amount that fits.
    fact = None
    entity, bps = p["entity"], p["capBps"]
    if entity in ASSETS:
        candidate = map_balance(entity, read_snapshot(ASSETS[entity][0]))
        if candidate["provenance"]["knownFrom"] <= p["cutoff"]:
            fact = candidate
    cap = int(fact["value"]) * bps // 10000 if fact and bps is not None else None
    rows, pool, uncertain = [], [], []
    for a in p["options"]:
        high, low = a["high"], a["low"]
        # The overall rollout cannot finish before its mandatory milestone.
        # Retain the submitted estimate in the proposal, never use it to win.
        mismatch=False
        if p.get("family")=="environment" and a["inputs"]["completion"] and a["days"] is not None:
            days=(date.fromisoformat(a["inputs"]["completion"]) - date.fromisoformat(p["date"])).days
            if days > a["days"]:
                a={**a,"days":None}
                mismatch=True
        fit = ("unused" if bps is None else "unknown" if cap is None or high is None else
               "within" if high <= cap else "over" if low is not None and low > cap else "crosses")
        if a["id"] in eligible:
            if fit in ("within", "unused"):
                pool.append(a)
            elif fit=="unknown":
                uncertain.append(a["id"])
        rows.append({**{k:a[k] for k in ("id","days","high","low")},"capFit":fit,"inconsistentDays":mismatch,
                     "minimumBps":(high*10000+int(fact["value"])-1)//int(fact["value"]) if fact and high is not None else None})
    choice = None
    preference = p["preference"]
    field = {"speed":"days","cost":"high"}.get(preference)
    if not eligible:
        status = "no-eligible-alternative"
    elif uncertain:
        status = "budget-unknown"
    elif not pool:
        status = "outside-budget"
    elif field and any(o[field] is None for o in pool):
        status = "missing-estimate"
    elif len(pool)==1:
        choice, status = pool[0]["id"], "sole-fit"
    elif not field:
        status = "policy-required"
    else:
        minimum = min(o[field] for o in pool)
        best = [o for o in pool if o[field]==minimum]
        if len(best)==1:
            choice, status = best[0]["id"], "recommended"
        else:
            status = "tied"
    winners = {}
    for key in ("days","low","high"):
        if pool and all(o[key] is not None for o in pool):
            winners[key]=[o["id"] for o in pool if o[key]==min(x[key] for x in pool)]
    return ({"eligibleIds":eligible,"alternativeId":choice,"status":status,"preference":preference,
             "withinBudget":[o["id"] for o in pool],"uncertainBudget":uncertain,"sensitivity":winners},
            {"basis":"User estimates of one-time incremental commitment through implementation",
             "currency":"TWD","asOf":p["priceDate"],"assurance":"none","model":"user-range/1",
             "capBps":bps,"capTWD":cap,"assets":fact,"estimates":rows,
             "statutoryExposure":None,"remediation":None,"forecastLoss":None,"avoidedLoss":None})
