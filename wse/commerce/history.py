"""As-of research desk. Retrospective notice evidence is disjoint from public sources.

The question is whether a review could responsibly be *opened*. An institution's
files, actual beliefs and reliance cannot be inferred from external evidence.
"""
from __future__ import annotations

from datetime import date
import csv
from collections import Counter

from research.commerce.nvidia import history as filings
from . import ecosystem as graph, desk, retrospect
from .desk import both
from .wire import decode, need, sha

LAST, FIRST = filings.LAST, filings.FIRST
MODES = {
    "A":both("Conventional desk","一般專業審查"),
    "B":both("Public information","僅公開資訊"),
    "C":both("Authorized file","經授權的交易資料"),
    "D":both("Permissioned network","假設的授權網路"),
}

CONTROL = ("CT-006","CT-007","CT-011","CT-013","CT-039","CT-015","CT-017","CT-018","CT-019","CT-020",
           "CT-021","CT-022","CT-023","CT-024","CT-026","CT-027","CT-028","CT-029","CT-033","CT-035",
           "FD-001","FD-002","FD-003","FD-004","FD-005","FD-006","FD-007","FD-008","FD-009","FD-010",
           "FD-021","FD-022","FD-023","FD-024","FD-025","FD-026")
INCUMBENT = tuple(f"FD-{i:03}" for i in range(21,27))
FLEET = ("CT-039","FD-007","FD-008","CT-015","CT-021","CT-026","CT-029")


def _briefs(events):
    labels = {}
    for row in graph.read_checked("replay/briefs.tsv").decode("utf-8").splitlines():
        key, zh, action = row.split("\t")
        need(key not in labels and zh and action, "translation key conflict")
        labels[key] = (zh,action)
    need([e["id"] for e in events]==list(labels),"translation coverage differs from source events")
    return labels


def _tables(public):
    """Date arithmetic when inputs become available. Preserve the later direct column."""
    tables = decode(graph.read_checked("nv-downstream/tables.json"))
    rows = []

    def read(filing,period):
        t = tables[filing]
        i = t["columns"].index(period)
        return tuple(t["USDm"][k][i] for k in ("CNHK","World"))

    def minus(l,r):
        return tuple(a-b for a,b in zip(l,r,strict=True))

    def add(period, old, new, when, explanation, first_sources, direct=None):
        need(old[1] == new[1] and old[1] > 0,"incompatible global denominator")
        if direct:
            need(direct[1]==new,"later direct comparative differs")
        rows.append(dict(period=period,billed=old[0],headquarters=new[0],globalTotal=old[1],
                         delta=new[0]-old[0],known=public[when]["publicOn"],formula=explanation,
                         records=first_sources,matchedBy=direct[0] if direct else None,
                         unit="USDm", area="China including Hong Kong"))

    if "fy26-geo-change" in public:
        h1 = minus(read("Q263","26M9"), read("Q263","26Q3"))
        later = "fy26-q2-recast" in public
        add("FY26 H1",read("Q262","26H1"),h1,"fy26-geo-change",
            "9M − Q3",["fy26-q2-billing","fy26-geo-change"],
            ("fy26-q2-recast",read("Q272","26H1")) if later else None)
        if "fy26-q1-recast" in public:
            q1 = read("Q271","26Q1")
            add("FY26 Q1",read("Q261","26Q1"),q1,"fy26-q1-recast","Q1",
                ["fy26-q1-billing","fy26-q1-recast"],("fy26-q1-recast",q1))
            add("FY26 Q2",read("Q262","26Q2"),minus(h1,q1),"fy26-q1-recast",
                "(9M − Q3) − Q1",["fy26-q2-billing","fy26-geo-change","fy26-q1-recast"],
                ("fy26-q2-recast",read("Q272","26Q2")) if later else None)
    return rows


def _on_file(on, events, sources, links):
    labels = _briefs(events)
    public = {e["id"]:e for e in events if e["publicOn"] <= on}
    mapped = {x["id"]:x for x in links if x["known"]<=on}
    known = {key:r["known"] for key,r in mapped.items()}
    items = []
    for key,e in public.items():
        known[key]=e["publicOn"]
        zh, action = labels[key]
        references = []
        for ptr in e["evidence"]:
            s = sources[ptr["source"]]
            need(s["publicOn"] <= on, "unavailable source")
            references.append(dict(id=s["id"], issuer=s["publisher"], url=s["url"], known=s["publicOn"],
                                   sha256=s["sha256"], locator=ptr["locator"], passages=ptr["passages"]))
        items.append(dict(id=key,known=e["publicOn"],topic=e["topic"],nature=e["nature"],
                          fact=both(e["disclosure"],zh), question=both(e["review"],action),
                          markers={k:v for k,v in e.items() if k in (
                              "periodEnd","eventDate","eventMonth","targetDate","effectiveOn")},
                          references=references,figures=e.get("figures",[])))
    direct = []
    for e in events:
        k = e["id"]
        if k in desk.DIRECT and e["eventDate"]<=on:
            # Only the notice itself is reconstructed. Never re-use the filing
            # narrative, forecast or charge before its public date.
            direct.append(dict(id=k,known=e["eventDate"],fact=desk.DIRECT[k],
                               publicRecord=k if k in public else None, basis="reconstructed-notice"))
    return public,mapped,items,known,direct


def _windows(known):
    def distance(a,b):
        return (date.fromisoformat(known[b])-date.fromisoformat(known[a])).days
    result=[]
    for a,b in (("CT-037","h20-notice"),("h20-notice","h20-duration"),
                ("h20-notice","h20-estimate"),("h20-estimate","fy26-q1-charge"),
                ("h200-license","h200-zero"),("h200-license","h200-partial"),
                ("FD-011","h20-notice")):
        if a in known and b in known:
            result.append(dict(start=a,end=b,on=known[a],until=known[b],calendarDays=distance(a,b)))
    return result


def _transcripts(mapped):
    # List the additional passages separately from the original filing claims.
    out = []
    for row in decode(graph.read_checked("replay/transcripts.json")):
        if row["record"] in mapped:
            r = mapped[row["record"]]
            need(r["known"]==row["available"] and r["sha256"]==row["sha256"], "different testimony")
            out.append(dict(**row, url=r["url"]))
    return out


def _clocks(mapped, items):
    """Source timestamps only. A stamp cannot establish receipt or a usable deadline."""
    links={r["source"]:r["id"] for r in mapped.values()}
    sources={r["id"]:r for e in items for r in e["references"]}
    readings=[]
    for row in csv.DictReader(graph.read_checked("replay-audit/clocks.tsv").decode().splitlines(),delimiter="\t"):
        k,t=row["key"],row["clock"]
        if t=="acceptance" and k in sources:
            source=k
            need(sources[k]["known"]==row["comparison_day"],"filing clock differs from availability")
        elif t=="publication" and k=="J30" and "CT-037" in mapped:
            source="CT-037"
        elif k=="JAN26" and k in links and t in ("publication","covered-entry"):
            source=links[k]
        elif t=="revision" and k in ("RA-KR","RA-CN","RA-B14") and k in links:
            source=links[k]
        elif t=="agent-release" and k in mapped:
            source=k
        else:
            continue
        readings.append(dict(record=source,clock=t,key=k,stamp=row["source_stamp"],
                    relation="related-release" if k=="J30" else "document",
                    referenceDay=row["comparison_day"],eastern=row["New_York"],
                    taipei=row["Taipei_and_Singapore"],dayOffset=int(row["date_shift_days"])))
    return readings


def _basis(mapped, items):
    # A desk may receive a new publication even if no curated reminder changes.
    # No future evidence, counterfactual actor or time-of-day inference is added.
    return sha([items, mapped, _transcripts(mapped), _clocks(mapped,items), retrospect.findings(items,mapped)])


def _review(actor, condition, known, direct, manifest):
    # A, C and D have no special evidence where the historical record supplies
    # none. Giving D the record of a later investigation would manufacture lead.
    notices = direct if condition!="B" and actor in {"exporter","regulator"} else []
    info = {**known,**{x["id"]:x["known"] for x in notices}}
    priorities={}
    for key,title in desk.TRACKS.items():
        revisions=[dict(record=source,known=info[source],task=both(en,zh))
                   for lane,source,en,zh in desk.STEPS if key==lane and source in info]
        revisions.sort(key=lambda row:row["known"])
        priorities[key]=dict(name=title,latest=revisions[-1] if revisions else None,
                             sameDay=[r for r in revisions if r["known"]==revisions[-1]["known"]],
                             first=revisions[0]["known"] if revisions else None,
                             history=[r["record"] for r in revisions])
    warnings = ["FD-011","CT-037","fy25-base","h20-notice","h20-duration","h20-estimate","fy26-q1-charge",
                "h20-application","h20-license","fy26-h1-net","h20-license-q3","h20-license-fy","h20-tension"]
    state=dict(actor=actor,priorities=priorities,noticeView=notices,publicRecordDigest=manifest,
               h20Milestones=[{"id":k,"known":info[k]} for k in warnings if k in info
                              and (k!="fy25-base" or "CT-037" in info)],
               windows=_windows(info),specificOrderVerified=False,
               shipmentDecision=None,actualIntervention=None,estimatedSavings=None,
               permissions=dict(graph.DENIED))
    return dict(condition=condition,label=MODES[condition],informationDigest=sha(state),**state)


def _data():
    events,sources = filings.evidence()
    return events,sources,graph.records()


def _snapshot(on, actor, condition, material):
    public,mapped,items,known,direct=_on_file(on,*material)
    chosen = _review(actor,condition,known,direct,_basis(mapped,items))
    chronology = {**known,**{r["id"]:r["known"] for r in chosen["noticeView"]}}
    # Retrospective interventions in other conditions never enter the selected
    # view. C/D are not shifted forward for undocumented permission changes.
    cards = desk.role(actor)
    milestones = [x for x in desk.STEPS if x[1] in known]
    highlights = dict.fromkeys([key for _,key,*_ in milestones if key in mapped]+
                               [k for k in (*CONTROL,*(f"FD-{i:03}" for i in range(12,21)),"CR-020","CT-030","CT-031","CT-032","CR-022") if k in mapped])
    overlap = graph.reconcile(list(mapped.values()))
    context = [{**mapped[k],"overlap":overlap[k][0]} for k in highlights]
    calculations = filings.derive(list(public.values()))
    if "h1-net-charge" in calculations:
        calculations["h1-net-charge"]["limit"] = (
            "H20 first-half pretax net charge. The same issuer reconciles the inputs and the "
            "net figure in fy26-h1-net. This is an arithmetic cross-check.")
    record = dict(version="historical-desk/2", asOf=on, role=cards, evaluation=chosen,
                  reading=both("Review questions for an authorized holder, subject to role and lawful access.",
                               "供有權人員依職責及合法查閱範圍評估的問題。"),
                  public=items[::-1], context=sorted(context,key=lambda r:r["known"],reverse=True),
                  calculations=calculations,geography=_tables(public),transcripts=_transcripts(mapped),
                  selection=both("Priorities are selected research prompts. The first prompt is the earliest selected "
                                 "in this evidence set. Other events can matter. Verify local deadlines independently.",
                                 "優先事項為選取的研究提示。最早日期只涵蓋本資料集。其他事件也可能重要，須另查當地期限。"),
                  ecosystem=dict(ids=list(reversed(mapped)),counts=dict(Counter(x["lane"] for x in mapped.values())),
                                 overlappingGroups=len({x[0] for x in overlap.values()})),
                  sourceClocks=_clocks(mapped,items),
                  controlRecords=[k for k in CONTROL if k in mapped],
                  fleetRecords=[k for k in FLEET if k in mapped],
                  incumbentRecords=[k for k in INCUMBENT if k in mapped],
                  unknowns=desk.gaps(chronology),
                  counterevidence=retrospect.findings(items,mapped),
                  limits=both("End of the source day. Verify local receipt and deadlines separately. Where available, only the sender and addressee get the "
                              "reported direct instruction early. No order file or evidence of what management decided is supplied.",
                              "以來源日結束時為準。另查當地收件時刻與期限。只有發文與受文方可提前看到事後披露的指令。未取得個別訂單或管理層實際決定。"),
                  permissions=dict(graph.DENIED))
    return record


def view(as_of=LAST, actor="exporter", condition="A", *, since=None, _material=None):
    """One role and one condition, with optional same-role retrospective comparison."""
    need(type(actor) is str and actor in desk.ROLE and type(condition) is str and condition in MODES,
         "unknown historical view")
    on = filings.cutoff(as_of)
    data = _material or _data()
    v = _snapshot(on, actor, condition, data)
    if since is not None:
        need(filings.cutoff(since)<on, "previous date must precede new review")
        before = _snapshot(since,actor,condition,data)
        def differences(rows):
            was = set(rows(before))
            return [k for k in rows(v) if k not in was]
        v["change"] = dict(since=since,previous=before["evaluation"],
              publicAdded=differences(lambda r:(i["id"] for i in r["public"])),
              noticesAdded=differences(lambda r:(i["id"] for i in r["evaluation"]["noticeView"])),
              contextAdded=differences(lambda r:r["ecosystem"]["ids"]),
              prioritiesReopened=[k for k in desk.TRACKS if
                                  before["evaluation"]["priorities"][k]!=v["evaluation"]["priorities"][k]])
    v["digest"]=sha(v)
    return v


def matrix(as_of=LAST, *, _material=None):
    """A retrospective teaching comparison across six desks. Never an actor's feed."""
    on = filings.cutoff(as_of)
    _,mapped,items,known,direct = _on_file(on,*(_material or _data()))
    manifest = _basis(mapped,items)
    desks = {a:{c:_review(a,c,known,direct,manifest) for c in MODES} for a in desk.ROLE}
    result=dict(asOf=on,version="desk-comparison/2",retrospective=True,
                publicIds=sorted(known),desks=desks,permissions=dict(graph.DENIED))
    result["digest"]=sha(result)
    return result
