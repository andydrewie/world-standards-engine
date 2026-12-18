"""Mechanical days, policy controls and economic thresholds for a constructed population."""
from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from datetime import date
from fractions import Fraction as F
from pathlib import Path
import json

from wse.commerce import ledger, intervention as trial, scenarios as s
from wse.commerce.wire import need, sha

HERE = Path(__file__).resolve().parent
UNSAFE = ("receipt", "equal", "unreported", "withdrawal", "tenant")
CLEAR = ("clerical", "clean", "missing", "circular")
FAMILIES = {
    "custody": ("recipient", "serial", "site"),
    "user": ("user", "beneficiary", "use"),
    "commercial": ("buyer", "billedTo", "beneficialOwner", "owner", "operator"),
    "clearance": ("permission", "restriction"),
    "signal": ("watch","alert","operating"),
    "valuation": (),
}
HOLD, SEEK, REFER = "hold-proposal", "seek-evidence", "human-review"


def score(history):
    opportunity = history["through"]
    on = date.fromisoformat(opportunity)
    by_day = history["byDay"]
    first = {}
    changed, previous = [], None
    for d, item in by_day.items():
        first.setdefault(item["handoff"], d)
        if previous != item:
            changed.append(dict(on=d, **item))
        previous = item
    eligible = next((d for d,v in by_day.items() if d >= opportunity and v["handoff"] == REFER),None)
    delay = sum(d >= opportunity and (not eligible or d < eligible) for d in by_day)
    return dict(first=first, movements=changed, decision=by_day[opportunity]["handoff"],
                firstReadyOnOrAfter=eligible, delayDays=delay, censored=not eligible,
                daysBeforeExpiry=(on - date.fromisoformat(first[HOLD])).days if HOLD in first else None)


def summarize(v):
    r = v["report"]
    return {"handoff": r["handoff"], "stops": r["blocking"], "gaps": r["open"],
            "exposureMinor": r["exposureMinor"], "visible": len(r["visible"])}


def admission():
    accepted, outcomes, roots, excluded = 0, {}, [], 0
    for name in s.SCENES:
        start, end, threshold = s.SCENES[name][:3]
        days = s.dates(start, end)
        book = s.synthetic(name)
        outcomes[name] = {}
        for actor in trial.ACTORS:
            counts = {cond: {"through":threshold, "byDay":{}} for cond in trial.CONDITIONS}
            for d in days:
                obs = s.experiment(name,d,actor)
                roots.append(obs["digest"])
                for cond, v in obs["options"].items():
                    need(v["matched"] and not any(v["report"]["permissions"].values()), "unsafe result")
                    # An independent filter reads only legal grant metadata, ignoring the
                    # actual results and the order of row delivery. Check forbiddances.
                    grants = {e["id"] for e in book["entries"] if e["issued"] <= d
                              and (not e["withdrawn"] or e["withdrawn"] > d)
                              and any(g["purpose"]=="commitment-review" and g["reader"] in (actor,"all")
                                      and g["available"] <= d <= g["until"] and g["arrived"] <= d
                                      and (not g["revoked"] or g["revoked"] > d)
                                      and (g["channel"]=="public" or cond=="D"
                                           or (cond=="C" and g["channel"] in ("local","shared"))
                                           or (cond=="A" and g["channel"]=="local"))
                                      for g in e["grants"])}
                    rights = {ev["id"] for ev in v["admission"]["deliveries"]}
                    need(grants == rights and set(v["report"]["visible"]) <= grants, "ungranted data")
                    need(all(o["known"]<=d and (o["revoked"] or d)<=d for o in v["report"]["events"]),
                         "later observation")
                    accepted += 1
                    excluded += len(book["entries"])-len(grants)
                    counts[cond]["byDay"][d] = summarize(v)
            outcomes[name][actor] = {key:score(days) for key,days in counts.items()}
    return dict(matchedCells=accepted, excludedRows=excluded, digest=sha(roots),
                unit="One scene × cutoff × role × evidence access. Method pair evaluated on the identical view.",
                scenes=outcomes)


def opportunity(complete):
    totals = {}
    for cond in trial.CONDITIONS:
        def row(k):
            return complete["scenes"][k]["exporter"][cond]
        adverse = Counter(row(k)["decision"] for k in UNSAFE)
        legitimate = Counter(row(k)["decision"] for k in CLEAR)
        totals[cond] = {
            "adverse":dict(adverse), "legitimate":dict(legitimate),
            "missedAgainstHiddenRisk":[k for k in UNSAFE if row(k)["decision"] == REFER],
            "falseAlarmsAgainstHiddenTruth":[k for k in CLEAR if row(k)["decision"] == HOLD],
            "legitimateUnreadyDaysAtLeast":sum(row(k)["delayDays"] for k in CLEAR),
            "censoredLegitimate":[k for k in CLEAR if row(k)["censored"]],
        }
        need(row("clean")==row("unreported"), "unseen truth leaked into a result")
    return totals


def compare_families():
    results, measured = {}, 0
    for name, params in s.SCENES.items():
        d=params[2]
        by_case={}
        book=s.synthetic(name)
        for condition in trial.CONDITIONS:
            p,_=ledger.project(book,sha(book),d,"exporter",condition)
            def issue(packet):
                result = trial.assess(packet,d,"exporter",condition)
                return (result["handoff"], result["blocking"], result["open"])
            base = issue(p)
            for key, group in FAMILIES.items():
                ablated = deepcopy(p)
                ablated["events"] = [r for r in p["events"] if r["key"] not in group]
                if key == "valuation":
                    ablated["recoverableMinor"]=None
                fewer = issue(ablated)
                measured += 1
                if base != fewer:
                    by_case[condition + "." + key]=dict(original=base,without=fewer)
        results[name]=by_case
    def metrics(trials):
        return dict(differentIssues=sum(r["original"][1:] != r["without"][1:] for r in trials),
                    differentHandoffs=sum(r["original"][0] != r["without"][0] for r in trials))
    by_group = {g: metrics([out for changes in results.values() for tag,out in changes.items()
                            if tag.split(".")[1]==g]) for g in FAMILIES}
    return dict(removals=measured, perGroup=measured//len(FAMILIES), byGroup=by_group, changed=results)


def ratio(x):
    return str(x.numerator)+"/"+str(x.denominator) if x is not None else None


def economics(*, fee, downside, effectiveness_bps, false_bps, days, per_day, preserved_bps, access_bps):
    """USD cents. All else equal. Existing process preserves some upside provisionally.

    p * q * (1-r) * s * D - (1-p) * q * f * t * h - c
    where f is conditional on a legitimate funded search being timely.
    """
    for v in (fee,downside,days,per_day):
        need(type(v) is int and v>=0,"negative or fractional cost")
    for v in (effectiveness_bps,false_bps,preserved_bps,access_bps):
        need(type(v) is int and 0<=v<=10000,"invalid probability")
    q, r, f, s0 = [F(x,10000) for x in (access_bps,preserved_bps,false_bps,effectiveness_bps)]
    upside = q*(1-r)*s0*downside
    penalty = q*f*days*per_day
    break_even = (fee+penalty)/(upside+penalty) if upside+penalty else None
    # A necessary joint saving probability even if there were no erroneous holds.
    joint = F(fee,downside) if downside else None
    return dict(benefitIfAdverseMinor=ratio(upside),costIfLegitimateMinor=ratio(penalty),
                requiredPrevalence=ratio(break_even), necessaryEffectiveRescueRate=ratio(joint),
                canBePositive=bool(upside>fee),
                expectedChangeAtOnePctMinor=ratio(F(1,100)*upside-F(99,100)*penalty-fee))


def thresholds():
    assumptions=dict(fee=23000,downside=10_000_000,effectiveness_bps=5000,false_bps=100,
                     days=2,per_day=200000,preserved_bps=0,access_bps=8000)
    rows=[]
    for cost in (15000,23000,100000):
        for responsiveness in (0,2000,8000,10000):
            for preserved in (0,5000,10000):
                for false in (0,100,500):
                    cfg={**assumptions,"fee":cost,"access_bps":responsiveness,
                         "preserved_bps":preserved,"false_bps":false}
                    rows.append(dict(assumed=cfg,derived=economics(**cfg)))
    return {"reference":dict(assumed=assumptions,derived=economics(**assumptions)),
            "denominator":len(rows),"neverPositive":sum(not r["derived"]["canBePositive"] for r in rows),
            "gridHash":sha(rows)}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    need(s.manifest()==json.loads(s.PIN.read_text()),"unreviewed scenarios")
    full=admission()
    report = {"version":"timed-comparison/1", "opportunity":opportunity(full),
              "thresholds":thresholds(), "families":compare_families(), "daily":full}
    out=HERE/"observations.json"
    data=json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2)+"\n"
    if args.check:
        need(out.read_text()==data,"observation disagreement")
    else:
        with out.open("x") as w:w.write(data)
    print(json.dumps({**{k:report[k] for k in ("opportunity","thresholds")},
                      "cells":full["matchedCells"], "excluded":full["excludedRows"],
                      "removals":report["families"]["byGroup"]},indent=2))


if __name__=="__main__":
    main()
