"""Dated assertions, independent corroboration, scoped corrections and physical custody."""
from __future__ import annotations

from collections import Counter, defaultdict
from . import kernel
from .findings import check
from .profile import PHYSICAL, invoice_claims, relationship, required, subjects
from .wire import canonical, sha


def _usable_record(rec, spec):
    # The submitting institution is responsible for authenticating these attestations.
    # A verified method on a declaration alone is never a fact.
    if not rec["reviewer"] or rec["reviewer"] == rec["issuer"]:
        return "unreviewed"
    if rec["value"] is None:
        return "unresolved"
    if rec["role"] == "verifier":
        if rec["kind"] != "fact":
            return "not-fact"
        if rec["method"] != spec["method"]:
            return "wrong-method"
    elif rec["kind"] not in ("declaration", "fact"):
        return "not-assertion"
    return None


def _separate(left, right):
    # Different filenames, staff members and methods do not imply different origins.
    if left["reviewer"] == right["issuer"] or right["reviewer"] == left["issuer"]:
        return False
    def ancestry(r):
        return {r[k] for k in ("origin", "issuer", "id", "source")} | set(r.get("roots", []))
    return not ancestry(left).intersection(ancestry(right))


def _latest(packet, key):
    """A general opinion may predate a movement. A confirmation of that movement cannot."""
    if key in ("custody", "warehouse"):
        rows = [e for e in (packet["custody"] or {}).get("events", [])
                if e["access"] == "review" and e["observedOn"] <= packet["actionDate"]]
    elif key == "liquidity":
        rows = packet["finance"]["ladder"]
        cutoff = min(packet["asOf"], packet["actionDate"])
        # Cash is an opening balance. A same-day record cannot prove settlement
        # of that day's expenses. A later reconciliation may replace the balance.
        from datetime import date, timedelta
        passed = max((e["on"] for e in rows if e["recordedOn"] <= packet["asOf"]
                      and e["kind"] == "outflow" and e["on"] < cutoff), default=None)
        if passed:
            return max((date.fromisoformat(passed)+timedelta(days=1)).isoformat(),
                       max(e["recordedOn"] for e in rows if e["recordedOn"] <= packet["asOf"]))
    elif key == "presentation":
        return packet["terms"]["presentedOn"] or ""
    elif key == "collection":
        rows = invoice_claims(packet)
    elif key == "priority":
        rows = packet["terms"]["claims"]
    else:
        return ""
    return max((e["recordedOn"] for e in rows if e["recordedOn"] <= packet["asOf"]), default="")


def _closure_filter(records, states, specs, independent=None, claims=()):
    """Keep a live verifier objection until its own correction is independent.

    A later positive assertion can be competent in isolation yet originate
    with the very declarant it purports to clear. Test the actual correction,
    even when a different favorable pair is available. A visible objection
    cannot be retired by a party reviewing its own replacement.
    """
    if not any(r["supersedes"] and r["role"] == "verifier" and r["value"] for r in records):
        return set()
    visible = [r for r,s in zip(records,states,strict=True) if s != "later" and r["access"] == "review"]
    live = [r for r,s in zip(records,states,strict=True)
            if s == "current" and r["access"] == "review" and not _usable_record(r,specs[r["link"]])]
    adverse = {r["id"] for r in live if r["role"] == "verifier" and r["value"] is False}
    if not adverse:
        return set()
    if independent is None:
        lineage = _ancestry({"all": visible}, visible)["all"]
        lookup = {r["id"]:r for r in lineage}

        def independent(a,b):
            x,y = lookup[a["id"]],lookup[b["id"]]
            return not (x["circular"] or y["circular"]) and _separate(x,y)

    protected = set()
    for r in visible:
        if r["value"] is not True or adverse.isdisjoint(r["supersedes"]):
            continue
        current = [t for t in (*live, *claims)
                   if t["role"] == "claimant" and t["value"] and r["link"]==t["link"]
                   and canonical(r["scope"]) == canonical(t["scope"])]
        if not current or not all(independent(r,t) for t in current):
            protected.add(r["id"])
    return protected


def _index(packet, specs, *, independent=None, claims=()):
    known, effective = packet["asOf"], packet["actionDate"]
    records = packet["evidence"]
    states = kernel.currency(records, effective, known)
    displaced = set()
    protected = _closure_filter(records, states, specs, independent, claims)
    for rec, state in zip(records, states, strict=True):
        # Only an inspectable, competent replacement displaces the old assertion.
        # A hidden or unverified correction cannot silently clear a live adverse finding.
        # Expiry of a properly admitted replacement does not revive its predecessor.
        if (rec["id"] not in protected and state not in {"later", "not-effective"} and rec["validFrom"] <= effective
                and rec["access"] == "review" and not _usable_record(rec, specs[rec["link"]])
                and (not rec["value"] or rec["recordedOn"] >= _latest(packet, rec["link"]))):
            displaced.update(rec["supersedes"])
    # Use permission metadata only. If the same source has contradictory grants,
    # or a private amendment addresses an active record, seek clarification.
    public = {(r["link"], r["source"]) for r, s in zip(records, states, strict=True)
              if s == "current" and r["access"] == "review" and r["id"] not in displaced}
    active = {r["id"] for r, s in zip(records, states, strict=True)
              if s == "current" and r["access"] == "review" and r["id"] not in displaced}
    indexed, gaps, visible = defaultdict(list), defaultdict(list), []
    for rec, state in zip(records, states, strict=True):
        key = rec["link"]
        if state == "later":
            continue
        if rec["access"] != "review":
            if state == "current" and rec["id"] not in displaced:
                overlaps = (key, rec["source"]) in public or bool(active.intersection(rec["supersedes"]))
                gaps[key].append({"reason": "access-ambiguity" if overlaps else "restricted"})
            continue
        if rec["id"] in displaced:
            state = "superseded"
        elif rec["id"] in protected and state == "current":
            state = "unresolved-correction"
        if state == "current":
            expected = relationship(packet, specs[key])
            if canonical(rec["scope"]) != canonical(expected["scope"]):
                state = "other-scope"
            else:
                state = _usable_record(rec, specs[key]) or "current"
                if state == "current" and rec["value"] and rec["recordedOn"] < _latest(packet, key):
                    state = "predates-event"
        if state == "current":
            indexed[key].append(rec)
        else:
            gaps[key].append({"id": rec["id"], "reason": state})
        visible.append({"link": key, "status": state, **{k: rec[k] for k in (
            "id", "issuer", "origin", "source", "reviewer", "kind", "role", "method",
            "validFrom", "validThrough", "recordedOn", "value", "disclose", "limit")},
            "scopeSha256": sha(rec["scope"]), "roots": sorted(rec.get("roots", [rec["origin"]])),
            "supersedes": sorted(rec["supersedes"]),
            "withdrawnOn": rec["withdrawnOn"] if rec["withdrawnOn"] and rec["withdrawnOn"] <= known else None})
    return indexed, gaps, sorted(visible, key=lambda x: x["id"])


def _ancestry(indexed,visible):
    # A source can have copies. Its records can also cite another current
    # source by name or identifier. Follow parents only, so a shared downstream
    # digest does not turn two independent suppliers into a single one.
    labels, tokens, roots = defaultdict(set), defaultdict(set), defaultdict(set)
    # Expiry or withdrawal ends support. It does not make an admitted
    # derivative independent. Private and future records never enter visible.
    for r in visible:
        s=r["source"]
        for alias in (s,r["id"]):
            labels[alias].add(s)
        tokens[s].update({s,r["issuer"],r["id"],r["origin"],*r.get("roots",[])})
        roots[s].update(r.get("roots",[]))
        if r["origin"] not in (r["id"],s):
            roots[s].add(r["origin"])
    parents={s:{k for x in roots[s] for k in labels.get(x,())} for s in tokens}
    lookup={}
    active=set()
    def visit(key):
        if key in active:
            return set(),True
        if key in lookup:
            return lookup[key]
        active.add(key)
        found,circular=set(tokens[key]),False
        for p in sorted(parents[key]):
            inherited,cycle=visit(p)
            found.update(inherited)
            circular=circular or cycle
        active.remove(key)
        lookup[key]=found,circular
        return found,circular
    for source in sorted(tokens):
        visit(source)
    return {link:[{**r,"roots":lookup[r["source"]][0],"circular":lookup[r["source"]][1]} for r in rs]
            for link,rs in indexed.items()}


def _paired(records):
    claims = [r for r in records if r["role"] == "claimant"]
    verified = [r for r in records if r["role"] == "verifier"]
    pair = any(a["value"] and b["value"] and not a["circular"] and not b["circular"] and
               _separate(a,b) for a in claims for b in verified)
    return (any(r["value"] for r in claims), any(not r["value"] for r in claims),
            any(r["value"] for r in verified), any(not r["value"] for r in verified), pair)


def _label(state, flags, exclusions):
    yes, no, checked, negative, agreeing_pair = flags
    if state == "conflict":
        return ("opposed", "Current records disagree about this same proposition.",
                "Reconcile the adverse record with the issuer. Preserve both accounts.")
    if state == "block":
        return ("refuted", "A current reviewed verification refutes this requirement.",
                "Stop this proposal and resolve the adverse finding or change the terms.")
    if state == "supported":
        return ("corroborated", "The assertion and a separately sourced check agree on these terms.",
                "Retain the two sources and revisit them if the scope changes.")
    if yes and checked and not agreeing_pair:
        return ("dependent", "The apparent confirmation shares an origin, issuer or review dependency.",
                "Obtain an independent check from a different source.")
    if no and not negative:
        return ("unconfirmed-adverse", "An unconfirmed adverse assertion requires investigation.",
                "Ask the responsible reviewer to confirm or refute the assertion.")
    priority = ("other-scope", "predates-event", "expired", "withdrawn", "superseded", "restricted",
                "not-effective", "wrong-method", "not-fact", "not-assertion", "unreviewed", "unresolved")
    reason = next((v for v in priority if any(g["reason"] == v for g in exclusions)), None)
    if reason:
        return (reason, "The required assertion or check is unavailable for this review.",
                "Resolve the exclusion shown in the evidence record and check the current terms.")
    if yes:
        return ("declaration-only", "An assertion is present without an independent verification.",
                "Obtain the independent check using the required method.")
    return ("missing-claim" if checked else "missing",
            "No applicable assertion and independent confirmation were established.",
            "Obtain the first-party record and its independent check.")


def assess(packet):
    specs = required(packet["action"])
    provided = {i["id"]: i for i in packet["links"]}
    indexed, gaps, visible = _index(packet, specs)
    resolved = _ancestry(indexed, visible)
    flags = [_paired(resolved.get(k,())) for k in specs]
    results, graph = [], []
    for (key, spec), bits, state in zip(specs.items(), flags, kernel.reconcile(flags), strict=True):
        edge = relationship(packet, spec)
        rows = sorted(indexed[key], key=lambda x: x["id"])
        reason, why, follow = _label(state, bits, gaps[key])
        attached = provided.get(key)
        mismatch = []
        if attached is not None:
            before = attached["scope"].get("terms", {})
            before = before if isinstance(before, dict) else {}
            current = edge["scope"]["terms"]
            mismatch = [path for path in before.keys() | current.keys()
                        if path not in before or path not in current or canonical(current[path]) != canonical(before[path])]
        if state not in {"block", "conflict"}:
            if any(g["reason"] == "access-ambiguity" for g in gaps[key]):
                state, reason, why = "open", "access-ambiguity", "Conflicting permissions or a restricted amendment affect a source needed here."
                follow = "Ask an authorized reviewer for a limited determination. Do not infer the withheld content."
            if attached is None:
                state, reason, why = "open", "missing-link", "The relationship is absent."
            elif canonical(attached) != canonical(edge):
                state, reason, why = "open", "changed-link", "The recorded relationship covers different terms."
            elif any(v is None for v in edge["scope"]["entities"].values()):
                state, reason, why = "open", "unresolved-party", "A named role lacks an identified legal entity."
            if reason in {"missing-link", "changed-link", "unresolved-party"}:
                follow = "Identify the correct parties and obtain matching records for the revised link."
        if key == "license" and state == "supported":
            claimed = (packet.get("regulatory") or {}).get("licenseMatches")
            why = ("The two records agree on the filed license position. " +
                   ("The file reports a match. Check validity, conditions and applicable rules separately."
                    if claimed is True else
                    "The file reports no matching license. A supported record cannot establish permission."
                    if claimed is False else
                    "Coverage remains unknown. A supported record cannot establish permission."))
            follow = "Review actual parties, license scope and applicable restrictions with export counsel."
        # Include only as-known, decision-relevant material in basis fingerprints.
        # A future withdrawal is not an input to yesterday's review.
        visible_refs = {r["id"] for r in rows}
        basis_rows = [v for v in visible if v["id"] in visible_refs]
        evidence_refs = [v["id"] for v in basis_rows]
        path = [f"links/{key}", *[s[1:] if s.startswith("$") else "proposal." + s
                                  for s in subjects(packet, spec) if s != "$invoiceClaims"]]
        if key == "contract" and packet["action"] not in ("credit", "guarantee"):
            path.append("terms.dispute")
        if key == "collection":
            path.append("terms.claims")
        ancestry=sorted((r["id"],sha(sorted(r["roots"])),r["circular"]) for r in resolved.get(key,()))
        out = check(key, state, reason, spec["owner"], why, follow,
                    rule="evidence." + key, basis=[spec, attached, basis_rows, reason, ancestry],
                    scope=edge, refs=evidence_refs, reads=path, question=spec["question"], zh=spec["zh"],
                    sources=[spec["reference"]])
        out["excluded"] = sorted(gaps[key], key=canonical)
        out["changedTerms"] = sorted(mismatch)
        out["method"] = spec["method"]
        results.append(out)
        graph.append({**edge, "state": state, "assertion": spec["question"], "review": key,
                      "limit": spec["limitation"], "observations": evidence_refs,
                      "decision": packet["proposal"]["id"]})
    return results, graph, visible


def custody(packet):
    """Reconcile the observed leg. A future contemplated shipment has no receipt yet."""
    if packet["action"] not in PHYSICAL:
        return []
    p, data = packet["proposal"], packet["custody"]
    known, effective = packet["asOf"], packet["actionDate"]
    subject = {k: p[k] for k in ("lot", "product", "quantity", "site")}
    events = [] if data is None else [e for e in data["events"]
                                       if e["recordedOn"] <= known and e["observedOn"] <= effective
                                       and e["access"] == "review"]
    visible = sorted(events, key=lambda e: (e["observedOn"], e["id"]))
    restricted = any(e["recordedOn"] <= known and e["observedOn"] <= effective and e["access"] != "review"
                     for e in (data or {}).get("events", []))
    moments = Counter(e["observedOn"] for e in visible)
    first_tie = min((day for day,n in moments.items() if n>1), default=None)
    tied = first_tie is not None
    base = {} if data is None else {k: data[k] for k in ("current", "serialFirst", "serialLast")}
    state, code = "supported", "reconciled"
    issues = []
    gaps = []
    people = {i["id"] for i in packet["entities"]}
    if restricted:
        gaps.append("restricted-event")
    if tied:
        gaps.append("ambiguous-order")
    pending = None
    location = None
    holder = None
    seal = None
    observed_steps = Counter(e["step"] for e in events)
    if data is None or not data["current"] or not visible:
        gaps.append("missing-custody")
    if data is not None and data["serialLast"] - data["serialFirst"] + 1 != p["quantity"]:
        issues.append("serial-range")
    for e in visible:
        if e["observedOn"] > e["recordedOn"]:
            issues.append("recorded-before-observation")
        if any(e[k] != p[k] for k in ("quantity", "product", "lot")):
            issues.append("wrong-goods")
        if any(e[k] != data[k] for k in ("serialFirst", "serialLast")):
            issues.append("wrong-serials")
        if e["source"] not in people or e["recipient"] not in people:
            gaps.append("unidentified-custodian")
        if not e["seal"]:
            gaps.append("missing-seal")
        if seal and e["seal"] and seal != e["seal"]:
            issues.append("broken-seal")
        seal = e["seal"] or seal
        if e["step"] == "commission" and (e["source"] != e["recipient"] or e["site"] != p["site"]
                                            or observed_steps["commission"]>1):
            issues.append("invalid-commission")
        if first_tie and e["observedOn"] >= first_tie:
            # Preserve the certain prefix and row contradictions, then
            # stop ordering. A lexical event identifier is not a timestamp.
            continue
        if e["step"] == "commission":
            if holder is not None or pending:
                issues.append("invalid-commission")
            holder, location = e["recipient"], e["site"]
        elif e["step"] == "dispatch":
            if location and e["site"] != location:
                gaps.append("unobserved-move")
            if pending:
                issues.append("overlapping-dispatch")
            if not holder:
                gaps.append("unobserved-holder")
            elif e["source"] != holder:
                issues.append("wrong-dispatcher")
            pending = e
        else:
            if pending is None:
                gaps.append("unobserved-dispatch")
            elif any(e[k] != pending[k] for k in ("source", "recipient")):
                issues.append("broken-handoff")
            pending, holder, location = None, e["recipient"], e["site"]
    if tied and visible and data["current"] and moments[visible[-1]["observedOn"]]==1:
        last = visible[-1]
        if last["step"] in ("receive","commission") and last["recipient"] != data["current"]:
            issues.append("other-custodian")
    if pending or not observed_steps["receive"] or not observed_steps["commission"]:
        gaps.append("unclosed-chain")
    elif not tied and data and data["current"] and holder != data["current"]:
        issues.append("other-custodian")
    if issues:
        state, code = "conflict", issues[0]
    elif gaps:
        state, code = "open", gaps[0]
    out = check("custody-chain", state, code, "Logistics",
                {"supported": "The serial range, quantity, seal and transfers match through the staging depot.",
                 "open": "An observed leg or custodian is missing.",
                 "conflict": "The observations cannot all describe one consistent transfer."}[state],
                "Reconcile serials, seals, the sender and the receiving depot. Verify final delivery separately.",
                rule="trace.chain", basis=[base, visible, restricted, sorted(set(issues + gaps))], scope=subject, sources=["trace"],
                reads=["custody", "proposal.lot", "proposal.quantity", "proposal.product", "proposal.site"],
                refs=[e["id"] for e in visible], question="Do dispatch and receipt reconcile?",
                zh="出貨與收貨紀錄是否一致？")
    out["issues"] = sorted(set(issues + gaps))
    return [out]
