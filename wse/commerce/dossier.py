"""Read-only projections of the evaluated packet. Neither graph edges nor notes grant rights."""
from __future__ import annotations

from .wire import FUNDED, INSTRUMENTS, sha

KINDS = {
    "order": "purchase-order", "contract": "contract", "invoice": "invoice",
    "lot": "lot", "shipment": "shipment", "product": "product", "account": "account",
    "facility": "facility", "site": "site", "instrument": "instrument",
}
ROLE_LABELS = {
    "buyer": "purchases-under", "seller": "sells-under", "payer": "proposed-payer-for",
    "beneficiary": "claims-payment-under", "consignee": "named-to-receive", "owner": "claims-title-to",
    "operator": "operates", "endUser": "uses", "controller": "reported-controller-of", "financier": "named-financier-for",
}


def worklist(checks, blocking, gaps, instruction):
    """Separate primary work from consequences of the very same missing premise."""
    index = {c["id"]: c for c in checks}
    dependent, carried = {}, set()
    for key in blocking + gaps:
        c = index[key]
        affected = [v for v in c.get("unresolvedPremises", []) if v in gaps or v in blocking]
        # Preserve any independent legal or scope gap as its own task.
        for cause in affected:
            dependent.setdefault(cause, []).append(key)
        if c.get("conditionalState") in ("supported", "outside") and affected and key in gaps:
            carried.add(key)
    tasks = [
        {"condition": k, "owner": index[k]["owner"], "action": index[k]["next"],
         "alsoRecheck": sorted(dependent.get(k, ()))}
        for k in blocking + gaps if k not in carried
    ]
    if not tasks:
        tasks.append({"condition": None, "owner": "Authorized reviewer", "action": instruction, "alsoRecheck": []})
    return tasks


def graph(r, checks, relations, visible, operation, composition):
    """Typed links. Statements of affiliation and plans remain declarations."""
    p, as_of = r["proposal"], r["asOf"]
    entities = {e["id"]: e for e in r["entities"]}
    nodes, edges = {}, []
    table = {row["id"]: row for row in checks}
    records = {v["id"]: v for v in visible}
    action = r["action"]

    def node(kind, value, **fields):
        handle = kind + ":" + value
        if handle not in nodes:
            nodes[handle] = {"id": handle, "kind": kind, "key": value}
        nodes[handle].update(fields)
        return handle

    def org(value, role="party"):
        if value is None:
            return node("unresolved", role)
        return node("organization", value, identified=value in entities)

    def end(path):
        if path.startswith("roles."):
            return org(p["roles"][path[6:]], path[6:])
        return node(KINDS[path], p[path])

    decision = node("proposal", p["id"], revision=p["revision"], action=action)
    mandate = node("policy", r["policyId"])

    def edge(left, predicate, right, *, grounded=(), source=None, kind="declaration", facts=None,
             author=None, knowledge=None, effective=None, until=None, limit=None):
        reviewed = [table[key] for key in grounded if key in table]
        observations = [records[v] for c in reviewed for v in c["refs"]
                        if v in records and records[v]["link"] == c["id"]]
        ids = sorted({o["id"] for o in observations})
        if observations:
            # This is the common interval of the cited observations only.
            # An empty intersection is never a new license interval.
            knowledge = max(o["recordedOn"] for o in observations)
            effective = max(o["validFrom"] for o in observations)
            until = min(o["validThrough"] for o in observations)
        edge_id = "e" + str(len(edges) + 1)
        attrs = {
            "id": edge_id, "from": left, "relation": predicate, "to": right,
            "kind": kind, "assertedBy": author or sorted({o["issuer"] for o in observations if o["role"] == "claimant"})
                          or ["submitter"],
            "corroboration": [{"id": o["id"], "issuer": o["issuer"], "method": o["method"],
                               "recordedOn": o["recordedOn"], "status": o["status"]} for o in observations
                              if o["role"] == "verifier"],
            "source": source or "proposal", "observations": ids,
            "asOf": as_of, "firstJointKnowledge": knowledge, "effectiveFrom": effective,
            "effectiveThrough": until, "scope": {"decision": decision, "order": p["order"],
                                                   "contract": p["contract"], "action": action},
            "checkedBy": [c["id"] for c in reviewed], "states": {c["id"]: c["state"] for c in reviewed},
            "conflicts": [c["id"] for c in reviewed if c["state"] == "conflict"],
            "corrections": sorted({v for o in observations for v in o["supersedes"] if v in records}),
            "expiresBeforeCommonStart": bool(effective and until and until < effective),
            "inspection": "internal-review", "disclosure": "none", "facts": facts or {},
            "limit": limit or "The submitted relation needs its own verification. Affiliation conveys no authority.",
        }
        edges.append(attrs)

    edge(decision, "evaluated-under", mandate, grounded=["mandate", "policy-date"], source="policyId",
         kind="decision", limit="This is a review mandate. No vote or payment is recorded.")
    for e in r["entities"]:
        company = org(e["id"])
        edge(company, "declared-group", node("group", e["group"]), source="entities/" + e["id"])
    for key, role in ROLE_LABELS.items():
        target = {"owner": "lot", "consignee": "shipment", "operator": "product", "endUser": "product",
                  "controller": "roles.endUser", "financier": "facility"}.get(key, "contract")
        if key == "payer" and action in INSTRUMENTS:
            role, target = "proposed-bank-payer-for", "instrument"
        elif key == "payer" and action in {"factor", "po", "inventory"}:
            target = "facility"
        edge(org(p["roles"][key], key), role, end(target), grounded=["identity"],
             source="proposal.roles." + key, facts={"role": key}, author=["submitter"])
    from .profile import required
    specs = required(action)
    for recorded in relations:
        spec = specs[recorded["id"]]
        edge(end(spec["left"]), recorded["relation"], end(spec["right"]), grounded=[spec["id"]],
             source="links/" + spec["id"], kind="interpretation",
             facts={"state": recorded["state"], "method": spec["method"],
                    "binding": sha(recorded["scope"])}, limit=spec["limitation"])
    edge(end("order"), "under", end("contract"), grounded=["contract"])
    edge(decision, "addresses", end("order"), grounded=["mandate"])
    # The commercial obligation and the issuer obligation must remain separate.
    if action in INSTRUMENTS:
        edge(end("instrument"), "undertaking-in-favour-of", end("roles.beneficiary"),
             source="terms", grounded=["undertaking", "bank-role", "presentation", "presentation-match", "bank-exception"],
             facts={k: r["terms"][k] for k in ("bankRole", "independent", "faceMinor", "paidMinor", "bankDeadline")},
             limit="The instrument needs its own review. Protect the response deadline during a sale dispute.")
        edge(end("roles.buyer"), "applicant-reimbursement-to-examine", end("roles.financier"),
             kind="assumption", source="proposal",
             limit="Neither reimbursement terms nor actual payment are established.")
    if action == "export":
        edge(end("instrument"), "licensed-scope-to-examine", end("lot"),
             source="regulatory", grounded=["license", "filing-scope", "ear.rs", "ear.hq", "ear.cloud"],
             facts={"reviewedDates": [(r["regulatory"] or {}).get(k) for k in ("licenseFrom", "licenseThrough")]},
             limit="A reviewed assertion. Inspect every actual condition and applicable instrument.")
    if action in {"advance", "reserve", "po", "inventory", "factor"}:
        edge(end("invoice"), "payment-instruction-for", end("account"),
             grounded=["account", "collection", "beneficiary-right"], source="terms.collectionBasis",
             limit="Identity of the payee, discharge and destination account are separate questions.")
    edge(end("lot"), "described-as", end("product"), facts={"quantity": p["quantity"]})
    if r["regulatory"]:
        ownership = r["regulatory"].get("ownership") or {}
        for stake in ownership.get("stakes", []):
            edge(org(stake["owner"]), "equity-interest", org(stake["entity"]),
                 grounded=["ownership"], source="regulatory.ownership", facts={"bps": stake["bps"]},
                 limit="An equity interest does not resolve legal control in every regime.")
    if r["custody"]:
        for event in r["custody"]["events"]:
            if (event["access"] != "review" or event["recordedOn"] > as_of
                    or event["observedOn"] > r["actionDate"]):
                continue
            step = node("custody-event", event["id"])
            edge(org(event["source"]), event["step"], step, grounded=["custody-chain"],
                 facts={"site": event["site"], "lot": event["lot"], "quantity": event["quantity"],
                        "serials": [event["serialFirst"], event["serialLast"]]}, source=event["id"],
                 knowledge=event["recordedOn"], effective=event["observedOn"], until=event["observedOn"],
                 limit="A submitted physical observation does not establish the next transfer.")
            edge(step, "to", org(event["recipient"]), source=event["id"], knowledge=event["recordedOn"],
                 effective=event["observedOn"], until=event["observedOn"], grounded=["custody-chain"])
            edge(step, "describes", node("lot", event["lot"]), source=event["id"],
                 knowledge=event["recordedOn"], effective=event["observedOn"], until=event["observedOn"],
                 grounded=["custody-chain"])
    if composition:
        input_records = {rec["id"]: rec for rec in composition["sources"]}
        for lot in composition["claims"]:
            part = node("component-lot", lot["inputLot"], product=lot["part"])
            edge(part, "allocated-to", end("lot"), grounded=["component-" + lot["part"].lower()],
                 source=lot["count"], facts=lot, effective=composition["producedOn"],
                 author=[input_records[lot["declaration"]]["issuer"]],
                 knowledge=max(input_records[lot[key]]["recordedOn"] for key in ("count", "declaration")),
                 limit="Matched counts are conditional on the stated allocation ledger.")
            if lot["certificate"]:
                attestation = input_records[lot["certificate"]]
                edge(node("certificate", lot["certificate"]), "names-production-site",
                     node("site", lot["certifiedSite"]), source=lot["certificate"],
                     grounded=["component-" + lot["part"].lower()],
                     author=[attestation["issuer"]], knowledge=attestation["recordedOn"],
                     effective=attestation["validFrom"], until=attestation["validThrough"],
                     limit="Inspect the actual site and the production-date review before reliance.")
    if action in FUNDED:
        edge(end("facility"), "proposed-commitment", end("order"), grounded=["capital-cap", "capital-stress"],
             facts={"amountMinor": p["amountMinor"], "currency": p["currency"]},
             limit="A request to fund creates no payment.")
        if action == "factor":
            edge(end("invoice"), "evidences", node("receivable", p["invoice"]),
                 grounded=["assignment", "invoice"], source="terms",
                 limit="Subject to set-off, prior payment, notice, title and applicable law.")
            edge(end("roles.buyer"), "named-debtor-on", node("receivable", p["invoice"]),
                 grounded=["invoice", "debtor-rights"], source="proposal",
                 limit="The funding bank and the trade debtor are different roles.")
        for claim in r["terms"]["claims"]:
            if claim["recordedOn"] > as_of:
                continue
            fact = {k: claim[k] for k in ("facility", "amountMinor", "state", "verified")}
            relevant = []
            if claim["effective"] <= r["actionDate"]:
                if claim["asset"] == p["invoice"]:
                    relevant.append("beneficiary-right")
                if claim["asset"] == r["terms"]["asset"]:
                    relevant.append("competing-claims")
            edge(org(claim["creditor"]), "claims-against", node("collateral", claim["asset"]),
                 grounded=relevant, source=claim["source"], facts=fact,
                 effective=claim["effective"], knowledge=claim["recordedOn"],
                 limit="A submitted claim is neither a title determination nor a priority opinion.")
    if operation:
        for key, signal in operation["signals"].items():
            edge(node("operational-observation", key), "tests-consistency-of", end("lot"),
                 grounded=["resource-consistency"], source="operations/" + key,
                 kind="estimate", facts={"state": signal.get("state"), "records": signal.get("evidence", [])},
                 limit="Consistency cannot identify a party, destination or actual route.")
    return {"version": "wse.relationships/1", "nodes": list(nodes.values()), "edges": edges,
            "convention": "Check statuses belong to specific propositions. Read checkedBy against checks and "
                          "observations against the visible evidence registry. Missing dates are unknown. "
                          "Actor and group nodes are scoped to this packet."}


def questions(r, checks, money, todos):
    """Twelve questions applied to the same submitted commitment, including residual gaps."""
    p, f, t = r["proposal"], r["finance"], r["terms"]
    risks = [x["id"] for x in checks if x["state"] in ("block", "conflict", "open")]
    alternatives = {
        "export": ["Keep custody at the depot pending review.", "Requalify a permitted user on a new file."],
        "advance": ["Reduce the advance and reconfirm the instruction.", "Request a protected milestone payment."],
        "reserve": ["Seek staged escrow releases tied to delivery.", "Renegotiate or compare an alternate source."],
        "factor": ["Seek release of the earlier claim.", "Exclude the disputed receivable."],
        "inventory": ["Segregate eligible units.", "Confirm receipts with the independent warehouse."],
        "po": ["Await acceptance.", "Limit funding to independently confirmed milestones."],
        "credit": ["Protect the presentation deadline.", "Ask the issuing bank about a valid amendment."],
        "guarantee": ["Seek urgent bank review.", "Resolve discrepancies before the deadline if permitted."],
        "acquire": ["Make closing conditional on consent.", "Compare a supply agreement with a purchase."],
    }
    return [
        ("purpose", "declaration", p["intent"]),
        ("exchange", "declaration", {k: p[k] for k in ("product", "quantity", "currency", "amountMinor")}),
        ("participants", "declaration", p["roles"]),
        ("obligations", "interpretation", {"contract": p["contract"], "performance": t["performance"],
                                           "separateInstrumentReview": r["action"] in INSTRUMENTS}),
        ("representations", "declaration", [x["id"] for x in checks if x["rule"].startswith("evidence.")]),
        ("independentSupport", "interpretation", [x["id"] for x in checks if x["reason"] == "corroborated"]),
        ("requirements", "interpretation", [x["rule"] for x in checks]),
        ("lossMechanisms", "assumption", {"issues": risks, "supplierState": f["distress"],
                                            "uncoveredDays": money["uncoveredDays"]}),
        ("lossBearer", "interpretation", {
            "firstExposedParty": p["roles"]["payer"] if r["action"] in FUNDED else
                            p["roles"]["financier"] if r["action"] in INSTRUMENTS else p["roles"]["owner"],
            "ultimateAllocation": None, "review": "Verify title, recourse, cancellation, security and insolvency law."}),
        ("alternatives", "assumption", alternatives[r["action"]]),
        ("reconsider", "interpretation", [i["condition"] for i in todos if i["condition"]] + ["material change", "expiry", "correction"]),
        ("authority", "decision", {"reviewers": sorted({i["owner"] for i in todos}),
                                    "riskAcceptance": "external institution", "authorizationRecorded": False}),
    ]
