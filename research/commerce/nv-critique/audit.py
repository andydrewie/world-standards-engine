"""Offline historical diagnostics. Select observations by public day before doing arithmetic."""
from datetime import date
from decimal import Decimal
from hashlib import sha256
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
START = '2022-01-01'
END = '2026-12-17'
PERCENTS = tuple(range(0, 41, 5))
METRICS = ('stockUSDm', 'excessAccrualUSDm', 'supplyUSDbn')


def require(ok, condition):
    if not ok:
        raise ValueError(condition)


def day(text):
    value = date.fromisoformat(text)
    require(value.isoformat() == text and START <= text <= END, 'date outside the historical edition')
    return value


def read_one(name):
    raw = (HERE / name).read_bytes()
    pins = json.loads((HERE / 'pins.json').read_bytes())
    require(sha256(raw).hexdigest() == pins['sha256'][name], 'changed ' + name)
    return json.loads(raw)


def grid(rows):
    tests = {key: {str(t): [] for t in PERCENTS} for key in METRICS}
    comparable = {key: 0 for key in METRICS}
    changes = []
    for first, last in zip(rows, rows[1:]):
        row = {'base': first['source'], 'end': last['source'], 'known': last['known']}
        for key in METRICS:
            if key == 'supplyUSDbn' and first['definition'] != last['definition']:
                row[key] = None
                continue
            comparable[key] += 1
            a, b = Decimal(first[key]), Decimal(last[key])
            require(a > 0 and b >= 0, 'unusable balance')
            row[key] = {'delta': str(b - a),
                        'percent': str((100 * (b - a) / a).quantize(Decimal('0.01')))}
            for t in PERCENTS:
                if 100 * (b - a) >= t * a:
                    tests[key][str(t)].append(last['source'])
        changes.append(row)
    return dict(intervals=comparable, alerts={k: {t: len(named) for t, named in table.items()}
                                             for k, table in tests.items()},
                byQuarter=changes, alertedSources=tests)


def track(records, balances, on):
    keys = {row['source'] for row in balances}
    eligible = [r for r in records if 'search' in r and r.get('bodyKnown', r['known']) <= on]
    hits = {}
    for record in eligible:
        series = record['search']
        count = {k: sum(n for _, n in rows) for k, rows in series.items()}
        hits[record['id']] = count
    key_hits = [i for i in hits if i in keys]
    near = [i for i in key_hits if hits[i]['substring'] != 0]
    whole = [i for i in key_hits if hits[i]['token'] != 0]
    exact_docs = [r for r in eligible if hits[r['id']]['token']]
    return {'monthlyCoverageAssumed': False, 'documentCounts': hits,
            'balanceFilings': len(key_hits), 'substringBalanceFilings': near,
            'substringAppearances': sum(hits[i]['substring'] for i in near),
            'tokenBalanceFilings': whole, 'tokenAppearsIn': [r['id'] for r in exact_docs],
            'tokenRoots': sorted({r['root'] for r in exact_docs})}


def dates(available):
    by_id = {r['id']: r for r in available}
    out = []
    for key, target, use in [
        ('J20', '2025-04-01', 'report target'),
        ('J29PDF', '2025-04-01', 'report target'),
        ('J29PDF', '2025-04-09', 'later reported private notice'),
        ('J29PDF', '2025-04-15', 'public 8-K'),
        ('FY2025', '2025-04-09', 'later reported private notice'),
        ('FY2025', '2025-04-15', 'public 8-K'),
        ('B25', '2025-05-28', 'quarterly result'),
        ('APR16', '2025-04-30', 'information request deadline'),
        ('APR16', '2025-05-01', 'later web listing'),
        ('DELAY', '2026-12-09', 'quarterly filing'),
    ]:
        terminal = {'2025-04-01': 'J20', '2025-04-09': 'B25', '2025-04-15': 'B25',
                    '2025-04-30': 'APRPDF', '2025-05-01': 'MAY01',
                    '2025-05-28': 'Q126', '2026-12-09': 'Q327'}[target]
        if key in by_id and terminal in by_id:
            start = by_id[key]['known']
            out.append(dict(start=start, target=target, calendarDays=(day(target) - day(start)).days,
                            meaning=use, evidence=[key, terminal]))
    return out


def as_of(on, reg, balances, edges, roles):
    day(on)
    docs = [x for x in reg['records'] if x['known'] and x['known'] <= on]
    visible = {x['id'] for x in docs}
    rows = [b for b in balances if b['source'] in visible and b['known'] <= on]
    public = [e['id'] for e in edges if e['source'] in visible and e['known'] <= on]
    return dict(edition='nvidia-critique-view/1', publicThrough=on, authority='research only',
                approve=False, authorize=False, execute=False, release=False,
                sources=[x['id'] for x in docs], mapRecords=public,
                latestBalance=rows[-1] if rows else None, groupBalanceTests=grid(rows),
                publicationOnly=[x['id'] for x in docs if x.get('bodyKnown', x['known']) > on],
                search=track(docs, rows, on), intervals=dates(docs),
                documentedMoments=[r for r in roles if set(r['sources']) <= visible],
                warning='An exact product token cannot establish a restriction. Dates compare records. No actual intervention times were measured.')


def replay(on):
    return as_of(on, read_one('sources.json'), read_one('balances.json'), read_one('ecosystem.json'),
                 read_one('moments.json'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('on', help='inclusive publication cutoff, YYYY-MM-DD')
    args = parser.parse_args()
    try:
        print(json.dumps(replay(args.on), ensure_ascii=False, indent=2))
    except (ValueError, KeyError, OSError) as exc:
        parser.error(str(exc))
