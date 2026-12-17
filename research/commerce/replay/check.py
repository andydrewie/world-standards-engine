"""Every event boundary, every desk. Counts refer to role-by-access views of dated facts."""
from __future__ import annotations

from datetime import date, timedelta
import json
import sys
from pathlib import Path
from collections import Counter

from wse.commerce import desk, ecosystem as graph, history as h
from wse.commerce.wire import need, sha


def audit():
    data=h._data()
    rows,sources,edges=data
    dates={e["publicOn"] for e in rows}
    dates.update(e["known"] for e in edges)
    dates.update(e["eventDate"] for e in rows if e["id"] in desk.DIRECT)
    dates.update((h.FIRST,h.LAST))
    dates.update((date.fromisoformat(d)-timedelta(1)).isoformat() for d in sorted(dates))
    views, snapshots, previous = Counter(),[], set()
    last_keys,last_manifest = None,None
    for when in sorted(dates):
        visible={e["id"] for e in edges if e["known"]<=when}
        public={e["id"] for e in rows if e["publicOn"]<=when}
        g=graph.index(when,rows=edges)
        need(visible=={e["id"] for e in g["links"]},"missing or anticipatory ecosystem link")
        need(visible=={k for group in g["overlapGroups"].values() for k in group},"hidden evidence in lineage")
        need(previous<=visible,"retrospective entry loss")
        previous=visible
        views["graphDays"]+=1
        if when < h.FIRST:
            continue
        mat=h.matrix(when,_material=data)
        need(set(mat["publicIds"])==public | visible,"wrong historical record")
        views["reviewDays"]+=1
        public_digest=mat["desks"]["observer"]["B"]["publicRecordDigest"]
        if last_keys is not None:
            change=last_keys!=mat["publicIds"]
            need(change==(public_digest!=last_manifest),"public receipt digest drift")
            if change:
                views["newPublicDays"]+=1
        last_keys,last_manifest=mat["publicIds"],public_digest
        for a in desk.ROLE:
            r=mat["desks"][a]
            need(len({r[v]["informationDigest"] for v in "ACD"})==1,"invented cooperative receipt")
            for mode,report in r.items():
                need(report["publicRecordDigest"]==public_digest,"incorrect public basis")
                expected = {e["id"]:e["eventDate"] for e in rows if e["id"] in desk.DIRECT
                            and e["eventDate"]<=when and mode!="B" and a in ("regulator","exporter")}
                actual={r["id"]:r["known"] for r in report["noticeView"]}
                need(expected==actual,"incorrect recipient or day")
                known=visible|public|set(expected)
                for item in report["priorities"].values():
                    need(set(item["history"])<=known,"look-ahead")
                    need(not item["latest"] or item["latest"]["known"]<=when,"future priority")
                need(report["estimatedSavings"] is report["shipmentDecision"] is None,
                     "attributing an actual outcome")
                need(not any(report["permissions"].values()),"authority leak")
                views["views"]+=1
        r=h.view(when,"observer","B",_material=data)
        need({e["id"] for e in r["public"]}==public,"incorrect date filter")
        need(all(doc["known"]<=when for e in r["public"] for doc in e["references"]), "source leakage")
        need(all(val["knownFrom"]<=when for val in r["calculations"].values()),"estimation leakage")
        need(all(val["known"]<=when and set(val["records"])<=public and
                 (not val["matchedBy"] or val["matchedBy"] in public) for val in r["geography"]),"geography leakage")
        need(all(x["publicBy"]<=when and set(x["sources"])<=public|visible and x["avoidedLossMinor"] is None
                 for x in r["counterevidence"]),"early or ungrounded interpretation")
        need(all(r["state"]=="open" and not r["evidenceForLot"] for r in r["unknowns"]),"lot inferred")
        snapshots.append([when,mat["digest"],r["digest"],g["digest"]])
    e=graph.index(h.LAST,rows=edges)
    return dict(denominators=views,groupSummary=e["counts"],partiesAndLabels=len(e["nodes"]),
                events=len(rows),edition="explicit-receipt/8",resultDigest=sha(snapshots),
                controls=dict(execution=0,structuralDateExceptions=0,identifiedOrders=0,
                              timingAdvantageImputedToSoftware=False,avoidedLoss=None))


if __name__=="__main__":
    answer = audit()
    path = Path(__file__).with_name("current.json")
    encoded = json.dumps(answer,sort_keys=True,indent=2)+"\n"
    if sys.argv[1:]==["--check"]:
        need(path.read_text()==encoded,"historical replay changed")
    else:
        need(not sys.argv[1:],"bad option")
        with path.open("x") as file:
            file.write(encoded)
    print(encoded,end="")
