"""Incremental value of an optional enhanced check. All inputs fictional."""
from argparse import ArgumentParser
import csv
from datetime import date, timedelta
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCK = 'ea4668916dc22893f15db8b9284730409f569adf138c4be4bae32c1d1c9f2e00'
N, A, D, M, K = 100_000, 1_000, 800, 500, 250   # requests, adverse, timely adverse, addressable, protected


def check(condition, label):
    if not condition:
        raise ValueError(label)


def inputs(folder):
    lock = (HERE / 'lock.sha256').read_bytes()
    check(sha256(lock).hexdigest() == LOCK, 'design and input lock')
    source = {}
    for row in lock.decode().splitlines():
        digest, name = row.split('  ')
        raw = ((HERE if name == 'design.md' else folder) / name).read_bytes()
        check(sha256(raw).hexdigest() == digest, name)
        if name.endswith('.json'):
            source[name] = json.loads(raw)
        if name.endswith('.tsv'):
            source[name] = list(csv.DictReader(raw.decode().splitlines(), delimiter='\t'))
    return source


# T is timely, E successful if exercised, B protected, P the common addressable set if imposed.
# Four data regimes. In the last regime, E = T intersect P has an unknown size.
def bounds(a, d, k, e, m):
    if m is None:
        return max(0, e - k), min(e, a - k)
    if e is None:
        return max(0, d + m - k - a), min(d, m - k)
    return max(0, e - k), min(e, m - k)


def witness(a, d, k, e, m, u):
    # Construct an explicit partition. Outside a common pool, failures can fall anywhere in E's complement.
    size = a if m is None else m
    if e is None:
        e = u + max(0, d - u - (a - size))
    both = e - u
    cells = [both, k - both, u, size - k - u, a - size]
    check(min(cells) >= 0 and sum(cells) == a, 'partition')
    check(0 <= d - e <= (a - size if m is not None else a - e), 'placement of timely failures')
    return dict(zip(['both', 'deskOnly', 'enhancedOnly', 'neitherInside', 'outside', 'timelyFailures'],
                    cells + [d - e]))


def exhaustive():
    # Enumerate labelled sets before projecting to counts. At most 2^15 assignments at size 5.
    support, n = {}, 0
    for a in range(1, 6):
        for t, b, p in product(range(1 << a), repeat=3):
            n += 1
            d, k, m = t.bit_count(), b.bit_count(), p.bit_count()
            e = (t & p).bit_count()
            u = (t & p & ~b).bit_count()
            keys = [(a, d, k, e, None)]
            if b & ~p == 0:
                keys += [(a, d, k, e, a - d + e), (a, d, k, e, m), (a, d, k, None, m)]
            for key in keys:
                support.setdefault(key, set()).add(u)
    for key, observed in support.items():
        lo, hi = bounds(*key)
        check(observed == set(range(lo, hi + 1)), ('support', key))
        for u in observed:
            witness(*key, u)
    return {'labelledSetAssignments': n, 'distinctProjectedArgumentTuples': len(support)}


def population(cfg, published):
    timely = N * cfg['access_bps'] // 10_000
    gain, fee = cfg['downside'], cfg['fee']
    cost = cfg['days'] * cfg['per_day']
    check((timely, cfg['effectiveness_bps'], cfg['false_bps'], cfg['preserved_bps']) ==
          (80_000, 5_000, 100, 0), 'selection assumptions')

    def mistakes(d):
        return Q((timely - d) * cfg['false_bps'], 10_000)

    def net(u, d=D, harm=cost):
        return (u * gain - mistakes(d) * harm) / N - fee

    original = {str(d): net(Q(d, 2), d) for d in (0, 500, D, A)}
    check(original[str(D)] == Q(published), 'reference replication')
    cross = -original['0'] / (original[str(A)] - original['0'])
    check(cross == Q(655, 1251), 'adverse reply threshold')
    result = dict(publishedMinor=original, publishedThresholdFraction=cross, fullMistakes=mistakes(D))
    e = D // 2
    variants = {'separate': (e, None), 'common': (e, A-D+e),
                'common500': (e, M), 'marginal500': (None, M)}
    for name, (effective, pool) in variants.items():
        def case(k):
            key = A, D, k, effective, pool
            r = bounds(*key)
            return {'newRescues': r, 'netMinor': [net(u) for u in r],
                    'witnesses': [witness(*key, u) for u in r]}
        result[name] = {'zeroProtected': case(0), 'protected250': case(K)}
        groups = {'strictGo': [], 'unresolved': [], 'noPositive': []}
        for k in range(1 + (A if pool is None else pool)):
            lower, upper = case(k)['netMinor']
            sign = 'strictGo' if lower > 0 else 'noPositive' if upper <= 0 else 'unresolved'
            groups[sign].append(k)
        for values in groups.values():
            if values:
                check(values == list(range(values[0], values[-1] + 1)), 'noncontiguous band')
        result[name]['protectedCountRanges'] = {g: [v[0], v[-1]] if v else [] for g, v in groups.items()}
    endpoints = [net(u, d) for d in range(0, A+1, 2) for u in bounds(A, d, K, d//2, M)]
    result['common500Protected250UnobservedEvenDMinor'] = [min(endpoints), max(endpoints)]
    result['common500AdjacentMinor'] = {
        str(k): [net(u) for u in bounds(A, D, k, e, M)] for k in (138, 139, 238, 239)}
    lo, hi = bounds(A, D, K, e, M)
    max_cost = Q(hi * gain - N * fee)
    f = mistakes(D)
    result['sensitivity'] = {
        'jointBeforeFeeMinor': [net(u) + fee for u in (lo, hi)],
        'maxIrreversibleHarmPerMistakeMinorAtUpper': max_cost / f,
        'breakEvenNewMistakesAtUpper': max_cost / cost,
        'perRequestMinorByReversibleDays': {str(i): [net(u, harm=i*cfg['per_day']) for u in (lo, hi)]
                                           for i in (0, 1, 2)},
        'aggregateMinorByHarmAtUpper': {str(h): max_cost - h*f for h in (252525, 252526)},
        'aggregateMinorByNewMistakesAtUpper': {str(j): max_cost - j*cost for j in (499, 500, 501)},
        'strictMinimumNewRescues': (fee*N + f*cost) // gain + 1,
    }
    check(result['common500']['protectedCountRanges'] ==
          {'strictGo': [0, 138], 'unresolved': [139, 238], 'noPositive': [239, 500]}, 'bands')
    check(result['sensitivity']['breakEvenNewMistakesAtUpper'] == 500, 'false-stop cutoff')
    return result


def calendar(source, r, gain, fee, first, expiry, lags):
    # R is the full-portfolio mean incremental benefit net of marginal false holds, before lookup.
    # Aggregate policy choice for each data model. No sorting by outcomes of individual requests.
    premium = fee['D'] - fee['C']
    out = {}
    for end in (expiry, date(2025, 6, 6), date(2025, 6, 3)):
        pairs, groups = {}, {}
        for c, d in product(lags, repeat=2):
            timely_c = first['C'] + timedelta(days=c) <= end
            timely_d = first['D'] + timedelta(days=d) <= end
            label = ('C' if timely_c else '') + ('D' if timely_d else '') or 'none'
            pairs[f'{c},{d}'] = label
            v = {x: [timely * y - fee[x] for y in r] for x, timely in [('C',timely_c),('D',timely_d)]}
            gap = [yd - max(0, yc) for yc, yd in zip(v['C'], v['D'])]
            stats = {'compareFixedPurchasesSingleSuccessDMinusCMinor': (timely_d - timely_c)*gain - premium,
                     'DVsBestOptionalIncumbentMinor': sorted(gap),
                     'DVsRequiredSubstitutableCMinor': sorted(yd - yc for yc, yd in zip(v['C'], v['D']))}
            check(groups.setdefault(label, stats) == stats, 'timing grouping')
        out[str(end)] = {'byLagCThenD': pairs, 'byGroup': groups,
                         'counts': {g: list(pairs.values()).count(g) for g in sorted(groups)}}
    base = out[str(expiry)]
    check(base['counts'] == {'C': 2, 'CD': 10, 'D': 20, 'none': 4}, 'lag sweep')
    check(out['2025-06-06']['counts'] == {'D': 18, 'none': 18}, 'early commitment')
    check(out['2025-06-03']['counts'] == {'none': 36}, 'expired')
    row = {(x['scene'], x['at'], x['from'], x['to']): x for x in source['option/sensitivity.tsv']}
    receipt = row['receipt', 'deadline', 'C', 'D']
    for i in lags:
        label = base['byLagCThenD'][f'{i},{i}']
        check(base['byGroup'][label]['compareFixedPurchasesSingleSuccessDMinusCMinor'] ==
              int(receipt[f'effectiveNetMinorLag{i}']), 'single order replication')
    check(base['byGroup']['C']['compareFixedPurchasesSingleSuccessDMinusCMinor'] == -10_008_000,
          'reverse outcome')
    out['onlyDInTimeCreditThresholdsMinor'] = {
        'anyPositiveAbove': fee['D'] - max(r), 'strictPositiveGuaranteedAbove': fee['D'] - min(r)}
    out['onlyDInTimeNetMinorByAvoidedCostMinor'] = {
        str(a): [v - fee['D'] + a for v in r]
        for a in (0, 1168, 1169, 11168, 11169, fee['C'])}
    check(out['onlyDInTimeNetMinorByAvoidedCostMinor']['1169'][1] == 1 and
          out['onlyDInTimeNetMinorByAvoidedCostMinor']['11169'][0] == 1, 'credit boundaries')
    out['incrementalOneDayBilateralCostAtFeeParityMinor'] = premium
    out['timelySubstitutePriceComparisonMinor'] = {str(x): x-premium for x in range(premium-1, premium+2)}
    return out


def clerical(source, expiry, fee, daily):
    events = source['experiments/observations.json']['daily']['scenes']['clerical']['exporter']
    def held(channel, day):
        last = max((m for m in events[channel]['movements'] if m['on'] <= str(day)), key=lambda m: m['on'])
        return last['handoff'] == 'hold-proposal'
    holds = {x: [held(x, expiry + timedelta(days=i)) for i in range(3)] for x in 'ACD'}
    check(holds == {'A': [False, True, False], 'C': [True, True, False], 'D': [True, True, False]},
          'active hold days')
    for row in source['option/sensitivity.tsv']:
        x = row['from']
        if (row['scene'], row['at'], x in 'AC', row['to']) == ('clerical','end',True,'D'):
            delta = holds['D'].index(False) - holds[x].index(False)
            check(-int(row['legitimateNetMinor']) == delta*daily + fee['D'] - fee.get(x, 0), 'clerical')
    return dict(onHoldJune8to10=holds, extraActiveHoldDayVsA=sum(holds['D'])-sum(holds['A']))


def queue(published, gain, fee, first, expiry):
    duration = timedelta(days=2)
    seats = ('one','two','three')
    out = {}
    for n in range(4):
        policy = 'D'*n + 'C'*(3-n)
        start = first['D']
        done = {}
        for case, channel in zip(seats, policy):
            start = max(start, first[channel]) + duration
            if start <= expiry:
                done[case] = str(start)
        old = {'lookupMinor': sum(fee[x] for x in policy), 'canRequestOn': done}
        check(published[policy + '-2-1'] == old, 'published schedule')
        cost = n * fee['D']
        choices = {}
        for reserve in (False, True):
            order = list(seats[:n])
            order.insert(1 if reserve else n, 'routine')
            current = first['D']
            finish = {}
            for case in order:
                ready = date(2025, 6, 6) if case == 'routine' else first['D']
                current = max(current, ready) + duration
                if current <= expiry:
                    finish[case] = str(current)
            marginal = {}
            for value in (0, gain):
                for capacity in range(3):
                    units = min(capacity, sum(x in finish for x in seats))
                    marginal[f'routine{value}Cap{capacity}'] = units*gain - cost - value*('routine' not in finish)
            choices['preserve' if reserve else 'enhancedFirst'] = dict(
                finish=finish, batchVsIncumbentMinor=marginal)
        out[str(n)] = dict(published=old, optionalLookupMinor=cost, **choices)
    key = f'routine{gain}Cap2'
    check([out[str(n)]['enhancedFirst']['batchVsIncumbentMinor'][key] for n in range(4)] ==
          [0, 9_977_000, 9_954_000, 9_931_000], 'displacement')
    y = gain - fee['D']
    out['incrementFromBuyingSecondIfTwoEffectiveMinorByForegoneRoutineMinor'] = {
        str(x): y-x for x in range(y-1, y+2)}
    return out


def clean(x):
    if isinstance(x, Q):
        return int(x) if x.denominator == 1 else str(x)
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (tuple, list)):
        return [clean(v) for v in x]
    return x


def study(folder):
    source = inputs(folder)
    ref = source['experiments/observations.json']['thresholds']['reference']
    cfg = ref['assumed']
    assumptions = source['option/assumptions.json']
    prior = source['incumbents/results.json']
    single = prior['singleOrder']
    fee = {k: v['feeMinor'] for k, v in single['access'].items()}
    first = {k: date.fromisoformat(v['first']) for k, v in single['access'].items()}
    expiry = date.fromisoformat(single['asOf'])
    gain = cfg['downside']
    check(fee['D'] == cfg['fee'] and gain == single['endpointMinor'] == assumptions['default']['stakeMinor']
          and cfg['per_day'] == assumptions['default']['dailyCostMinor'], 'fee and stake convention')
    population_results = population(cfg, ref['derived']['expectedChangeAtOnePctMinor'])
    return clean({'designAndSourcesSHA256': LOCK, 'units': 'USD cents, rational where needed. Fictional.',
        'assumptions': dict(requests=N, adverse=A, timelyAdverse=D, protected=K, commonAddressable=M,
                            feeMinor=fee, first={x:str(y) for x,y in first.items()}, expiry=str(expiry), **cfg),
        'smallSetExhaustion': exhaustive(), 'population': population_results,
        'calendar': calendar(source, population_results['sensitivity']['jointBeforeFeeMinor'],
                             gain, fee, first, expiry, assumptions['lagDays']),
        'clerical': clerical(source, expiry, fee, cfg['per_day']),
        'queue': queue(prior['schedules'], gain, fee, first, expiry)})


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=HERE.parents[2], help='repository root')
    parser.add_argument('--check', action='store_true', help='compare with stored results')
    args = parser.parse_args()
    data = study(args.root / 'research/commerce')
    rendered = json.dumps(data, indent=2, sort_keys=True) + '\n'
    if args.check:
        check(rendered == (HERE/'results.json').read_text(), 'results differ')
        print('Verified input hashes, published controls, bounds, timing, displacement and results.')
    else:
        print(rendered, end='')
