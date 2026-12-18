"""Conditional bill of materials for an invented board. Not a chip specification."""
from __future__ import annotations

from dataclasses import dataclass

from . import kernel, operations
from .findings import check
from .wire import need, sha, unique

VERSION = "board-sourcing/1"
METHOD = "joint-production/1"
BILL = {"DIE": 1, "STACK": 2}
SUBJECT = ("product", "lot", "site", "quantity", "order")
PRODUCTION = "2026-10-31"
ROLES = ("declaration", "count", "certificate")
QUANTITIES = ("received", "rejected", "priorAllocation")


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


def _scope(lot, target):
    return dict(inputLot=lot["id"], part=lot["part"], sourceSite=lot["site"],
                outputLot=target["lot"], order=target["order"])


def _events(packet, target):
    """Only observations of this complete range of finished units can contradict its date."""
    data = packet.get("custody")
    if not data or data["serialLast"] - data["serialFirst"] + 1 != target["quantity"]:
        return []
    selected = []
    for e in data["events"]:
        if (e["access"] != "review" or e["recordedOn"] > packet["asOf"]
                or e["observedOn"] > min(e["recordedOn"], packet["actionDate"])
                or any(e[k] != target[k] for k in ("lot", "product", "quantity"))
                or any(e[k] != data[k] for k in ("serialFirst", "serialLast"))):
            continue
        if e["step"] == "commission" and (e["site"] != target["site"] or e["source"] != e["recipient"]):
            continue
        selected.append(e)
    return sorted(selected, key=lambda e: (e["observedOn"], e["id"]))


def _operation_sources(packet, target, operating):
    """The caller supplies the same internal, as-known evaluation used by the resource check."""
    payload = packet.get("operations")
    if payload is None:
        return None, []
    need(operating is not None and operating["known"] == packet["asOf"]
         and operating["effective"] == packet["actionDate"], "missing current operations evaluation")
    if operating["status"] == "outside" or payload["subject"] != target:
        return None, []
    admitted = set(operating["evidence"])
    # A later withdrawal must not enter the earlier review digest, even indirectly.
    rows = [{**r, "withdrawn": None, "review": {**r["review"], "withdrawn": None}}
            for r in payload["records"]
            if r["id"] in admitted and r["review"] and r["review"]["id"] in admitted
            and r["access"] == "buyer-internal" and max(r["known"], r["review"]["known"]) <= packet["asOf"]]
    # The declaration states the period even when the readings themselves are incomplete.
    return dict(id=payload["id"], period=list(operations.PRODUCTION)), rows


def _names(*tokens):
    return {name for t in tokens for name in (t, t.removeprefix("RAW-"))}


@dataclass
class _Lineage:
    origins: set[str]
    issuers: set[str]
    components: set[str]
    streams: set[str]
    circular: bool

    def linked(self, other):
        return bool((self.origins | self.issuers) & (other.origins | other.issuers))


def _lineages(scoped, streams):
    """Follow named parents, keeping a common derivative from merging distinct inputs."""
    # Namespace graph vertices so a reused identifier does not overwrite another record.
    labels, parents, issuers, sources = {}, {}, {}, {}
    for row in scoped:
        key = ("component", row["id"])
        labels[key] = _names(row["id"], row["source"])
        sources[key] = _names(row["source"])
        parents[key] = _names(*row["roots"])
        issuers[key] = {row["issuer"]}
    for row in streams:
        key = ("stream", row["id"])
        labels[key] = _names(row["id"], row["instrument"], row["review"]["id"])
        sources[key] = _names(row["instrument"])
        parents[key] = _names(*row["roots"])
        issuers[key] = {row["issuer"], row["control"]}
    origins = {k: labels[k] | parents[k] for k in labels}
    # References go upstream. Two separate lines can feed the same consolidated report.
    upstream = {k: set() for k in labels}
    for k in labels:
        for j in labels:
            if k == j:
                if k[1] in parents[k]:
                    upstream[k].add(k)
                continue
            by_stream = k[0] == "component" and j[0] == "stream" and sources[k] & labels[j]
            if parents[k] & labels[j] or j[1] in sources[k] or by_stream:
                upstream[k].add(j)
    # Transitive closure over at most 96 component rows and 48 operating observations.
    for via in labels:
        for node in labels:
            if via in upstream[node]:
                upstream[node].update(upstream[via])
    result = {}
    for k in labels:
        if k[0] != "component":
            continue
        ancestors = {k} | upstream[k]
        names = set().union(*(origins[n] for n in ancestors))
        result[k[1]] = _Lineage(
            names, set().union(*(issuers[n] for n in ancestors)),
            {n[1] for n in ancestors if n[0] == "component"},
            {n[1] for n in labels if n[0] == "stream" and origins[n] & names},
            any(n in upstream[n] for n in ancestors),
        )
    return result


def _bounds(allocations, issues):
    """For one part, never add duplicate allocations or assume overlapping counts are disjoint."""
    groups = []
    for claim, count, evidence in allocations:
        # Changing a declaration or lot name cannot partition the same physical count.
        signature = (count["source"].removeprefix("RAW-"), tuple(count[k] for k in QUANTITIES))
        amounts = {signature: claim["reportedAvailable"]}
        members = [claim]
        for group in groups.copy():
            names, entries, rows = group
            if names & evidence:
                groups.remove(group)
                evidence.update(names)
                amounts.update(entries)
                members.extend(rows)
        groups.append((evidence, amounts, members))
    lower = upper = 0
    for _, entries, rows in groups:
        if len(rows) > len(entries):
            issues.append("duplicate-allocation")
        if len(entries) > 1:
            issues.append("shared-allocation-source")
        if len(rows) > 1:
            members = sorted(row["inputLot"] for row in rows)
            for row in rows:
                row["overlapGroup"] = members
        lower += max(entries.values())
        upper += sum(entries.values())
    return lower, upper


def evaluate(packet, *, operating=None):
    """Check submitted AC-8 inputs against the current internal review of the same packet."""
    data = packet.get("components")
    if data is None:
        return [], None
    known = packet["asOf"]
    target = {key: packet["proposal"][key] for key in SUBJECT}
    produced = data["producedOn"]
    unique(data["lots"], "component lot", 32)
    records = [lot[role] for lot in data["lots"] for role in ROLES if lot[role] is not None]
    unique(records, "component observation", 96)
    for row in records:
        need(row["validFrom"] <= row["validThrough"] and
             (row["withdrawnOn"] is None or row["withdrawnOn"] >= row["recordedOn"]),
             "invalid component review period")
    fits = (target == data["subject"] and target["product"] == "AC-8"
            and produced <= min(known, packet["actionDate"]))
    sources = [{**row, "withdrawnOn": row["withdrawnOn"] if row["withdrawnOn"]
                and row["withdrawnOn"] <= known else None}
               for row in records if row["access"] == "review" and row["recordedOn"] <= known]
    current = {row["id"]: row for row, status in
               zip(sources, kernel.currency(sources, produced, known), strict=True) if status == "current"}
    # Only scoped, usable rows can act as named parents in another allocation.
    scoped = []
    for lot in data["lots"]:
        for role in ROLES:
            row = lot[role]
            if not row or row["id"] not in current:
                continue
            if role == "certificate":
                if row["site"] != lot["site"] or row["part"] != lot["part"]:
                    continue
            elif row["scope"] != _scope(lot, target) or row["recordedOn"] < produced:
                continue
            scoped.append(current[row["id"]])
    events = _events(packet, target) if fits else []
    period, streams = _operation_sources(packet, target, operating) if fits else (None, [])
    lineage = _lineages(scoped, streams)
    checks, balances, claims = [], {}, []
    for key, per in BILL.items():
        required = target["quantity"] * per
        issues, conflicts, allocations = [], [], []
        used, shared = set(), set()
        lots = sorted((lot for lot in data["lots"] if lot["part"] == key), key=lambda lot: lot["id"])
        if not fits:
            issues.append("other-production")
        if not lots:
            issues.append("missing-component")
        if period and not period["period"][0] <= produced <= period["period"][1]:
            issues.append("different-production-period")
        for event in events:
            if produced > event["observedOn"]:
                conflicts.append("production-after-" + event["step"])
            elif produced == event["observedOn"]:
                issues.append("same-day-production")
        for lot in (lots if fits else []):
            rows = {}
            for role in ROLES:
                rec = lot[role]
                if rec is None or rec["id"] not in current:
                    issues.append("missing-" + role)
                    continue
                rows[role] = current[rec["id"]]
                used.add(rec["id"])
                if rec["id"] in lineage:
                    used.update(lineage[rec["id"]].components)
                    shared.update(lineage[rec["id"]].streams)
            cert = rows.get("certificate")
            if cert:
                if cert["id"] not in lineage:
                    issues.append("certificate-scope")
                elif cert["qualified"] is False:
                    conflicts.append("disqualified")
                elif cert["qualified"] is None:
                    issues.append("qualification-unconfirmed")
            if lot["id"] == target["lot"]:
                conflicts.append("circular-lot")
                continue
            if "count" not in rows or "declaration" not in rows:
                continue
            declaration, count = pair = (rows["declaration"], rows["count"])
            if any(row["scope"] != _scope(lot, target) for row in pair):
                issues.append("other-lot")
                continue
            if any(row["recordedOn"] < produced for row in pair):
                issues.append("predates-count")
                continue
            a, b = (lineage[r["id"]] for r in pair)
            dependent = a.linked(b)
            if cert and cert["id"] in lineage:
                audit = lineage[cert["id"]]
                if audit.circular or audit.linked(a) or audit.linked(b):
                    issues.append("self-certification")
            if a.circular or b.circular:
                issues.append("circular-source")
            if dependent:
                issues.append("common-source")
            if any(count[k] != declaration[k] for k in QUANTITIES):
                conflicts.append("inconsistent-quantity")
                continue
            usable = count["received"] - count["rejected"] - count["priorAllocation"]
            if usable < 0:
                conflicts.append("impossible-balance")
                continue
            if a.circular or b.circular or dependent:
                continue
            claim = {"inputLot": lot["id"], "part": key, "sourceSite": lot["site"],
                     "reportedAvailable": usable, "declaration": declaration["id"],
                     "count": count["id"], "certificate": cert["id"] if cert else None,
                     "certifiedSite": cert["site"] if cert else None,
                     "certificatePart": cert["part"] if cert else None}
            allocations.append((claim, count, a.origins | b.origins))
            claims.append(claim)

        # Count completeness is independent of certificate, date and identity questions.
        total, possible = _bounds(allocations, issues)
        complete = bool(lots) and len(allocations) == len(lots)
        least = max(0, required - possible) if complete else None
        gap = least if total == possible or total >= required else None
        state = "conflict" if conflicts else "block" if least else "open" if issues else "supported"
        code = (conflicts or (["short"] if least else issues) or ["reconciled"])[0]
        balance = dict(part=key, perUnit=per, required=required, independentlyCounted=total,
                       possibleMaximum=possible if complete else None, shortage=gap,
                       shortageAtLeast=least, sharedOperations=sorted(shared),
                       issues=sorted(set(issues + conflicts)))
        balances[key] = balance
        explanation = (f"The stated build needs {required} {key} units. "
                       f"The conservative net count from matched records is {total}.")
        if not complete:
            explanation += " The quantity record is incomplete, so the shortage is unknown."
        elif total != possible:
            explanation += f" If the distinct entries are disjoint, they cover at most {possible}."
        if least:
            explanation += f" The submitted allocations fall short by at least {least}."
        if shared:
            explanation += " Some origins also appear in the operations review."
        if balance["issues"]:
            explanation += " Review " + ", ".join(balance["issues"]) + "."
        linked = sorted((r for r in streams if r["id"] in shared), key=lambda r: r["id"])
        refs = sorted(used) + [e["id"] for e in events] + [k for r in linked for k in (r["id"], r["review"]["id"])]
        if period:
            refs.append(period["id"])
        headers = [[lot["id"], lot["site"]] for lot in lots]
        basis = [headers, [current[i] for i in sorted(used)], events, period, linked, balance,
                 produced, VERSION, METHOD]
        out = check("component-" + key.lower(), state, code, "Quality engineering",
                    explanation, "Match the build date to custody and plant records. Verify distinct allocations "
                    "and each site's production-date certificate.",
                    rule="component-balance", basis=basis, scope=[target, data["subject"], produced], refs=refs,
                    reads=["components", "custody", "operations", "proposal.order", "proposal.product",
                           "proposal.lot", "proposal.site", "proposal.quantity", "asOf", "actionDate"],
                    sources=["trace", "operations"] if period else ["trace"],
                    question=f"Can the named inputs supply the {key} requirement?",
                    zh=f"指定批次能提供足夠的 {key} 零件嗎？")
        out["issues"] = balance["issues"]
        checks.append(out)
    return checks, dict(version=VERSION, producedOn=produced, balances=balances, claims=claims, sources=sources,
                        scope="Submitted lots and assumed bill only. Use balances, never sum overlapping claims. "
                              "A scoped certificate does not identify a physical unit.",
                        basisSha256=sha([BILL, VERSION, METHOD]))
