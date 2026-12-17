"""Common advisory evaluator for command line and local application. No network calls."""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from copy import deepcopy

from . import components, dossier, economics, evidence, kernel, obligations, operations, regulation, requirements, schema
from .findings import check
from .profile import LIMITS
from .wire import PROTOCOL, POLICY, canonical, get, need, sha

ENGINE = "commerce-review/1"
ROOT = Path(__file__).resolve().parents[2]
IMPLEMENTATION = (
    "wse/commerce/wire.py", "wse/commerce/schema.py", "wse/commerce/kernel.py",
    "wse/commerce/profile.py", "wse/commerce/evidence.py", "wse/commerce/economics.py",
    "wse/commerce/components.py", "wse/commerce/dossier.py", "wse/commerce/requirements.py", "wse/commerce/obligations.py", "wse/commerce/regulation.py", "wse/commerce/operations.py",
    "wse/commerce/engine.py", "wse/commerce/findings.py", "wse/treasury_capital.py",
    "wse/atlas_exposure.py", "research/commerce/record/kernel.sha256",
)
INSTRUCTIONS = {
    "hold-proposal": ("hold", "Stop this proposal and resolve the restriction or contradiction."),
    "reassess": ("reassess", "Review current terms and authority before any new action."),
    "seek-evidence": ("investigate", "Obtain the missing or renewed evidence."),
    "human-review": ("human-review", "Refer the selected checks for a separate decision by an authorized person."),
}

REG_TITLES = {
    "scope.date": ("Which edition can we rely on?", "可依據哪個版本？"),
    "scope.item": ("Is this movement within the selected item profile?", "這次移轉是否在所選品項規則範圍內？"),
    "scope.parties": ("Are the relevant parties and use identified?", "各方與用途是否已查明？"),
    "ear.flags": ("Has the diligence team resolved the warning signs?", "盡職調查團隊是否已釐清警訊？"),
    "ear.gp10": ("Is there knowledge of a violation?", "是否知悉違規情事？"),
    "ear.permission": ("Has permission been denied?", "許可是否遭拒？"),
    "ear.list": ("Is there a separate restricted-party issue?", "是否另有限制名單問題？"),
    "ear.rs": ("Does the destination require a license review?", "目的地是否要求審查許可？"),
    "ear.hq": ("Where are the relevant headquarters?", "相關總部設於何處？"),
    "ear.cloud": ("Who will have access to the computing capacity?", "誰將使用這些算力？"),
    "ear.notice": ("Is notice required after the change?", "變更後是否需要通知？"),
    "ofac.identity": ("Does the sanctions screen cover the correct party?", "制裁篩查對象是否正確？"),
    "ofac.ownership": ("What does the ownership chain establish?", "持股鏈能證明什麼？"),
    "ofac.control": ("Is control distinct from ownership?", "控制與持股是否已分別檢視？"),
}


# A license depends on classification, but the classification does not depend
# on an unexpired license. Use the owner of each fact in the forward direction.
EVIDENCE_OWNERS = {
    k: link for link, fields in {
        "classification": "subjectEAR eccn",
        "consignee": "leg origin destination consigneeVerified consigneeHQ consigneeParentHQ",
        "end-user": "endUserVerified userHQ parentHQ",
        "end-use": "endUseVerified dataCenter groupAccess aggregateTPP noticeGiven",
        "ownership": "ownership",
        "screening": ("partiesScreened kycVerified flagsResolved listedRestriction knownViolation "
                      "ofacNexus ofacScreened ofacDirect ofacControl ofacAuthorization"),
        "license": ("licenseFrom licenseThrough licenseDenied licenseMatches licenseConditions "
                    "exceptionClaimed savingsClaimed reportPlan recommenderClaimed"),
    }.items() for k in fields.split()
}


def source_manifest():
    return {name: sha256((ROOT / name).read_bytes()).hexdigest() for name in IMPLEMENTATION}


def _regulatory(r, existing):
    if r["action"] != "export":
        return [], None
    facts = r["regulatory"] or {}
    p = r["proposal"]
    # Evaluate the filed screen on its own terms. A different proposed leg requires
    # an additional review even if the filed screen was favourable.
    subject = {k: p["route"][k] for k in ("leg", "origin", "destination")}
    filed = {k: facts.get(k) for k in subject}
    parties = {"endUser": p["roles"]["endUser"], "controller": p["roles"]["controller"]}
    ownership = facts.get("ownership") or {}
    graph_match = parties["endUser"] == ownership.get("target")
    terms = bool(None not in filed.values() and filed == subject and graph_match)
    screens = regulation.screen(r["actionDate"], r["asOf"], facts)
    rows = [check("filing-scope", "supported" if terms else "open",
                  "same-leg" if terms else "unmatched-leg-or-user", "Export counsel",
                  "The screened movement and party match the packet." if terms else
                  "The submitted screen does not establish the proposed movement and end user.",
                  "Rebuild the screen for the actual movement, recipient, ownership and use.",
                  rule="filing-scope", basis=[subject, filed, parties, ownership.get("target")],
                  refs=["consignee", "end-user", "ownership"], reads=["proposal.route", "regulatory"],
                  question="Is this the same leg and user?", zh="是否為同一運送階段及使用者？",
                  sources=["trade"])]
    assessed = {x["id"]: x for x in existing}
    for source in screens["findings"]:
        key = source["id"]
        dependencies = {x for x in source["dependencies"] if x not in {"action", "knowledge"}}
        need(dependencies <= EVIDENCE_OWNERS.keys(), "unmapped legal premise")
        linked = {EVIDENCE_OWNERS[k] for k in dependencies}
        # These law applications remain conditional. A submitted red flag survives
        # a gap. A positive screen never fills missing corroboration.
        state = source["status"]
        if state == "outside":
            # A licensing document is not needed to establish a trigger is absent.
            # The underlying facts that exclude the trigger still need support.
            linked.discard("license")
        unsupported = [k for k in sorted(linked) if assessed[k]["state"] != "supported"]
        if state in {"supported", "outside"} and unsupported:
            state = "open"
        en, zh = REG_TITLES.get(key, (key, key))
        basis = [screens["version"], screens["edition"], sorted(source["sources"]),
                 {d: facts.get(d) for d in dependencies},
                 {k: assessed[k]["basisSha256"] for k in sorted(linked)},
                 source["reason"], state]
        statement = source["reason"]
        if state == "block" and unsupported:
            statement = "Precautionary stop on submitted adverse information. " + statement
        if unsupported:
            statement += " Unresolved premises: " + ", ".join(unsupported) + "."
        item = check(key, state, "basis-open" if unsupported and state == "open" else key + "-" + state,
                     source["owner"], statement, source["next"],
                     rule=key, basis=basis, scope=[p["id"], key, subject, screens["edition"]],
                     refs=linked, reads=["regulatory." + k for k in sorted(dependencies)] + ["actionDate", "asOf"],
                     question=en, zh=zh, sources=source["sources"])
        item.update(edition=screens["edition"], authorityType=source["kind"],
                    conditionalState=source["status"], unresolvedPremises=unsupported)
        rows.append(item)
    summary = {k: v for k, v in screens.items() if k not in {"status", "findings"}}
    summary["conditionalStatus"] = screens["status"]
    summary["additionalReview"] = [
        "Refresh restricted-party lists and all license conditions at the actual commitment.",
        "Resolve U.S. electronic export filing obligations, including 15 CFR 758.1, and local import or transit rules.",
        "Review later transfers, tenants, remote access and any changed use on their own facts.",
    ]
    return rows, summary


def _operations(packet):
    payload = packet["operations"]
    if payload is None:
        return [], None
    subject = {k: packet["proposal"][k] for k in ("order", "lot", "product", "site", "quantity")}
    # Validate the complete input, then evaluate the party's view. A future reading
    # or unreleased opinion must not change even an exclusion count or the prior basis.
    as_of = packet["asOf"]
    operations._validate(payload, subject, packet["actionDate"], as_of)
    rows = [{**row, "review": None if row["review"] and row["review"]["known"] > as_of else row["review"]}
            for row in payload["records"] if row["known"] <= as_of]
    o = operations.evaluate({**payload, "records": rows}, subject=subject,
                            effective=packet["actionDate"], known=as_of)
    # Optional diagnostics may prompt a question. No emissions comparison proves an identity.
    status = {"conflict": "open", "outside": "outside", "open": "outside",
              "supported": "supported"}[o["status"]]
    evidence_ids = o.get("evidence", [])
    row = check("resource-consistency", status, "operational-" + o["status"], "Plant engineer",
                o["reason"], "Check metering, allocated use, yield, outsourcing and reporting boundaries. "
                "No inference of identity or destination follows.",
                rule="resource-consistency", scope=subject, basis=[o["signals"], o["status"]],
                refs=evidence_ids, reads=["operations", "proposal.quantity", "proposal.site", "proposal.product",
                            "proposal.order", "proposal.lot", "actionDate", "asOf"],
                question="Can the stated production be reconciled?", zh="所述產量是否與資源紀錄相符？",
                sources=["operations"], basis_kind="estimate")
    row["observation"] = o["status"]
    return [row], o


def _current(r):
    checks, graph, records = evidence.assess(r)
    checks.extend(evidence.custody(r))
    cash_checks, money = economics.projection(r)
    checks.extend(cash_checks)
    commercial, security = obligations.assess(r, checks, money)
    checks.extend(commercial)
    trade, law = _regulatory(r, checks)
    checks.extend(trade)
    consistency, operational = _operations(r)
    checks.extend(consistency)
    component_checks, composition = components.evaluate(r)
    checks.extend(component_checks)
    need(len(checks) == len(set(c["id"] for c in checks)), "duplicate result identity")
    requirements.attach(checks, r["action"])
    # Numerical facts (e.g. the reserve arithmetic) survive an evidence gap as
    # conditional calculations. A new observation still changes their review basis.
    by_id = {c["id"]: c for c in checks}
    for row in checks:
        if row["rule"].startswith("evidence.") or row["rule"] in {
                "component-balance", "trace.chain", "policy-conflict", "resource-consistency", "competing-claims"}:
            continue
        ancestors = {key: by_id[key]["basisSha256"] for key in row["refs"] if key in by_id}
        if ancestors:
            row["basisSha256"] = sha([row["basisSha256"], ancestors])
    economics.complete(r, money, security, checks)
    historical = r["asOf"] > r["actionDate"]
    gain = (money.get("sensitivity") or {}).get("assumedProjectBenefitMinor")
    handoff, permissions = kernel.route(checks, historical, gain=max(0, gain or 0))
    status, instruction = INSTRUCTIONS[handoff]
    blocking = [c["id"] for c in checks if c["state"] in {"block", "conflict"}]
    gaps = [c["id"] for c in checks if c["state"] == "open"]
    todos = [{"condition": c["id"], "owner": c["owner"], "action": c["next"]}
             for k in blocking + gaps for c in checks if c["id"] == k]
    if not todos:
        todos.append({"condition": None, "owner": "Authorized reviewer", "action": instruction})
    return {
        "version": PROTOCOL, "engine": ENGINE, "policyId": POLICY, "action": r["action"],
        "asOf": r["asOf"], "actionDate": r["actionDate"], "proposal": r["proposal"],
        "institutionalIntent": {"purpose": r["proposal"]["intent"], "policy": POLICY,
                                "limits": dict(LIMITS), "authority": "external-human"},
        "relationships": graph, "entities": r["entities"], "observations": records,
        "checks": checks, "blocking": blocking, "open": gaps, "review": todos,
        "calculations": money, "regulation": law, "operations": operational,
        "components": composition, "model": dossier.graph(r, checks, graph, records, operational, composition),
        "questions": [dict(id=k, kind=kind, answer=answer) for k, kind, answer in
                      dossier.questions(r, checks, money, todos)],
        "worklist": dossier.worklist(checks, blocking, gaps, instruction),
        "status": status, "handoff": handoff, "instruction": instruction, "permissions": permissions,
        "disclosure": {"audience": "internal-review", "default": "withhold",
                       "scope": "The raw decision includes commercial terms and evidence references. "
                                "Use the separate permissioned review for a recipient."},
        "reproducibility": {"protocol": PROTOCOL, "kernelLock": kernel.PIN,
                            "implementationSha256": sha(source_manifest()),
                            "basis": "UTF-8 canonical JSON, integer USD cents and basis points",
                            "wallClock": False},
        "requestSha256": sha(r), "retrospective": historical,
        "limits": [
            "Advisory review of named questions only. No legal clearance, payment direction or execution.",
            "The institution supplies issuer authentication, classification, scope and access decisions.",
            "The commercial assumptions are conditional. The scenarios estimate effects without predicting outcomes.",
            "New facts require another dated review. The clock is supplied for replay, never inferred from a device.",
        ],
    }


def evaluate(request):
    """Evaluate submitted terms. A prior report is never accepted as evidence or permission."""
    r = deepcopy(schema.validate(request))
    result = _current(r)
    if result["retrospective"]:
        # Reconstruct the selected packet's then-visible records, keeping the
        # submitted proposal fixed. An actual previous issue requires compare().
        history = _current({**r, "asOf": r["actionDate"]})
        result["historical"] = {k: history[k] for k in ("asOf", "handoff", "blocking", "open")}
        result["historical"]["basis"] = "Same proposed terms, then-visible records. No proof of a prior decision."
    else:
        result["historical"] = None
    result["digest"] = sha(result)
    return schema.clean(result)


def compare(previous, current):
    """Both files are evaluated afresh. Sensitive records remain in the internal packet."""
    old, new = evaluate(previous), evaluate(current)
    need(old["proposal"]["id"] == new["proposal"]["id"] and old["action"] == new["action"],
         "only revisions of the same case and action can share a change record")
    need(new["asOf"] >= old["asOf"], "knowledge date moved backwards")
    need(new["proposal"]["revision"] > old["proposal"]["revision"] or
         (new["proposal"] == old["proposal"] and new["actionDate"] == old["actionDate"]),
         "changed proposal requires a later revision")
    before, after = ({c["id"]: c for c in x["checks"]} for x in (old, new))
    shared = sorted(before.keys() & after.keys())
    pairs = []
    for k in shared:
        a, b = before[k], after[k]
        pairs.append((a["scopeSha256"] == b["scopeSha256"], a["basisSha256"] == b["basisSha256"],
                      not new["retrospective"], a["state"], b["state"]))
    stable, changed = [], []
    for k, pair, retain in zip(shared, pairs, kernel.unchanged(pairs), strict=True):
        scope, basis, fresh, former, now = pair
        if retain:
            stable.append(k)
        else:
            changed.append({"id": k, "before": former, "after": now, "scopeChanged": not scope,
                            "basisChanged": not basis, "historical": not fresh,
                            "changedTerms": after[k].get("changedTerms", [])})
    record = {
        "version": "wse.commerce-change/1", "previous": old, "current": new,
        "unchanged": stable, "retainedSupport": [k for k in stable if before[k]["state"] == "supported"],
        "reconsidered": changed, "added": sorted(after.keys() - before.keys()),
        "removed": sorted(before.keys() - after.keys()), "permissions": new["permissions"],
        "method": "Full re-evaluation at each cutoff. Unchanged identifies findings with the same scope, "
                  "basis and state. No earlier authorization transfers.",
    }
    record["digest"] = sha(record)
    return schema.clean(record)


def replay(request, saved, *, expected_digest=None):
    """Internal equality check. A separately retained trusted digest is needed for origin."""
    fresh = evaluate(request)
    if expected_digest is not None:
        need(fresh["digest"] == expected_digest, "separate reference differs")
    need(canonical(fresh) == canonical(saved), "saved result differs from fresh evaluation")
    return {"digest": fresh["digest"], "exact": True, "externalReference": expected_digest is not None,
            "permissions": fresh["permissions"]}
