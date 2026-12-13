"""Pre-commitment review. Human interpretations in JSON, evidence and gates in Lean."""

import argparse
from decimal import Decimal, ROUND_CEILING, localcontext
import json

from . import board, buyer
from .portfolio import day
from .records import ROOT, canonical, digest, index_unique, load
from .review_errors import message, require
from .service import evaluate

POLICY = load(ROOT / "cases/decision/policy.json")
PROFILES = index_unique([*POLICY["profiles"], load(ROOT / "cases/decision/buyer.json")], "profile")
PACKET_VERSION = "decision-history/2"
QUANTITIES = {"boundary":"coveredKwh", "power":"qualifiedKwh"}
FINANCE = "cost delayDays dailyCost lowBps highBps exposure"
HEADER = "profile entity site object owner date cutoff currency records " + FINANCE
EVENT = "key state recorded ref entity site period scope object edition id"
BAD = ("Check the decision fields and dates.", "請核對決策欄位與日期。")
CORRUPT_HISTORY = ("Could not verify the revision history. Reopen a trusted copy of the complete file.",
                   "無法核對修訂歷程。請重新開啟可信的完整備份。")
INVALID = ("Check the evidence reference, date and saved record.", "請核對證據來源、日期與儲存紀錄。")


def shape(value, keys):
    require(isinstance(value, dict) and set(value) == set(keys.split()), BAD)


def text(value):
    return isinstance(value, str) and 0 < len(value) <= 400 and value == value.strip() and value.isprintable()


def select(profile, cutoff):
    p = PROFILES[profile]
    eligible = [e for e in p["editions"] if e["from"] <= day(cutoff)]
    require(eligible, ("No reference edition at this cutoff.", "此截止日尚無可用的參考版本。"))
    return {**{k: v for k, v in p.items() if k != "editions"}, **eligible[-1]}


def catalog():
    return dict(version=POLICY["version"], packetVersion=PACKET_VERSION,
                profiles=[select(k, "9999-12-31") for k in PROFILES])


def validate(d):
    customer = isinstance(d, dict) and d.get("profile") == "buyer"
    shape(d, HEADER + (" energy bid" if customer else ""))
    if customer:
        require(all(d[k] is None for k in FINANCE.split()), buyer.BAD)
        buyer.validate(d)
    require(all(text(d[k]) for k in ("owner", "entity", "site", "object", "profile")), BAD)
    require(d["profile"] in PROFILES and d["currency"] in ("TWD", "USD"), BAD)
    require(day(d["cutoff"]) <= day(d["date"]), ("Cutoff must be on or before the decision.", "截止日不得晚於決策日。"))
    for key in FINANCE.split():
        maximum = 10000 if key.endswith("Bps") else 9_007_199_254_740_991
        n = d[key]
        require(n is None or type(n) is int and 0 <= n <= maximum, BAD)
    require(None in (d["lowBps"], d["highBps"]) or d["lowBps"] <= d["highBps"], BAD)
    p = select(d["profile"], d["cutoff"])
    checks = index_unique(p["checks"], "check")
    require(isinstance(d["records"], list) and len(d["records"]) <= 250, INVALID)
    for r in d["records"]:
        shape(r, EVENT + (" quantity" if customer else ""))
        require(all(text(r[k]) for k in EVENT.split()) and r["key"] in checks, INVALID)
        if customer:
            buyer.integer(r["quantity"])
            require(r["key"] in QUANTITIES or r["quantity"] is None, INVALID)
        day(r["recorded"])
        require(r["recorded"] <= day(r["period"]), ("Evidence postdates the action.", "證據日期晚於行動日。"))
        require(r["state"] in ("yes", "no", "unknown", "withdrawn"), INVALID)
        original = select(d["profile"], r["edition"])
        require(r["edition"] == original["from"] and r["edition"] <= r["period"], INVALID)
        require(scope_id(original, r["object"], r["key"], r.get("quantity")) == r["scope"], INVALID)
        require(r["id"] == digest(canonical({k: v for k, v in r.items() if k != "id"})), INVALID)
    index_unique(d["records"], "record")
    return p


def scope_id(p, item, key, quantity):
    parts = [POLICY["version"], p, item, key]
    if p["id"] == "buyer" and key in QUANTITIES:
        parts.extend([QUANTITIES[key], quantity])
    return digest(canonical(parts))


def quantity(d, key):
    return d["energy"][QUANTITIES[key]] if d["profile"] == "buyer" and key in QUANTITIES else None


def binding(d, p, key):
    return dict(entity=d["entity"], site=d["site"], period=d["date"],
                scope=scope_id(p, d["object"], key, quantity(d, key)))


def record(body):
    shape(body, "draft key state recorded ref")
    d = body["draft"]
    p = validate(d)
    r = {k: v for k, v in body.items() if k != "draft"}
    require(text(r["key"]), INVALID)
    if p["id"] == "buyer":
        r["quantity"] = quantity(d, r["key"])
        if r["key"] in QUANTITIES and r["state"] == "yes":
            require(r["quantity"] is not None, ("Enter the electricity figure first.", "請先輸入對應的用電量。"))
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
    if p["id"] == "buyer":
        # Derived arithmetic is independent of the source attestations. Each must pass.
        balance = buyer.energy_balance(d["energy"])
        state = {"matched":"yes", "shortfall":"no", "unknown":"unknown"}[balance["fit"]]
        claims["balance"] = dict(id="balance", state=state, fit="missing" if state=="unknown" else "matched", refs=[])
        rules.append(dict(id="balance", interpretationId="decision.buyer.balance.v1",
                          profiles=["TW"], domains=[p["domain"]], applies={"op":"fact", "key":"selected"},
                          requires={"op":"fact", "key":"balance"}, effect="block"))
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
    if p["id"] == "buyer":
        answer.update(**buyer.impact(d, claims, balance), model=p["model"])
    return dict(**answer, digest=digest(canonical([d, p, answer])), execution={**receipt, **execution})


def _revision(example, legacy, previous, assessment):
    # The native digest already commits to the draft, selected policy and assessment.
    return digest(canonical([PACKET_VERSION, POLICY["version"], example, legacy, previous, assessment]))


def linked(entries, example, legacy=None):
    """Serialize evaluated draft/digest pairs. Always use reopen to verify incoming files."""
    data = dict(version=PACKET_VERSION, policy=POLICY["version"], example=example,
                legacy=legacy, history=[], head=None)
    for row in entries:
        shape(row, "draft digest")
        current = _revision(example, legacy, data["head"], row["digest"])
        data["history"].append(dict(**row, previous=data["head"], revision=current))
        data["head"] = current
    return dict(**data, checksum=digest(canonical(data)))


def _history_integrity(data):
    """Check the archive format separately from the native policy and assessments."""
    current = isinstance(data, dict) and data.get("version") == PACKET_VERSION
    shape(data, "version example history checksum" + (" policy legacy head" if current else ""))
    require((data["policy"] if current else data["version"]) == POLICY["version"]
            and type(data["example"]) is bool and isinstance(data["history"], list)
            and 1 <= len(data["history"]) <= 50, BAD)
    require(digest(canonical({k: v for k, v in data.items() if k != "checksum"})) == data["checksum"], CORRUPT_HISTORY)
    rows = data["history"]
    for row in rows:
        shape(row, "draft digest" + (" previous revision" if current else ""))
    if not current:
        return dict(mode="legacy-unlinked", legacyCount=len(rows), authenticated=False, head=None)

    legacy = data["legacy"]
    if legacy is not None:
        shape(legacy, "count checksum")
        count = legacy["count"]
        require(type(count) is int and 1 <= count <= len(rows), CORRUPT_HISTORY)
        # Migration cannot establish that the source history was complete. Preserve
        # the prefix exactly so its old checksum can be checked independently.
        prefix = [dict(draft=r["draft"], digest=r["digest"]) for r in rows[:count]]
        source = dict(version=data["policy"], example=data["example"], history=prefix)
        require(digest(canonical(source)) == legacy["checksum"], CORRUPT_HISTORY)
    previous = None
    for row in rows:
        require(row["previous"] == previous, CORRUPT_HISTORY)
        previous = _revision(data["example"], legacy, previous, row["digest"])
        require(row["revision"] == previous, CORRUPT_HISTORY)
    require(data["head"] == previous, CORRUPT_HISTORY)
    return dict(mode="linked-from-legacy" if legacy else "linked",
                legacyCount=legacy["count"] if legacy else 0, authenticated=False, head=previous)


def reopen(data):
    integrity = _history_integrity(data)
    results = []
    previous = None
    for rev in data["history"]:
        draft = rev["draft"]
        result = assess(draft)
        if previous is not None:
            records = previous["records"]
            require(draft["profile"] == previous["profile"] and draft["records"][:len(records)] == records, INVALID)
        previous = draft
        require(result["digest"] == rev["digest"], INVALID)
        results.append(result)
    return dict(packet=data, results=results, historyIntegrity=integrity)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("draft", help="One saved decision draft or workspace JSON")
    try:
        data = load(cli.parse_args().draft)
        if isinstance(data, dict) and "history" in data:
            record = reopen(data)
            result = dict(record["results"][-1], historyIntegrity=record["historyIntegrity"])
        else:
            result = assess(data)
    except (ValueError, OSError, KeyError, TypeError, OverflowError, RecursionError) as error:
        cli.error(" / ".join(message(error)))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
