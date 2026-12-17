"""Two uses of one facility and a separately examined bank undertaking.

Synthetic internal policy only. Independent challenge contract in
research/commerce/record/facility.md. No right to fund, trade or dishonor.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path
from hashlib import sha256

from . import engine, kernel, schema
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
    exact(facts,FIELDS,"capital calculation")
    need(facts["relation"] in ("shared","independent","unknown"),"unrecognized proceeds relation")
    shared = facts["relation"]=="shared"
    for k,n in facts.items():
        if k=="relation" or (n is None and k not in ("warehouse","production")):
            continue
        integer(n,k,-HIGH if k in SIGNED else 0,HIGH)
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


def common_basis(packets, proceeds, review):
    """Dated crosswalk over four offerings for an explicitly authorized inside reviewer."""
    return sha({"packets":{k:sha(packets[k]) for k in ACTIONS},"pool":proceeds,"policy":VERSION,
                "assertion":{k:v for k,v in review.items() if k!="subject"}})


def _join(bundle):
    clean(bundle)
    exact(bundle,("version","packets","pool","review"),"linked commitments")
    need(bundle["version"]==VERSION and len(canonical(bundle))<=MAX_BYTES,"wrong bundle version or size")
    packets = bundle["packets"]
    exact(packets,ACTIONS,"facility packets")
    for k,packet in packets.items():
        schema.validate(packet)
        need(packet["action"]==k,"unrelated action")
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
            need(x["finance"]==packets["po"]["finance"],"two views of facility cash")
            if x["custody"] and master["custody"]:
                need(x["custody"]==master["custody"],"different staged units")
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
    need((review["relation"]=="shared")==bool(pool),"inconsistent shared pool identification")
    when=day(review["issued"])
    need(when<=day(review["expires"]),"reversed authorization")
    if review["withdrawn"] is not None:
        need(when<=day(review["withdrawn"]),"withdrawal before issue")
    if review["access"]!="review" or when>master["asOf"]:
        return "withheld"
    if when>master["actionDate"] or review["expires"]<master["actionDate"] or (
                   review["withdrawn"] and review["withdrawn"]<=master["asOf"]):
        return "out-of-date"
    if review["relation"]!="unknown" and (
            not (review["warehouseRight"] and review["productionRight"]) or
            (review["warehouseRight"]==review["productionRight"])!=(review["relation"]=="shared")):
        return "unreconciled-rights"
    if review["party"]==review["verifier"] or review["front"]==review["origin"] or (
            review["method"]!="mandate-check"):
        return "uncorroborated"
    need(type(review["subject"]) is str and len(review["subject"])==64,"invalid crosswalk digest")
    if review["subject"]!=common_basis(packets,pool,review):
        return "different-terms"
    return "usable"


def _money(reports, pool, opinion):
    a,b = (reports[k]["calculations"] for k in LINES)
    need(all(a[k]==b[k] for k in ("capRoomMinor","reserveCeilingMinor","reserveUpperBoundMinor")),
         "different common limits")
    exact_caps=dict(warehouse=a["requestMinor"],production=b["requestMinor"],cash=a["reserveCeilingMinor"],
                    cashBest=a["reserveUpperBoundMinor"],gross=a["capRoomMinor"],
                    relation=opinion["relation"] if opinion else "unknown",pool=None,poolBest=None)
    for k,c in (("first",a),("second",b)):
        limits=[c["ceilingComponents"][name] for name in CEILINGS]
        quality=c["waterfall"]["upperBoundMinor"]
        exact_caps[k]=min(limits) if None not in limits else None
        exact_caps[k+"Best"]=min((n for n in [*limits,quality] if n is not None),default=None)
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
    if not opinion or opinion["creditReserved"] is None or value is None:
        return "open"
    if not opinion["creditReserved"] or value<0:
        return "block"
    charged=(loan["finance"]["committedMinor"],loan["finance"]["outstandingMinor"])
    if any(v is not None and v<value for v in charged):
        return "block"
    return "open" if None in charged else "supported"


def review(bundle, *, details=False):
    """Four independent replays joined by the predeclared synthetic facility test."""
    status=_join(bundle)
    opinion=bundle["review"] if status=="usable" else None
    packets=bundle["packets"]
    reports={k:engine.evaluate(packets[k]) for k in ACTIONS}
    exporter,bank=reports["export"],reports["credit"]
    stock=exporter["calculations"]["strandingScenario"]
    numbers=_money(reports,bundle["pool"],opinion)
    allocation=allocate(numbers)
    tests={
        "sale-status":"block" if bank["calculations"]["bank"]["saleDisputed"] is True
                      else "open" if bank["calculations"]["bank"]["saleDisputed"] is None else "supported",
        "shipment":_outcome(exporter), "warehouse":_outcome(reports["inventory"]),
        "production":_outcome(reports["po"]), "proceeds":allocation["state"],
        "crosswalk":"supported" if opinion else "open",
        "credit-reserve":_reserved(packets["po"],bank,opinion),
        "total-mandate":"block" if allocation["total"]>reports["po"]["calculations"]["grossCapMinor"]
                        else "supported",
    }
    handoff,gates=kernel.route([dict(state=s) for s in tests.values()],exporter["retrospective"])
    need(not any(gates.values()) and not any(any(r["permissions"].values()) for r in reports.values()),
         "unexpected authority")
    ready=handoff=="human-review"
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
        exit_cash=stock["negotiatedExitCostMinor"]+stock["carryMinor"]
    rec=dict(version=VERSION,asOf=bank["asOf"],actionDate=bank["actionDate"],
             order=bank["proposal"]["order"],lot=bank["proposal"]["lot"],facility=bank["proposal"]["facility"],
             reviewState=status, tests=tests, numericalInputs=numbers, allocation=allocation,
             proposedFundingHandoff=handoff, readyForIndependentDecision=ready,
             independentInstrument=dict(handoff=bank["handoff"],responseDeadline=response,daysRemaining=days,
                                        preserveExamination=True,honorDetermination=None,
                                        remainingMinor=schedule["remainingMinor"],saleDisputed=schedule["saleDisputed"],
                                        independentStop=bank["blocking"],open=bank["open"]),
             stockStress=stock,reviewedExitRight=available,conditionalExitCashMinor=exit_cash,
             bankAndBorrowerAreSeparate=True,
             components={k:brief(r) for k,r in reports.items()},
             limits=["Conditional USD cents. A maximum never authorizes cash.",
                     "Each leg has its own review. A bank deadline survives a disputed sale.",
                     "The cash and gross premises must already include the remaining bank exposure.",
                     "The exporter and the financier have separate cash flows. Recoveries require lawful evidence.",
                     "The reviewer must establish scope, priority, permission and completeness."],
             permissions=gates,inputSha256=sha(bundle),
             implementationSha256=sha256(Path(__file__).read_bytes()).hexdigest())
    if details:
        rec["reports"]=reports
    rec["digest"]=sha(rec)
    return clean(rec)
