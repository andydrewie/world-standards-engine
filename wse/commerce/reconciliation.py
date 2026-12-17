"""Extra controls for one authorized reviewer of four linked files.

A common source namespace is an explicit assumption here. References point up
to named sources. An added record can trigger a stop or expose dependence but
cannot fill another desk's missing affirmative verification. Model rules for
this fictional institution, pending credit, operations and legal review.
"""
from __future__ import annotations

from collections import defaultdict, deque
from . import components, evidence, kernel, profile
from .wire import canonical, sha

VERSION = "shared-review/1"
POLICIES = {
    "objection": (
        "Credit or compliance desk responsible for the exact instruction",
        "Carry a current scoped denial to its target. Require an independently reviewed correction.",
        "A different action, party, instruction or other material scope is excluded.",
        "Current visible denial, scope, applicable method and specific correction."),
    "corroboration": (
        "Evidence officer",
        "Require a separate originating claim and check at the responsible desk. Follow visible named parents.",
        "A common downstream summary is insufficient to establish dependence.",
        "Institution-wide source handles, issuers, permitted parent records, admissible pair."),
    "production": (
        "Operations controller",
        "Reconcile one completion date and the gross, rejected and previously allocated quantities by immutable line.",
        "Only a complete single batch. Split, partial or successive counts require another model.",
        "Matching finished order and lot, site, part, observation identifier, counts and origins."),
}


def schedule():
    return [{ "id":key, "owner":owner, "edition":VERSION, "authority":"synthetic common reviewer mandate",
              "force":"fictional internal condition", "applicability":"linked-commitments/1, one authorized institution",
              "review":"pending-independent-specialist", "interpretation":text, "exceptions":limits,
              "evidence":inputs, "source":"research/commerce/record/reconciliation.md"}
            for key,(owner,text,limits,inputs) in POLICIES.items()]


class Origins:
    """Directed reachability over admitted records, including former dependencies.

    A source can be cited by handle or observation ID. Combine copies at a
    source, not at a common issuer or downstream digest. A cycle or unresolvable
    predecessor cycle precludes positive reliance. Integer sets bound memory
    on long chains. No recursive walk on user-supplied input.
    """
    def __init__(self, packets):
        labels, tokens, named = (defaultdict(set) for _ in range(3))

        def add(key, ids, issuers, roots):
            for label in ids:
                labels[label].add(key)
            tokens[key].update(ids | issuers | roots)
            named[key].update(roots)

        for doc in packets.values():
            for r in doc["evidence"]:
                ids = {r["id"],r["source"]}
                add(r["source"],ids,{r["issuer"],r["origin"]},
                    set(r.get("roots",())) | ({r["origin"]}-ids))
            for lot in (doc.get("components") or {}).get("lots",[]):
                for role in components.ROLES:
                    if r:=lot[role]:
                        add(r["source"],{r["id"],r["source"]},{r["issuer"]},set(r["roots"]))
            for r in (doc.get("operations") or {}).get("records",[]):
                ids={r["id"],r["instrument"]}
                if r["review"]:
                    ids.add(r["review"]["id"])
                add(r["instrument"],ids,{r["issuer"],r["control"]},set(r["roots"]))

        alphabet={v:i for i,v in enumerate(sorted(set().union(*tokens.values())))}
        self.origins = {s:sum(1<<alphabet[x] for x in values) for s,values in tokens.items()}
        waiting = {s:{p for handle in refs for p in labels.get(handle,())} for s,refs in named.items()}
        children=defaultdict(list)
        for child, parents in waiting.items():
            for parent in parents:
                children[parent].append(child)
        ready=deque(s for s,parents in waiting.items() if not parents)
        while ready:
            source=ready.popleft()
            for child in children[source]:
                self.origins[child] |= self.origins[source]
                waiting[child].remove(source)
                if not waiting[child]:
                    ready.append(child)
        self.untrusted={s for s,parents in waiting.items() if parents}

    def separate(self,a,b):
        x,y = a["source"],b["source"]
        return (x not in self.untrusted and y not in self.untrusted
                and not self.origins[x] & self.origins[y]
                and a.get("reviewer") != b["issuer"] and b.get("reviewer") != a["issuer"])


def _assertions(packets, roots, report):
    for action,packet in packets.items():
        specs=profile.required(action)
        scope={k:canonical(profile.relationship(packet,s)["scope"]) for k,s in specs.items()}
        admitted, _, _ = evidence._index(packet,specs,independent=roots.separate)
        for link,rows in admitted.items():
            declarations=[r for r in rows if r["role"]=="claimant" and r["value"]]
            responses=[r for r in rows if r["role"]=="verifier" and r["value"]]
            if declarations and responses and not any(roots.separate(a,b) for a in declarations for b in responses):
                report(action,"corroboration",link,"open",action,rows)
            for row in rows:
                if row["value"] is False:
                    report(action,"objection",link,"conflict",action,[row])
        claims=[r for rows in admitted.values() for r in rows if r["role"]=="claimant"]
        for source, other in packets.items():
            if source==action:
                continue
            records=[r for r in other["evidence"] if r["link"] in specs and
                     canonical(r["scope"])==scope[r["link"]]]
            if not any(r["value"] is False for r in records):
                continue
            # Preserve the issuing file's identifier and correction namespace,
            # rechecking coverage and recency against the actual target action.
            matched,_,_=evidence._index({**packet,"evidence":records},specs,
                                        independent=roots.separate,claims=claims)
            for link, rows in matched.items():
                for row in rows:
                    if row["value"] is False:
                        report(action,"objection",link,"conflict",source,[row])


def _batches(packets, roots, report):
    days=defaultdict(list)
    lines=defaultdict(list)
    for lane,packet in packets.items():
        data=packet.get("components")
        if data is None:
            continue
        target={k:packet["proposal"][k] for k in components.SUBJECT}
        made=data["producedOn"]
        if (target != data["subject"] or made>min(packet["asOf"],packet["actionDate"])
                or target["product"]!="AC-8"):
            continue
        rows=[lot[k] for lot in data["lots"] for k in components.ROLES if lot[k]]
        active={r["id"] for r,t in zip(rows,kernel.currency(rows,made,packet["asOf"]),strict=True) if t=="current"}
        for lot in data["lots"]:
            measures=[]
            for role in ("count","declaration"):
                row=lot[role]
                if (not row or row["id"] not in active or row["recordedOn"] < made
                        or row["scope"]!=components._scope(lot,target)):
                    continue
                measures.append(row)
                days[sha(target)].append((made,lane,row))
                key=(row["id"],role,sha(row["scope"]))
                lines[key].append((tuple(row[k] for k in components.QUANTITIES),lane,row))
            if len(measures)==2 and not roots.separate(*measures):
                report("funding","corroboration","count-"+lot["part"],"open",lane,measures)
            cert=lot["certificate"]
            if cert and cert["id"] in active and any(not roots.separate(m,cert) for m in measures):
                report("funding","corroboration","site-"+lot["part"],"open",lane,[cert,*measures])
    for groups,issue in ((days,"completion-day"),(lines,"stock-line")):
        for group in groups.values():
            if len({record[0] for record in group})>1:
                for _,lane,row in group:
                    report("funding","production",issue,"conflict",lane,[row])


def assess(visible):
    """Caller must project to the permitted review calendar before this join."""
    roots=Origins(visible)
    issues=defaultdict(set)

    def report(target,rule,issue,state,source,records):
        issues[(target,rule,issue,state,source)].update(r["id"] for r in records)

    _assertions(visible,roots,report)
    _batches(visible,roots,report)
    rows=[dict(target=t,rule=k,issue=i,state=s,filedWith=f,records=sorted(ids))
          for (t,k,i,s,f),ids in sorted(issues.items())]
    def rank(bank):
        flags={r["state"] for r in rows if (r["target"]=="credit")==bank}
        return "conflict" if "conflict" in flags else "open" if flags else "supported"
    return dict(edition=VERSION,issues=rows,funding=rank(False),bank=rank(True),schedule=schedule())
