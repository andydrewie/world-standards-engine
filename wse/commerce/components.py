"""Conditional bill of materials for an invented board. Not a chip specification."""
from __future__ import annotations

from . import kernel
from .findings import check
from .wire import need, sha, unique

VERSION = "board-sourcing/1"
BILL = {"DIE": 1, "STACK": 2}
SUBJECT = ("product", "lot", "site", "quantity", "order")
PRODUCTION = "2026-10-31"


def sample(variant="aligned"):
    """Two independent records for each fictional input lot, plus a scoped site certificate."""
    subject = {"product": "AC-8", "lot": "LOT-08", "site": "FAB-1", "order": "PO-800", "quantity": 800}
    spec = {"version": VERSION, "subject": subject, "producedOn": PRODUCTION, "lots": []}
    for key, n, waste, reserved in (("DIE", 815, 5, 10), ("STACK", 1716, 16, 100)):
        s = "plant-" + key
        scope = {"part": key, "inputLot": "source-" + key, "sourceSite": s,
                 "outputLot": subject["lot"], "order": subject["order"]}
        counts = {"received": n, "rejected": waste, "priorAllocation": reserved}
        if key == "STACK" and variant == "short":
            counts["priorAllocation"] += 1

        def event(prefix, author, roots, date, **values):
            return {"id": prefix + "-" + key, "issuer": author, "source": "doc-" + prefix + "-" + key,
                    "roots": roots, "access": "review", "recordedOn": date,
                    "validFrom": "2026-10-01", "validThrough": "2026-11-30", "withdrawnOn": None,
                    **values}
        spec["lots"].append({
            "id": scope["inputLot"], "part": key, "site": s,
            "declaration": event("DECL", "assembler", ["production-ledger"], "2026-11-01", scope=scope, **counts),
            "count": event("COUNT", "surveyor", ["warehouse-count"], "2026-11-03",
                           scope=dict(scope), **counts),
            "certificate": event("CERT", "quality-review", ["site-audit"], "2026-10-04",
                                 part=key, site=s, qualified=True),
        })
    last = spec["lots"][-1]
    if variant == "alias":
        last["certificate"]["site"] = "other-site"
    elif variant == "common":
        last["count"]["roots"] = ["production-ledger"]
    elif variant == "reused":
        last["count"]["scope"]["outputLot"] = "LOT-09"
    elif variant == "opposed":
        last["count"]["received"] -= 1
    elif variant == "withdrawn":
        last["certificate"]["withdrawnOn"] = "2026-12-10"
    elif variant not in ("aligned", "short"):
        raise ValueError("unknown component example")
    return spec


def _usable(row, known, day):
    if row is None or row["access"] != "review" or row["recordedOn"] > known:
        return False
    return kernel.currency([row], day, known)[0] == "current"


def _ancestry(r):
    return {r["id"], r["issuer"], r["source"], *r["roots"]}


def evaluate(packet):
    data = packet.get("components")
    if data is None:
        return [], None
    known = packet["asOf"]
    target = {key: packet["proposal"][key] for key in SUBJECT}
    produced = data["producedOn"]
    unique(data["lots"], "component lot", 32)
    records = [lot[role] for lot in data["lots"] for role in ("declaration", "count", "certificate")
               if lot[role] is not None]
    unique(records, "component observation", 96)
    for row in records:
        need(row["validFrom"] <= row["validThrough"] and
             (row["withdrawnOn"] is None or row["withdrawnOn"] >= row["recordedOn"]),
             "invalid component review period")
    fits = (target == data["subject"] and target["product"] == "AC-8"
            and produced <= min(known, packet["actionDate"]))
    checks, balances, claims = [], {}, []
    for key, per in BILL.items():
        required = target["quantity"] * per
        issues, conflicts, refs, basis = [], [], [], []
        total = 0
        lots = [lot for lot in data["lots"] if lot["part"] == key]
        if not fits:
            issues.append("other-production")
        if not lots:
            issues.append("missing-component")
        for lot in lots:
            scope = dict(inputLot=lot["id"], part=key, sourceSite=lot["site"],
                         outputLot=target["lot"], order=target["order"])
            if not fits:
                continue
            rows = {}
            for group in ("declaration", "count", "certificate"):
                rec = lot[group]
                if _usable(rec, known, produced):
                    rows[group] = rec
                    refs.append(rec["id"])
                    basis.append({**rec, "withdrawnOn": None})
                else:
                    issues.append("missing-" + group)
            cert = rows.get("certificate")
            if cert:
                if cert["site"] != lot["site"] or cert["part"] != key:
                    issues.append("certificate-scope")
                elif cert["qualified"] is False:
                    conflicts.append("disqualified")
                elif cert["qualified"] is None:
                    issues.append("qualification-unconfirmed")
            counts = [rows.get(i) for i in ("declaration", "count")]
            if None in counts:
                continue
            declaration, count = counts
            if any(row["scope"] != scope for row in counts):
                issues.append("other-lot")
                continue
            if any(row["recordedOn"] < produced for row in counts):
                issues.append("predates-count")
                continue
            ancestry = [_ancestry(r) for r in counts]
            if ancestry[0] & ancestry[1]:
                issues.append("common-source")
                continue
            if cert and (_ancestry(cert) & ancestry[0]):
                issues.append("self-certification")
            fields = ("received", "rejected", "priorAllocation")
            if any(count[k] != declaration[k] for k in fields):
                conflicts.append("inconsistent-quantity")
                continue
            usable = count["received"] - count["rejected"] - count["priorAllocation"]
            if usable < 0:
                conflicts.append("impossible-balance")
                continue
            total += usable
            claims.append({"inputLot": lot["id"], "part": key, "sourceSite": lot["site"],
                           "reportedAvailable": usable, "declaration": declaration["id"],
                           "count": count["id"], "certificate": cert["id"] if cert else None,
                           "certifiedSite": cert["site"] if cert else None,
                           "certificatePart": cert["part"] if cert else None})
        # A partial ledger is a lower bound on allocations. An adverse certificate
        # still matters. The policy tests the complete submitted batch, no substitution.
        quantity_gaps = set(issues) - {"missing-certificate", "certificate-scope",
                                      "qualification-unconfirmed", "self-certification"}
        gap = None if quantity_gaps or conflicts else max(0, required - total)
        state = "conflict" if conflicts else "block" if gap else "open" if issues else "supported"
        code = (conflicts or (["short"] if gap else issues) or ["reconciled"])[0]
        balance = dict(part=key, perUnit=per, required=required, independentlyCounted=total,
                       shortage=gap, issues=sorted(set(issues + conflicts)))
        balances[key] = balance
        explanation = (f"The stated build needs {required} {key} units. "
                       f"The matched count after rejections and other commitments is {total}.")
        out = check("component-" + key.lower(), state, code, "Quality engineering",
                    explanation, "Reconcile the lot allocation and production-date certificate with the source site.",
                    rule="component-balance", basis=[basis, balance, produced, VERSION],
                    scope=[target, data["subject"], produced], refs=refs,
                    reads=["components", "proposal.order", "proposal.product", "proposal.lot",
                           "proposal.site", "proposal.quantity", "asOf", "actionDate"],
                    sources=["trace"], question=f"Can the named inputs supply the {key} requirement?",
                    zh=f"指定批次能提供足夠的 {key} 零件嗎？")
        checks.append(out)
    sources = [{**record, "withdrawnOn": (record["withdrawnOn"] if record["withdrawnOn"]
                    and record["withdrawnOn"] <= known else None)}
                   for record in records if record["access"] == "review" and record["recordedOn"] <= known]
    return checks, dict(version=VERSION, producedOn=produced, balances=balances, claims=claims, sources=sources,
                        scope="Submitted lots and assumed bill only. A scoped certificate does not identify a physical unit.",
                        basisSha256=sha([BILL, VERSION]))
