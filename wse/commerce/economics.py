"""One illustrative USD facility. Separate liquidity, exposure, coverage and scenario effects."""
from __future__ import annotations

from datetime import date
from fractions import Fraction as F
from . import kernel
from .findings import check
from .profile import LIMITS, PAY
from .wire import FUNDED, MAX_INTEGER, get, need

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


def _cash(packet, *, unreconciled=False):
    """Protect base costs at inception and bridge review to the action's 30-day window."""
    p, f, terms = (packet[k] for k in ("proposal", "finance", "terms"))
    reserve, _, _ = PROFILES["balanced"]
    integrate = terms["integrateMinor"] if packet["action"] == "acquire" else 0
    costs = [f["committedMinor"], f["stressMinor"]]
    required = sum(v for v in costs if v is not None)
    complete = None not in costs and not unreconciled
    start = date.fromisoformat(packet["actionDate"]).toordinal()
    # Negative offsets are known commitments before a proposed future action.
    # A retrospective review keeps day zero at the action and revises its evidence.
    first = min(0, date.fromisoformat(packet["asOf"]).toordinal() - start)
    days = {}
    ignored = []
    for flow in f["ladder"]:
        if flow["recordedOn"] > packet["asOf"]:
            continue
        offset = date.fromisoformat(flow["on"]).toordinal() - start
        if not first <= offset < 30:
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
        outflows = [v["amountMinor"] for v in flows if v["kind"] == "outflow"]
        if offset == 0:
            outflows.append(integrate)
        required += sum(v for v in outflows if v is not None)
        complete &= None not in outflows
        receipts = [v for v in flows if v["kind"] == "receipt"]
        committed = _sum(*(v["amountMinor"] for v in receipts if v["basis"] == "committed"))
        upper = _diff(cash, required + (amount if offset >= 0 else 0))
        ladder.append(dict(day=offset, knownCostMinor=required, complete=complete,
                           atMostAfterMinor=upper, exactAfterMinor=upper if complete else None,
                           ifPriorReceiptsSettleMinor=_sum(upper, contingent) if complete else None,
                           excludedReceiptsMinor=_sum(*(v["amountMinor"] for v in receipts)),
                           refs=sorted(v["id"] for v in flows)))
        # Missing amounts affect only the conditional settlement path, never the floor.
        contingent = _sum(contingent, committed)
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


def projection(packet, *, unreconciled=False):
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
            inputs["finance.ladder"] = sorted(
                (r for r in inputs["finance.ladder"] if r["recordedOn"] <= packet["asOf"]),
                key=lambda r: r["id"])
        refs = {"capital-cap": ["exposure"], "capital-stress": ["liquidity"],
                "capital-recovery": ["recovery"], "capital-concentration": ["recovery"]}.get(key, [])
        results.append(check(key, status, "threshold-" + status, owner, reason, follow, rule=key,
                             scope=[p["id"], p["currency"], p["order"], packet["action"]],
                             basis=[inputs, data], reads=paths, question=question, zh=zh,
                             refs=refs, sources=["capital"], basis_kind="decision"))

    state, cash = _cash(packet, unreconciled=unreconciled)
    c.update(cash)
    amount = p["amountMinor"]
    upper = cash["reserveUpperBoundMinor"]
    bound = "ceiling" if cash["reserveCeilingMinor"] is not None else "upper bound"
    add("capital-stress", state, "Treasury",
        ("A prior outflow passed its due date without a fresh balance. " if unreconciled else "") +
        f"Reserve {_usd(floor)}. Cash-test {bound} before the proposed {_usd(amount)} is {_usd(upper)}.",
        "Reconcile cash, intervening payments, the action's 30-day outflows and stress allowance. "
        "Reprice or stage only after review.",
        "How much cash can leave without breaking the reserve?", "保留現金下限後，最多還能支出多少？",
        "asOf actionDate proposal.amountMinor finance.cashMinor finance.committedMinor finance.stressMinor finance.ladder"
        + (" terms.integrateMinor" if packet["action"] == "acquire" else ""), data=cash)
    exposure = exposure_summary(dict(currency=p["currency"], advanceMinor=amount, existingMinor=f["outstandingMinor"],
                                     limitMinor=LIMITS["grossCapMinor"], claimedGuaranteeMinor=0, guaranteeRef=None))
    c["grossMinor"] = exposure["grossMinor"]
    c["grossLowerBoundMinor"] = exposure["lowerBoundMinor"]
    c["grossCapMinor"] = exposure["limitMinor"]
    c["capRoomMinor"] = _diff(exposure["limitMinor"], exposure["existingMinor"])
    receivable = " proposal.roles.buyer proposal.invoice proposal.contract" if packet["action"] == "factor" else ""
    add("capital-cap", {"within": "supported", "exceeded": "block", "unknown": "open"}[exposure["limitStatus"]],
        "Credit", f"At least {_usd(c['grossLowerBoundMinor'])} against {_usd(c['grossCapMinor'])} gross.",
        "Confirm existing exposure across facilities before considering any recovery.",
        "Does gross exposure fit the buyer limit?", "總曝險是否超過上限？",
        "proposal.amountMinor finance.outstandingMinor" + receivable, data=exposure)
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

    def exact(fields, fn):
        return _defined([m[x] for x in fields.split()], fn)

    purchase = exact("foreignMinor fxMoveBps commodityMoveBps",
                     lambda x, fx, p: F(x * ((10_000 + fx) * (10_000 + p) - 10**8), 10**8))
    interest = exact("floatingMinor rateMoveBps valuationDays", lambda x, b, d: F(x * b * d, 3650000))
    energy = exact("energyMinor energyMoveBps", lambda x, b: F(x * b, 10000))
    disruption = _defined([c["uncoveredDays"], m["downtimeDayMinor"], m["replaceMinor"]],
                          lambda days, contribution, premium: days * contribution + premium)
    # Up to 36,500 days at 10^12 cents per day exceeds the exact JSON integer domain.
    if disruption is not None and disruption > MAX_INTEGER:
        disruption = str(disruption)
    amount = packet["proposal"]["amountMinor"]
    alt = exact("alternativeBps valuationDays", lambda b, d: F(amount * b * d, 3650000))
    benefit = exact("projectBps valuationDays", lambda b, d: F(amount * b * d, 3650000))
    incremental = _diff(benefit, alt)
    incremental_loss = (exact("pdBps lgdBps", lambda pd, lgd: F(amount * pd * lgd, 10**8))
                        if basis else None)
    return dict(
        kind="assumption", currency="USD", valuationDays=horizon,
        workingCapitalMinor=wc, daysSalesOutstanding=_exact(dso), daysInventory=_exact(dio),
        daysPayable=_exact(dpo), cashConversionDays=_exact(ccc),
        creditBasis="illustration" if basis else "unavailable", eadMinor=_round(ead), eadExact=_exact(ead),
        pdBps=m["pdBps"] if basis else None, lgdBps=m["lgdBps"] if basis else None,
        expectedLossMinor=_round(loss), expectedLossExact=_exact(loss),
        spreadBps=_diff(m["yieldBps"], m["benchmarkBps"]),
        fxAndCommodityDeltaMinor=_round(purchase), floatingCostDeltaMinor=_round(interest),
        energyDeltaMinor=_round(energy),
        interruptionWithReplacementMinor=disruption,
        opportunityCostMinor=_round(alt), assumedProjectBenefitMinor=_round(benefit),
        incrementalBeforeRiskMinor=_round(incremental),
        incrementalLossMinor=_round(incremental_loss),
        afterIllustrativeLossMinor=_round(_diff(incremental, incremental_loss)),
        limitations=[
            "These are conditional estimates. No default rate, recovery or tradable price has been observed.",
            "Each result rounds once from exact inputs. Rounded line items may differ from their displayed total.",
            "Loss covers the modeled facility including prior balances and assumed drawdown. Project benefit covers the proposal only.",
            "The incremental comparison assumes unchanged default and recovery rates for the new amount only. No double deduction for collateral.",
            "Cash-conversion days are an operating indicator and do not increase unrestricted cash.",
        ])


def _exit_terms(packet):
    """Return unrounded proceeds, settlement fee and signed financing effect."""
    m = packet["finance"]["metrics"]
    stock, obligation = m["stockCostMinor"], m["purchaseCommitmentMinor"]
    recovery = _defined([stock, m["resaleBps"]], lambda s, b: F(s * b, 10000))
    fee = _defined([obligation, m["cancelBps"]], lambda o, b: F(o * b, 10000))
    carry = _defined([stock, m["carryBps"], m["carryDays"]], lambda s, b, d: F(s * b * d, 3650000))
    return stock, obligation, recovery, fee, carry


def _gross_cash(principal, carry):
    """Do not reduce a gross payment by a hypothetical benefit from negative rates."""
    return _round(_defined([principal, carry], lambda p, c: p + max(0, c)))


def exit_cash(packet):
    """Conditional gross cash for settlement, assuming separately established exit rights."""
    _, _, _, fee, carry = _exit_terms(packet)
    return _gross_cash(fee, carry)


def stranded(packet):
    """Current stock, future purchase commitments and funding charges on separate bases."""
    stock, obligation, recovery, fee, carry = _exit_terms(packet)
    trapped = _diff(stock, recovery)
    return dict(kind="assumption", stockMinor=stock, assumedAlternativeProceedsMinor=_round(recovery),
                strandedStockMinor=_round(trapped), carryMinor=_round(carry), purchaseCommitmentMinor=obligation,
                negotiatedExitCostMinor=_round(fee), exitWithCarryMinor=_round(_sum(trapped, carry, fee)),
                grossCashIfPerformanceRequiredMinor=_gross_cash(obligation, carry),
                caveat="An exit fee assumes contractual termination rights or a negotiated settlement. "
                       "A licensing issue does not cancel a purchase obligation. "
                       "Exit with carry is a net scenario including any assumed financing benefit. "
                       "Gross cash includes positive carrying charges only, with no offset for inventory. "
                       "Each amount rounds once from exact inputs.")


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
    # A missing exact ceiling stays missing even if a best case excludes this amount.
    every = None not in bounds.values()
    if action in PAY and bounds["unpaid"] is None and t["faceMinor"] is not None:
        bounds["face"] = t["faceMinor"]
    if bounds["gross"] is None:
        bounds["grossUpperBound"] = c["grossCapMinor"]
    if bounds["reviewer"] is None:
        bounds["rosterUpperBound"] = LIMITS["delegationMinor"]
    if bounds["reserve"] is None and c["reserveUpperBoundMinor"] is not None:
        bounds["reserveUpperBound"] = c["reserveUpperBoundMinor"]
    optimistic = c.get("waterfall", {}).get("upperBoundMinor")
    if secured is None and optimistic is not None:
        bounds["securityUpperBound"] = optimistic
    c["ceilingComponents"] = bounds
    known = [v for v in bounds.values() if v is not None]
    c["upperBoundMinor"] = min(known) if known else None
    c["maximumMinor"] = c["upperBoundMinor"] if every and c["upperBoundMinor"] >= 0 else None
    c["bindingLimits"] = sorted(k for k, v in bounds.items() if v is not None and v == c["upperBoundMinor"])
    c["basis"] = "Illustrative ceilings on supplied terms. No amount is authorized. Nonmonetary checks still apply."
    c["recoverableIfTermsHoldMinor"] = None if secured is None else min(c["requestMinor"], secured)
    c["netIfRecoveredMinor"] = _diff(c["grossMinor"], c["recoverableIfTermsHoldMinor"])
    c["afterNoRecoveryMinor"] = c["grossMinor"]
    c["sensitivity"] = _metrics(packet, c)
    c["unresolvedOutsideAmount"] = [v["id"] for v in checks if v["state"] in {"open", "block", "conflict"}
                                    and v["id"] not in {"capital-stress", "capital-cap", "commitment-limit",
                                                        "security-limit", "invoice-balance"}]
