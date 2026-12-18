"""Independent reading of the sealed cases, separate from candidate routing."""
from collections import Counter, defaultdict
from copy import deepcopy
from csv import DictWriter
from io import StringIO

from checklist import review
from design import canonical

TOPICS = ["purchaser", "remote", "other"]


def surface(data, view):
    d = deepcopy(data)
    r = d["roles"]
    day = r["merchant"]["asOf"]
    on = r["merchant"]["actionDate"]
    for field in ("fields", "reviews"):
        r[field] = sorted([a for a in r[field] if a["known"] <= day], key=lambda a:a["id"])
    info = [r]
    if view == "share":
        info.append(d["allocation"]["shareBps"])
    if view in ("allocation", "visible"):
        info.append(d["allocation"])
    if view == "visible":
        opinions = [a for a in d["opinions"] if
                    a["known"] <= day and a["access"] == "review" and a["from"] <= on]
        info.append(sorted(opinions, key=lambda a:a["id"]))
    return canonical(info)


def classes(cases):
    results = {}
    for view in ("roles", "share", "allocation", "visible"):
        sets = defaultdict(list)
        for x in cases:
            sets[surface(x["data"], view)].append(x["expected"])
        results[view] = dict(observations=len(sets),
                             ceiling=sum(max(Counter(g).values()) for g in sets.values()))
    return results


def csv_bytes(cases):
    rows = []
    for item in cases:
        packet = item["data"]
        sheet = review(packet)
        roles = packet["roles"]["merchant"]
        row = dict(case=item["id"], asOf=roles["asOf"], action=roles["actionDate"],
                   totalTPP=roles["regulatory"]["aggregateTPP"], allocationBps=packet["allocation"]["shareBps"],
                   fieldCount=sheet["knownFields"], lastFactOrPublication=sheet["latestFieldOrRule"],
                   roleDisposition=sheet["role"])
        for topic in TOPICS:
            detail = sheet["checks"][topic]
            row.update({topic+"_"+key: detail[key] for key in ("affirmative", "negative", "inquiries", "state")})
        row["outerDisposition"] = sheet["handoff"]
        rows.append(row)
    result = StringIO()
    w = DictWriter(result, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return result.getvalue().encode()
