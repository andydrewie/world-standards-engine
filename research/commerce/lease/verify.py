"""Offline evidence, chronology and arithmetic checks. Never download or execute an exhibit."""
import argparse
import csv
from datetime import date, datetime, timedelta
from fractions import Fraction
from io import StringIO
from itertools import product
import json
from pathlib import Path
import re

if __package__:
    from . import model, polaris, supplier
    from .evidence import digest, normalized
else:
    import model
    import polaris
    import supplier
    from evidence import digest, normalized


# Complete the two operational qualifications beyond the initial passage windows.
# Use the same normalized NOTES receipt and keep the original source ledger stable.
QUALIFICATIONS = {
    'withdrawal': (270785, 271754, 'c7b33aec25a68ce1fac92c6d288b42b1ba019c64ee1ff4409bcd0e1944fa1eb8'),
    'lateAccrual': (401809, 402224, 'b6d487d7cbf1a8f69041f1d1589d49e57547c65e295914d930fb4aa40ef078a0'),
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def source_checks(book):
    docs = book['documents']
    anchors = book['terms']
    check(len(set(s['url'] for s in docs.values())) == len(docs), 'duplicate URLs')
    check(set(docs) == {s['source'] for s in anchors.values()}, 'coverage')
    for k, s in docs.items():
        known = max(s['filedOn'], datetime.fromisoformat(s['acceptedUtc']).date().isoformat())
        check(s['reportOn'] <= s['filedOn'] and known == s['knownOn'] <= s['checkedOn']
              <= model.LAST, k + ' time')
        check(s['url'].startswith('https://www.sec.gov/Archives/edgar/data/1839341/'
                                  + s['accession'].replace('-', '') + '/'), k + ' locator')
        check(Path(s['file']).name == s['file'] and s['bytes'] > 0, k + ' local key')
        for h in ('sha256', 'textSha256'):
            check(re.fullmatch('[0-9a-f]{64}', s[h]), k + ' digest')
    for k, s in anchors.items():
        check(0 <= s['start'] < s['end'] and s['locator']
              and re.fullmatch('[0-9a-f]{64}', s['sha256']), k + ' anchor')
    previous = model.BASE.parent / 'nv-downstream' / 'sources.json'
    if previous.exists():
        prior = {s['id']: s for s in json.loads(previous.read_text('utf-8'))['sourceRecords']}
        for k in ('ANNUAL', 'Q1', 'Q2', 'Q3'):
            prior_row = prior[docs[k]['file'].removesuffix('.html')]
            check(all(prior_row[f] == docs[k][f] for f in ('url', 'sha256', 'bytes'))
                  and prior_row['known'] == docs[k]['knownOn'], k + ' prior study')


def _original(folder, row):
    raw = (folder / row['file']).read_bytes()
    check(len(raw) == row['bytes'] and digest(raw) == row['sha256'], row['file'] + ' bytes')
    return raw


def raw_checks(book, data, folder, snapshot):
    docs = book['documents']
    if snapshot:
        latest = json.loads(_original(folder, book['submissions']))['filings']['recent']
        check(latest['acceptanceDateTime'][0] == book['submissions']['newestAcceptanceUtc'],
              'index date')
        screened = {a for i, a in enumerate(latest['accessionNumber'])
                    if latest['form'][i] in ('10-Q', '10-Q/A', '8-K', '8-K/A')
                    and '2026-05-06' <= latest['filingDate'][i] <= model.LAST}
        check(screened == {s['accession'] for s in docs.values()
                           if s['form'].startswith(('10-Q', '8-K'))}, 'screened filings')
        for k, s in docs.items():
            idx = latest['accessionNumber'].index(s['accession'])
            for field, target in (('filingDate', 'filedOn'), ('acceptanceDateTime', 'acceptedUtc'),
                                  ('reportDate', 'reportOn'), ('form', 'form')):
                check(latest[field][idx] == s[target], k + ' index ' + field)
            if k not in ('NOTES', 'POLARIS'):
                check(s['url'].endswith('/' + latest['primaryDocument'][idx]), k + ' document')
    spans = {}
    for k, doc in docs.items():
        text = normalized(_original(folder, doc))
        check(digest(text.encode()) == doc['textSha256'], k + ' normalized digest')
        # Prior reports distinguish the financial statement opinion, ICFR opinion
        # and gross contractual amounts before refinancing. Check the full bodies.
        if k == 'ANNUAL':
            check('present fairly, in all material respects' in text
                  and 'adverse opinion on the effectiveness' in text
                  and '/s/ KPMG LLP' in text
                  and '2029 460,000 — 2030 — — Thereafter 625,000 — Total $ 1,085,000 $ —' in text,
                  'FY 2025 statements pp.66–67 and Note 8 p.91')
        if k == 'Q1':
            check('Notes payable 2,085,000 1,085,000' in text
                  and 'Term Loan Facility Remaining 2026 $ — $ — 2027 — 1,000,000' in text
                  and 'Total $ 1,085,000 $ 1,000,000' in text, 'March Note 6 pp.20–21')
        if k in ('Q2', 'Q3'):
            check('Notes payable 4,385,000 1,085,000' in text
                  and 'Proceeds from the issuance of debt 4,275,250' in text,
                  'after refinancing ' + k)
        if k == 'NOTES':
            for name, (a, b, pin) in QUALIFICATIONS.items():
                spans[name] = text[a:b]
                check(digest(spans[name].encode()) == pin, name + ' qualification')
        for name, ref in book['terms'].items():
            if ref['source'] == k:
                part = text[ref['start']:ref['end']]
                check(ref['end'] <= len(text) and digest(part.encode()) == ref['sha256'],
                      name + ' passage')
                spans[name] = part
    # Presence in the cited passage supplements byte checks. It cannot test legal meaning.
    for key, tests in {
        'trigger': ['15 or more days', 'later of', 'abatement of all revenue credits',
                    'each Datacenter Lease'],
        'rent': ['all conditions', 'full amount of all lease payments', 'begin to accrue'],
        'scope': ['Austin, Texas', 'excluding Real Estate Leases', 'change orders'],
        'issuer': [data['issuer'].upper()], 'security': ['$3.3 billion', '99.250%'],
        'payment': ['May 15 and November 15', 'November 15, 2026'],
        'withdrawal': ['excess funds', 'may be withdrawn', 'duty to monitor'],
        'lateAccrual': ['interest shall be paid on the unpaid principal'],
        'principal': ['11.5% per annum', 'semi-annually', 'fifteenth Business Day'],
        'prefund': ['One Business Day prior', 'interest will cease to accrue'],
        'coupon': ['7.750% per annum', '360-day year'],
        'maturity': ['May 15, 2031'], 'termination': ['six-month', 'twelve-month'],
        'reserve': ['$343 million', 'next Payment Date'], 'guarantee': ['not guaranteed'],
        'polarisTrigger': ['on or prior to December 31, 2026', '$40,000,000',
                           'within ten (10) Business Days'],
        'polarisESA': ['Maximum Demand', 'can no longer be reduced'],
        'polarisSeptember': ['prior to December 31, 2026', 'had not been satisfied', '422,865'],
        'blockPrior': ['64.8 million', '36.6 million', 'January 2026'],
        'blockAmount': ['41,948 — 41,948'], 'blockYtd': ['— — 41,948'],
        'blockExit': ['Block, Inc. and Proto Global LLC', 'all future delivery obligations'],
    }.items():
        check(all(test in spans[key] for test in tests), key + ' text check')
    for report in data['disclosures']:
        key = report['termId']
        secured = [f'{n:,}' for n in report['securedColumnThousands'] if n]
        check(all(val in spans[key] for val in secured) and 'November 15, 2029' in spans[key],
              key + ' schedule')
        reserve = report['restrictedReserveTenthsMillion']
        check(f'{reserve//10}.{reserve%10} million' in spans.get(key + 'Notes', spans[key]),
              key + ' restricted funds')
        cash = spans[key + 'Cash']
        for name in ('ppePurchasesThousands', 'operatingCashDeferredChangeThousands'):
            check(format(report[name], ',') in cash, key + ' ' + name)
        check('180.9 million was funded by CoreWeave' in spans[key + 'Fund'], key + ' funded')
        # Confirm all three reported columns on every row, with signs and em dash for zero.
        def cell(num):
            return '—' if not num else f'({-num:,})' if num < 0 else f'{num:,}'
        table = spans[key + 'Def'].replace('$ ', '')
        d = report['deferredThousands']
        for values in zip(d['colocation'], d['hostedMining'], d['total'], strict=True):
            check(' '.join(map(cell, values)) in table, key + ' row ' + str(values))


def controls(row, when):
    check(row['actualBenefitMinor'] is None and row['permissions']
          and all(p is False for p in row['permissions'].values()), 'authority')
    def walk(v):
        if isinstance(v, dict):
            check(v.get('knownOn', when) <= when, 'future source')
            for k, child in v.items():
                if k.endswith('Minor'):
                    check(child is None or type(child) is int or k == 'annualMinor', k)
                walk(child)
        elif isinstance(v, list):
            for child in v:
                walk(child)
    walk(row)


def cases():
    total = 0
    for f in csv.DictReader(StringIO(model.pinned('cases.tsv')), delimiter='\t'):
        def param(key):
            return None if f[key] == '-' else f[key]
        r = model.summary(f['asOf'], final_commencement=param('rent'),
                          credits_end=param('allCredits'), exception=param('exception'))
        controls(r, f['asOf'])
        t = r['timing']
        observed = {'state': r['state'], 'nominalFirstDate': t['nominalFirstDate'],
                    'firstPrincipalMinor': t['firstPrincipalMinor'],
                    'maturityPrincipalMinor': t['maturityPrincipalMinor'],
                    'plusOneDayShift': (r['alternate'] or {}).get('firstDateShiftDays')}
        for k, value in observed.items():
            check(('-' if value is None else str(value)) == f[k], (f['case'], k, value, f[k]))
        if r['state'] not in ('conditional', 'maturity-only'):
            check(not r['schedule'] and r['alternate'] is None, f['case'] + ' hold')
        check(model.render(r) and model.render(r, True), 'bilingual')
        total += 1
    return total


def date_sweep():
    # Independent April/October cutoffs in chronological order. Check every date pair
    # (issue, d), with opposite ordering exercised in the dated cases.
    due = ['2026-11-15', '2027-05-15', '2027-11-15', '2028-05-15', '2028-11-15',
           '2029-05-15', '2029-11-15', '2030-05-15', '2030-11-15', '2031-05-15']
    thresholds = [d[:5] + ('04-30' if d[5:7] == '05' else '10-31') for d in due]
    start = date(2026, 5, 6)
    total = (date(2031, 5, 15) - start).days + 1
    step, face = 18_975_000_000, 330_000_000_000
    for offset in range(total):
        day = start + timedelta(days=offset)
        s = day.isoformat()
        eligible = sum(boundary < s for boundary in thresholds)
        r = model.summary(final_commencement=start.isoformat(), credits_end=s)
        check(r['timing']['nominalFirstDate'] == (due + [None])[eligible], s)
        if eligible == 0:
            check(r['state'] == 'stub-review' and r['schedule'] == [], s + ' stub')
            continue
        rows = r['schedule']
        check([row['nominalOn'] for row in rows] == due, s + ' dates')
        for i, item in enumerate(rows):
            opening = face - step * max(0, i - eligible)
            principal = opening if i == 9 else step * int(i >= eligible)
            expected = Fraction(opening * 31, 800) if i else None
            check((item['openingPrincipalMinor'], item['principalMinor'], item['regularCouponMinor'],
                   item['closingPrincipalMinor']) == (opening, principal, expected, opening - principal),
                  s + ' ' + str(i))
        if eligible >= 9:
            check(r['state'] == 'maturity-only' and r['alternate'] is None, s + ' maturity')
            continue
        alt = r['alternate']
        changed = s == thresholds[eligible]
        diff = step * int(changed)
        check(alt['maturityPrincipalDeltaMinor'] == diff and alt['totalPrincipalDeltaMinor'] == 0
              and alt['regularCouponDeltaMinor'] == Fraction(diff * (9 - eligible) * 31, 800)
              and alt['nominalFirstDate'] == due[eligible + int(changed)], s + ' one-day change')
    return total


def disclosure_checks():
    for when, terms, disclosure in [
            ('2026-05-05', False, None), ('2026-05-06', True, None),
            ('2026-07-27', True, None), ('2026-07-28', True, 'june'),
            ('2026-11-04', True, 'june'), ('2026-11-05', True, 'september'),
            ('2026-12-17', True, 'september')]:
        row = model.summary(when)
        controls(row, when)
        check(bool(row['terms']) == terms and not row['verifiedTriggerOn'], when)
        issuer = row['issuerSchedule']
        bridge = row['cashBridge']
        check((issuer or {}).get('termId') == disclosure, when + ' report')
        if not disclosure:
            check(bridge is None, when + ' cash')
            continue
        expected = [sum(a['principalMinor'] for a in row['schedule']
                        if int(a['nominalOn'][:4]) == y) for y in range(2026, 2032)]
        check(list(issuer['annualMinor'].values()) == expected
              and issuer['assumedFirstDate'] == row['timing']['nominalFirstDate'], when)
        ytd = bridge['ytdDisclosures']
        check(ytd[0]['rollLessCashFlowMinor'] == 100_000
              and all(y['fundedCapexMinor'] == 18_090_000_000 for y in ytd), when)
        check(bridge['leaseCreditBalanceMinor'] is None
              and bridge['spendableReserveMinor'] is None, when)
        delta = bridge['impliedQ3Deferred']
        if disclosure == 'june':
            check(delta is None and len(ytd) == 1, when + ' cutoff')
        else:
            check(len(ytd) == 2 and ytd[1]['rollLessCashFlowMinor'] == 0, when)
            check(delta['hostedMining']['cashReceivedMinor'] == -161_300_000
                  and delta['total']['cashReceivedMinor'] == -82_500_000
                  and list(delta['colocation'].values()) == [
                      65_228_800_000, 78_800_000, -5_473_000_000, -2_531_700_000,
                      57_302_900_000], when + ' implied change')
    r = model.summary()
    check(r['terms']['grossAtIssuePriceMinor'] == 327_525_000_000, 'issue proceeds')
    check(r['alternate']['regularCouponDeltaMinor'] == 2_205_843_750, 'default coupon')
    for bad in [True, False, '2026-11-31', '2026-W45-1', '20261105', '2026-1-1',
                '2026-11-05Z', ' 2026-11-05', [], {}, 20261105]:
        for key in ('as_of', 'final_commencement', 'credits_end', 'exception'):
            reject(model.summary, **{key: bad})
    for action in (model.summary, supplier.review, polaris.compare):
        reject(action, as_of='2026-12-18')
        reject(action, as_of=None)


def reject(action, **kw):
    try:
        action(**kw)
    except ValueError:
        return
    raise ValueError('accepted malformed input ' + str(kw))


def other_transactions():
    for when in ('2026-03-01', '2026-03-02', '2026-03-18', '2026-07-27',
                 '2026-07-28', '2026-11-04', '2026-11-05', '2026-12-17'):
        data = supplier.review(when)
        controls(data, when)
        prior = 2_820_000_000 if when >= '2026-03-02' else None
        loss = 4_194_800_000 if when >= '2026-07-28' else None
        check(data['approximateImpliedDeferredMinor'] == prior
              and data['recognizedLossMinor'] == loss
              and data['nineMonthRepeat'] == (when >= '2026-11-05')
              and all(data[k] is None for k in ('terminationOn', 'terminationCashMinor',
                        'avoidedPaymentMinor', 'verifiedSameOrder')), when + ' supplier')
    flags = ('by_buyer_group', 'ends_reduction_right', 'absent_at_closing', 'terms_unchanged')
    all_true = dict.fromkeys(flags, True)
    count = 0
    for values in product((None, False, True), repeat=len(flags)):
        conditions = dict(zip(flags, values, strict=True))
        for when, entry, state in [
                ('2026-05-05', '2026-10-01', 'terms-unavailable'),
                ('2026-08-13', '2026-10-01', 'closing-unconfirmed'),
                ('2026-08-14', '2026-10-01', 'conditional'),
                ('2026-11-05', '2026-08-13', 'closing-branch-review'),
                ('2026-11-04', '2026-09-30', 'conditional'),
                ('2026-11-05', '2026-09-30', 'reconcile-issuer-status'),
                ('2026-11-05', None, 'missing-evidence'),
                ('2026-11-05', '2026-12-30', 'conditional'),
                ('2026-11-05', '2026-12-31', 'date-wording-review'),
                ('2026-11-05', '2027-01-01', 'candidate-late')]:
            row = polaris.compare(when, amendment_on=entry, **conditions)
            controls(row, when)
            if conditions == all_true:
                check(row['state'] == state, (when, entry, row['state']))
            if row['state'] == 'date-wording-review':
                check(row['withinAgreementUpperDate'] is True
                      and row['withinSummaryUpperDate'] is False, 'boundary date')
            conditional = state == 'conditional' and conditions == all_true
            check(row['scenarioGrossMinor'] == (4_000_000_000 if conditional else None)
                  and row['actualPayableMinor'] is None and row['transferDeadline'] is None,
                  (when, entry, conditions))
            count += 1
    for k in flags:
        reject(polaris.compare, **{k: 1})
        reject(polaris.compare, **{k: 'yes'})
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='run offline checks (default)')
    parser.add_argument('--originals', type=Path, help='also verify retained raw EDGAR documents')
    parser.add_argument('--without-index', action='store_true',
                        help='check documents only if the archived SEC submissions snapshot is absent')
    args = parser.parse_args()
    if args.without_index and not args.originals:
        parser.error('--without-index requires --originals')
    book = json.loads(model.pinned('sources.json'))
    data = json.loads(model.pinned('inputs.json'))
    source_checks(book)
    disclosure_checks()
    output = {'datedCases': cases(), 'milestoneDays': date_sweep(),
              'acquisitionCombinations': other_transactions(), 'supplierCutoffs': 8,
              'documents': len(book['documents']), 'passages': len(book['terms']),
              'additionalQualifications': len(QUALIFICATIONS),
              'checkedOriginals': False, 'checkedIndex': False}
    if args.originals:
        raw_checks(book, data, args.originals, not args.without_index)
        output['checkedOriginals'] = True
        output['checkedIndex'] = not args.without_index
    print(json.dumps(output, sort_keys=True))


if __name__ == '__main__':
    main()
