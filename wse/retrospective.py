"""Day-end reconstructions. Only the two pinned Lean programs resolve and score gates."""
import argparse
from copy import deepcopy
from fractions import Fraction
import json
import re

from . import board
from .portfolio import require, day, PROOFS
from .records import ROOT, canonical, digest, index_unique, load
from .service import evaluate

BASE = ROOT / "research/replay"
MODEL = "retrospective/1.0"
LOSS = 2_596_046 * 1000  # TSMC Q3 2018 consolidated Note 38, TWD thousands


def _amount(n):
    if n is None:
        return None
    require(type(n) in (int, str) and re.fullmatch(r"[0-9]{1,22}(?:\.[0-9]{1,18})?", str(n)),
            "Supply one nonnegative amount as an integer or decimal string")
    return Fraction(n)


def _calc(f, *values):
    return None if None in values else f(*values)


def _exact(**fields):
    return {k: str(x) if isinstance(x, Fraction) else x for k, x in fields.items()}


def economics(loss, low, high, cost, currency="TWD"):
    """One horizon and currency. Shares describe incremental prevention vs existing controls."""
    require(currency in ("TWD", "USD"), "One currency required")
    base, lo, hi, spend = map(_amount, (loss, low, high, cost))
    require(all(v is None or v <= 1 for v in (lo, hi)) and
            (None in (lo, hi) or lo <= hi), "Unordered shares or share above one")
    a, b = (_calc(lambda x, y: x*y, base, s) for s in (lo, hi))
    return _exact(currency=currency, grossLow=a, grossHigh=b,
                  netLow=_calc(lambda x, y: x-y, a, spend),
                  netHigh=_calc(lambda x, y: x-y, b, spend),
                  breakEven=spend/base if base and spend is not None else None, wseSavings=None)


def power(base_mwh, base_factor, next_mwh, next_factor, contract_mwh=None):
    """Annual attribution on a fixed purchase boundary, tCO2e/MWh. No contract subtraction."""
    q, f, r, g, volume = map(_amount, (base_mwh, base_factor, next_mwh, next_factor, contract_mwh))
    before, after = _calc(lambda a, b: a*b, q, f), _calc(lambda a, b: a*b, r, g)
    return _exact(before=before, after=after, contractMWh=volume, physicalAvoided=None,
                  change=after/before-1 if before and after is not None else None,
                  requiredCut=1-q/r if r and q and f else None,
                  flatFactor=before/r if r and before is not None else None)


def read_pinned(path):
    from .records import decode_json
    raw = path.read_bytes()
    require(digest(raw)==load(BASE/"pins.json").get(str(path.relative_to(ROOT))),
            "Recheck historical source before use: "+path.name)
    return decode_json(raw)


def incidents():
    rows = []
    for name in ("labor", "env", "rights", "banks"):
        for x in read_pinned(board.RESEARCH/"incidents"/(name+".json")):
            rows.append(dict(x, available="2026-12-12" if x["id"]=="bank-ctbc-2026" else x["publication"] or "2026-12-12",
                             revoked=x.get("reversal")=="原處分撤銷", wseSavings=None))
    return index_unique(rows, "disposition")


def cases():
    from .replay_cases import assemble
    return index_unique(assemble(incidents()), "reconstruction")


def _binding(case, row):
    # Fixed case reference date, never the observation date. Scope travels with the observation.
    return dict(entity=row["actor"], site=case["id"], period=case["cutoff"], scope=row["scope"])


def replay(case, cutoff):
    case = deepcopy(case)
    day(cutoff)
    visible = []
    for r in case["records"]:
        if r["known"] is None or day(r["known"]) > cutoff:
            continue
        require(r["event"] is None or day(r["event"]) <= r["known"], "Future event as observation")
        require(r["state"] in ("yes","no","unknown","withdrawn","conflict") and
                r["kind"] in ("action","outcome","signal","correction") and r["source"],
                "Unknown observation or evidence state")
        visible.append(r)
    visible.sort(key=lambda r: (r["known"],r["id"]))
    index_unique(visible,"dated record")
    policy = {k:case[k] for k in ("id","actor","scope","cutoff","domain","options","questions","title","company")}
    keys = sorted(case["questions"])
    require(all(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", k) for k in keys), "Reserved or invalid key")
    require(all(r["key"] in keys for r in visible), "Unmapped assertion")
    groups, support = [], {}
    for key in keys:
        records = [r for r in visible if r["key"] == key]
        expected = _binding(case,case)
        groups.append(dict(id=key, **expected, records=[
            dict(**_binding(case,r), recorded=r["known"], state=r["state"]) for r in records]))
        # Presentation references only. The Lean resolver selects and checks the stream.
        current = max((r["known"] for r in records), default=None)
        support[key] = dict(expected=expected, ids=[r["id"] for r in records],
                            currentIds=[r["id"] for r in records if r["known"]==current])
    claims, receipt, permission = board.resolve_groups(cutoff,"none",groups,support)
    options = index_unique(case["options"], "review path")
    require(all(set(o)=={"requires","label","id"} and o["requires"] and set(o["requires"]) <= set(keys) for o in options.values()),
            "Every review path needs explicit questions")
    rules = [dict(id=k, interpretationId="replay."+case["id"]+"."+k+".v1",
                  profiles=["TW"], domains=[case["domain"]], applies={"op":"fact","key":"use."+k},
                  requires={"op":"fact","key":k}, effect="block") for k in keys]
    alts = []
    for key, o in options.items():
        facts = {k:v["state"] for k,v in claims.items()}
        facts.update({"use."+k: "yes" if k in o["requires"] else "no" for k in keys})
        alts.append(dict(id=key, label=o["label"][0], facts=facts, costs=[]))
    identity = digest(canonical([MODEL, policy, cutoff, visible, rules, alts]))
    wire = dict(schemaVersion="1.0.0", decisionId="Replay-"+identity, profile="TW",
                actionDate=case["cutoff"], knowledgeDate=cutoff, coverageGaps=[],
                proposedAlternativeId=alts[0]["id"], rules=rules, alternatives=alts)
    result, execution = evaluate(wire)
    rows = index_unique(result["alternatives"],"assessed path")
    require(rows.keys()==options.keys(), "Path identity drift")
    return dict(model=MODEL, policy=policy, cutoff=cutoff, visible=visible, claims=claims,
                alternatives=[{**rows[k],**o} for k,o in options.items()],
                historicalPrediction=False, executionAuthorized=permission, wseSavings=None,
                wire=wire, execution={**execution,**receipt},
                properties=PROOFS+["Wse.BoardProofs."+name for name in board.CLAIMS])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    tools = p.add_subparsers(required=True, dest="mode")
    at = tools.add_parser("at")
    at.add_argument("case")
    at.add_argument("cutoff", nargs="?")
    for name, fields in [("cost", ["loss","low","high","cost"]),
                         ("power", ["base_mwh","base_factor","next_mwh","next_factor"])]:
        sub = tools.add_parser(name)
        for field in fields:
            sub.add_argument(field, type=lambda v: None if v=="?" else v)
        if name=="cost":
            sub.add_argument("--currency",default="TWD")
        else:
            sub.add_argument("--contract-mwh")
    args = vars(p.parse_args())
    mode = args.pop("mode")
    if mode=="at":
        c = cases()[args["case"]]
        out = replay(c,args["cutoff"] or c["cutoff"])
    else:
        out = {"assumptions":args,"result":(economics if mode=="cost" else power)(**args)}
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__=="__main__":
    main()
