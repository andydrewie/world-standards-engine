"""Pre-commitment review. Human interpretations in JSON, evidence and gates in Lean."""

import argparse
from decimal import Decimal, ROUND_CEILING, localcontext
import json

from . import board
from .portfolio import day, require
from .records import ROOT, canonical, digest, index_unique, load
from .service import evaluate

POLICY = load(ROOT / "cases/decision/policy.json")
PROFILES = index_unique(POLICY["profiles"], "profile")
FINANCE = "cost delayDays dailyCost lowBps highBps exposure"
HEADER = "profile entity site object owner date cutoff currency records " + FINANCE
EVENT = "key state recorded ref entity site period scope object edition id"
BAD = "Check the decision fields and dates. 請核對決策欄位與日期。"
INVALID = "Check the evidence reference, date and saved record. 請核對證據來源、日期與儲存紀錄。"


def shape(value, keys):
    require(isinstance(value, dict) and set(value) == set(keys.split()), BAD)


def text(value):
    return isinstance(value, str) and 0 < len(value) <= 400 and value == value.strip() and value.isprintable()


def select(profile, cutoff):
    p = PROFILES[profile]
    eligible = [e for e in p["editions"] if e["from"] <= day(cutoff)]
    require(eligible, "No reference edition at this cutoff. 此截止日尚無可用的參考版本。")
    return {**{k: v for k, v in p.items() if k != "editions"}, **eligible[-1]}


def catalog():
    return dict(version=POLICY["version"], profiles=[select(k, "9999-12-31") for k in PROFILES])


def validate(d):
    shape(d, HEADER)
    require(all(text(d[k]) for k in ("owner", "entity", "site", "object", "profile")), BAD)
    require(d["profile"] in PROFILES and d["currency"] in ("TWD", "USD"), BAD)
    require(day(d["cutoff"]) <= day(d["date"]), "Cutoff must be on or before the decision. 截止日不得晚於決策日。")
    for key in FINANCE.split():
        maximum = 10000 if key.endswith("Bps") else 9_007_199_254_740_991
        n = d[key]
        require(n is None or type(n) is int and 0 <= n <= maximum, BAD)
    require(None in (d["lowBps"], d["highBps"]) or d["lowBps"] <= d["highBps"], BAD)
    p = select(d["profile"], d["cutoff"])
    checks = index_unique(p["checks"], "check")
    require(isinstance(d["records"], list) and len(d["records"]) <= 250, INVALID)
    for r in d["records"]:
        shape(r, EVENT)
        require(all(text(v) for v in r.values()) and r["key"] in checks, INVALID)
        day(r["recorded"])
        require(r["recorded"] <= day(r["period"]), "Evidence postdates the action. 證據日期晚於行動日。")
        require(r["state"] in ("yes", "no", "unknown", "withdrawn"), INVALID)
        original = select(d["profile"], r["edition"])
        require(r["edition"] == original["from"] and r["edition"] <= r["period"], INVALID)
        require(binding({"object": r["object"], "date": r["period"], "entity": r["entity"],
                         "site": r["site"]}, original, r["key"])["scope"] == r["scope"], INVALID)
        require(r["id"] == digest(canonical({k: v for k, v in r.items() if k != "id"})), INVALID)
    index_unique(d["records"], "record")
    return p


def binding(d, p, key):
    return dict(entity=d["entity"], site=d["site"], period=d["date"],
                scope=digest(canonical([POLICY["version"], p, d["object"], key])))


def record(body):
    shape(body, "draft key state recorded ref")
    d = body["draft"]
    p = validate(d)
    r = {k: v for k, v in body.items() if k != "draft"}
    r.update(binding(d, p, r["key"]), object=d["object"], edition=p["from"])
    r["id"] = digest(canonical(r))
    validate({**d, "records": d["records"] + [r]})
    return {"record": r}


def economics(d):
    """Whole currency units in. Exact decimal endpoints, threshold rounded upward to 6 places."""
    cost, delay, daily, low, high, loss = (d[k] for k in FINANCE.split())
    wait = 0 if delay == 0 or daily == 0 else None if None in (delay, daily) else delay * daily
    total = None if None in (cost, wait) else cost + wait
    with localcontext() as ctx:
        ctx.prec = 60

        def net(bps):
            if None in (total, loss, bps):
                return None
            return format(Decimal(loss * bps) / 10000 - total, "f")

        pct = None
        if loss and total is not None:
            pct = str((Decimal(total * 100) / loss).quantize(Decimal("0.000001"), rounding=ROUND_CEILING))
        if total == 0:
            feasibility = "no-cost"
        elif total is None or loss is None:
            feasibility = "unknown"
        else:
            feasibility = "impossible" if total > loss else "conditional"
        return dict(feasibility=feasibility, total=None if total is None else str(total), breakEvenPct=pct,
                    netLow=net(low), netHigh=net(high), attributedSavings=None)


def assess(d):
    p = validate(d)
    groups, support, rules = [], {}, []
    cutoff = d["cutoff"]
    for check in p["checks"]:
        key = check["id"]
        rows = [r for r in d["records"] if r["key"] == key]
        # All dated events reach Lean. Display only references for its latest visible day.
        groups.append(dict(id=key, **binding(d, p, key), records=[
            {k: r[k] for k in ("entity", "site", "period", "scope", "recorded", "state")} for r in rows
        ]))
        latest = max((r["recorded"] for r in rows if r["recorded"] <= cutoff), default=None)
        support[key] = dict(id=key, refs=[r["ref"] for r in rows if r["recorded"] == latest])
        rules.append(dict(id=key, interpretationId=f'decision.{p["id"]}.{key}.v1',
                          profiles=["TW"], domains=[p["domain"]], applies={"op":"fact", "key":"selected"},
                          requires={"op":"fact", "key":key}, effect="block"))
    claims, receipt, permission = board.resolve_groups(cutoff, "none", groups, support)
    facts = {k: v["state"] for k, v in claims.items()}
    wire = dict(schemaVersion="1.0.0", decisionId="Decision-" + digest(canonical([d, p])),
                profile="TW", actionDate=d["date"], knowledgeDate=cutoff, coverageGaps=[],
                proposedAlternativeId="proceed", rules=rules, alternatives=[
                    dict(id="proceed", label=p["title"][0], facts=dict(selected="yes", **facts), costs=[])
                ])
    result, execution = evaluate(wire)
    outcome = result["alternatives"][0]
    next_step = p["available"]
    if outcome["status"] == "ready-within-assessed-scope":
        next_step = ["Submit the evidence and any remaining obligations to the authorized reviewer before acting.",
                     "行動前請將證據與其他待辦義務提送有權審查者。"]
    excluded = [{k: r[k] for k in ("key", "recorded", "ref")}
                for r in d["records"] if r["recorded"] > cutoff]
    if excluded and outcome["status"] == "ready-within-assessed-scope":
        next_step = ["This is a historical result. Reassess with the later records before handoff.",
                     "此為歷史結果。提交前請納入較晚的紀錄重新評估。"]
    answer = dict(excluded=excluded, version=POLICY["version"], editionFrom=p["from"], standards=p["standards"],
                  status=outcome["status"], checks=list(claims.values()), available=next_step,
                  money=economics(d), executionAuthorized=permission, wire=wire, outcome=outcome)
    return dict(**answer, digest=digest(canonical([d, p, answer])), execution={**receipt, **execution})


def reopen(data):
    shape(data, "version example history checksum")
    require(data["version"] == POLICY["version"] and type(data["example"]) is bool
            and isinstance(data["history"], list) and 1 <= len(data["history"]) <= 50, BAD)
    require(digest(canonical({k: v for k, v in data.items() if k != "checksum"})) == data["checksum"], INVALID)
    results = []
    previous = None
    for rev in data["history"]:
        shape(rev, "draft digest")
        draft = rev["draft"]
        result = assess(draft)
        if previous is not None:
            records = previous["records"]
            require(draft["profile"] == previous["profile"] and draft["records"][:len(records)] == records, INVALID)
        previous = draft
        require(result["digest"] == rev["digest"], INVALID)
        results.append(result)
    return dict(packet=data, results=results)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("draft", help="One saved decision draft or workspace JSON")
    data = load(cli.parse_args().draft)
    if isinstance(data, dict) and "history" in data:
        result = reopen(data)["results"][-1]
    else:
        result = assess(data)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
