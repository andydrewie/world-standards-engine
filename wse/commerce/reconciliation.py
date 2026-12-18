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

VERSION = "shared-review/2"
# Match the support requirements of obligations._priority and facility's sale
# and reserve reviews. Issues do not affect unrelated numerical inputs.
RELIANCE = {
    "sale-status": ("credit", ("contract",)),
    "credit-reserve": ("credit", ("undertaking",)),
    "first": ("inventory", ("custody", "priority", "warehouse")),
    "second": ("po", ("priority", "purchase")),
}
POLICIES = {
    "objection": (
        "Credit or compliance desk responsible for the exact instruction",
        "Reconcile current scoped denials. Investigate a lone negative declaration. Require independent correction.",
        "A different action, party, instruction or other material scope is excluded.",
        "Current visible denial, scope, applicable method and specific correction."),
    "corroboration": (
        "Evidence officer",
        "Require a separate originating claim and check at the responsible desk. Follow visible named parents.",
        "A common downstream summary is insufficient to establish dependence.",
        "Institution-wide source handles, issuers, permitted parent records, admissible pair."),
    "permissions": (
        "Grant administrator",
        "Resolve inconsistent availability of a live source before relying on it.",
        "Only approved current grant metadata is visible to the common reviewer. Hidden payloads never qualify.",
        "Grant status, current window and stable link/source or superseded observation reference."),
    "reliance": (
        "Facility risk officer",
        "Propagate an objection or gap to every financial test that uses the proposition.",
        "A bank-only screening concern does not decide the sale or the eligible proceeds.",
        "Reviewed contract, undertaking and proof of priority, security and control for the affected line."),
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
    def __init__(self, packets, *, mandate=None):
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
                        add(r["source"],components._names(r["id"],r["source"]),{r["issuer"]},
                            components._names(*r["roots"]))
            for r in (doc.get("operations") or {}).get("records",[]):
                ids={r["id"],r["instrument"]}
                if r["review"]:
                    ids.add(r["review"]["id"])
                add(r["instrument"],components._names(*ids),{r["issuer"],r["control"]},
                    components._names(*r["roots"]))

        if mandate is not None:
            # These handles can also be cited by an admitted upstream source.
            # Give each end its own local node and follow its named parents.
            for label,party in (("origin","party"),("front","verifier")):
                key = ("mandate",label)
                source = mandate[label]
                tokens[key].update((source,mandate[party]))
                named[key].add(source)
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

    def independent_mandate(self):
        a,b=("mandate","origin"),("mandate","front")
        return a not in self.untrusted and b not in self.untrusted and not self.origins[a] & self.origins[b]

    def separate(self,a,b):
        x,y = a["source"],b["source"]
        return (x not in self.untrusted and y not in self.untrusted
                and not self.origins[x] & self.origins[y]
                and a.get("reviewer") != b["issuer"] and b.get("reviewer") != a["issuer"])


def grant_index(packets):
    """A minimal institution-wide grant directory. Do not use private scope,
    value, holder or issuer fields. Aliases only match within a topic. Forbid
    using an access clash as affirmative evidence for either side.
    """
    restricted = [r for packet in packets.values() for r in packet["evidence"] if r["access"] != "review"]
    if not restricted:
        return set(), set()
    clock = packets["export"]
    states = kernel.currency(restricted, clock["actionDate"], clock["asOf"])
    sources, changes = set(), set()
    for r, state in zip(restricted, states, strict=True):
        if state == "current":
            sources.add((r["link"], r["source"]))
            changes.update((r["link"], before) for before in r["supersedes"])
    return sources, changes


def _assertions(packets, roots, report, grants):
    private, restricted_changes = grants
    for action, packet in packets.items():
        specs = profile.required(action)
        scope = {k:canonical(profile.relationship(packet,s)["scope"]) for k,s in specs.items()}
        admitted, _, history = evidence._index(packet,specs,independent=roots.separate)
        # A correction in the target file can retire an identical outside copy.
        # Never let a positive correction elsewhere cure the target's own stop.
        retired = {r["id"] for r in history if r["status"] == "superseded"}
        displaced = {canonical(r) for r in packet["evidence"] if r["id"] in retired}
        opposition = defaultdict(list)
        positive = set()
        for link, rows in admitted.items():
            declarations = [r for r in rows if r["role"]=="claimant" and r["value"]]
            responses = [r for r in rows if r["role"]=="verifier" and r["value"]]
            if declarations or responses:
                positive.add(link)
            if declarations and responses and not any(roots.separate(a,b) for a in declarations for b in responses):
                report(action,"corroboration",link,"open",action,rows)
            for r in rows:
                if (link,r["source"]) in private or (link,r["id"]) in restricted_changes:
                    report(action,"permissions",link,"open",action,[r])
                if r["value"] is False:
                    opposition[link].append((action,r))
        claims = [r for rows in admitted.values() for r in rows if r["role"]=="claimant"]
        # Evaluate every file with an exactly scoped current assertion on
        # a disputed topic, including a positive account in a third file.
        disputed = set(opposition) | {
            r["link"] for doc in packets.values() for r in doc["evidence"]
            if r["value"] is False and r["link"] in scope and canonical(r["scope"]) == scope[r["link"]]
        }
        for source, other in packets.items():
            if source == action or not disputed:
                continue
            records = [r for r in other["evidence"] if r["link"] in disputed and
                       canonical(r["scope"]) == scope[r["link"]]]
            if not records:
                continue
            matched,_,_ = evidence._index({**packet,"evidence":records},specs,
                                          independent=roots.separate,claims=claims)
            for link, rows in matched.items():
                for r in rows:
                    if r["value"] is False and canonical(r) not in displaced:
                        opposition[link].append((source,r))
                    elif r["value"] and canonical(r) not in displaced:
                        positive.add(link)
        for link, objections in opposition.items():
            for source,r in objections:
                contrary = link in positive or r["role"] == "verifier"
                report(action,"objection",link,"conflict" if contrary else "open",source,[r])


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


def assess(visible, *, grants):
    """Caller must project to the permitted review calendar before this join."""
    roots=Origins(visible)
    issues=defaultdict(set)

    def report(target,rule,issue,state,source,records):
        issues[(target,rule,issue,state,source)].update(r["id"] for r in records)

    _assertions(visible,roots,report,grants)
    _batches(visible,roots,report)
    rows=[dict(target=t,rule=k,issue=i,state=s,filedWith=f,records=sorted(ids))
          for (t,k,i,s,f),ids in sorted(issues.items())]
    def rank(bank):
        flags={r["state"] for r in rows if (r["target"]=="credit")==bank}
        return "conflict" if "conflict" in flags else "open" if flags else "supported"
    reliance = {}
    for test, (target, keys) in RELIANCE.items():
        evidence_rows = [i for i,r in enumerate(rows) if r["target"]==target and r["issue"] in keys]
        stop = any(rows[i]["state"] == "conflict" for i in evidence_rows)
        reliance[test] = dict(target=target, premises=list(keys), issueIndexes=evidence_rows,
                              state="block" if stop else "open" if evidence_rows else "supported")
    return dict(edition=VERSION,issues=rows,funding=rank(False),bank=rank(True),
                reliance=reliance,schedule=schedule())
