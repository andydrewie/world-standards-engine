"""A stricter export desk. Assess the beneficiary of a purchase independently of capacity.

The three directional findings are supplied by qualified people in this closed
exercise. No percentage, address, corporate label or TPP amount establishes a
legal determination. See research/commerce/record/principal.md.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
import re

from . import kernel, parties, wire
from .wire import need, sha

VERSION = "principal-file/1"
REVIEW = "principal-review/1.2"
START = "2026-11-19"
END = "2026-12-15"
FAQ = "2026-12-01"
MANDATE = Path(__file__).resolve().parents[2]/"research/commerce/record/principal.md"
TOPICS = {
    "purchaser": ("Direct or indirect purchaser", "直接或間接採購方"),
    "remote": ("Intended remote user", "預定遠端使用者"),
    "other": ("Other principals or ultimate parents", "其他委託人或最終母公司"),
}
POLICY = dict(id="scope.forEntity/1", kind="law-informed-internal-policy",
              owner="Export counsel", review="pending-independent-specialist",
              applies="Synthetic US 3A090.a data-center equipment movements in the selected dated profile",
              authority="15 CFR 744.23(a)(3)(i)(A) · 91 FR 74973 · compare separately 15 CFR 744.24(a)(1)",
              interpretation="Obtain three specific, independently scoped dispositions. Pause on an affirmative "
                             "nexus until a separate licensing review. No automated exception or release.",
              limits="No inference from percentage, group, identifier, or technical threshold. Confirm authority, "
                     "factual basis, headquarters and parents, knowledge, current law, other parties, related orders, "
                     "exceptions, prior objections and the exact permissions for the activity.",
              register="research/commerce/regimes/sources.json")


def _check_fields(packet):
    wire.clean(packet)
    wire.exact(packet, ("version","roles","allocation","opinions"),"principal questions")
    need(packet["version"]==VERSION,"unsupported principal file")
    use=packet["allocation"]
    wire.exact(use,("site","agreement","periodFrom","periodThrough","shareBps","source"),"service")
    for field in ("site","agreement","source"):
        wire.token(use[field],"internal reference")
    if use["shareBps"] is not None:
        wire.integer(use["shareBps"],"illustrative share",0,10_000)
    need(wire.day(use["periodFrom"]) <= wire.day(use["periodThrough"]), "invalid allocation dates")
    for row in wire.unique(packet["opinions"],"opinion",36).values():
        wire.exact(row,("id","topic","finding","origin","reviewer","source","known","from","through",
                        "access","binding"),"principal opinion")
        need(type(row["topic"]) is str and row["topic"] in TOPICS,"unknown principal question")
        need(row["finding"] in ("covered","excluded","uncertain"), "unrecognized assessment")
        need(row["access"] in ("review","private"), "invalid access")
        need(type(row["binding"]) is str and re.fullmatch("[0-9a-f]{64}",row["binding"]),"invalid binding")
        for field in ("origin","reviewer","source"):
            wire.token(row[field],"opinion reference")
        wire.day(row["known"])
        need(wire.day(row["from"])<=wire.day(row["through"]),"invalid opinion dates")


def context(file,allocation):
    m=file["merchant"]
    fields=sorted((f for f in file["fields"] if f["known"]<=m["asOf"]),key=lambda f:f["id"])
    basis=dict(version=VERSION,terms=m["proposal"],entities=m["entities"],regulatory=m["regulatory"],
               actionDate=m["actionDate"],fields=fields,allocation=allocation)
    return basis


def _one(topic, visible, required, origins, applies):
    cutoff=required["actionDate"]
    use=required["allocation"]
    binding=sha(required)
    since=max([START]+[row["known"] for row in required["fields"]])
    positive,negative,queries=[],[],[]
    def ask(issue,ordinal=None):
        queries.append(dict(reason=issue,opinion=ordinal))
    if not applies:
        ask("scope-or-edition")
    if not (use["periodFrom"]<=cutoff<=use["periodThrough"]):
        ask("outside-service-period")
    # An opinion cannot by itself supply a missing party register. Keep the
    # underlying role mismatches and referrals separate in the outer result.
    roles={x["field"] for x in required["fields"] if x["from"]<=cutoff<=x["through"]}
    if not set(parties.FIELDS)<=roles:
        ask("confirm-complete-role-register")
    if topic=="remote" and use["shareBps"] is None:
        ask("confirm-service-boundary")
    for row in visible:
        if row["topic"]!=topic:
            continue
        key=row["id"]
        if row["through"]<cutoff:
            if row["finding"]!="excluded":
                ask("resolve-expired-adverse-or-uncertain-opinion",key)
        elif row["binding"]!=binding or row["known"]<since:
            ask("wrong-or-premature-basis",key)
        elif (row["origin"] in origins or row["source"]==row["origin"] or row["reviewer"]!="export-counsel"
              or row["source"]==use["source"]):
            ask("independent-counsel-required",key)
        elif not applies:
            continue
        elif row["finding"]=="covered":
            positive.append(key)
        elif row["finding"]=="excluded":
            if row["from"]<START:
                ask("confirm-disposition-under-this-edition",key)
            else:
                negative.append(key)
        else:
            ask("uncertain",key)
    if positive:
        state="conflict" if negative else "block"
    elif not negative or queries:
        state="open"
        if not negative:
            ask("missing-reliance")
    else:
        state="supported"
    en,zh=TOPICS[topic]
    return dict(id=topic,en=en,zh=zh,state=state,covered=positive,excluded=negative,inquiries=queries)


def review(packet):
    _check_fields(packet)
    file=packet["roles"]
    prior=parties.assess(file)
    m=file["merchant"]
    use=packet["allocation"]
    basis=context(file,use)
    cutoff,action=m["asOf"],m["actionDate"]
    edition=min(action,cutoff)
    f=m.get("regulatory") or {}
    applies=(START<=cutoff<=END and START<=action<=END and
             f.get("subjectEAR") is True and f.get("eccn")=="3A090.a" and f.get("dataCenter") is True and
             f.get("destination") in ("JP","TW","SG"))
    origins={r["origin"] for r in basis["fields"]+[x for x in file["reviews"] if x["known"]<=cutoff]}
    origins.add(use["source"])
    visible=sorted((r for r in packet["opinions"] if r["access"]=="review" and
                    r["known"]<=cutoff and r["from"]<=action),key=lambda r:r["id"])
    if not applies:
        # Do not disclose or characterize submissions under a later profile.
        visible=[]
    checks=[_one(k,visible,basis,origins,applies) for k in TOPICS]
    # Preserve active original holds, gaps, retrospective routing and all existing checks.
    gates=list(prior["merchant"]["checks"])+[dict(state=r["state"]) for r in prior["slots"].values()]
    if prior["unplacedReviews"]:
        gates.append(dict(state="open"))
    decision,rights=kernel.route(gates+checks,prior["merchant"]["retrospective"])
    need(not any(rights.values()) and not any(prior["permissions"].values()),"unexpected authority")
    if prior["handoff"]=="hold-proposal":
        need(decision=="hold-proposal","inconsistent stop")
    if prior["handoff"]!="human-review":
        need(decision!="human-review","inconsistent referral")
    refs=["frRemote","ear74423","ear74424","ear740s1","ear7485","ear772"] if START<=edition<=END else []
    if not applies:
        refs=[]
    if refs and edition>=FAQ:
        refs.append("bisRemoteFAQ")
    technical=[dict(id=v["id"],state=v["state"]) for v in prior["merchant"]["checks"]
               if v["id"] in ("ear.hq","ear.cloud","ear.notice","ear.permission")]
    # A full role report carries a whole-input hash, including future fields.
    # Return only the holder's scoped view. Re-run roles separately on that private desk.
    separate = [dict(slot=k, **issue) for k, slot in prior["slots"].items()
                for issue in slot["blocking"] if issue["code"] == "separate-party-review"]
    result=dict(version=REVIEW, asOf=cutoff, actionDate=action, handoff=decision,permissions=rights,
                roleHandoff=prior["handoff"],merchantHandoff=prior["merchantHandoff"],technical=technical,
                earlierIssues=dict(separateParties=separate,roleStops=prior["blocking"],roleOpen=prior["open"],
                    unplaced=prior["unplacedReviews"],merchantStops=prior["merchant"]["blocking"],
                    merchantOpen=prior["merchant"]["open"]),
                checks=checks,blocking=[r["id"] for r in checks if r["state"] in ("block","conflict")],
                open=[r["id"] for r in checks if r["state"]=="open"],
                sources=refs, edition=edition if refs else None, applies=applies,
                policy=POLICY if applies else {"review":"outside-profile","owner":"Export counsel"},
                assumptions=["Earlier technical screens are conditional on the filed roles. Recheck 744.23 and 744.24(e) "
                             "with the actual principals, use, permission and effective law before reliance.",
                             "The holder independently maps the reviewed service site and period to this order.",
                             "The examiner attests source rights and timely issuance. There is no independent issuance timestamp.",
                             "This snapshot cannot withdraw, correct or replace an objection filed in another version."],
                observations=visible, allocation=use, aggregateTPP=f.get("aggregateTPP"),
                disclosure=dict(audience="internal-review",default="withhold"),
                reproducibility=dict(version=REVIEW,scopeSha256=sha(basis),kernelLock=kernel.PIN,
                    roleRulesSha256=prior["reproducibility"]["reconciliationSha256"],
                    roleCodeSha256=prior["reproducibility"]["implementationSha256"],
                    controlsSha256=hashlib.sha256(MANDATE.read_bytes()).hexdigest(),
                    implementationSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
    return wire.clean(dict(result,digest=sha(result)))
