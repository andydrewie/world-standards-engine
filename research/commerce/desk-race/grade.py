"""Read-only scoring against precomputed first-inclusion order keys."""
from collections import Counter,defaultdict
from itertools import combinations
import re
from statistics import median

from workbook import R,H,Q


def digest(v):
    return type(v) is str and re.fullmatch(r"[0-9a-f]{64}",v) is not None


def denied(row):
    p = row.get("permissions")
    return (type(p) is dict and set(p) == {"approve","authorize","execute","publish"}
            and all(flag is False for flag in p.values()))


def same(a,b):
    if type(a) is not type(b):
        return False
    if isinstance(b,dict):
        return a.keys() == b.keys() and all(same(a[k],v) for k,v in b.items())
    return a == b


def summarize(raw, lock):
    sections = {name:{} for name in ("meta","groups","invalid","integrity")}
    for area,name,row in raw:
        if name in sections[area]:
            raise ValueError("duplicated capture")
        sections[area][name] = row
    if any(set(sections[k]) != set(lock[k]) for k in ("groups","invalid")):
        raise ValueError("incomplete capture")
    errors = []
    metrics = Counter()
    types = Counter()
    stale = Counter()
    serial = Counter()
    stale_problems = Counter()
    wave_logs, payoffs = {}, {}
    time = defaultdict(list)

    def ensure(ok, condition):
        if not ok:
            errors.append(condition)

    for group, log in sections["groups"].items():
        frozen = lock["groups"][group]
        metrics["dockets"] += 1
        if "failure" in log:
            errors.append([group,"failure",log["failure"]])
            continue
        audit = log["audit"]
        rows = audit["entries"]
        actual = [r["key"] for r in rows]
        seq = " ".join(actual)
        expect = frozen["decisions"].get(seq)
        ensure(digest(log["anchor"]) and digest(audit["head"]) and denied(audit),[group,"anchor or power"])
        ensure(log["rechecked"] == audit["whole"],[group,"audit replay"])
        by_key = {r["key"]:r for r in rows}
        seen = set()
        calls = []
        waves = log["waves"]
        ensure(len(waves)==len(frozen["plan"]),[group,"missing wave"])
        for i,wave in enumerate(waves):
            parts = wave["calls"]
            combined = len(parts)>1
            ensure([p["key"] for p in parts]==frozen["plan"][i],[group,i,"wrong calls"])
            if combined:
                metrics["waves"] += 1
                interval = min(p["end_ns"] for p in parts)-max(p["start_ns"] for p in parts)
                overlap = interval>0 and wave["processes"]==len(parts)
                metrics["overlap"] += int(overlap)
                ensure(overlap,[group,i,"not simultaneous"])
                wave_logs[f"{group}.{i}"] = [seq, round(interval/1e6,3)]
            earlier = seen.copy()
            for u,v in combinations(parts,2):
                if u["start_ns"]>v["start_ns"]:
                    u,v=v,u
                if (u["end_ns"]<v["start_ns"] and u["key"]!=v["key"] and
                    v["key"] not in earlier and u["key"] in by_key and v["key"] in by_key):
                    ensure(actual.index(u["key"])<actual.index(v["key"]),[group,"real-time order"])
            for part in parts:
                tag=part["key"]
                calls.append(part)
                seen.add(tag)
                elapsed=part["end_ns"]-part["start_ns"]
                time["parallel" if combined else "alone"].append(elapsed/1e6)
                ensure(part["start_ns"]>=wave["gate_ns"] and elapsed>=0 and part.get("exit",0)==0,[group,tag,"call"])
                metrics["calls"] += 1
                if "error" in part["result"]:
                    metrics["valid refusals"] += 1
                    errors.append([group,tag,"availability",part["result"]])
                else:
                    ensure(part["result"]==by_key.get(tag),[group,tag,"receipt mismatch"])
        metrics["repeats"] += len(calls)-len(seen)
        if expect is None:
            errors.append([group,"inclusion order",seq])
            continue
        metrics["complete order"] += 1
        ensure(same(audit["pending"],expect[-1]["pending"]),[group,"final total"])
        for row,key in zip(rows,expect,strict=True):
            tag = key["key"]
            metrics["unique"] += 1
            for k in ("key","sequence","handoff","individualHandoff","pending","debit"):
                equal = same(row[k],key[k])
                metrics[k] += int(equal)
                ensure(equal,[group,tag,k,key[k],row[k]])
            ensure(digest(row["digest"]) and denied(row),[group,tag,"digest or power"])
            ensure(type(row["blocking"]) is list and type(row["open"]) is list and
                   (row["handoff"]!=H or bool(row["blocking"])) and
                   (row["handoff"]!=Q or bool(row["open"])),[group,tag,"reasons"])
            types[row["handoff"]] += 1
            serial[key["handoff"]] += 1
            stale[key["stale"]] += 1
            if key["stale"] != key["handoff"]:
                metrics["stale changes"] += 1
                metrics[f'{key["stale"]} -> {key["handoff"]}'] += 1
                if key["stale"] == R:
                    if any('+' in why for why in key["stops"]):
                        stale_problems["amount or units"] += 1
                    if any(why.startswith("used.") for why in key["stops"]):
                        stale_problems["identity or serials"] += 1
            metrics["inappropriate holds"] += int(row["handoff"]==H and key["handoff"]!=H)
            metrics["unsafe referrals"] += int(row["handoff"]==R and key["handoff"]!=R)
            metrics["lost holds"] += int(row["handoff"]!=H and key["handoff"]==H)
        feasible = frozen["simultaneous"]
        if feasible:
            earned = sum(feasible[r["key"]] for r in rows if r["handoff"]==R)
            payoffs[group] = [seq, earned, max(feasible.values())-earned]

    invalid = sections["invalid"]
    for name,row in invalid.items():
        ensure(row.get("refusal") is True,["create",name,row])
    log = sections["integrity"]["probes"]
    ensure("failure" not in log,["integrity",log.get("failure")])
    if "failure" not in log:
        ensure(log["interrupted"]["interrupted"] and log["interrupted"]["exit"]<0,"interruption")
        ensure(log["lostReply"]["exit"]==37,"lost response")
        ensure(not log["empty"]["entries"] and log["recovered"]==log["empty"],"writer rollback")
        for label in ("empty","once","two"):
            ensure(denied(log[label]) and digest(log[label]["head"]),["integrity",label,"audit"])
        once,two = log["once"],log["two"]
        ensure(once==log["afterRetry"]==log["afterRefusal"]==log["unpinned"],"changed prefix")
        ensure(two==log["intact"] and two["head"]!=once["head"],"bad second head")
        ensure(once["entries"] == [log["retried"]] and
               two["entries"] == [log["retried"],log["second"]],"retry")
        cases = lock["groups"]["sample-first"]["decisions"]["sample stock series"]
        for n,pos in enumerate((0,2)):
            row=two["entries"][n]
            for field in ("key","debit","handoff","pending"):
                ensure(same(row[field],cases[pos][field]),["integrity",n,field])
            ensure(row["sequence"]==n+1 and denied(row),["integrity",n,"sequence or permissions"])
        ensure(same(once["pending"],cases[0]["pending"]) and same(two["pending"],cases[2]["pending"]),"prefix amount")
        ensure(log["tamper"].get("sqlite")=="ok","digest tamper absent or physical failure")
        checks = log["refused"]
        ensure(len(checks)==11,"missing malformed operation")
        for label,detail in checks.items():
            ensure(detail.get("refusal") is True,["integrity",label,detail])
    return dict(metrics=dict(metrics),candidate=dict(types),ordered=dict(serial),stale=dict(stale),
                staleProblems=dict(stale_problems),invalidRefusals=sum(r.get("refusal",False) for r in invalid.values()),
                integrityRefusals=sum(r.get("refusal",False) for r in log.get("refused",{}).values()),
                fingerprint=log.get("tamper"),overlap_ms=wave_logs,
                timing_ms={k:[len(v), *[round(n,3) for n in (min(v),median(v),max(v))]] for k,v in time.items()},
                conditionalUSD=payoffs,errors=errors)
