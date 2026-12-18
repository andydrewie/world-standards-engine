"""End-of-day review economics for an invented order. No execution or real transaction inputs."""
from __future__ import annotations

import argparse
from datetime import date
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

from . import intervention, ledger, scenarios
from .wire import clean, day, integer, need, sha

VERSION = "amendment-window/1"
SETTINGS = Path(__file__).resolve().parents[2] / "research/commerce/option/assumptions.json"
SETTINGS_HASH = "136c9ec804566cce0cfaa3206d20a4a9d64f7c6980e0e9f3c634a7d14c8a918f"
JOURNAL_HASH = "9cd663d1b6a3aed90eb93da92aba5d985262ebd093244f664ceb928752a49e35"
LIMITS = {
    "en": [
        "Fictional stress in USD cents. Nothing establishes an actual price, avoided loss or amendment.",
        "The deadline permits a request only. Independent advice, valid terms, consent and effective action are required.",
        "The effective-change and legitimate-delay branches are alternatives. Do not add them.",
        "A competent reviewer and the software use the same admitted file. Faster access has no demonstrated software premium.",
    ],
    "zh": [
        "虛構壓力測試，以美分計。無法據此認定實際價格、避免的損失或已達成的修約。",
        "期限內只可提出請求。仍須獨立意見、有效條款、對方同意及實際行動。",
        "修約有效與合法訂單延誤是兩種替代情境，不可相加。",
        "人工與軟體使用同一份可供查閱的檔案。取得資料較快的價值無法歸功於軟體本身。",
    ],
}


def _settings():
    raw = SETTINGS.read_bytes()
    need(sha256(raw).hexdigest() == SETTINGS_HASH, "changed illustrative assumptions")
    need(sha256(scenarios.PIN.read_bytes()).hexdigest() == JOURNAL_HASH, "changed journal receipt")
    return json.loads(raw)


def _days(later, earlier):
    return (date.fromisoformat(later) - date.fromisoformat(earlier)).days


def _signal(report):
    """Only currently usable specifics. An internal pause alone cannot recreate old evidence."""
    issues = {v["id"]: v["reason"] for v in report["checks"] if v["state"] == "block"}
    times = []
    for event in report["events"]:
        if event["status"] != "current":
            continue
        key = event["key"]
        specific = issues.get(key) == "independent-contradiction" and (
            event["value"] != report["scope"]["proposal"].get(key))
        direction = issues.get(key) == "adverse-direction" and event["value"] in ("barred", "denied")
        watch = (key == "watch" and event["value"] == "change"
                 and bool({"permission", "restriction"}.intersection(report["open"])))
        if (event["kind"] == "independent" and (specific or direction)) or watch:
            times.append(max(event["known"], event["from"]))
    return min(times, default=None)


def _records(report):
    """Same underlying current observation, irrespective of the channel or admission date."""
    return {sha({k: v for k, v in e.items() if k not in ("known", "channel")}): max(e["known"], e["from"])
            for e in report["events"] if e["status"] == "current"}


def _comparison_clock(old, new):
    common = new.keys() & old.keys()
    moves = {_days(old[k], new[k]) for k in common if old[k] != new[k]}
    unmatched = new.keys() ^ old.keys()
    if len(moves) == 1:
        lead = next(iter(moves))
    else:
        lead = 0 if not moves and not unmatched and common else None
    return dict(sameRecordLeadDays=lead, sharedRecords=len(common), additionalRecords=len(new.keys() - old.keys()),
                baselineOnlyRecords=len(old.keys() - new.keys()), distinctLeadsDays=sorted(moves))


def _assessment(scene, when, actor, deadline):
    current = scenarios.experiment(scene, when, actor)
    need(current["matched"] and current["optionThrough"] == deadline, "inconsistent trial")
    rows = []
    for name in intervention.CONDITIONS:
        item = current["options"][name]
        report = item["report"]
        need(item["matched"] and report["permissions"] == ledger.DENIED == item["permissions"]
             and not any(report["permissions"].values()), "method disagreement or operational authority")
        need(report["asOf"] == when and report["actor"] == actor and report["condition"] == name,
             "wrong decision context")
        # These pinned journals have no second access interval per reader and observation.
        # Among simultaneous grants the journal selects one earliest route for that reader.
        charge = 0
        for row in item["admission"]["deliveries"]:
            need(row["firstUse"] <= when <= row["until"], "outside permission")
            if row["firstUse"] == when:
                charge += row["costMinor"]
        rows.append((name, charge, report["handoff"] == "human-review"))
    return current, tuple(rows)


@lru_cache(maxsize=1024)
def _prior_totals(scene, when, actor, deadline):
    """Cache only each desk's daily charge and readiness flag from fixed fictional files."""
    return _assessment(scene, when, actor, deadline)[1]


def _history(scene, as_of, actor, start, deadline):
    """Accrue each selected lookup once, including fees sunk before a subsequent correction."""
    names = tuple(intervention.CONDITIONS)
    costs = dict.fromkeys(names, 0)
    waiting = dict.fromkeys(names, 0)
    pending = dict.fromkeys(names, True)
    current, today = _assessment(scene, as_of, actor, deadline)
    for when in scenarios.dates(start, as_of):
        rows = today if when == as_of else _prior_totals(scene, when, actor, deadline)
        for name, fee, ready in rows:
            costs[name] += fee
            if when >= deadline and pending[name]:
                if ready:
                    pending[name] = False
                elif when < as_of:
                    waiting[name] += 1
    # Only accounting totals and the current file leave this calculation.
    conditions, records = {}, {}
    for name in names:
        item = current["options"][name]
        r = item["report"]
        first = _signal(r)
        if first:
            need(first <= as_of, "future signal")
        margin = _days(deadline, first) if first else None
        conditions[name] = dict(
            handoff=r["handoff"], blocking=r["blocking"], open=r["open"], firstSignalOn=first,
            marginDays=margin, costMinor=costs[name], activeFileCostMinor=item["admission"]["costMinor"],
            unreadyDays=waiting[name] if as_of >= deadline else None,
            delayCensored=pending[name] if as_of >= deadline else None,
            conditionalRecoveryMinor=r["scope"]["recoverableMinor"], exposureMinor=r["exposureMinor"],
            sameFileAgreement=item["matched"],
        )
        records[name] = _records(r)
    proposal = current["options"]["A"]["report"]["scope"]
    capital = dict(committedMinor=proposal["commitMinor"], releasedMinor=proposal["releasedMinor"],
                   unreleasedMinor=proposal["commitMinor"] - proposal["releasedMinor"],
                   verifiedAvoidableMinor=None)
    return conditions, records, capital


def _timely(condition, lag):
    margin = condition["marginDays"]
    return margin is not None and lag <= margin


def _switch(before, after, cost, endpoint):
    """For signed change S in {-1,0,1}, solve S*G-C >= 0 and S*G-C > 0 on 0 <= G <= endpoint."""
    step = int(after) - int(before)
    flat = -cost
    end = step * endpoint - cost
    threshold = None
    if step == 1 and cost >= 0:
        threshold, rule = cost, "at-least"
    elif step == -1 and cost <= 0:
        threshold, rule = -cost, "at-most"
    else:
        rule = "always" if cost <= 0 else "never"
    low, high = sorted((flat, end))
    profitable = None
    if high > 0:
        profitable = [max(0, cost + 1) if step == 1 else 0,
                      min(endpoint, -cost - 1) if step == -1 else endpoint]
    return dict(
        baselineTimely=before, candidateTimely=after, timelyDifference=step,
        netIfNoRemedyMinor=flat, netIfEffectiveMinor=end, netRangeMinor=[low, high],
        breakEvenMinor=threshold, breakEvenRule=rule, profitableStakeRangeMinor=profitable,
        canBreakEvenWithinRange=high >= 0,
    )


def _daily_limit(extra_days, cost):
    """Nonnegative daily prices that keep the lawful-order comparison at least even."""
    if extra_days > 0 and cost <= 0:
        return "at-most", (-cost) // extra_days
    if extra_days < 0 and cost >= 0:
        return "at-least", (cost - extra_days - 1) // (-extra_days)
    return ("always" if cost <= 0 else "never"), None


def _fee_limit(net, included_fee):
    # The highest TOTAL optional fee preserving a nonnegative net in this branch.
    gross = net + included_fee
    return gross if gross >= 0 else None


def summary(scene, as_of=None, *, baseline="A", candidate="D", actor="exporter", review_days=0,
            baseline_days=0, extra_fee_minor=0, daily_cost_minor=200_000, stake_minor=10_000_000):
    """Evaluate a fictional desk's alternatives through one known date, using integer USD cents."""
    need(type(scene) is str and scene in scenarios.SCENES, "unknown scenario")
    need(type(actor) is str and actor in intervention.ACTORS, "unknown reviewer")
    need(all(type(k) is str and k in intervention.CONDITIONS for k in (baseline, candidate)), "unknown condition")
    start, end, through, focus = scenarios.SCENES[scene][:4]
    cutoff = focus if as_of is None else day(as_of)
    need(start <= cutoff <= end, "outside experiment window")
    for n in (review_days, baseline_days):
        integer(n, "review days", 0, 366)
    for n in (extra_fee_minor, daily_cost_minor, stake_minor):
        integer(n, "illustrative USD cents")
    control = _settings()
    views, records, capital = _history(scene, cutoff, actor, start, through)
    left, right = views[baseline], views[candidate]
    cost = right["costMinor"] - left["costMinor"] + extra_fee_minor
    if actor != "exporter":
        status = "role-unpriced"
    elif cutoff < through:
        status = "before-deadline"
    elif left["exposureMinor"] is None or right["exposureMinor"] is None:
        status = "valuation-missing"
    else:
        status = "conditional"
    result = dict(
        status=status, **_comparison_clock(records[baseline], records[candidate]),
        incrementalCostMinor=cost if actor == "exporter" else None,
        extraUnreadyDays=None, delayCostMinor=None,
        baselineTimely=None, candidateTimely=None, timelyDifference=None,
        breakEvenMinor=None, breakEvenRule=None, netIfNoRemedyMinor=None, netIfEffectiveMinor=None,
        netIfLegitimateMinor=None, actualBenefitMinor=None, netRangeMinor=None, profitableStakeRangeMinor=None,
        canBreakEvenWithinRange=None, testedStakeMinor=None, referenceCapMinor=None, censored=None,
        legitimateDailyRule=None, legitimateDailyBoundMinor=None, totalFeeLimitsMinor=None,
    )
    sensitivity = []
    matched_lags = []
    if status == "conditional":
        cap = min(capital["unreleasedMinor"], left["exposureMinor"], right["exposureMinor"])
        stake = min(stake_minor, cap)
        extra_days = right["unreadyDays"] - left["unreadyDays"]
        delay = daily_cost_minor * extra_days
        before = _timely(left, baseline_days)
        result.update(_switch(before, _timely(right, review_days), cost, stake))
        result.update(extraUnreadyDays=extra_days, delayCostMinor=delay, netIfLegitimateMinor=-cost-delay,
                      referenceCapMinor=cap, testedStakeMinor=stake,
                      censored=left["delayCensored"] or right["delayCensored"])
        result["legitimateDailyRule"], result["legitimateDailyBoundMinor"] = _daily_limit(extra_days, cost)
        result["totalFeeLimitsMinor"] = {
            branch: _fee_limit(result[field], extra_fee_minor)
            for branch, field in [("noRemedy", "netIfNoRemedyMinor"), ("effective", "netIfEffectiveMinor"),
                                  ("legitimate", "netIfLegitimateMinor")]
        }
        for lag in sorted({review_days, baseline_days, *control["lagDays"]}):
            after = _timely(right, lag)
            sensitivity.append(dict(reviewDays=lag, **_switch(before, after, cost, stake)))
            matched_lags.append(dict(reviewDays=lag, **_switch(_timely(left, lag), after, cost, stake)))
    assumptions = dict(kind="fictional-stress", reviewDays=review_days, baselineDays=baseline_days,
                       extraFeeMinor=extra_fee_minor, dailyCostMinor=daily_cost_minor, stakeMinor=stake_minor,
                       externalInputsAuthenticated=False, amendmentRightEstablished=False,
                       scope="One selected lookup per record. Aggregate charges remain after correction.",
                       sourceSha256=SETTINGS_HASH)
    out = dict(version=VERSION, scene=scene, asOf=cutoff, actor=actor, optionThrough=through, currency="USD",
               baseline=baseline, candidate=candidate, conditions=views, comparison=result, capital=capital,
               assumptions=assumptions, sensitivity=sensitivity, matchedLagSensitivity=matched_lags,
               journalSha256=JOURNAL_HASH, limits={k: list(v) for k, v in LIMITS.items()},
               matched=True, permissions=ledger.DENIED.copy())
    out["digest"] = sha(out)
    return clean(out)


def _money(value):
    if value is None:
        return "—"
    return f"{'-' if value < 0 else ''}USD {abs(value)//100:,}.{abs(value)%100:02}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", choices=scenarios.SCENES)
    parser.add_argument("--as-of")
    parser.add_argument("--baseline", choices=intervention.CONDITIONS, default="A")
    parser.add_argument("--candidate", choices=intervention.CONDITIONS, default="D")
    parser.add_argument("--actor", choices=intervention.ACTORS, default="exporter")
    parser.add_argument("--review-days", type=int, default=0)
    parser.add_argument("--baseline-days", type=int, default=0)
    parser.add_argument("--extra-fee-minor", type=int, default=0)
    parser.add_argument("--daily-cost-minor", type=int, default=200_000)
    parser.add_argument("--stake-minor", type=int, default=10_000_000)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--zh", action="store_true")
    args = vars(parser.parse_args())
    as_json = args.pop("json")
    zh = args.pop("zh")
    try:
        result = summary(**args)
    except ValueError as exc:
        parser.error(str(exc))
    if as_json:
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
        return
    c = result["comparison"]
    def local(en, tc):
        return tc if zh else en

    status = {
        "conditional": ("conditional", "僅作條件分析"),
        "before-deadline": ("before deadline", "未到截止日"),
        "role-unpriced": ("no model for this role", "不評估此身分的經濟效益"),
        "valuation-missing": ("valuation missing", "缺少估值"),
    }
    routes = {
        "human-review": ("refer to a person", "送交人工審查"),
        "hold-proposal": ("hold proposal", "暫停提案"),
        "seek-evidence": ("seek evidence", "補件"),
        "reassess": ("reassess", "重新審查"),
    }
    meaning = {
        "at-least": ("at least", "至少"), "at-most": ("at most", "至多"),
        "always": ("all nonnegative amounts", "所有非負金額"),
        "never": ("no nonnegative amount", "無符合條件的非負金額"),
    }
    a = result["assumptions"]
    print(result["scene"], result["asOf"], result["baseline"], "→", result["candidate"],
          local(*status[c["status"]]))
    print(local("Last request date", "修約申請截止日"), result["optionThrough"])
    print(local("File · handoff · current signal since · lookup costs", "資料集 · 處置 · 現行訊號起日 · 累計查證費"))
    for k in (result["baseline"], result["candidate"]):
        item = result["conditions"][k]
        print(k, local(*routes[item["handoff"]]), item["firstSignalOn"] or "—", _money(item["costMinor"]))
    print(local("Earlier access in days", "提前取得天數"), c["sameRecordLeadDays"]
          if c["sameRecordLeadDays"] is not None else "—", local("· additional records", "· 額外紀錄數"),
          c["additionalRecords"])
    print(local("Response days", "回應天數"), a["baselineDays"], "→", a["reviewDays"],
          local("· extra fee", "· 額外費用"), _money(a["extraFeeMinor"]))
    if c["incrementalCostMinor"] is not None:
        print(local("Incremental review cost", "審查成本差額"), _money(c["incrementalCostMinor"]))
    if c["status"] == "conditional":
        def timing(flag):
            return local("in time", "趕得及") if flag else local("no timely signal", "無可及時採用的訊號")

        print(local("Request", "提出請求"), timing(c["baselineTimely"]), "→", timing(c["candidateTimely"]))
        print(local("Break-even stake", "損益兩平所需金額"), local(*meaning[c["breakEvenRule"]]),
              _money(c["breakEvenMinor"]) if c["breakEvenMinor"] is not None else "")
        print(local("Tested stake", "測試金額"), _money(c["testedStakeMinor"]),
              local("· illustrative ceiling", "· 假設上限"), _money(c["referenceCapMinor"]))
        print(local("No effective remedy", "未能有效修約"), _money(c["netIfNoRemedyMinor"]))
        print(local("Effective remedy at tested stake", "依測試金額有效修約"), _money(c["netIfEffectiveMinor"]))
        print(local("Further days waiting", "額外等候天數"), c["extraUnreadyDays"],
              local("· per day", "· 每日成本"), _money(a["dailyCostMinor"]),
              local("· still open", "· 尚未結案") if c["censored"] else "")
        print(local("Legitimate order including delay", "合法訂單含延誤成本"), _money(c["netIfLegitimateMinor"]))
    for text in result["limits"]["zh" if zh else "en"]:
        print(text)


if __name__ == "__main__":
    main()
