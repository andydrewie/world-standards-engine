"""Dated public data and conditional arithmetic. No permission, exposure forecast or saved-loss estimate."""
import argparse
import json
import re
from datetime import date
from decimal import Decimal as D, localcontext, ROUND_HALF_EVEN
from pathlib import Path

BASE = Path(__file__).resolve().parent
LAST = '2026-12-17'
ZERO, ONE = D(0), D(1)


def read(name):
    def unique(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f'duplicate property {k}')
            out[k] = v
        return out
    return json.loads((BASE / (name + '.json')).read_text(encoding='utf-8'), object_pairs_hook=unique)


def day(value):
    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', value) or date.fromisoformat(value).isoformat() > LAST:
        raise ValueError('Expected YYYY-MM-DD no later than ' + LAST)
    return value


def pct(x):
    return D(x) / 100


def amount(x):
    """Strings keep fixed displayed precision, never reused as model inputs."""
    if x is None:
        return None
    return str(D(x).quantize(D('.000001'), rounding=ROUND_HALF_EVEN))


def ratio(a, b):
    return amount(100 * D(a) / D(b)) if b else None


def pv(value, days, rate, basis=365):
    if days < 0 or rate < 0 or basis <= 0:
        raise ValueError('invalid timing or rate')
    return D(value) / (ONE + rate * days / basis)


def available(rows, through):
    return [r for r in rows if day(r['known']) <= day(through)]


def records(through):
    """Gate each evidence family before joins. A period-end balance is not already public at period end."""
    return {n: available(read(n), through) for n in ('earnings', 'releases', 'statements', 'events')}


def working_capital(data):
    cfo = {r['period']: r for r in data['releases']}
    panel = []
    for row in data['earnings']:
        name, x = row['period'], row['USDm']
        c = cfo.get(name)
        # Quarter-end balances over a common 91-day activity measure. Cost is only a proxy for purchases.
        dso = D(x['ar']) * 91 / x['revenue']
        dsi = D(x['inventory']) * 91 / x['cost']
        payable = D(x['ap']) * 91 / x['cost']
        panel.append(dict(quarterEnding=row['end'], known=row['known'], sources=[row['source']] + ([c['source']] if c else []),
                          currentSurplusUSDm=x['currentAssets'] - x['currentLiabilities'],
                          tradeBalancesUSDm=x['ar'] + x['inventory'] - x['ap'],
                          reportedDSO=c['dsoDays'] if c else None, reportedDSI=c['dsiDays'] if c else None,
                          proxyDSO=amount(dso), proxyDSI=amount(dsi), proxyDPO=amount(payable),
                          proxyCycleDays=amount(dso + dsi - payable)))
    return panel


def arithmetic(data):
    """Historical source reconciliations only. Sensitivities appear in a separate output."""
    events = {r['id']: r.get('values', {}) for r in data['events']}
    er = {r['period']: r['USDm'] for r in data['earnings']}
    fs = {r['period']: r for r in data['statements']}
    z = {}
    if 'FY2023Q1' in fs:
        deltas = {}
        for name, row in fs.items():
            if name == 'FY2022':
                continue  # Only Q4 and full-year are in this public observation window.
            quarters = [r['USDm'] for r in data['earnings'] if row['ytdStart'] <= r['end'] <= row['end']]
            fields = row['USDm']
            residual = {'operatingCashUSDm': fields['operatingCashYTD'][0] - sum(x['operatingCash'] for x in quarters)}
            if row['flow'] == 'year':
                for k in ('revenue','cost','grossProfit'):
                    residual[k + 'USDm'] = fields[k][0] - sum(x[k] for x in quarters)
            if any(residual.values()):
                deltas[name] = residual
        z['nonzeroCumulativeLessAsPublishedQuarters'] = deltas
    if 'h20q1' in events and 'FY2026Q1' in er:
        x, y = events['h20q1'], er['FY2026Q1']
        h = x['netChargeUSDm']
        z['h20q1'] = dict(approximateComponentSumUSDm=x['onHandRoundedUSDm'] + x['ordersRoundedUSDm'],
                          reportedTotalUSDm=h, otherAdjustmentsUSDm=x['otherAdjustmentsUSDm'],
                          furtherAdjustedGrossProfitUSDm=y['grossProfit'] + h + x['otherAdjustmentsUSDm'],
                          mechanicalMarginPoints=ratio(h, y['revenue']),
                          fixedStockDaysRemovingOnlyChargeFromCost=amount(D(91) * y['inventory'] / (y['cost'] - h)))
    if 'h20h1' in events and 'h20q1' in events:
        z['h20h1'] = dict(netUSDm=events['h20q1']['netChargeUSDm'] - events['h20h1']['q2ReleaseUSDm'],
                          otherQ2ReleasesUSDm=events['h20h1']['allQ2ReleaseUSDm'] - events['h20h1']['q2ReleaseUSDm'])
    if 'geo' in events and all(f'FY2026Q{i}' in fs for i in (1,2,3)):
        a,b,c = (fs[f'FY2026Q{i}']['geoUSDm'] for i in (1,2,3))
        orig = {k: a[k][0] + b[k][0] for k in a}
        recast = {k: v - c[k][0] for k, v in events['geo']['nineMonthsHQUSDm'].items()}
        z['geoFY26H1'] = dict(billingUSDm=orig, impliedHqUSDm=recast,
                              chinaHkDifferenceUSDm=recast['CN_HK'] - orig['CN_HK'])
    if 'equity' in events:
        x = events['equity']
        z['placement'] = dict(sharePriceTimesCountUSD=str(x['shares'] * D(x['priceUSD'])))
    if 'price26' in events:
        x = events['price26']
        face = x['principalUSDm']
        def weighted(rates):
            return sum(f * pct(r) for f,r in zip(face, rates, strict=True))
        coupons = weighted(x['couponPct'])
        public = weighted(x['publicPricePct'])
        z['issue'] = issue = dict(principalUSDm=sum(face), annualCouponRunRateUSDm=amount(coupons),
                                  weightedCouponPct=ratio(coupons, sum(face)), publicPriceUSDm=amount(public),
                                  originalDiscountUSDm=amount(sum(face) - public),
                                  spreadsBp=[int((D(y) - D(t)) * 100) for y,t in zip(x['yieldPct'], x['benchmarkPct'], strict=True)])
        if 'offer26' in events:
            alloc = events['offer26']['faceUSDm']
            issue['allocationUSDm'] = {k: amount(sum(map(D, v))) for k, v in alloc.items()}
        if 'close26' in events:
            net = weighted(events['close26']['underwriterPricePct'])
            issue['issuerBeforeOtherExpensesUSDm'] = amount(net)
            issue['underwriterDiscountUSDm'] = amount(public - net)
            if 'debt-july' in events:
                issue['netCashFlowGapUSDm'] = amount(net - events['debt-july']['netIssuanceUSDm'])
    if 'commit-oct' in events and 'commit-july' in events:
        j, o = events['commit-july'], events['commit-oct']
        broad = j['totalUSDb'] + sum(j['separateLeaseUSDb'])
        z['commitments'] = dict(headlineChangeUSDb=o['totalUSDb'] - j['totalUSDb'],
                                broaderJulyUSDb=broad, broaderChangeUSDb=o['totalUSDb'] - broad,
                                supplyChangeUSDb=sum(o['supplyUSDb']) - sum(j['supplyUSDb']),
                                supplyThroughFY28USDb=sum(o['supplyUSDb'][:2]),
                                throughFY28SharePct=ratio(sum(o['supplyUSDb'][:2]), sum(o['supplyUSDb'])),
                                grossGuaranteesUSDm=sum(o['grossGuaranteesUSDm']))
    if 'FY2027Q3' in er:
        b = er['FY2027Q3']
        z['balance'] = dict(cashPlusMarketDebtUSDm=b['cash'] + b['marketDebt'],
                            broaderWithMarketEquityUSDm=b['cash'] + b['marketDebt'] + b['marketEquity'],
                            oneDayOfSalesProxyUSDm=amount(D(b['revenue']) / 91))
        if 'equity-oct' in events:
            x = events['equity-oct']
            z['balance']['equityCrossFootUSDm'] = b['marketEquity'] + x['nonmarketableUSDm'] + x['otherAssetsPublicEquityUSDm']
            z['balance']['nonmarketableLessPrivateUSDm'] = x['nonmarketableUSDm'] - x['privateUSDm']
    if 'debt-july' in events and 'debt-oct' in events:
        x = events['debt-oct']
        face = events['debt-july']['principalUSDm'] - x['maturityUSDm']
        z['debtOctober'] = dict(principalUSDm=face, carryingUSDm=face - x['discountAndCostUSDm'])
    return z


def option_cases(x, config, rate):
    """Compare a matched incumbent and candidate. Time zero is hypothetical, not a dated issuer action."""
    rows = []
    due, reuse, stop = (config[key] for key in ('purchaseDay','materialReuseDay','exerciseDeadlineDayInclusive'))
    fee, recovery = pct(config['cancellationFeePct']), pct(config['fallbackRecoveryOfCostPct'])
    premium = pct(config['optionPremiumPct'])
    ops = D(config['incrementalReviewUSDm'])
    false_hold = D(config['falseHoldUSDm'])
    for bp in config['poolSharesBp']:
        pool = D(x['supplyUSDm']) * bp / 10000
        for m in config['comparisons']:
            flexible = pool * pct(m['exercisablePct'])
            # Event loss avoided if timely exercised, net of both cancelled purchase and lost recovery.
            delta = (pv(flexible, due, rate) - pv(flexible * recovery, reuse, rate)
                     - pv(flexible * fee, stop, rate))
            def exercise(party):
                return bool(m[party+'Right'] and m[party+'Day'] <= stop and delta > 0)
            old, new = exercise('conventional'), exercise('candidate')
            on_event = (int(new) - int(old)) * max(delta, ZERO)
            contract_cost = (int(m['candidateRight']) - int(m['conventionalRight'])) * pool * premium
            fixed = contract_cost + ops
            event_net, clean_net = on_event - fixed, -(fixed + false_hold)
            pstar = -clean_net / (event_net - clean_net) if clean_net < 0 <= event_net else None
            net = {str(w): amount(pct(w)*event_net + (ONE-pct(w))*clean_net) for w in config['eventWeightsPct']}
            rows.append(dict(test=m['id'], poolBp=bp, testPoolUSDm=amount(pool), exercisableSliceUSDm=amount(flexible),
                             incumbentExercises=old, candidateExercises=new, grossIncrementOnShockUSDm=amount(on_event),
                             optionCostDifferenceUSDm=amount(contract_cost), shockNetUSDm=amount(event_net),
                             noShockNetUSDm=amount(clean_net), minimumShockWeightPct=ratio(pstar,1) if pstar is not None else None,
                             netAtShockWeightUSDm=net))
    return rows


def alternative_cases(config, rate):
    x = config
    face = D(x['invoiceFaceUSDm'])
    best = pv(x['netMaterialValueUSDm'], x['reuseDay'], rate)
    friction = D(x['requalifyAndAdaptUSDm']) + D(x['displacedContributionUSDm'])
    firm = D(x['firmCashStillDueUSDm'])
    rows = []
    for t in x['receiptDays']:
        factor = pv(1, t, rate)
        for discount in x['discountsPct']:
            alternative = face * (1 - pct(discount)) * factor - friction
            rows.append(dict(receiptDays=t, discountPct=discount, resaleNetAfterFirmUSDm=amount(alternative - firm),
                             reuseNetAfterFirmUSDm=amount(best - firm), incrementalVersusReuseUSDm=amount(alternative - best),
                             maximumDiscountPct=ratio(face - (best + friction) / factor, face)))
    return rows


def import_cases(event, config, rate, actual_published):
    x = config
    invoice = D(x['baseInvoiceUSDm'])
    cost = D(x['incrementalProductUSDm']) + D(x['inspectionAndHandlingUSDm'])
    alternative = D(x['compliantAlternativeContributionUSDm'])
    pass_rates = [0] if actual_published else x['hypotheticalPassThroughPct']
    rows = []
    for base in x['customsValuesUSDm']:
        duty = D(base) * pct(event['tariffPct'])
        for t in x['receiptDays']:
            factor = pv(1,t,rate)
            hurdle = (cost + alternative + duty) / factor
            for passed in pass_rates:
                contribution = (invoice + duty*pct(passed))*factor - cost - duty
                rows.append(dict(customsValueUSDm=base, receiptDays=t, passThroughPct=passed,
                                 dutyUSDm=amount(duty), contributionUSDm=amount(contribution),
                                 incrementalVersusAlternativeUSDm=amount(contribution - alternative),
                                 breakEvenInvoiceUSDm=amount(hurdle), signedRequiredPassThroughPct=ratio(hurdle - invoice, duty)))
    return rows


def credit_cases(pricing, config):
    # The original two-year offering yield is a scale reference only. No term structure or invoice spread inferred.
    face, base_days = D(config['invoiceUSDm']), config['referenceDays']
    rows = []
    for bp in config['syntheticRateAdditionsBp']:
        rate = pct(pricing['yieldPct'][0]) + D(bp)/10000
        early = pv(face,base_days,rate)
        for t in config['collectionDays']:
            late = pv(face,t,rate)
            rows.append(dict(simpleRatePct=amount(rate*100), collectionDays=t,
                             laterReceiptCostUSDm=amount(early - late), breakEvenSurchargePct=ratio(early-late,late)))
    return rows


def funding_cases(events, config):
    rows = []
    amt = D(config['fundingBlockUSDm'])
    time = D(config['fundingDays']) / config['dayBasis']
    for k, margin in [('loan40','floatingMarginBp'), ('loan55','termSofrMarginBp'), ('loan45','dailySofrMarginBp')]:
        if k not in events:
            continue
        terms = events[k]
        for base in config['sofrScenariosPct']:
            funding = amt*time*(pct(base) + D(terms[margin])/10000)
            fee = amt*time*terms['undrawnBp']/10000 if 'undrawnBp' in terms else None
            rows.append(dict(facility=k, syntheticBasePct=base, drawnCarryUSDm=amount(funding),
                             undrawnFeeUSDm=amount(fee), differenceUSDm=amount(funding-fee if fee is not None else None)))
    return rows


def collateral_cases(x, config, rate):
    debt = D(x['ddtl40DebtUSDm'])
    noncurrent = D(x['noncurrentRoundedUSDm'])
    current = D(x['currentUSDm']) * pct(config['currentCollectiblePct'])
    costs = D(config['seniorAndSaleCostsUSDm'])
    rows = []
    for days in config['saleDays']:
        factor = pv(1,days,rate)
        required = (debt / factor - current + costs) / noncurrent
        for h in config['noncurrentHaircutsPct']:
            value = max(ZERO, (noncurrent*(1 - pct(h)) + current - costs) * factor)
            shortfall = max(ZERO, debt - value)
            rows.append(dict(days=days, haircutPct=h, netCollateralPvUSDm=amount(value),
                             shortfallUSDm=amount(shortfall), conditionalSeverityPct=ratio(shortfall,debt),
                             signedBreakEvenHaircutPct=amount(100*(1-required))))
    return rows


def residual_cases(config):
    rows = []
    for usage in config['thirdPartyUsePct']:
        gross = D(config['periodCapUSDm']) * (1 - pct(usage))
        rows.append(dict(thirdPartyUsePct=usage, assumedFeeUSDm=amount(gross),
                         lessInternalUseValueUSDm=amount(gross * (1 - pct(config['economicUsePctOfResidual'])))))
    return rows


def support_cases(config, rate):
    rows = []
    for proceeds in config['netReplacementProceedsUSDm']:
        immediate = max(ZERO, D(config['effectiveGuaranteedSliceUSDm']) - proceeds)
        for fraction in config['laterReimbursementPct']:
            recovery = pv(immediate*pct(fraction),config['reimbursementDays'],rate)
            rows.append(dict(netReplacementProceedsUSDm=proceeds, reimbursementPct=fraction,
                             initialCashUSDm=amount(immediate), residualCostPvUSDm=amount(immediate-recovery)))
    return rows


def scenarios(data, config):
    if config['yearDays'] != 365:
        raise ValueError('This exercise uses 365-day simple discounting')
    ev = {r['id']:r for r in data['events']}
    inputs = {k:v.get('values', {}) for k,v in ev.items()}
    rate = pct(config['simpleDiscountPct'])
    out = {}
    def add(name, ids, fn):
        if set(ids) <= set(ev):
            out[name] = dict(known=max(ev[k]['known'] for k in ids), events=ids, outcomes=fn())
    add('option',['basis25'],lambda: option_cases(inputs['basis25'], config['option'], rate))
    add('reuse',['h20q1'],lambda: alternative_cases(config['reuse'], rate))
    add('cloud',['residual','terms'],lambda: residual_cases(config['cloud']))
    add('importSensitivity',['h200'],lambda: import_cases(inputs['h200'],config['import'],rate,False))
    add('importAtReportedPassThrough',['h200','h200-h1'],lambda: import_cases(inputs['h200'],config['import'],rate,True))
    add('tradeCredit',['price26','credit27'],lambda: credit_cases(inputs['price26'], config['credit']))
    add('support',['ports','ports-form'],lambda: support_cases(config['support'],rate))
    add('collateral',['loan40','cw27'],lambda: collateral_cases(inputs['cw27'],config['secured'],rate))
    for key in ('loan40','loan55','loan45'):
        add(key, [key], lambda: funding_cases({key:inputs[key]},config['secured']))
    return out


def report(through=LAST):
    with localcontext() as ctx:
        ctx.prec = 38
        data = records(through)
        return dict(through=through, limitation='Historical quantities and conditional tests only. No inferred mitigation, permission or firm-specific loss.',
                    published=data, diagnostics=working_capital(data), reconciliations=arithmetic(data),
                    conditionalTests=scenarios(data, read('assumptions')))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--through', type=day, default=LAST)
    p.add_argument('--section', choices=['published','diagnostics','reconciliations','conditionalTests'])
    args = p.parse_args()
    output = report(args.through)
    if args.section:
        output = {k: v for k, v in output.items() if k in ('through','limitation',args.section)}
    print(json.dumps(output, ensure_ascii=False, indent=2))
