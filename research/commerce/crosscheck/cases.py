"""Build fictional proposals only. Do not call the decision evaluator to construct a test."""
from copy import deepcopy
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from wse.commerce import components, examples, facility, facility_examples, schema


def baseline():
    # Common cash and loan facility. Deliberately similar instructions, separately reviewed.
    bundle = facility_examples.fixture("balanced")
    for lane, packet in bundle["packets"].items():
        if lane in ("inventory", "po"):
            p = packet["proposal"]
            p["roles"]["beneficiary"] = "affiliate"
            p.update(account="ACC-AGENT-9", amountMinor=1_750_000)
            packet["terms"]["collectionBasis"] = "mandate"
            packet["components"] = components.sample()
        examples.document(packet, issue="2026-11-19")
        for r in packet["evidence"]:
            for k in ("id", "source", "origin"):
                r[k] = lane + "-" + r[k]
    return bundle


def extra(row, key):
    return {**deepcopy(row), "id": key, "source": key + "-src", "origin": key + "-org",
            "issuer": key + "-agency", "reviewer": key + "-reviewer"}


def add_claim(packet, state, recorded, verified):
    packet["terms"]["claims"].append({
        "id": "FILE-22", "asset": "INV-P", "creditor": "other-bank", "facility": "L-9",
        "amountMinor": 3_000_000, "state": state, "source": "registry-22",
        "recordedOn": recorded, "effective": "2026-11-18", "verified": verified,
    })


def create(name):
    b = baseline()
    docs = b["packets"]
    po, wh, lc, shipment = (docs[lane] for lane in ("po", "inventory", "credit", "export"))
    row = examples.observation
    caller = row(po, "account")
    contact = row(po, "account", "claimant")
    if name == "C01":
        pass
    elif name == "C02":
        po["evidence"].remove(caller)
        po["evidence"].append(deepcopy(row(wh, "account")))
    elif name in ("C03", "X01", "X02", "X03", "X04"):
        adverse = extra(caller, "Trace-19")
        adverse["value"] = False
        if name == "X02":
            adverse["scope"]["terms"]["account"] = "ACC-AGENT-OLD"
        if name == "X03":
            adverse["recordedOn"] = "2026-11-21"
        if name == "X04":
            adverse["access"] = "private"
        (po if name == "C03" else wh)["evidence"].append(adverse)
    elif name in ("C04", "C05", "C06"):
        add_claim(shipment, "released" if name == "C05" else "active",
                  "2026-11-21" if name == "C06" else "2026-11-19", name != "C05")
    elif name in ("C07", "L01", "L02", "L03", "L04"):
        # A bridge is an additional current opinion. Its mere presence supplies no callback.
        location = po if name == "C07" else lc
        bridge = extra(row(location, "contract"), "Cross-reference")
        location["evidence"].append(bridge)
        if name == "L02":
            bridge["roots"] = [caller["source"], contact["source"]]
        else:
            bridge["roots"] = [contact["source"]]
            caller["roots"] = [bridge["source"]]
        if name == "L03":
            bridge["withdrawnOn"] = po["asOf"]
        if name == "L04":
            po["evidence"].append(extra(caller, "Backup") | {"roots": ["Backup-Root"]})
    elif name in ("C08", "X05"):
        negative = extra(row(lc, "screening"), "Screen-20")
        negative["value"] = False
        (lc if name == "C08" else shipment)["evidence"].append(negative)
    elif name in ("C09", "X06"):
        denial = extra(caller, "Object")
        denial["value"] = False
        correction = extra(caller, "Amend")
        correction.update(issuer=denial["issuer"], recordedOn="2026-11-20", supersedes=[denial["id"]])
        if name == "X06":
            correction["reviewer"] = contact["issuer"]
        po["evidence"].extend((denial, correction))
    elif name in ("L05", "L06"):
        w = row(po, "custody")
        part = po["components"]["lots"][1]
        if name == "L05":
            part["declaration"]["roots"] = [w["origin"]]
            part["count"]["roots"] = [w["source"]]
        else:
            w["roots"] = [part["declaration"]["source"], part["count"]["source"]]
    elif name == "P01":
        po["components"]["producedOn"] = "2026-10-30"
    elif name == "P02":
        for key in ("declaration", "count"):
            v = po["components"]["lots"][1][key]
            v["received"] += 1
            v["rejected"] += 1
    elif name == "P03":
        v = po["components"]["lots"][1]["count"]
        v.update(id="Other-Count", source="Other-Measurement", issuer="Other-Analyst", roots=["Other-Register"])
    elif name == "P04":
        for packet in (po, wh):
            packet["components"] = components.sample("short")
        lc["terms"]["injunction"] = True
        examples.document(lc, keys=["presentation"], issue="2026-11-19")
    elif name == "P05":
        del po["components"]
    else:
        raise ValueError(name)
    for doc in docs.values():
        schema.validate(doc)
    # Only a new synthetic construction gets a fresh crosswalk. Never repair prior evidence.
    b["review"]["subject"] = facility.common_basis(docs, b["pool"], b["review"])
    return b
