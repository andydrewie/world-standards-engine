"""Conventional, same-information checklist prepared from the written policy.

Only the original merchant clearance is stipulated. No WSE imports, expected
labels, old or new responses, opinion generator or stored answer table.
"""
from hashlib import sha256
import json


def sha(obj):
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return sha256(raw.encode("utf8")).hexdigest()


def rank(rows):
    if any(s in {"B", "X"} for s in rows):
        return "hold-proposal"
    if "O" in rows:
        return "seek-evidence"
    return "human-review"


def role_tab(day, fields, checks):
    # The ten role claims remain fixed except a re-documented site or a
    # corroborating row. Identity and initial merchant support are given.
    result = []
    for f in fields:
        answers = [x for x in checks if x["target"] == f["id"] and x["from"] <= day <= x["through"]]
        current = [x for x in answers if x["binding"] == sha(f) and x["known"] >= f["known"]]
        if any(x["result"] == "stop" for x in current):
            outcome = "B"
        elif (not f["from"] <= day <= f["through"] or len(current) < len(answers)
              or any(x["result"] == "question" for x in current)
              or not any(x["result"] == "clear" and x["origin"] != f["origin"] for x in current)):
            outcome = "O"
        else:
            outcome = "S"
        result.append(outcome)
    if len(set(x["field"] for x in fields)) != 10:
        result.append("O")
    return result


def review(item):
    role = item["roles"]
    trade = role["merchant"]
    cutoff, event = trade["asOf"], trade["actionDate"]
    facts = sorted([z for z in role["fields"] if z["known"] <= cutoff], key=lambda r:r["id"])
    checks = [z for z in role["reviews"] if z["known"] <= cutoff]
    old = role_tab(event, facts, checks)
    old_origins = {x["origin"] for x in facts + checks}
    latest = max(["2026-11-19"] + [x["known"] for x in facts])
    capacity = item["allocation"]
    characteristics = trade["regulatory"]
    authority = (
        "2026-11-19" <= cutoff <= event <= "2026-12-15" and
        capacity["periodFrom"] <= event <= capacity["periodThrough"] and
        characteristics["subjectEAR"] is True and characteristics["eccn"] == "3A090.a" and
        characteristics["dataCenter"] is True)
    bound = sha({"allocation":capacity, "actionDate":event, "entities":trade["entities"],
                 "fields":facts, "terms":trade["proposal"], "regulatory":characteristics,
                 "version":item["version"]})
    tab = {}
    for t in ("purchaser", "remote", "other"):
        positives = exclusions = reasons = 0
        for v in item["opinions"]:
            if (v["topic"] != t or v["access"] != "review" or v["known"] > cutoff or v["from"] > event):
                continue
            if v["through"] < event:
                reasons += int(v["finding"] != "excluded")
                continue
            independent = (v["reviewer"] == "export-counsel" and v["origin"] not in old_origins
                           and len({v["origin"], v["source"], capacity["source"]}) == 3)
            ready = authority and independent and v["known"] >= latest and v["binding"] == bound
            if not ready or v["finding"] == "uncertain":
                reasons += 1
            elif v["finding"] == "covered":
                positives += 1
            elif t == "remote" and capacity["shareBps"] is None:
                reasons += 1
            else:
                exclusions += 1
        if positives:
            code = "X" if exclusions else "B"
        else:
            code = "S" if exclusions and not reasons else "O"
        tab[t] = dict(affirmative=positives, negative=exclusions, inquiries=reasons, state=code)
    new = "".join(x["state"] for x in tab.values())
    return dict(knownFields=len(facts), latestFieldOrRule=latest, binding=bound, checks=tab,
                states=new, role=rank(old), handoff=rank(old+list(new)))
