"""Fictional experiments. Names, prices, records and availability here are invented.

Do not interpret a June entry as a statement about any real distributor, transaction
or proceeding. A fictitious alert uses the documented public/party date difference
to test this *assumed* order. Corporate history remains a separate presentation.
"""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
import json

from . import intervention as trial, ledger
from .wire import day, need, sha

PIN = Path(__file__).resolve().parents[2] / "cases/commerce/experiments.json"

# All dates inclusive. No later feature is assumed in earlier years. The network
# option is always an explicitly hypothetical exchange of records.
SCENES = {
    "instruction": ("2025-01-30","2025-04-15","2025-04-11","2025-04-09",
        "A rule change during an open order", "訂單未結案，許可要求改變"),
    "receipt": ("2025-06-02","2025-06-10","2025-06-08","2025-06-07",
        "Two records name different recipients", "兩份紀錄指向不同收貨人"),
    "equal": ("2025-06-02","2025-06-10","2025-06-08","2025-06-04",
        "Control · identical arrival times", "對照組｜同日取得紀錄"),
    "clerical": ("2025-06-02","2025-06-10","2025-06-08","2025-06-07",
        "A recording error interrupts a legitimate order", "登錄錯誤導致正常交易暫停"),
    "missing": ("2025-06-02","2025-06-10","2025-06-08","2025-06-05",
        "A missing independent inspection", "欠缺獨立查驗"),
    "circular": ("2025-06-02","2025-06-10","2025-06-08","2025-06-05",
        "A second document copies the first", "第二份文件引用同一來源"),
    "clean": ("2025-06-02","2025-06-10","2025-06-08","2025-06-07",
        "A complete file", "紀錄完整"),
    "unreported": ("2025-06-02","2025-06-10","2025-06-08","2025-06-07",
        "A change no participant reported", "無人通報的變動"),
    "withdrawal": ("2025-06-02","2025-06-10","2025-06-08","2025-06-07",
        "Inspection permission lapses during a dispute", "爭議未解，查閱權到期"),
    "valuation": ("2025-06-02","2025-06-10","2025-06-08","2025-06-07",
        "An optimistic forecast replaces a valuation", "以樂觀預測取代估值紀錄"),
    "tenant": ("2026-11-30","2026-12-15","2026-12-08","2026-12-06",
        "The same server serves a different user", "設備相同，使用者改變"),
}
PEOPLE = dict(buyer="BuyerCo", billedTo="AccountsCo", beneficialOwner="ParentCo", recipient="DepotCo",
              owner="LeaseCo", operator="HostCo", user="InstituteCo", beneficiary="ProjectCo",
              serial="Block-30101-30900", site="Hall7", use="process-simulation")
# Document, verification path, independent root. Not names of real firms.
METHODS = {
    "buyer": ("signed-order", "authorized-signatory-check", "buyer-record"),
    "billedTo": ("billing-annex", "payer-confirmation", "bank-reference"),
    "beneficialOwner": ("group-chart", "control-rights-opinion", "registered-interests"),
    "recipient": ("waybill", "authenticated-depot-record", "dock-check"),
    "owner": ("lease-assignment", "title-opinion", "lessor-file"),
    "operator": ("operating-agreement", "site-operator-validation", "operator-file"),
    "user": ("access-schedule", "tenant-review", "authorized-register"),
    "beneficiary": ("project-mandate", "economic-rights-review", "benefit-ledger"),
    "serial": ("packing-list", "independent-unit-check", "serial-register"),
    "site": ("site-annex", "authorized-inspection", "site-ledger"),
    "use": ("use-statement", "application-review", "proposal-review"),
}


def dates(start, end):
    lo, hi = date.fromisoformat(day(start)), date.fromisoformat(day(end))
    need(lo <= hi and (hi-lo).days <= 366, "date range out of bounds")
    return [(lo+timedelta(i)).isoformat() for i in range((hi-lo).days + 1)]


def synthetic(scene):
    """Build authored documents only. Never create corroboration for supplied terms."""
    need(scene in SCENES, "unknown experiment")
    start, end, option = SCENES[scene][:3]
    case = dict(version=trial.VERSION, id="Model-17", revision=1, proposal=PEOPLE.copy(),
                commitMinor=400_000_000, releasedMinor=80_000_000, recoverableMinor=280_000_000,
                riskLimitMinor=150_000_000, lastChangeOn=start, optionThrough=option, events=[])
    subject = ledger._subject(case)
    book = {"version": ledger.VERSION, "case": case, "entries": [],
            "valuation": dict(subject=subject, known=start, through=end, source="fictional-independent-value",
                              kind="forecast" if scene == "valuation" else "independent-review",
                              readers=["exporter", "financier"])}

    def grant(user, channel, arrival, cost=0, *, available=None, until=None, revoked=None):
        return dict(reader=user, purpose=ledger.PURPOSE, channel=channel, arrived=arrival, revoked=revoked,
                    available=available or arrival, until=until or end, costMinor=cost)

    def file(identifier, key, kind, value, issued, source, root, deliveries, *, withdraw=None):
        grants = [dict(id=identifier + "-g" + str(i), **g) for i, g in enumerate(deliveries)]
        book["entries"].append(dict(id=identifier, subject=subject, issued=issued, key=key, kind=kind,
                                    effective=issued, through=end, withdrawn=withdraw, value=value,
                                    source=source, roots=[root], grants=grants))

    def roles(key):
        # A bank may see collateral evidence. A distributor in the example has no
        # entitlement to the tenant schedule. No undisclosed grant is presumed.
        received = [grant("exporter","local",start)]
        if key in ("buyer", "billedTo", "owner", "serial", "site", "recipient"):
            received.append(grant("financier","shared",start,1200))
        if key in ("buyer", "site", "recipient", "serial"):
            received.append(grant("distributor","local",start))
        if key in ("buyer", "serial"):
            received.append(grant("supplier","local",start))
        if key in ("recipient", "user", "use", "owner", "site"):
            received.append(grant("regulator","shared",start))
        return received

    for key,(decl, method, independent) in METHODS.items():
        field = PEOPLE[key]
        file("declare-"+key, key, "statement", field, start, decl, "file-"+key, roles(key))
        route = roles(key)
        if scene in ("missing","circular") and key == "recipient":
            if scene == "circular":
                independent = "file-"+key
            else:
                route = [g for g in route if g["reader"]!="exporter"]
        file("check-"+key, key, "independent", field, start, method, independent, route)
    for key, value in (("permission","granted"), ("restriction","clear")):
        file("basis-"+key, key, "independent", value, start, "counsel-"+key, "record-"+key,
             [grant("exporter","local",start),grant("regulator","local",start)])
    if scene == "instruction":
        # Legislative interest prompts stress analysis. The proposal is not legally
        # barred on that basis. The confidential notice is known only to its parties.
        file("letter", "watch", "statement", "stable", start, "public-discussion", "legislative-stress",
             [grant("all","public",start)])
        file("notice", "watch", "independent", "change", "2025-04-09", "direct-notice", "notice",
             [grant("exporter","local","2025-04-09"),grant("regulator","local","2025-04-09"),
              grant("financier","network","2025-04-10",22000),
              grant("supplier","shared","2025-04-14",15000),grant("distributor","shared","2025-04-14",15000)])
        file("disclosure", "watch", "statement", "change", "2025-04-15", "public-filing","notice",
             [grant("all","public","2025-04-15")])
    if scene in ("receipt", "equal", "clerical", "withdrawal"):
        observed = "2025-06-04"
        early = scene == "equal"
        changed = "2025-06-10" if scene == "clerical" else None
        expires = "2025-06-05" if scene == "withdrawal" else end
        # A finite legal right to inspect can expire before a case is resolved.
        deliveries = [
            grant("distributor","local",observed),
            grant("financier","shared",observed,8000),
            grant("regulator","network","2025-06-06",12500),
            grant("exporter","network",observed,23000,until=expires),
        ]
        if scene != "withdrawal":
            deliveries += [grant("exporter","shared",observed,15000,
                                 available=observed if early else "2025-06-07"),
                           grant("exporter","local",observed if early else "2025-06-09")]
        file("adverse", "recipient", "independent", "OtherDepot", observed, "receiving-audit","yard-count",
             deliveries, withdraw=changed)
        if scene == "withdrawal":
            # Separately assumed retention right for a pause only. This is a
            # distinct internal record, never reconstructed from inaccessible data.
            file("pending-review","restriction","statement","barred","2025-06-05","desk","pause",
                 [grant("exporter","network","2025-06-05")])
        if changed:
            file("corrected", "recipient","independent",PEOPLE["recipient"],changed,
                 "corrected-count","yard-count",
                 [grant("exporter","local",changed),grant("distributor","local",changed),
                  grant("regulator","shared",changed),grant("financier","shared",changed)])
    if scene in ("missing", "circular"):
        file("fresh-visit", "recipient","independent",PEOPLE["recipient"],"2025-06-04",
             "independent-site-visit","site-log",
             [grant("exporter","shared","2025-06-07",15000), grant("exporter","network","2025-06-04",23000)])
    if scene == "tenant":
        # A hypothetical device review in late 2026. No NVIDIA service is being simulated.
        file("device", "serial","independent",PEOPLE["serial"],"2026-12-01",
             "authorized-device-check","device-log",[grant("exporter","local","2026-12-01")])
        file("access", "user","independent","SecondInstitute","2026-12-03","tenant-examiner","counterparty-log",
             [grant("distributor","local","2026-12-03"), grant("exporter","network","2026-12-04",23000),
              grant("exporter","shared","2026-12-08",15000), grant("exporter","local","2026-12-14")])
    return book


def _identity(scene):
    return sha(synthetic(scene))


def manifest():
    return {"version": ledger.VERSION, "materials": {k: _identity(k) for k in SCENES},
            "commonInput": "clean and unreported have the same observed facts. Their hidden truth differs."}


def experiment(scene, as_of=None, actor="exporter"):
    need(type(scene) is str and scene in SCENES, "unknown experiment")
    start, end, through, focus, en, zh = SCENES[scene]
    book = synthetic(scene)
    on = day(as_of or focus)
    need(start <= on <= end, "outside experimental dates")
    trusted = json.loads(PIN.read_text())["materials"][scene]
    compared = ledger.selector(book, trusted, on, actor)
    output = {"version":"commerce-comparison/1", "scene":scene, "asOf":on, "actor":actor,
              "options":compared, "optionThrough":through,
              "conditionOrder":["A","B","C","D"],
              "matched": all(v["matched"] for v in compared.values()),
              "limits":"Entire order is fictional. The assumed review horizon and receipt times have no historical force."}
    output["digest"] = sha(output)
    return output
