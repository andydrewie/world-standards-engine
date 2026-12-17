"""A follow-on order conditioned on earlier service. No telemetry or named users.

The stipulations concern a defined slice at an existing site, not the devices
yet to ship. Custodians verify grants, completeness and issuer identities off
system. This exercise does not query devices or infer jobs from activity.
"""
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import re

from . import kernel, principal, wire
from .wire import need

VERSION = "service-file/1"
GUIDE = Path(__file__).resolve().parents[2] / "research/commerce/record/service.md"
TOPICS = {
    "rights": ("Exclusive entitlement", "專屬使用權", "Contract owner"),
    "service": ("No outside service", "未對其他對象提供服務", "Service assurance"),
}
FIELDS = ("id", "binding", "topic", "role", "issuer", "roots", "from", "through",
          "known", "expires", "access", "finding")


def binding(mandate, proposal):
    return wire.sha({"mandate":mandate, "context":principal.context(proposal["roles"], proposal["allocation"])})


def _validate(packet):
    wire.clean(packet)
    need(len(wire.canonical(packet)) <= wire.MAX_BYTES, "service review exceeds packet limit")
    wire.exact(packet, ("version","principal","mandate","attestations"), "service file")
    need(packet["version"] == VERSION, "unsupported service profile")
    m = packet["mandate"]
    wire.exact(m, ("pool","user","operator","agreement","site","start","end"), "mandate")
    for k in ("pool","user","operator","agreement","site"):
        wire.token(m[k], k)
    start = date.fromisoformat(wire.day(m["start"]))
    end = date.fromisoformat(wire.day(m["end"]))
    n = (end-start).days + 1
    need(1 <= n <= 31, "expected one to 31 mandate days")
    records = wire.unique(packet["attestations"], "attestation", 128)
    for r in records.values():
        wire.exact(r, FIELDS, "attestation")
        need(isinstance(r["binding"], str) and re.fullmatch("[0-9a-f]{64}",r["binding"]),
             "invalid attestation scope")
        need(r["topic"] in (*TOPICS, "device") and r["role"] in ("operator","reviewer"),
             "unknown assertion or issuer role")
        wire.token(r["issuer"], "issuer")
        roots = r["roots"]
        need(type(roots) is list and 1 <= len(roots) <= 8, "missing or excessive source roots")
        for root in roots:
            wire.token(root, "source root")
        need(len(set(roots)) == len(roots), "repeated source root")
        need(wire.day(r["from"]) <= wire.day(r["through"]), "reversed reporting period")
        wire.day(r["known"])
        wire.day(r["expires"])
        need(r["access"] in ("review","private"),"unknown access")
        need(r["finding"] in ("confirmed","exception","unknown"),"unknown finding")
    return [(start+timedelta(days=i)).isoformat() for i in range(n)]


def _alignment(m, p):
    order = p["roles"]["merchant"]
    allocation = p["allocation"]
    subjects = order["proposal"]["roles"]
    tests = {
        "account-user": m["user"] == subjects["endUser"],
        "operator": m["operator"] == subjects["operator"],
        "allocation-site": m["site"] == allocation["site"],
        "agreement": m["agreement"] == allocation["agreement"],
        "coverage": allocation["periodFrom"] <= m["start"] and m["end"] <= allocation["periodThrough"],
        "before-order": m["end"] < order["actionDate"],
        "complete-period": m["end"] < order["asOf"],
    }
    return [k for k,v in tests.items() if not v]


def _participants(m, p):
    """Conservative conflict screen using only the known party file.

    A shared reported group prompts review. Neither independence nor control
    can be established from these tokens.
    """
    file = p["roles"]
    base = file["merchant"]
    interests = set(base["proposal"]["roles"].values()) | {m["operator"], m["user"]}
    interests.update(f["party"] for f in file["fields"] if f["known"] <= base["asOf"])
    groups = {v["group"] for v in base["entities"] if v["id"] in interests and v["group"]}
    return interests | groups | {v["id"] for v in base["entities"] if v["group"] in groups}


def _present(row, m, scope, action, participants):
    """Return a reason. Lapsed favorable reliance cannot erase a known exception."""
    if row["binding"] != scope:
        return "different-scope"
    if not (m["start"] <= row["from"] and row["through"] <= m["end"]):
        return "outside-period"
    if row["known"] <= row["through"]:
        return "premature-opinion"
    if (row["role"]=="operator") != (row["issuer"] == m["operator"]):
        # A known operator cannot convert its own adverse filing into a
        # non-event by selecting "reviewer". Preserve an in-scope stop,
        # identify the role discrepancy, never grant independent credit.
        if row["issuer"]==m["operator"] and row["finding"]=="exception" and row["topic"] in TOPICS:
            return "exception"
        return "unconfirmed-issuer"
    if row["topic"] == "device":
        return "context-only"
    if row["finding"] == "unknown":
        return "inconclusive"
    if row["finding"] == "exception":
        return "exception"
    if row["expires"] < action:
        return "expired"
    if row["role"] == "reviewer" and participants.intersection([row["issuer"], *row["roots"]]):
        return "check-interest"
    return "current"


def _topic(key, days, visible):
    records = [r for r in visible if r["topic"] == key]
    confirmed = [r for r in records if r["admission"] == "current"]
    operators = [r for r in confirmed if r["role"] == "operator"]
    reviews = [r for r in confirmed if r["role"] == "reviewer"]
    ancestry = {r["id"]:set(r["roots"]) | {r["issuer"]} for r in confirmed}
    exceptions = []
    for r in records:
        if r["admission"] == "exception":
            exceptions.append({"id":r["id"], "from":r["from"], "through":r["through"]})
    paired, missing, common = [], [], []
    for day in days:
        a = [r["id"] for r in operators if r["from"]<=day<=r["through"]]
        b = [r["id"] for r in reviews if r["from"]<=day<=r["through"]]
        # Give a deterministic witness. No need to report every possible pairing.
        pair = next(((l,r) for l in a for r in b if ancestry[l].isdisjoint(ancestry[r])), None)
        if pair:
            paired.append(dict(day=day, operator=pair[0], reviewer=pair[1]))
        else:
            missing.append(day)
            if a and b:
                common.append(day)
    for e in exceptions:
        # The exception may concern any day in the interval. A partial
        # overlap alone does not establish a contradiction.
        e["contradicted"] = not any(e["from"] <= d <= e["through"] for d in missing)
    state = ("conflict" if any(e["contradicted"] for e in exceptions) else
             "block" if exceptions else "open" if missing else "supported")
    title,zh,owner = TOPICS[key]
    concerns = sorted({d for r in records if r["admission"]=="check-interest"
                       for d in missing if r["from"] <= d <= r["through"]})
    subject = {"rights":"the complete grant history, including any unused rights",
               "service":"any provision to others, including service without an assigned right"}[key]
    request = []
    if exceptions:
        request.append("Resolve the stated exceptions for their full intervals with the responsible reviewer.")
    if concerns:
        request.append("Check conflicts and obtain a source outside the participants and their declared groups.")
    if missing:
        request.append("Obtain an operator statement and independent limited confirmation covering "
                       + subject + " for the listed gaps. Do not request raw logs.")
    return dict(id=key,en=title,zh=zh,state=state,owner=owner,supportingPairs=paired,
                nextRequests=request,checkInterestDays=concerns,
                missingDays=missing,sharedOriginDays=common,exceptions=exceptions)


def review(packet):
    days = _validate(packet)
    p = packet["principal"]
    prior = principal.review(p)
    base = p["roles"]["merchant"]
    m = packet["mandate"]
    gaps = _alignment(m, p)
    target = binding(m, p)
    visible = []
    if not gaps:
        participants = _participants(m,p)
        for row in sorted(packet["attestations"], key=lambda r:r["id"]):
            # Restricted assertions and future reports leave no count, name,
            # full-file digest or implicit warning in this recipient's view.
            if row["access"] != "review" or row["known"] > base["asOf"]:
                continue
            visible.append(dict(row,admission=_present(row,m,target,base["actionDate"],participants)))
    topics = {k:_topic(k, days, visible) for k in TOPICS}
    authority = [r["id"] for r in visible if r["admission"]=="exception"
                 and r["issuer"]==m["operator"] and r["role"]=="reviewer"]
    lapsed = [r["id"] for r in visible if r["known"]>r["expires"]]
    for key,topic in topics.items():
        if any(r["id"] in authority and r["topic"]==key for r in visible):
            topic["nextRequests"].insert(0,"Confirm the operator's role and the adverse statement before proceeding.")
    checks = [dict(state={"hold-proposal":"block", "seek-evidence":"open",
                          "reassess":"open", "human-review":"supported"}[prior["handoff"]]),
              *topics.values()]
    outcome, permissions = kernel.route(checks, base["asOf"]>base["actionDate"])
    need(not any(permissions.values()) and not any(prior["permissions"].values()),
         "unexpected operating permissions")
    order = base["proposal"]
    result = dict(
        version="service-review/1.2",policy="prior-pool/1.2",asOf=base["asOf"],
        actionDate=base["actionDate"],order=order["order"],revision=order["revision"],
        currency=order["currency"],orderFaceMinor=order["amountMinor"],lossEstimateMinor=None,
        prior=prior,mandate=m,aligned=not gaps,alignmentIssues=gaps,topics=topics,records=visible,
        operatorRoleDisputes=authority,knownAfterExpiry=lapsed,
        blocking=[k for k,t in topics.items() if t["state"] in ("block","conflict")],
        open=[k for k,t in topics.items() if t["state"]=="open"],
        handoff=outcome,permissions=permissions,
        disclosure=dict(audience="internal-review",default="withhold"),
        limits=["A separate institutional condition on a repeat order, not a determination under export law.",
                "Attestors, contract scope, timing, consent and source completeness must be verified separately.",
                "Screening named participants and groups cannot establish freedom from conflicts. Verify independence separately.",
                "This snapshot cannot restore a withheld objection or settle an earlier dispute. Reconcile the retained history.",
                "Only disclosed roots are compared. A device signal cannot identify the beneficiary or establish an unused right."],
        reproducibility=dict(binding=target,ruleSha256=sha256(GUIDE.read_bytes()).hexdigest(),
                             implementationSha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                             kernelLock=kernel.PIN,basis="Permitted view, no digest of withheld assertions"))
    return wire.clean(dict(result,digest=wire.sha(result)))
