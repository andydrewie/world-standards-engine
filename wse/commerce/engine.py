"""Common advisory evaluator for command line and local application. No network calls."""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from copy import deepcopy

from . import components, continuity, dossier, economics, evidence, kernel, obligations, operations, regulation, requirements, schema
from .findings import check
from .profile import LIMITS
from .wire import PROTOCOL, POLICY, canonical, get, need, sha

ENGINE = "commerce-review/1"
ROOT = Path(__file__).resolve().parents[2]
IMPLEMENTATION = (
    "wse/commerce/wire.py", "wse/commerce/schema.py", "wse/commerce/kernel.py",
    "wse/commerce/profile.py", "wse/commerce/evidence.py", "wse/commerce/economics.py",
    "wse/commerce/components.py", "wse/commerce/dossier.py", "wse/commerce/requirements.py", "wse/commerce/obligations.py", "wse/commerce/regulation.py", "wse/commerce/operations.py",
    "wse/commerce/engine.py", "wse/commerce/findings.py", "wse/commerce/continuity.py", "wse/treasury_capital.py",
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
    "ear.notice": ("Was the recipient informed about future changes of use?", "是否已告知收受人日後變更用途的要求？"),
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
    state = "supported" if terms else "open"
    code = "same-leg" if terms else "unmatched-leg-or-user"
    description = ("The screened movement and party match the packet." if terms else
                   "The submitted screen does not establish the proposed movement and end user.")
    conflicts=[]
    if parties["endUser"] and parties["endUser"]==p["roles"]["consignee"]:
        for left,right in (("userHQ","consigneeHQ"),("parentHQ","consigneeParentHQ")):
            if facts.get(left) and facts.get(right) and facts[left]!=facts[right]:
                conflicts.append(left)
    # Entity aliases are local to this packet. A blocked owner presenting
    # independently as a contracting participant warrants their own review,
    # even below the threshold for the company's derivative treatment.
    direct = set(ownership.get("blocked",[]))
    for tier in screens.get("ownership",{}).get("tiers",[]):
        direct.update(tier)
    active = sorted(k for k,v in p["roles"].items() if v in direct and v!=parties["endUser"])
    # Keep precautionary action on adverse declarations when a legal edition
    # is unknown. Do not decide the legal question through the internal rule.
    uncertain = any(t["id"]=="scope.date" and t["status"]=="open" for t in screens["findings"])
    asserted = [k for k in ("knownViolation","licenseDenied","listedRestriction","ofacDirect")
                if facts.get(k) is True and uncertain]
    if conflicts:
        state,code="conflict","contradictory-headquarters"
        description="One company is given different headquarters for the same role or parent. Resolve " + ", ".join(conflicts) + "."
    custodian = (r.get("custody") or {}).get("current")
    overlap = bool(custodian and custodian in direct and custodian!=parties["endUser"])
    if overlap and state=="supported":
        state,code="open","custodian-needs-review"
        description=("An entity named in the blocked ownership set also holds this lot. Check the "
                     "custody service and any applicable permissions separately from the ownership threshold.")
    if active:
        state,code="block","party-needs-own-review"
        description=("A person in the submitted blocked ownership set is also a party. Obtain a separate scoped "
                     "review for " + ", ".join(active) + ". A target-company percentage cannot clear a participant.")
    if asserted:
        state,code="block","adverse-unresolved-edition"
        description="An unresolved edition cannot remove the reported warning. Examine " + ", ".join(asserted) + "."
    rows = [check("filing-scope", state, code, "Export counsel", description,
                  "Rebuild the screen for the actual movement, recipient, ownership and use.",
                  rule="filing-scope", basis=[subject, filed, parties, p["roles"]["consignee"],
                  ownership.get("target"), conflicts, active, asserted, custodian if overlap else None,
                  {k:facts.get(k) for k in ("userHQ","parentHQ","consigneeHQ","consigneeParentHQ")}],
                  refs=["consignee", "end-user", "ownership", "screening"], reads=["proposal.route", "proposal.roles", "regulatory", "custody.current"],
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
        if state == "outside" and not source.get("reliesOnLicenseFile",False):
            # Preserve conditional exceptions granted only on reviewed
            # documentation. Other absent triggers have their own evidence.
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
        if unsupported and source["status"] in {"supported", "outside"}:
            statement = ("No conclusion on this test. Its result on the submitted assumptions "
                         "requires corroboration for the actual proposal.")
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
        "The technical screens are conditional on the roles submitted. Reconcile operational parties, "
        "purchasers and anyone on whose behalf they act separately.",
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
    # A new derivative cannot erase an earlier tension by making the
    # sources look dependent. A switch to shared streams requires review.
    if any(s["linked"] for s in o["signals"].values()):
        status = "open"
        o["reason"] += " Separate the reused measurements before relying on this comparison."
    evidence_ids = o.get("evidence", [])
    row = check("resource-consistency", status, "operational-" + o["status"], "Plant engineer",
                o["reason"], "Check metering, allocated use, yield, outsourcing and reporting boundaries. "
                "No inference of identity or destination follows.",
                rule="resource-consistency", scope=subject,
                basis=[operations.visible_file(payload, as_of), o["signals"], o["status"]],
                refs=evidence_ids, reads=["operations", "proposal.quantity", "proposal.site", "proposal.product",
                            "proposal.order", "proposal.lot", "actionDate", "asOf"],
                question="Can the stated production be reconciled?", zh="所述產量是否與資源紀錄相符？",
                sources=["operations"], basis_kind="estimate")
    row["observation"] = o["status"]
    return [row], o


def _current(r):
    checks, graph, records = evidence.assess(r)
    checks.extend(evidence.custody(r))
    unreconciled = (any(x["id"]=="liquidity" and x["state"]!="supported" for x in checks)
                    and any(e["kind"]=="outflow" and e["recordedOn"]<=r["asOf"]
                            and e["on"]<min(r["asOf"],r["actionDate"])
                            for e in r["finance"]["ladder"]))
    cash_checks, money = economics.projection(r, unreconciled=unreconciled)
    checks.extend(cash_checks)
    commercial, security = obligations.assess(r, checks, money)
    checks.extend(commercial)
    trade, law = _regulatory(r, checks)
    checks.extend(trade)
    consistency, operational = _operations(r)
    checks.extend(consistency)
    component_checks, composition = components.evaluate(r, operating=operational)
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
        prior = {k:history[k] for k in ("asOf","handoff","blocking","open")}
        prior["basis"] = "Same proposed terms, then-visible records. No proof of a prior decision."
        # Flat fields in one file have no per-revision clock. If the required
        # earlier evidence is unavailable, do not back-project the current
        # screening, net balance or policy interpretation as a historical fact.
        incomplete = [x["id"] for x in history["relationships"] if x["state"]=="open"]
        if incomplete:
            observed = {d["id"] for d in history["relationships"]}
            observed.update(("custody-chain","policy-conflict"))
            prior["blocking"] = [k for k in history["blocking"] if k in observed]
            prior["open"] = incomplete
            prior["handoff"] = "hold-proposal" if prior["blocking"] else "seek-evidence"
            prior["basis"] = ("Incomplete dated file. Only observed evidence, custody and dated directions can supply "
                              "prior stops here. Obtain the original packet to reconstruct other findings.")
        result["historical"] = prior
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
                      not (old["retrospective"] or new["retrospective"]), a["state"], b["state"]))
    stable, changed = [], []
    for k, pair, retain in zip(shared, pairs, kernel.unchanged(pairs), strict=True):
        scope, basis, fresh, former, now = pair
        if retain:
            stable.append(k)
        else:
            changed.append({"id": k, "before": former, "after": now, "scopeChanged": not scope,
                            "basisChanged": not basis, "historical": not fresh,
                            "changedTerms": after[k].get("changedTerms", [])})
    # The fresh standalone result answers a different question from the
    # revision. Do not let a removed annex, observation or search result
    # settle an unresolved finding merely by dropping it from the file.
    dropped = [k for k,v in before.items() if v["state"] in ("open", "conflict", "block")
               and (k not in after or after[k]["state"] == "outside")]
    def frozen(rows, when):
        # A correction has a new identity and names its predecessor. A
        # withdrawal can update status, never rewrite the earlier statement.
        return {r["id"]:sha({k:v for k,v in r.items() if k not in ("withdrawnOn","disclose")})
                for r in rows if r["recordedOn"]<=when and r["access"]=="review"}
    current_ids = frozen(current["evidence"], new["asOf"])
    old_ids = frozen(previous["evidence"], old["asOf"])
    for r in old["observations"]:
        if (r["status"]=="current" and r["value"] is False and old_ids[r["id"]]!=current_ids.get(r["id"]) and
                r["link"] in after and before[r["link"]]["scopeSha256"]==after[r["link"]]["scopeSha256"]):
            dropped.append(r["link"])
    # Removing an effective mandatory instruction is a change to investigate.
    # A real withdrawal or a documented end date has a different effect.
    present={d["id"]:d for d in current["terms"]["directives"] if d["recordedOn"]<=new["asOf"]}
    for d in previous["terms"]["directives"]:
        if (d["mode"]!="forbid" or d["action"]!=old["action"] or d["recordedOn"]>old["asOf"] or
                not d["validFrom"]<=new["actionDate"]<=d["validThrough"] or
                (d["withdrawnOn"] and d["withdrawnOn"]<=old["asOf"])):
            continue
        p=present.get(d["id"])
        if not p or any(d[k]!=p[k] for k in d if k!="withdrawnOn"):
            dropped.append("policy-conflict")
    current_claims = {c["id"]:c for c in current["terms"]["claims"] if c["recordedOn"]<=new["asOf"]
                      and c["effective"]<=new["actionDate"]}
    for c in previous["terms"]["claims"]:
        if c["recordedOn"]>old["asOf"] or c["effective"]>old["actionDate"] or c["state"] not in (
                "active", "filed", "disputed"):
            continue
        item=current_claims.get(c["id"])
        if (not item or any(item[t]!=c[t] for t in ("asset","creditor","facility","amountMinor")) or
                (item["state"] in ("released","subordinated") and
                 (not item["verified"] or item["recordedOn"]<=c["recordedOn"] or item["effective"]<c["effective"]))):
            if c["asset"]==current["proposal"]["invoice"] and "beneficiary-right" in before:
                dropped.append("beneficiary-right")
            if c["asset"]==current["terms"]["asset"] and "competing-claims" in before:
                dropped.append("competing-claims")
    # A favorable older copy cannot settle newly reported adverse information.
    # Keep old remedies separate from actual business changes such as reducing
    # a proposed amount. Within one day the available clock cannot prove order.
    ancestry=None
    def fresh(link, cutoff=""):
        nonlocal ancestry
        if after.get(link,{}).get("state")!="supported":
            return False
        if ancestry is None:
            visible=new["observations"]
            active={k:[] for k in after}
            for r in visible:
                if r["status"]=="current":
                    active[r["link"]].append(r)
            ancestry=evidence._ancestry(active,visible)
        # A new signature from a dependent source cannot refresh an older
        # independent pair. Retain a matching live assertion for the new check.
        day=max(cutoff,old["asOf"])
        candidates=[r for r in ancestry[link] if r["role"]=="claimant" or r["recordedOn"]>day]
        return evidence._paired(candidates)[-1]
    # An older apparent authorization cannot overturn a known expiry on
    # the same lot. Expiry is an open question, distinct from a refusal.
    prior_through = (previous.get("regulatory") or {}).get("licenseThrough")
    if (prior_through and prior_through < current["actionDate"]
            and before.get("license", {}).get("state") == "open"
            and after.get("license", {}).get("state") == "supported"
            and all(old["proposal"][key] == new["proposal"][key]
                    for key in ("instrument", "lot", "product"))
            and not fresh("license")):
        dropped.append("license")
    for key,link in (("continuity","solvency"),("performance","contract"),
                     ("legal-direction","screening"),
                     ("bank-exception","presentation"),("control-transfer","control"),
                     ("firm-order","purchase"),("debtor-rights","assignment"),
                     ("deposit-security","reservation")):
        if (key in before and before[key]["state"] in ("block","conflict") and
                after[key]["state"]=="supported" and
                not fresh(link)):
            dropped.append(key)
    # Changing the proposed amount alone can genuinely cure an overage.
    # Replacing the books, contract cap or a measured recovery time is a
    # different claim. A later report about cash cannot cure a stale drawing.
    # Require a fresh check of each changed premise that could have removed
    # the adverse result, even if a reviewer also changes the nominal amount.
    guards = (
        ("invoice-balance","invoice","terms.faceMinor terms.paidMinor"),
        ("beneficiary-right","collection","terms.collectionBasis"),
        ("competing-claims","priority","terms.security terms.seniorMinor terms.law terms.asset"),
        ("presentation-match","undertaking","terms.faceMinor terms.paidMinor terms.expiry"),
        ("presentation-match","presentation","terms.presentedOn terms.documents terms.bankDeadline"),
        ("bank-role","undertaking","terms.independent terms.bankRole terms.instrumentType terms.law"),
        ("commitment-limit","authority","terms.limitMinor terms.checker"),
        ("capital-cap","exposure","finance.outstandingMinor"),
        ("capital-stress","liquidity","finance.cashMinor finance.committedMinor finance.stressMinor"),
        ("capital-stress","control","terms.integrateMinor"),
        ("capital-recovery","recovery","finance.restoreDays finance.stockDays finance.alternate"),
        ("capital-concentration","recovery","finance.shareBps"),
        ("security-limit","priority","terms.seniorMinor terms.collateralMinor terms.haircutBps terms.asset"),
        ("security-limit","invoice","terms.faceMinor terms.paidMinor"),
    )
    def requires_update(key,link,fields):
        return (key in before and link in before and before[key]["state"] in ("block","conflict")
                and key in after and after[key]["state"] in ("supported","open")
                and any(get(previous,field)!=get(current,field) for field in fields)
                and not fresh(link))
    for key,link,fields in guards:
        if requires_update(key,link,fields.split()):
            dropped.append(key)
    for key,rule in before.items():
        if rule["state"] not in ("block","conflict"):
            continue
        for field in rule["inputs"]:
            if field.startswith("regulatory."):
                link = EVIDENCE_OWNERS.get(field.split(".",1)[-1])
                if link and requires_update(key,link,[field]):
                    dropped.append(key)
    dropped.extend(continuity.unresolved_bounds(old,new,before,after,fresh))
    if "capital-stress" in before and continuity.past_due(previous,current,fresh):
        dropped.append("capital-stress")
    if ("custody-chain" in before and continuity.rewritten_leg(previous,current)
            and before["custody-chain"]["state"] in ("conflict","block")):
        dropped.append("custody-chain")
    # Component lots have no implicit amendment operation. Replacing a count
    # in place or dropping a certificate cannot remedy an earlier adverse lot.
    def production(req):
        return {r["id"]:sha({k:v for k,v in r.items() if k!="withdrawnOn"})
                for lot in (req.get("components") or {}).get("lots",[])
                for r in (lot["count"],lot["certificate"],lot["declaration"])
                if r and r["access"]=="review" and r["recordedOn"]<=req["asOf"]}
    archive,present=production(previous),production(current)
    for k,v in before.items():
        if v["rule"]=="component-balance" and v["state"] in ("block","conflict"):
            if any(key in archive and archive[key]!=present.get(key) for key in v["refs"]):
                dropped.append(k)
            def custody_records(q):
                return {e["id"]:e for e in (q.get("custody") or {}).get("events",[])
                        if e["access"]=="review" and e["recordedOn"]<=q["asOf"] and e["observedOn"]<=q["actionDate"]}
            old_events,new_events=custody_records(previous),custody_records(current)
            if (any(t.startswith("production-after-") for t in v.get("issues",[])) and
                    previous["proposal"]["lot"]==current["proposal"]["lot"] and
                    (any(new_events.get(i)!=e for i,e in old_events.items()) or
                     previous["components"]["producedOn"]!=(current.get("components") or {}).get("producedOn"))):
                dropped.append(k)
    unsettled = sorted(set(dropped))
    stop = continuity.stop_keys(old,new,unsettled)
    handoff = ("hold-proposal" if stop or new["blocking"] else
               "seek-evidence" if unsettled and not new["retrospective"] else new["handoff"])
    record = {
        "version": "wse.commerce-change/1", "handoff": handoff, "unresolvedHistory": unsettled, "previous": old, "current": new,
        "unchanged": stable, "retainedSupport": [k for k in stable if before[k]["state"] == "supported"],
        "reconsidered": changed, "added": sorted(after.keys() - before.keys()),
        "removed": sorted(before.keys() - after.keys()), "permissions": new["permissions"],
        "method": "Full re-evaluation at each cutoff. Unchanged identifies findings with the same scope, "
                  "basis and state. Reconcile omitted objections and earlier limits against the requested amount. No earlier authorization transfers.",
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
