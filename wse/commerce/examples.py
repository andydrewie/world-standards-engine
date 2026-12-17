"""Author synthetic examples. This module never receives evidence from the user interface."""
from __future__ import annotations

from copy import deepcopy

from . import profile, regulation
from .wire import ACTIONS, FUNDED, INSTRUMENTS, POLICY, PROTOCOL, need, sha


def _receipts(spec, link, issue="2026-11-14", revision=1):
    key = spec["id"]
    for role, issuer, method in (("claimant", "ledger-" + key, "declaration"),
                                 ("verifier", "independent-" + key, spec["method"])):
        id_ = f"{key}-{role}-{revision}"
        yield {
            "id": id_, "link": key, "issuer": issuer, "origin": "root-" + issuer,
            "source": "record-" + id_, "role": role, "kind": "fact" if role == "verifier" else "declaration",
            "reviewer": "examiner-" + key, "method": method, "scope": deepcopy(link["scope"]),
            "access": "review", "disclose": "none", "recordedOn": issue,
            "validFrom": "2026-11-14", "validThrough": "2026-12-31",
            "withdrawnOn": None, "supersedes": [], "value": True,
            "limit": spec["limitation"],
        }


def document(packet, keys=None, *, issue="2026-11-14"):
    """Create fictional, matching test records. Do not expose as an evaluation operation."""
    specs = profile.required(packet["action"])
    keys = set(specs if keys is None else keys)
    need(keys <= specs.keys(), "invalid test record binding")
    packet["links"] = [l for l in packet["links"] if l["id"] not in keys]
    packet["evidence"] = [e for e in packet["evidence"] if e["link"] not in keys]
    for id_, spec in specs.items():
        if id_ in keys:
            link = profile.relationship(packet, spec)
            packet["links"].append(link)
            packet["evidence"].extend(_receipts(spec, link, issue, packet["proposal"]["revision"]))
    return packet


def _terms(action):
    return {
        "maker": "controller-1", "checker": "controller-2",
        "performance": "supply", "limitMinor": 400_000_000 if action == "export" else 5_000_000,
        "faceMinor": 400_000_000 if action == "export" else 5_000_000, "paidMinor": 0,
        "collectionBasis": "direct", "restriction": "clear", "directives": [],
        "security": "first", "asset": {"inventory": "LOT-08", "po": "PO-800",
                                        "reserve": "ESCROW-4"}.get(action, "INV-8"),
        "claims": [], "collateralMinor": 5_000_000, "haircutBps": 1500, "seniorMinor": 0,
        "notice": "effective", "dispute": False, "cancellable": False, "refund": "escrow",
        "instrumentType": "demand-guarantee" if action == "guarantee" else "documentary-credit",
        "law": "NY", "bankRole": "issuer", "independent": True, "documents": "complying",
        "expiry": "2026-12-16", "presentedOn": "2026-12-14", "bankDeadline": "2026-12-17",
        "fraudConcern": False, "injunction": False,
        "changeConsent": True, "clearances": True, "title": True, "integrateMinor": 0,
    }


def _finance():
    return {
        "cashMinor": 15_000_000, "committedMinor": 4_000_000, "stressMinor": 4_500_000,
        "outstandingMinor": 6_000_000, "restoreDays": 10, "stockDays": 8,
        "alternate": "backup", "shareBps": 5500, "distress": "current",
        "ladder": [],
        "metrics": {
            "days": 365, "avgAR": 2_000_000, "avgStock": 3_000_000, "avgAP": 1_000_000,
            "sales": 36_500_000, "costSales": 21_900_000, "purchases": 18_250_000,
            "pdBps": 300, "lgdBps": 5500, "undrawnMinor": 1_000_000, "drawBps": 5000,
            "valuationDays": 365, "creditBasis": "illustration",
            "yieldBps": 670, "benchmarkBps": 450, "floatingMinor": 5_000_000, "rateMoveBps": 100,
            "foreignMinor": 1_000_000, "fxMoveBps": 500, "commodityMoveBps": 800,
            "energyMinor": 100_000, "energyMoveBps": 1500, "downtimeDayMinor": 130_000,
            "replaceMinor": 70_000, "alternativeBps": 500, "projectBps": 900,
            "stockCostMinor": 22_000_000, "purchaseCommitmentMinor": 8_000_000,
            "resaleBps": 4000, "cancelBps": 2500, "carryDays": 90, "carryBps": 650,
        },
    }


def _custody():
    # The observed leg ends at the staging depot. It is not the proposed export.
    return {
        "current": "depot", "serialFirst": 30101, "serialLast": 30900,
        "events": [dict(id=f"E-{i}", step=step, source=source, recipient=recipient,
                        observedOn=f"2026-11-{day}", recordedOn=f"2026-11-{day}", site=site,
                        seal="SEAL-8", quantity=800, lot="LOT-08", product="AC-8",
                        serialFirst=30101, serialLast=30900, access="review")
                   for i, (step, source, recipient, day, site) in enumerate((
                       ("commission", "maker", "maker", 10, "FAB-1"),
                       ("dispatch", "maker", "depot", 11, "FAB-1"),
                       ("receive", "maker", "depot", 13, "DEPOT-4")), 1)]}


def _organizations(action):
    return [dict(id=id_, kind="organization", country=country, group=group, label=label)
            for id_, label, country, group in (
                ("maker", "Orchard Devices", "US", "G-M"),
                ("affiliate", "Orchard Collections", "US", "G-M"),
                ("buyer", "River Purchasing", "US", "G-B"),
                ("reseller", "East Pier Distribution", "SG", "G-R"),
                ("customer", "Horizon Compute", "SG" if action == "export" else "US", "G-H"),
                ("operator", "Relay Operations", "SG" if action == "export" else "US", "G-O"),
                ("owner", "Horizon Holdings", "SG" if action == "export" else "US", "G-H"),
                ("bank", "Estuary Finance", "US", "G-F"),
                ("other-bank", "Mountain Finance", "US", "G-D"),
                ("depot", "Harbor Storage", "US", "G-S"),
                ("backup", "Second Line Devices", "US", "G-Q"))]


def base(action):
    """The cases are fictional. No implied public company, real license or credential."""
    need(action in ACTIONS, "unknown action")
    export = action == "export"
    buyer = "reseller" if export else "buyer"
    payer = "bank" if action in INSTRUMENTS + ("factor", "inventory", "po") else buyer
    roles = dict(buyer=buyer, seller="maker", payer=payer, beneficiary="maker",
                 consignee=buyer, owner="maker", operator="operator", endUser="customer",
                 controller="owner", financier="bank")
    proposal = {
        "id": "CASE-" + action, "revision": 1, "order": "PO-800", "contract": "SALE-45",
        "roles": roles, "product": "AC-8", "site": "FAB-1", "lot": "LOT-08", "quantity": 800,
        "shipment": "MOVE-18", "invoice": "INV-8", "account": "ACCOUNT-7", "facility": "LINE-4",
        "instrument": "LIC-7" if export else "BANK-9", "intent": "maintain-supply" if not export else "deliver-order",
        "use": "industrial-simulation", "currency": "USD", "amountMinor": 400_000_000 if export else 3_500_000,
        "route": dict(origin="US", destination="SG" if export else "US", leg="export" if export else "domestic"),
    }
    return {
        "version": PROTOCOL, "action": action, "policyId": POLICY, "actionDate": "2026-12-15",
        "asOf": "2026-12-15", "proposal": proposal, "entities": _organizations(action),
        "links": [], "evidence": [], "terms": _terms(action), "finance": _finance(),
        "regulatory": regulation.example("aligned") if export else None,
        "custody": _custody() if action in profile.PHYSICAL else None, "operations": None,
    }


def example(action="export"):
    sample = document(base(action))
    if action in INSTRUMENTS:
        document(sample, ["presentation"], issue=sample["terms"]["presentedOn"])
    return sample


def observation(packet, key, role="verifier"):
    return next(r for r in packet["evidence"] if r["link"] == key and r["role"] == role)
