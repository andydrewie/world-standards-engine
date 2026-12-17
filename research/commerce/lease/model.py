"""Bounded principal and ordinary coupon sensitivity. No live data or instructions."""
import argparse
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
LAST = '2026-12-17'
EXCEPTIONS = ('termination', 'principal-change', 'terms-unverified', 'lease-set-unknown')
PINS = {
    'sources.json': '57e2d8a966ef63c84204169e55dc2f35449ca1808d37ccfdd78da694aeda666f',
    'inputs.json': 'de6147024695c5d225113293183ad0e7319421a7dbe298323e0caa0046f7fae0',
    'cases.tsv': '5519292de833c169e7a5661104d0985679ab819ec8d1ee26affa98f4097c8956',
}


def pinned(name):
    raw = (BASE / name).read_bytes()
    if sha256(raw).hexdigest() != PINS[name]:
        raise ValueError(f'Changed receipt or input {name}')
    return raw.decode('utf-8')


def _day(value):
    if type(value) is str:
        try:
            parsed = date.fromisoformat(value)
            if parsed.isoformat() == value:
                return parsed
        except ValueError:
            pass
    raise ValueError('Use a valid YYYY-MM-DD date')


def _cutoff(value):
    if _day(value) > _day(LAST):
        raise ValueError(f'Research ends {LAST}')
    return value


def _exact(numerator, divisor):
    value, remainder = divmod(numerator, divisor)
    if remainder:
        raise ArithmeticError('fractional cent outside this study')
    return value


def _pair(en, zh):
    return {'en': en, 'zh': zh}


def _ref(book, key):
    term = book['terms'][key]
    source = book['documents'][term['source']]
    return dict(termId=key, locator=term['locator'], source=term['source'],
                passageSha256=term['sha256'],
                **{k: source[k] for k in ('url', 'sha256', 'knownOn', 'accession')})


def _payments(data):
    first, last = _day(data['firstPayment']), _day(data['maturity'])
    return [date(year, month, 15)
            for year in range(first.year, last.year + 1) for month in (5, 11)
            if first <= date(year, month, 15) <= last]


def _terms(data, book):
    unchanged = _exact(data['faceMinor'] * data['annualPrincipalBps'], 20_000)
    return {
        **{k: data[k] for k in (
            'issuer', 'parent', 'tenantDefined', 'security', 'issueDate', 'faceMinor',
            'firstPayment', 'maturity', 'couponBps', 'annualPrincipalBps', 'minimumDays')},
        'issuePriceBps': data['issuePriceBps'],
        'grossAtIssuePriceMinor': _exact(data['faceMinor'] * data['issuePriceBps'], 10_000),
        'secured': True, 'parentGuaranteesNotes': False,
        'originalFullInstallmentMinor': unchanged,
        **_ref(book, 'trigger'),
        'issuerRef': _ref(book, 'security'),
        'conditions': [_ref(book, k) for k in (
            'scope', 'rent', 'tenant', 'payment', 'principal', 'maturity', 'coupon',
            'modified', 'termination', 'prefund', 'holiday', 'reserve', 'waterfall',
            'guarantee', 'changes', 'amend')],
    }


def _maturity_table(row, book):
    fields = ('remaining2026', '2027', '2028', '2029', '2030', 'thereafter')
    *years, total = [n * 100_000 for n in row['securedColumnThousands']]
    if sum(years) != total:
        raise ValueError('issuer schedule does not reconcile')
    return {
        'annualMinor': dict(zip(fields, years, strict=True)), 'totalMinor': total,
        'periodEnd': row['periodEnd'], 'assumedFirstDate': row['assumedFirstDate'],
        **_ref(book, row['termId']),
    }


def _roll(blocks):
    fields = ('openingMinor', 'cashReceivedMinor', 'billedEarnedMinor',
              'straightLineMinor', 'closingMinor')
    for values in blocks.values():
        if sum(values[:4]) != values[4]:
            raise ValueError('rollforward mismatch')
    if any(a + b != c for a, b, c in zip(
            blocks['colocation'], blocks['hostedMining'], blocks['total'], strict=True)):
        raise ValueError('component mismatch')
    return {k: dict(zip(fields, (v * 100_000 for v in values), strict=True))
            for k, values in blocks.items()}


def _cash(row, book):
    amounts = _roll(row['deferredThousands'])
    col = amounts['colocation']
    change = row['operatingCashDeferredChangeThousands'] * 100_000
    return {
        'periodEnd': row['periodEnd'], 'knownOn': _ref(book, row['termId'])['knownOn'],
        'sources': [_ref(book, k) for k in row['termIds']],
        'deferred': amounts,
        'restrictedReserveMinor': row['restrictedReserveTenthsMillion'] * 10_000_000,
        'fundedCapexMinor': row['capexFundedTenthsMillion'] * 10_000_000,
        'ppePurchasesMinor': row['ppePurchasesThousands'] * 100_000,
        'cashFlowDeferredChangeMinor': change,
        'rollLessCashFlowMinor': col['closingMinor'] - col['openingMinor'] - change,
    }


def _cash_bridge(reports, book):
    if not reports:
        return None
    periods = [_cash(row, book) for row in reports]
    delta = None
    if len(reports) == 2:
        a, b = [row['deferredThousands'] for row in reports]
        increments = {}
        for k in a:
            if a[k][0] != b[k][0]:
                raise ValueError('different opening balances')
            increments[k] = [a[k][4], *(b[k][i] - a[k][i] for i in (1, 2, 3)), b[k][4]]
        delta = _roll(increments)
    return {
        'ytdDisclosures': periods, 'impliedQ3Deferred': delta,
        'warning': _pair(
            'Reported precision. Signed differences of cumulative figures do not establish '
            'individual cash payments, refunds, lease credits or available funds.',
            '依申報精度列示。累計數相減無法證明個別付款、退款、租金抵減或可動用資金。'),
        'leaseCreditBalanceMinor': None, 'spendableReserveMinor': None,
    }


def _timing(data, trigger=None):
    dates = _payments(data)
    minimum = timedelta(days=data['minimumDays'])
    first = next((d for d in dates if trigger and d - trigger >= minimum), None)
    previous = dates[dates.index(first) - 1] if first and first > dates[0] else None
    return {
        'triggerOn': trigger.isoformat() if trigger else None,
        'nominalFirstDate': first.isoformat() if first else None,
        'latestTriggerForFirst': (first - minimum).isoformat() if first else None,
        'previousPaymentDate': previous.isoformat() if previous else None,
        'daysToFirst': (first - trigger).days if first else None,
        'firstPrincipalMinor': None, 'maturityPrincipalMinor': None,
        'prefundRule': _pair(
            'Deposit sufficient installment funds with trustee or paying agent one Business Day '
            'before the applicable Payment Date. Confirm the calendar and holiday rule.',
            '分期還本款應於適用付款日前一個營業日足額存交受託人或付款代理人。須另核日曆及假日條款。'),
        'depositOn': None, 'bankSettlementOn': None,
    }


def _schedule(data, timing):
    dates = _payments(data)
    first = timing['nominalFirstDate']
    payment = _exact(data['faceMinor'] * data['annualPrincipalBps'], 20_000)
    outstanding = data['faceMinor']
    rows = []
    for d in dates:
        if d == dates[-1]:
            amount, kind = outstanding, 'maturity'
        elif first and d.isoformat() >= first:
            amount, kind = payment, 'installment'
        else:
            amount, kind = 0, 'no-amortization'
        # Omit the common May 6 issuance stub. Every retained coupon spans 180/360.
        coupon = None if d == dates[0] else _exact(outstanding * data['couponBps'], 20_000)
        outstanding -= amount
        rows.append({'nominalOn': d.isoformat(), 'kind': kind,
                     'openingPrincipalMinor': outstanding + amount,
                     'principalMinor': amount, 'regularCouponMinor': coupon,
                     'closingPrincipalMinor': outstanding})
        if d.isoformat() == first:
            timing['firstPrincipalMinor'] = amount
    timing['maturityPrincipalMinor'] = rows[-1]['principalMinor']
    return rows


def _later(data, trigger, timing, schedule):
    later = _timing(data, trigger + timedelta(days=1))
    rows = _schedule(data, later)
    shift = None
    if later['nominalFirstDate'] and later['nominalFirstDate'] != data['maturity']:
        shift = (_day(later['nominalFirstDate']) - _day(timing['nominalFirstDate'])).days
    deltas = []
    for a, b in zip(schedule[1:], rows[1:], strict=True):
        deltas.append({
            'nominalOn': a['nominalOn'],
            'principalDeltaMinor': b['principalMinor'] - a['principalMinor'],
            'regularCouponDeltaMinor': b['regularCouponMinor'] - a['regularCouponMinor'],
            'closingPrincipalDeltaMinor': b['closingPrincipalMinor'] - a['closingPrincipalMinor'],
        })
    return {
        'triggerOn': later['triggerOn'], 'nominalFirstDate': later['nominalFirstDate'],
        'firstDateShiftDays': shift, 'maturityPrincipalMinor': later['maturityPrincipalMinor'],
        'maturityPrincipalDeltaMinor': deltas[-1]['principalDeltaMinor'],
        'regularCouponDeltaMinor': sum(d['regularCouponDeltaMinor'] for d in deltas),
        'totalPrincipalDeltaMinor': sum(d['principalDeltaMinor'] for d in deltas),
        'differences': [d for d in deltas if d['principalDeltaMinor'] or d['regularCouponDeltaMinor']],
    }


def summary(as_of='2026-11-05', *, final_commencement='2029-10-31',
            credits_end='2029-10-31', exception=None):
    """Date inputs are hypothetical portfolio-wide facts, never inferred from reported totals."""
    _cutoff(as_of)
    if exception is not None and (type(exception) is not str or exception not in EXCEPTIONS):
        raise ValueError('Unknown exception')
    days = [_day(v) for v in (final_commencement, credits_end) if v is not None]
    data, book = (json.loads(pinned(name)) for name in ('inputs.json', 'sources.json'))
    public = _ref(book, 'trigger')['knownOn'] <= as_of
    reports = [r for r in data['disclosures'] if _ref(book, r['termId'])['knownOn'] <= as_of]
    terms = _terms(data, book) if public else None
    # Withheld terms include the deposit requirement before the filing day.
    timing = _timing(data)
    if not public:
        timing['prefundRule'] = None
    schedule, alternate = [], None
    if not public:
        state = 'terms-unavailable'
    elif exception is not None:
        state = 'exception-review'
    elif len(days) < 2:
        state = 'missing-evidence'
    elif min(days) < _day(data['issueDate']) or max(days) > _day(data['maturity']):
        state = 'input-scope-review'
    else:
        trigger = max(days)
        timing = _timing(data, trigger)
        first = timing['nominalFirstDate']
        if first == data['firstPayment']:
            state = 'stub-review'
        else:
            schedule = _schedule(data, timing)
            if first is None or first == data['maturity']:
                state = 'maturity-only'
            else:
                state = 'conditional'
                alternate = _later(data, trigger, timing, schedule)
    explanation = {
        'terms-unavailable': _pair('The executed terms were outside the dated public file.',
                                   '當日公開資料尚無簽立條款。'),
        'conditional': _pair('The later assumed milestone controls. Compare one day later.',
                             '以兩個假設條件中較晚者為準，另試延後一日。'),
        'stub-review': _pair('The first date overlaps the initial long interest period. '
                             'Confirm the first accrual before sizing principal.',
                             '首期跨越發行後的首段長計息期。須先核實首期計算方式。'),
        'maturity-only': _pair('No separate installment before maturity. '
                               'All remaining face is counted once at maturity.',
                               '到期前無另一期分期還本。到期日僅計一次剩餘本金。'),
        'missing-evidence': _pair('Both dates across all covered leases are required.',
                                  '須有完整涵蓋所有適用租約的兩個日期。'),
        'input-scope-review': _pair('Use dates from issuance through maturity.',
                                    '情境範圍僅限發行日至到期日。'),
        'exception-review': {
            'termination': _pair('Check deferral, replacement, reserve relief, redemption and default.',
                                 '須查遞延、替代租約、儲備例外、贖回及違約條件。'),
            'principal-change': _pair('Rebuild the installment base and adjustments under §14.03.',
                                      '須依第14.03條重核分期基數與調整。'),
            'terms-unverified': _pair('Verify current terms, consents and payment history.',
                                      '須核實現行條款、同意及付款紀錄。'),
            'lease-set-unknown': _pair('Reconcile covered agreements, amendments and projects.',
                                       '須比對適用協議、修訂及專案範圍。'),
        }.get(exception),
    }
    warning = _pair(
        'Hypothetical dates and unchanged principal terms. Nominal dates only. '
        'Common first interest period omitted. A timing change establishes neither free cash '
        'nor savings. No live confirmation, payment instruction or H20 attribution.',
        '日期屬假設，原本金條款維持不變。僅列名義日期，略去兩案相同的首段利息。'
        '時點改變無法證明可用現金或節省金額。未核實現況，無付款授權，與 H20 無可歸因關係。')
    return {
        'asOf': as_of, 'state': state, 'reason': explanation[state],
        'currency': 'USD', 'minorUnit': 'cent', 'terms': terms,
        'assumptions': {
            'finalCommencement': final_commencement, 'creditsEnd': credits_end,
            'exception': exception, 'hypothetical': True, 'aggregateDates': True,
            'ordinaryConditionsAssumed': state in ('conditional', 'maturity-only'),
        },
        'timing': timing, 'schedule': schedule, 'alternate': alternate,
        'issuerSchedule': _maturity_table(reports[-1], book) if reports else None,
        'cashBridge': _cash_bridge(reports, book), 'warnings': warning,
        'actualBenefitMinor': None, 'availableCashMinor': None, 'verifiedTriggerOn': None,
        'permissions': {'pay': False, 'release': False, 'trade': False, 'approve': False},
    }


def _dollars(cents):
    if cents is None:
        return '—'
    return f'USD {cents // 100:,}.{cents % 100:02d}'


def render(result, zh=False):
    lang = 'zh' if zh else 'en'
    timing = result['timing']
    lines = [f"{result['asOf']} · {result['state']}", result['reason'][lang]]
    if result['terms']:
        terms = result['terms']
        lines.append(f"{terms['issuer']} · {terms['security']}")
    if timing['triggerOn']:
        lines.extend([
            ('假設較晚條件日 ' if zh else 'Later assumption ') + timing['triggerOn'],
            ('名義首個符合日期 ' if zh else 'First eligible nominal date ') +
            (timing['nominalFirstDate'] or '—'),
            ('該日本金 ' if zh else 'Principal on that date ') + _dollars(timing['firstPrincipalMinor']),
            ('到期日本金 ' if zh else 'At maturity ') + _dollars(timing['maturityPrincipalMinor']),
            timing['prefundRule'][lang],
        ])
    if result['alternate']:
        alt = result['alternate']
        lines.append(('假設晚一日 ' if zh else 'One day later ') +
                     f"{alt['triggerOn']} → {alt['nominalFirstDate']}")
        lines.append(('額外普通票息 ' if zh else 'Additional regular coupons ') +
                     _dollars(alt['regularCouponDeltaMinor']))
    if result['issuerSchedule']:
        src = result['issuerSchedule']
        lines.append(('申報假設首期 ' if zh else 'Filing assumption ') +
                     f"{src['assumedFirstDate']} · {src['locator']}")
    return '\n'.join(lines + [result['warnings'][lang]])


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--as-of', default='2026-11-05')
    args.add_argument('--final-commencement', default='2029-10-31', metavar='DATE|unknown')
    args.add_argument('--credits-end', default='2029-10-31', metavar='DATE|unknown')
    args.add_argument('--exception', choices=EXCEPTIONS)
    args.add_argument('--zh', action='store_true')
    args.add_argument('--json', action='store_true')
    opts = vars(args.parse_args())
    zh, machine = opts.pop('zh'), opts.pop('json')
    for k in ('final_commencement', 'credits_end'):
        if opts[k] == 'unknown':
            opts[k] = None
    try:
        result = summary(**opts)
    except ValueError as exc:
        args.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2) if machine else render(result, zh))


if __name__ == '__main__':
    main()
