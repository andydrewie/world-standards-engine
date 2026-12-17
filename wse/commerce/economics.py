"""One illustrative USD facility. Separate liquidity, exposure, coverage and scenario effects."""
from __future__ import annotations

from datetime import date
from fractions import Fraction as F
from . import kernel
from .findings import check
from .profile import LIMITS, PAY
from .wire import FUNDED, get, need

from ..atlas_exposure import exposure_summary
from ..treasury_capital import CEILINGS, PROFILES


def _round(value):
    """Nearest integer, ties away from zero. Never use for eligibility thresholds."""
    if value is None:
        return None
    return (1 if value >= 0 else -1) * ((2 * abs(value.numerator) + value.denominator) //
                                      (2 * value.denominator))


def _exact(value):
    if value is None:
        return None
    f = F(value)
    return {"numerator": str(f.numerator), "denominator": str(f.denominator)}


def _defined(values, operation):
    return None if None in values else operation(*values)


def _sum(*args):
    return _defined(args, lambda *values: sum(values))


def _diff(a, b):
    return _defined([a, b], lambda x, y: x - y)


def _ratio(a, b, days):
    return F(a * days, b) if b and None not in (a, days) else None


def _usd(x):
    if x is None:
        return "unknown"
    return f"{'-' if x < 0 else ''}USD {abs(x)//100:,}.{abs(x)%100:02}"


def _cash(packet):
    """Protect the routine outflows at inception. Additional receipts never fund a prior trough."""
    p, f, terms = (packet[k] for k in ("proposal", "finance", "terms"))
    reserve, _, _ = PROFILES["balanced"]
    integrate = terms["integrateMinor"] if packet["action"] == "acquire" else 0
    costs = [f["committedMinor"], f["stressMinor"], integrate]
    required = sum(v for v in costs if v is not None)
    complete = None not in costs
    start = date.fromisoformat(packet["actionDate"]).toordinal()
    # The supplied ladder is *incremental* to the protected base, all inside 30 days.
    days = {}
    ignored = []
    for flow in f["ladder"]:
        if flow["recordedOn"] > packet["asOf"]:
            continue
        offset = date.fromisoformat(flow["on"]).toordinal() - start
        if not 0 <= offset < 30:
            ignored.append(flow["id"])
            continue
        days.setdefault(offset, []).append(flow)
    amount, cash = p["amountMinor"], f["cashMinor"]
    # Conservative order within each day. Never count unsettled or estimated future
    # receipts toward the hard floor. Show contracted receipts in the scenario only.
    ladder = []
    contingent = 0
    for offset in sorted(set(days) | {0}):
        flows = days.get(offset, [])
        outflows = [v for v in flows if v["kind"] == "outflow"]
        extra = sum(v["amountMinor"] or 0 for v in outflows)
        required += extra
        complete &= all(v["amountMinor"] is not None for v in outflows)
        receipts = sum(v["amountMinor"] or 0 for v in flows if v["kind"] == "receipt"
                       and v["basis"] == "committed")
        upper = _diff(cash, amount + required)
        ladder.append(dict(day=offset, knownCostMinor=required, complete=complete,
                           atMostAfterMinor=upper, exactAfterMinor=upper if complete else None,
                           ifPriorReceiptsSettleMinor=_sum(upper, contingent) if complete else None,
                           excludedReceiptsMinor=receipts,
                           refs=sorted(v["id"] for v in flows)))
        contingent += receipts
    worst = _diff(cash, required + reserve)
    state = kernel.reserve(cash, required, reserve, amount, complete)
    return state, dict(
        floorMinor=reserve, protectedCostLowerBoundMinor=required,
        reserveUpperBoundMinor=worst, reserveCeilingMinor=worst if complete else None,
        afterMinor=ladder[-1]["exactAfterMinor"], freeAfterMinor=_diff(worst, amount) if complete else None,
        gapAtLeastMinor=max(0, amount - worst) if worst is not None else None,
        reserveSatisfiedAtZero=None if worst is None or (not complete and worst >= 0) else worst >= 0,
        ladder=ladder, outsideHorizon=sorted(ignored),
    )


def projection(packet):
    p, f = packet["proposal"], packet["finance"]
    floor, concentration, gap = PROFILES["balanced"]
    need((floor, concentration, gap) == (LIMITS["reserveMinor"], LIMITS["shareBps"], LIMITS["gapDays"]),
         "changed prior policy edition")
    c = dict(currency=p["currency"], requestMinor=p["amountMinor"], grossMinor=None,
             reserveCeilingMinor=None, maximumMinor=None, uncoveredDays=None)
    if packet["action"] not in FUNDED:
        return [], c
    results = []

    def add(key, status, owner, reason, follow, question, zh, fields, *, data=None):
        paths = fields.split()
        inputs = {k: get(packet, k) for k in paths}
        if "finance.ladder" in inputs:
            inputs["finance.ladder"] = [r for r in inputs["finance.ladder"] if r["recordedOn"] <= packet["asOf"]]
        refs = {"capital-cap": ["exposure"], "capital-stress": ["liquidity"],
                "capital-recovery": ["recovery"], "capital-concentration": ["recovery"]}.get(key, [])
        results.append(check(key, status, "threshold-" + status, owner, reason, follow, rule=key,
                             scope=[p["id"], p["currency"], p["order"], packet["action"]],
                             basis=[inputs, data], reads=paths, question=question, zh=zh,
                             refs=refs, sources=["capital"], basis_kind="decision"))

    state, cash = _cash(packet)
    c.update(cash)
    amount = p["amountMinor"]
    upper = cash["reserveUpperBoundMinor"]
    bound = "ceiling" if cash["reserveCeilingMinor"] is not None else "upper bound"
    add("capital-stress", state, "Treasury",
        f"Reserve {_usd(floor)}. Cash-test {bound} before the proposed {_usd(amount)} is {_usd(upper)}.",
        "Reconcile cash, the 30-day outflows and the stress allowance. Reprice or stage only after review.",
        "How much cash can leave without breaking the reserve?", "保留現金下限後，最多還能支出多少？",
        "proposal.amountMinor finance.cashMinor finance.committedMinor finance.stressMinor finance.ladder"
        + (" terms.integrateMinor" if packet["action"] == "acquire" else ""), data=cash)
    exposure = exposure_summary(dict(currency=p["currency"], advanceMinor=amount, existingMinor=f["outstandingMinor"],
                                     limitMinor=LIMITS["grossCapMinor"], claimedGuaranteeMinor=0, guaranteeRef=None))
    c["grossMinor"] = exposure["grossMinor"]
    c["grossLowerBoundMinor"] = exposure["lowerBoundMinor"]
    c["grossCapMinor"] = exposure["limitMinor"]
    c["capRoomMinor"] = _diff(exposure["limitMinor"], exposure["existingMinor"])
    add("capital-cap", {"within": "supported", "exceeded": "block", "unknown": "open"}[exposure["limitStatus"]],
        "Credit", f"At least {_usd(c['grossLowerBoundMinor'])} against {_usd(c['grossCapMinor'])} gross.",
        "Confirm existing exposure across facilities before considering any recovery.",
        "Does gross exposure fit the buyer limit?", "總曝險是否超過上限？",
        "proposal.amountMinor finance.outstandingMinor", data=exposure)
    share = f["shareBps"]
    add("capital-concentration", "open" if share is None else "block" if share > concentration else "supported",
        "Procurement", f"One supplier accounts for {share if share is not None else 'unknown'} basis points. Limit {concentration}.",
        "Check the sourcing denominator and a qualified alternative.",
        "Is supplier concentration tolerable?", "供應商集中度是否在容許範圍內？",
        "finance.shareBps proposal.roles.seller", data=concentration)
    uncovered = _defined([f["restoreDays"], f["stockDays"]], lambda a, b: max(0, a - b))
    c["uncoveredDays"] = uncovered
    c["allowedDays"] = gap
    c["aboveToleranceDays"] = max(0, uncovered - gap) if uncovered is not None else None
    backup, seller = f["alternate"], p["roles"]["seller"]
    groups = {e["id"]: e["group"] for e in packet["entities"]}
    issue = ("block" if (uncovered is not None and uncovered > gap)
             or (backup is not None and seller == backup) else
             "open" if uncovered is None or backup not in groups or seller not in groups
             or groups[backup] == groups[seller] else "supported")
    add("capital-recovery", issue, "Operations",
        f"Uncovered days {uncovered if uncovered is not None else 'unknown'}. Maximum {gap}. "
        "The replacement must be independently qualified.",
        "Test recovery, qualify a second source or increase confirmed stock cover.",
        "How long would the line be idle?", "產線將停工幾天？",
        "finance.stockDays finance.restoreDays finance.alternate proposal.roles.seller",
        data=[gap, groups.get(backup), groups.get(seller)])
    return results, c


def _metrics(packet, c):
    """Exact rational arithmetic. Assumptions are sensitivity inputs, never policy evidence."""
    m = packet["finance"]["metrics"]
    dso = _ratio(m["avgAR"], m["sales"], m["days"])
    dio = _ratio(m["avgStock"], m["costSales"], m["days"])
    dpo = _ratio(m["avgAP"], m["purchases"], m["days"])
    ccc = _diff(_sum(dso, dio), dpo)
    wc = _diff(_sum(m["avgAR"], m["avgStock"]), m["avgAP"])
    basis = m["creditBasis"] == "illustration" and m["valuationDays"] == 365
    ead = _defined([c["grossMinor"], m["undrawnMinor"], m["drawBps"]],
                   lambda gross, u, factor: F(gross) + F(u * factor, 10000)) if basis else None
    loss = _defined([ead, m["pdBps"], m["lgdBps"]], lambda e, p, l: F(e * p * l, 10**8))
    horizon = m["valuationDays"]
    def dollars(fields, fn):
        value = _defined([m[x] for x in fields.split()], fn)
        return _round(value)
    purchase = dollars("foreignMinor fxMoveBps commodityMoveBps",
                       lambda x, fx, p: F(x * ((10_000 + fx) * (10_000 + p) - 10**8), 10**8))
    interest = dollars("floatingMinor rateMoveBps valuationDays", lambda x, b, d: F(x * b * d, 3650000))
    energy = dollars("energyMinor energyMoveBps", lambda x, b: F(x * b, 10000))
    disruption = _defined([c["uncoveredDays"], m["downtimeDayMinor"], m["replaceMinor"]],
                          lambda days, contribution, premium: days * contribution + premium)
    amount = packet["proposal"]["amountMinor"]
    alt = dollars("alternativeBps valuationDays", lambda b, d: F(amount * b * d, 3650000))
    benefit = dollars("projectBps valuationDays", lambda b, d: F(amount * b * d, 3650000))
    incremental_loss = (_defined([m["pdBps"], m["lgdBps"]],
                                 lambda pd, lgd: _round(F(amount * pd * lgd, 10**8)))
                        if basis else None)
    return dict(
        kind="assumption", currency="USD", valuationDays=horizon,
        workingCapitalMinor=wc, daysSalesOutstanding=_exact(dso), daysInventory=_exact(dio),
        daysPayable=_exact(dpo), cashConversionDays=_exact(ccc),
        creditBasis="illustration" if basis else "unavailable", eadMinor=_round(ead), eadExact=_exact(ead),
        pdBps=m["pdBps"] if basis else None, lgdBps=m["lgdBps"] if basis else None,
        expectedLossMinor=_round(loss), expectedLossExact=_exact(loss),
        spreadBps=_diff(m["yieldBps"], m["benchmarkBps"]),
        fxAndCommodityDeltaMinor=purchase, floatingCostDeltaMinor=interest, energyDeltaMinor=energy,
        interruptionWithReplacementMinor=disruption,
        opportunityCostMinor=alt, assumedProjectBenefitMinor=benefit,
        incrementalBeforeRiskMinor=_diff(benefit, alt),
        incrementalLossMinor=incremental_loss,
        afterIllustrativeLossMinor=_diff(_diff(benefit, alt), incremental_loss),
        limitations=[
            "These are conditional estimates. No default rate, recovery or tradable price has been observed.",
            "Loss covers the modeled facility including prior balances and assumed drawdown. Project benefit covers the proposal only.",
            "The incremental comparison assumes unchanged default and recovery rates for the new amount only. No double deduction for collateral.",
            "Cash-conversion days are an operating indicator and do not increase unrestricted cash.",
        ])


def stranded(packet):
    """Current stock, future purchase commitments and funding charges on separate bases."""
    m = packet["finance"]["metrics"]
    stock, obligation = m["stockCostMinor"], m["purchaseCommitmentMinor"]
    recovery = _defined([stock, m["resaleBps"]], lambda s, b: _round(F(s * b, 10000)))
    fee = _defined([obligation, m["cancelBps"]], lambda o, b: _round(F(o * b, 10000)))
    carry = _defined([stock, m["carryBps"], m["carryDays"]], lambda s, b, d: _round(F(s * b * d, 3650000)))
    trapped = _diff(stock, recovery)
    return dict(kind="assumption", stockMinor=stock, assumedAlternativeProceedsMinor=recovery,
                strandedStockMinor=trapped, carryMinor=carry, purchaseCommitmentMinor=obligation,
                negotiatedExitCostMinor=fee, exitWithCarryMinor=_sum(trapped, carry, fee),
                grossCashIfPerformanceRequiredMinor=_sum(obligation, carry),
                caveat="An exit fee assumes contractual termination rights or a negotiated settlement. "
                       "A licensing issue does not cancel a purchase obligation. "
                       "There is no offset for unsold inventory against cash due.")


def complete(packet, c, secured, checks):
    """Give a conditional numerical bound even when another, non-numerical check fails."""
    action, t = packet["action"], packet["terms"]
    c["strandingScenario"] = stranded(packet) if action == "export" or action == "reserve" else None
    if action not in FUNDED:
        c["basis"] = "No commitment ceiling is computed for this action."
        return
    bounds = {
        "reserve": c["reserveCeilingMinor"], "gross": c["capRoomMinor"],
        "reviewer": CEILINGS.get(t["checker"]), "mandate": t["limitMinor"],
    }
    if action in PAY:
        bounds["unpaid"] = _diff(t["faceMinor"], t["paidMinor"])
    if action in {"factor", "inventory", "po", "reserve"}:
        bounds["security"] = secured
    c["ceilingComponents"] = bounds
    known = [v for v in bounds.values() if v is not None]
    every = len(known) == len(bounds)
    if c["reserveUpperBoundMinor"] is not None:
        known.append(c["reserveUpperBoundMinor"])
    optimistic = c.get("waterfall", {}).get("upperBoundMinor")
    if optimistic is not None:
        known.append(optimistic)
    c["upperBoundMinor"] = min(known) if known else None
    c["maximumMinor"] = min(known) if every and min(known) >= 0 else None
    c["bindingLimits"] = sorted(k for k, v in bounds.items() if v is not None and v == c["upperBoundMinor"])
    c["basis"] = "Illustrative ceilings on supplied terms. No amount is authorized. Nonmonetary checks still apply."
    c["recoverableIfTermsHoldMinor"] = None if secured is None else min(c["requestMinor"], secured)
    c["netIfRecoveredMinor"] = _diff(c["grossMinor"], c["recoverableIfTermsHoldMinor"])
    c["afterNoRecoveryMinor"] = c["grossMinor"]
    c["sensitivity"] = _metrics(packet, c)
    c["unresolvedOutsideAmount"] = [v["id"] for v in checks if v["state"] in {"open", "block", "conflict"}
                                    and v["id"] not in {"capital-stress", "capital-cap", "commitment-limit",
                                                        "security-limit", "invoice-balance"}]
