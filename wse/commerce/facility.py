"""Two uses of one facility and a separately examined bank undertaking.

Synthetic internal policy only. Independent challenge contract in
research/commerce/record/facility.md. No right to fund, trade or dishonor.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import date
from pathlib import Path
from hashlib import sha256

from . import economics, engine, kernel, operations, schema, reconciliation
from .profile import LIMITS
from .wire import MAX_BYTES, canonical, clean, day, exact, integer, need, sha, token

VERSION = "linked-commitments/1"
LINES = ("inventory","po")
ACTIONS = ("export",*LINES,"credit")
PAIR = ("cash","first","second","pool")
SIGNED = {"cash","cashBest","gross"}
HIGH = 10**12
FIELDS = ("warehouse","production","gross","relation",*PAIR,*(k+"Best" for k in PAIR))


def allocate(facts):
    """One draw per line, optimistically feasible at zero or individually bounded.

    An incomplete premise can disqualify a maximum while a known ceiling can
    still block a request. Best is an upper bound, never a draw recommendation.
    """
    return _allocate(facts,HIGH)


def _allocate(facts,negative):
    # The compact public arithmetic wire only accepts ±10^12. The linked
    # review additionally sums up to 64 known mandatory outflows. Preserve
    # the entire signed deficit instead of throwing away the bank's clock.
    exact(facts,FIELDS,"capital calculation")
    need(facts["relation"] in ("shared","independent","unknown"),"unrecognized proceeds relation")
    shared = facts["relation"]=="shared"
    for k,n in facts.items():
        if k=="relation" or (n is None and k not in ("warehouse","production")):
            continue
        integer(n,k,-negative if k in SIGNED else 0,HIGH)
    need(shared or facts["pool"] is facts["poolBest"] is None,"unexpected common pool")
    for k in PAIR:
        need(facts[k] is None or facts[k+"Best"] == facts[k],"exact ceiling conflicts with best bound")
    a,b = facts["warehouse"],facts["production"]
    total=a+b
    ceilings={"cash":facts["cashBest"],"gross":facts["gross"]}
    if shared:
        ceilings["pool"]=facts["poolBest"]
    best={k:n for k,n in ceilings.items() if n is not None}
    reasons={k:total-n for k,n in best.items() if total>n}
    for k,x in (("first",a),("second",b)):
        limit=facts[k+"Best"]
        if limit is not None and x>limit:
            reasons[k]=x-limit
    if facts["firstBest"] is not None and facts["secondBest"] is not None:
        best["lines"]=facts["firstBest"]+facts["secondBest"]
    optimistic=min(best.values(),default=None)
    missing=[k for k in ("gross",*PAIR) if facts[k] is None and (k!="pool" or shared)]
    if facts["relation"]=="unknown":
        missing.append("relation")
    maximum = other = None
    if not missing and optimistic>=0:
        maximum=optimistic
        if a<=min(maximum,facts["first"]):
            other=min(facts["second"],maximum-a)
    return dict(state="block" if reasons else "open" if missing else "supported",
                total=total,maximum=maximum,otherAfterWarehouse=other,
                excessMinor=reasons,missing=missing,optimisticMinor=optimistic,
                binding=[k for k,v in best.items() if v==optimistic],currency="USD")


SHARED = ("order","contract","product","lot","site","shipment","quantity","currency","route","facility","use")
ROLE_KEYS = ("buyer","seller","financier","owner","endUser","operator","controller","consignee")
PROCEEDS = ("origin","valueMinor","haircutBps","seniorMinor")
ISSUE = ("subject","issued","expires","withdrawn","party","verifier","front","origin","method","access",
         "creditReserved","relation","exitRight","stockScope","warehouseRight","productionRight")
CEILINGS = ("mandate","reviewer","security","unpaid")



def _visible(packet, *, dates=None):
    """Project the authorized file. Optionally retain its admission and withdrawal dates."""
    v = deepcopy(packet)
    cutoff = v["asOf"]

    def remember(row, known, withdrawal):
        if dates is not None:
            dates.append(row[known])
            if row.get(withdrawal):
                dates.append(row[withdrawal])

    def admitted(row):
        if row["recordedOn"] > cutoff:
            return False
        if row.get("withdrawnOn") and row["withdrawnOn"] > cutoff:
            row["withdrawnOn"] = None
        remember(row, "recordedOn", "withdrawnOn")
        return True

    for parent, key in ((v["terms"], "claims"), (v["terms"], "directives"), (v["finance"], "ladder")):
        parent[key] = [r for r in parent[key] if admitted(r)]
    # Each desk still receives the original packet. A restricted amendment or
    # custody event can open its coverage check without disclosing the payload.
    v["evidence"] = [r for r in v["evidence"] if r["access"] == "review" and admitted(r)]
    custody = v.get("custody")
    if custody:
        custody["events"] = [r for r in custody["events"]
                             if r["access"] == "review" and r["observedOn"] <= v["actionDate"] and admitted(r)]
    if v.get("operations") is not None:
        v["operations"] = operations.visible_file(v["operations"], cutoff)
        for r in v["operations"]["records"]:
            remember(r, "known", "withdrawn")
            if r["review"]:
                remember(r["review"], "known", "withdrawn")
    for lot in (v.get("components") or {}).get("lots", []):
        for key in ("count", "declaration", "certificate"):
            r = lot[key]
            if r and (r["access"] != "review" or not admitted(r)):
                lot[key] = None
    return v


def _reconcile(packets, pool, search):
    """Cross-reference, without rewriting the evidence seen by an individual desk."""
    p=packets["export"]["proposal"]
    assets={p["lot"],p["order"],*(q["proposal"]["invoice"] for q in packets.values())}
    # An institution can encumber a right to proceeds without naming the goods.
    # A visible but stale assertion can still identify a right to check for
    # adverse claims. Only a usable opinion can establish favorable terms.
    if search:
        assets.update(k for k in (search["warehouseRight"],search["productionRight"]) if k)
    # The applicant submitted this pool in the common file. Its visibility
    # does not depend on permission to read the separate signer's opinion.
    if pool:
        assets.add(pool["origin"])
    claims,policies = {},{k:[] for k in ACTIONS}
    for lane,r in packets.items():
        for c in r["terms"]["claims"]:
            if c["recordedOn"]>r["asOf"] or c["effective"]>r["actionDate"] or c["asset"] not in assets:
                continue
            # Multiple deliveries do not multiply the value of a receivable.
            # An adverse entry remains until reconciled even if another desk
            # supplies a release with an ambiguous basis.
            claims.setdefault(sha(c),{"record":c,"filedWith":[]})["filedWith"].append(lane)
        rules=r["terms"]["directives"]
        current=kernel.currency(rules,r["actionDate"],r["asOf"])
        for d,status in zip(rules,current,strict=True):
            if status=="current" and d["action"] in policies:
                policies[d["action"]].append(dict(filedWith=lane,id=d["id"],source=d["source"],mode=d["mode"]))
    flags=[row["record"] for row in claims.values()]
    adverse=any(x["state"] in ("active","filed","disputed") for x in flags)
    pending=any(not x["verified"] for x in flags)
    states={}
    for action,rows in policies.items():
        modes={d["mode"] for d in rows}
        states[action]=kernel.directives("require" in modes,"forbid" in modes) if modes else "supported"
    return {"assetFindings":sorted(claims.values(),key=lambda x:sha(x["record"])),
            "assetState":"conflict" if adverse else "open" if pending else "supported",
            "directives":policies,"direction":states}


def _basis(visible, proceeds, review):
    # The signer's scheduled withdrawal is a term of the opinion (decision 14).
    # It is distinct from the date a withdrawal of supporting evidence is learned.
    return sha({"packets":{k:sha(visible[k]) for k in ACTIONS},"pool":proceeds,"policy":VERSION,
                "assertion":{k:v for k,v in review.items() if k!="subject"}})


def common_basis(packets, proceeds, review):
    """Dated crosswalk over four offerings for an explicitly authorized inside reviewer."""
    return _basis({k: _visible(packets[k]) for k in ACTIONS}, proceeds, review)


def _join(bundle):
    clean(bundle)
    exact(bundle,("version","packets","pool","review"),"linked commitments")
    need(bundle["version"]==VERSION and len(canonical(bundle))<=MAX_BYTES,"wrong bundle version or size")
    packets = bundle["packets"]
    exact(packets,ACTIONS,"facility packets")
    for k,packet in packets.items():
        schema.validate(packet)
        need(packet["action"]==k,"unrelated action")
    dates = []
    visible = {k: _visible(packets[k], dates=dates) for k in ACTIONS}
    master=packets["export"]
    keys=set()
    for k,x in packets.items():
        q=x["proposal"]
        need(q["id"] not in keys,"duplicate proposal")
        keys.add(q["id"])
        for field in ("asOf","actionDate","policyId"):
            need(master[field]==x[field],"inconsistent decision time or mandate")
        for field in SHARED:
            need(q[field]==master["proposal"][field],"mixed facility or goods")
        for field in ROLE_KEYS:
            need(q["roles"][field] and q["roles"][field]==master["proposal"]["roles"][field],
                 "missing or conflicting party")
        need(sorted(x["entities"],key=lambda e:e["id"])==sorted(master["entities"],key=lambda e:e["id"]),
             "entity references are not identical")
        if k in (*LINES,"credit"):
            need(q["roles"]["payer"]==q["roles"]["financier"],"different funding account")
        if k in LINES:
            need(visible[k]["finance"]==visible["po"]["finance"],"two views of facility cash")
            if x["custody"] and master["custody"]:
                need(visible[k]["custody"]==visible["export"]["custody"],"different staged units")
    # Different invoices must never silently be treated as different recoveries.
    # Same invoice for two proposed advances is outside this four-leg profile.
    first,second=packets["inventory"],packets["po"]
    need(first["proposal"]["invoice"]!=second["proposal"]["invoice"],"use the duplicate invoice review")
    pool=bundle["pool"]
    if pool is not None:
        exact(pool,PROCEEDS,"common security")
        token(pool["origin"],"security")
        for k in ("valueMinor","haircutBps","seniorMinor"):
            if pool[k] is not None:
                integer(pool[k],k,0,10000 if k=="haircutBps" else HIGH)
    review=bundle["review"]
    if review is None:
        return "missing"
    exact(review,ISSUE,"facility review")
    for f in ("party","verifier","front","origin"):
        token(review[f],f)
    need(review["access"] in ("private","review") and review["method"] in ("mandate-check","statement"),
         "unknown facility review method")
    for k in ("creditReserved","exitRight","stockScope"):
        need(type(review[k]) is bool or review[k] is None,"expected explicit review state")
    need(review["relation"] in ("shared","independent","unknown"),"invalid proceeds")
    for key in ("warehouseRight","productionRight"):
        if review[key] is not None:
            token(review[key],key)
    when=day(review["issued"])
    need(when<=day(review["expires"]),"reversed authorization")
    if review["withdrawn"] is not None:
        need(when<=day(review["withdrawn"]),"withdrawal before issue")
    if review["access"]!="review" or when>master["asOf"]:
        return "withheld"
    need((review["relation"]=="shared")==bool(pool),"inconsistent shared pool identification")
    if when>master["actionDate"] or review["expires"]<master["actionDate"] or (
                   review["withdrawn"] and review["withdrawn"]<=max(master["asOf"],master["actionDate"])):
        return "out-of-date"
    if review["relation"]!="unknown" and (
            not (review["warehouseRight"] and review["productionRight"]) or
            (review["warehouseRight"]==review["productionRight"])!=(review["relation"]=="shared")):
        return "unreconciled-rights"
    if ({review["party"],review["origin"]} & {review["verifier"],review["front"]} or
            review["method"]!="mandate-check" or
            not reconciliation.Origins(visible, mandate=review).independent_mandate()):
        return "uncorroborated"
    need(type(review["subject"]) is str and len(review["subject"])==64,"invalid crosswalk digest")
    if review["subject"]!=_basis(visible,pool,review):
        return "different-terms"
    if any(learned > when for learned in dates):
        return "predates-file"
    return "usable"


def _money(reports, pool, opinion):
    a,b = (reports[k]["calculations"] for k in LINES)
    need(all(a[k]==b[k] for k in ("capRoomMinor","reserveCeilingMinor","reserveUpperBoundMinor")),
         "different common limits")
    exact_caps=dict(warehouse=a["requestMinor"],production=b["requestMinor"],cash=a["reserveCeilingMinor"],
                    cashBest=a["reserveUpperBoundMinor"],gross=a["capRoomMinor"],
                    relation=opinion["relation"] if opinion else "unknown",pool=None,poolBest=None)
    for k,c in (("first",a),("second",b)):
        # An overpaid invoice leaves exactly zero additional proceeds. The
        # standalone invoice-balance test still reports the adverse arithmetic.
        limits=[None if c["ceilingComponents"][name] is None else max(0,c["ceilingComponents"][name])
                for name in CEILINGS]
        quality=c["waterfall"]["upperBoundMinor"]
        if "face" in c["ceilingComponents"]:
            limits.append(c["ceilingComponents"]["face"])
        exact_caps[k]=min(limits) if None not in limits else None
        exact_caps[k+"Best"]=min((n for n in [*limits,quality] if n is not None),default=None)
    if exact_caps["relation"]=="shared" and pool["haircutBps"]==10000:
        exact_caps["poolBest"]=0
    if exact_caps["relation"]=="shared" and pool["valueMinor"] is not None:
        haircut,senior=pool["haircutBps"],pool["seniorMinor"]
        best=max(0,pool["valueMinor"]*(10000-(haircut or 0))//10000-(senior or 0))
        exact_caps["poolBest"]=best
        exact_caps["pool"]=best if haircut is not None and senior is not None else None
    return exact_caps


def _outcome(v):
    return "block" if v["blocking"] else "open" if v["open"] or v["retrospective"] else "supported"


def _reserved(loan, credit, opinion):
    # The credit's remaining face may already consume the facility. Do not
    # deduct it twice. Require affirmative inclusion under this policy.
    value=credit["calculations"]["bank"]["remainingMinor"]
    if "undertaking" in credit["blocking"] or "bank-role" in credit["blocking"]:
        return "block"
    if opinion and opinion["creditReserved"] is False:
        return "block"
    charged=(loan["finance"]["committedMinor"],loan["finance"]["outstandingMinor"])
    if value is not None and (value<0 or any(v is not None and v<value for v in charged)):
        return "block"
    if (not opinion or opinion["creditReserved"] is None or value is None or
            "undertaking" in credit["open"] or "bank-role" in credit["open"]):
        return "open"
    return "open" if None in charged else "supported"


def _mandate(bundle, reports, allocation):
    # A single order is subject to a common ceiling. Distinct line items
    # cannot create a larger mandate, even if both individually fit.
    caps = [reports[k]["calculations"]["ceilingComponents"][field]
            for k in LINES for field in ("mandate","reviewer")]
    cap = min([LIMITS["delegationMinor"], *[v for v in caps if v is not None]])
    allocation["mandateMinor"] = cap
    if cap is not None:
        if allocation["optimisticMinor"] is None or cap < allocation["optimisticMinor"]:
            allocation["binding"] = ["mandate"]
            allocation["optimisticMinor"] = cap
        elif cap == allocation["optimisticMinor"]:
            allocation["binding"].append("mandate")
        if allocation["maximum"] is not None:
            allocation["maximum"] = min(cap, allocation["maximum"])
        if allocation["otherAfterWarehouse"] is not None:
            available=cap-reports["inventory"]["calculations"]["requestMinor"]
            allocation["otherAfterWarehouse"] = None if available<0 else min(available, allocation["otherAfterWarehouse"])
        if cap<allocation["total"]:
            allocation["excessMinor"]["mandate"]=allocation["total"]-cap
            allocation["state"]="block"
            return "block"
    if None in caps or len({bundle["packets"][k]["terms"]["checker"] for k in LINES})>1:
        allocation["maximum"]=allocation["otherAfterWarehouse"]=None
        return "open"
    return "supported"


def _sale_and_pool(bundle, bank, opinion):
    t=bundle["packets"]["credit"]["terms"]
    sale="supported"
    if t["dispute"] or t["performance"] in ("suspended","cancelled"):
        sale="block"
    elif t["dispute"] is None or t["performance"] is None or "contract" in bank["open"]:
        sale="open"
    if "contract" in bank["blocking"]:
        sale="block"
    status="supported"
    if opinion and opinion["relation"]=="shared":
        # No breakdown between shared and line-specific prior claims is
        # available. Do not clear a more generous common pool on that file.
        pool=bundle["pool"]
        senior=[bundle["packets"][k]["terms"]["seniorMinor"] for k in LINES]
        if any(v and (pool["seniorMinor"] is None or v>pool["seniorMinor"]) for v in senior):
            status="open"
    return sale,status


def review(bundle, *, details=False):
    """Four independent replays joined by the predeclared synthetic facility test."""
    status=_join(bundle)
    opinion=bundle["review"] if status=="usable" else None
    packets=bundle["packets"]
    reports={k:engine.evaluate(packets[k]) for k in ACTIONS}
    exporter,bank=reports["export"],reports["credit"]
    stock=exporter["calculations"]["strandingScenario"]
    shared=reconciliation.assess({key:_visible(doc) for key,doc in packets.items()},
                                 grants=reconciliation.grant_index(packets))
    dependencies=shared["reliance"]
    numbers=_money(reports,bundle["pool"],opinion)
    for line in ("first","second"):
        if dependencies[line]["state"]!="supported":
            # The optimistic bound still exposes an excessive request.
            numbers[line]=None
    allocation=_allocate(numbers,2**53-1)
    mandate=_mandate(bundle,reports,allocation)
    sale,pool_status=_sale_and_pool(bundle,bank,opinion)
    cross=_reconcile(packets,bundle["pool"],bundle["review"] if status!="withheld" else None)
    cross["commonEvidence"]=shared
    if cross["assetState"]!="supported" or pool_status!="supported":
        # Preserve the arithmetic counterfactual without claiming a currently
        # supported asset ceiling on the incomplete or competing proceeds.
        allocation["ignoringClaimConflict"]={k:allocation[k] for k in ("maximum","otherAfterWarehouse")}
        allocation["maximum"]=allocation["otherAfterWarehouse"]=None
    tests={
        "shared-claims":cross["assetState"], "common-evidence":shared["funding"],
        **{"policy-"+k:cross["direction"][k] for k in ("export",*LINES)},
        "sale-status":sale, "shared-priority":pool_status, "aggregate-mandate":mandate,
        "shipment":_outcome(exporter), "warehouse":_outcome(reports["inventory"]),
        "production":_outcome(reports["po"]), "proceeds":allocation["state"],
        "crosswalk":"supported" if opinion else "open",
        "credit-reserve":_reserved(packets["po"],bank,opinion),
        "total-mandate":"block" if allocation["total"]>reports["po"]["calculations"]["grossCapMinor"]
                        else "supported",
    }
    # Carry the exact sale and credit premises into funding. A local hold
    # always survives an open cross-desk query, and vice versa.
    for test in ("sale-status","credit-reserve"):
        states={tests[test],dependencies[test]["state"]}
        tests[test]="block" if "block" in states else "open" if "open" in states else "supported"
    handoff,gates=kernel.route([dict(state=s) for s in tests.values()],exporter["retrospective"])
    need(not any(gates.values()) and not any(any(r["permissions"].values()) for r in reports.values()),
         "unexpected authority")
    ready=handoff=="human-review"
    bank_conflict=cross["direction"]["credit"] in ("block","conflict")
    bank_objection=shared["bank"]=="conflict"
    bank_gap=shared["bank"]=="open"
    bank_state=bank["handoff"]
    if bank_conflict or bank_objection:
        bank_state="hold-proposal"
    elif bank_gap and bank_state=="human-review":
        bank_state="seek-evidence"
    schedule=bank["calculations"]["bank"]
    response=schedule["responseDeadline"]
    days=None if response is None else (date.fromisoformat(response)-date.fromisoformat(bank["asOf"])).days
    def brief(r):
        return {key:r[key] for key in ("digest","requestSha256","handoff","open","blocking","permissions")}
    available=bool(opinion and opinion["stockScope"] is True and opinion["exitRight"] is True)
    # A conditional change in cash is different from a write-down. The
    # numerical stress is retained even when legal availability is unknown.
    exit_cash=None
    if available and None not in (stock["negotiatedExitCostMinor"],stock["carryMinor"]):
        exit_cash=economics.exit_cash(packets["export"])
    rec=dict(version=VERSION,asOf=bank["asOf"],actionDate=bank["actionDate"],
             order=bank["proposal"]["order"],lot=bank["proposal"]["lot"],facility=bank["proposal"]["facility"],
             reviewState=status, tests=tests, numericalInputs=numbers, allocation=allocation, jointReview=cross,
             proposedFundingHandoff=handoff, readyForIndependentDecision=ready,
             independentInstrument=dict(handoff=bank_state,responseDeadline=response,daysRemaining=days,
                                        preserveExamination=True,honorDetermination=None,
                                        remainingMinor=schedule["remainingMinor"],saleDisputed=schedule["saleDisputed"],
                                        independentStop=bank["blocking"]+(["policy-credit"] if bank_conflict else [])
                                            +(["common-evidence"] if bank_objection else []),
                                        open=bank["open"]+(["common-evidence"] if bank_gap else []),
                                        urgent=days is None or days<=0 or bank_conflict or bank_objection or bool(bank["blocking"]) or
                                        (response is not None and response<bank["actionDate"])),
             stockStress=stock,reviewedExitRight=available,conditionalExitCashMinor=exit_cash,
             bankAndBorrowerAreSeparate=True,
             components={k:brief(r) for k,r in reports.items()},
             limits=["Conditional USD cents. A maximum never authorizes cash.",
                     "Each leg has its own review. A bank deadline survives a disputed sale.",
                     "The cash and gross premises must already include the remaining bank exposure.",
                     "The exporter and the financier have separate cash flows. Recoveries require lawful evidence.",
                     "The reviewer must establish scope, priority, permission and completeness."],
             permissions=gates,inputSha256=sha(bundle),
             implementationSha256=sha({"facility":sha256(Path(__file__).read_bytes()).hexdigest(),
                                       "reconciliation":sha256(Path(reconciliation.__file__).read_bytes()).hexdigest(),
                                       "commerce":sha(engine.source_manifest())}))
    if details:
        rec["reports"]=reports
    rec["digest"]=sha(rec)
    return clean(rec)
