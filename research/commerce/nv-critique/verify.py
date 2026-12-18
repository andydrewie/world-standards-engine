"""Offline review of the research edition and of the original trial's common decision fields."""
from collections import Counter
from datetime import date, timedelta
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

sys.dont_write_bytecode = True
import audit
import challenge
import opportunities
import original

HERE = Path(__file__).resolve().parent
require = audit.require


def pins():
    receipt = json.loads((HERE / 'pins.json').read_bytes())
    require(receipt['version'] == 'nvidia-critique-pins/1', 'edition')
    listed = receipt['sha256']
    expected = set('README.md zh-Hant.md design.md sources.json balances.json rechecks.json '
                   'moments.json ecosystem.json paired.json opportunities.json audit.py '
                   'original.py challenge.py opportunities.py verify.py'.split())
    require(set(listed) == expected, 'pin set')
    for key, expected in listed.items():
        require(sha256((HERE / key).read_bytes()).hexdigest() == expected, 'changed ' + key)


def check_sources(reg, edges, moments, repeats):
    require(reg['cutoff'] == audit.END and reg['version'] == 'nvidia-critique-sources/1', 'source edition')
    docs = {s['id']: s for s in reg['records']}
    require(len(docs) == len(reg['records']) == len(repeats) == 49, 'reference count')
    require(len(edges) == 23 and len(moments) == 33, 'edge or moment count')
    require(len(set(e['id'] for e in moments)) == len(moments), 'duplicate moment')
    old = {s['id']: s for s in json.loads((HERE.parent / 'nvidia/sources.json').read_bytes())['sources']}
    for sid, s in docs.items():
        require(urlsplit(s['url']).scheme == 'https' and s['rights'] in reg['rights'], sid)
        require(re.fullmatch('[0-9a-f]{64}', s['sha256']) and s['bytes'] > 0, sid + ' body')
        if sid != 'INDEX':
            require(audit.day(s['known']) <= audit.day(s['retrievedUtc'][:10]), sid + ' cutoff')
        if 'publisherMetadata' in s:
            meta = s['publisherMetadata']
            require(s['bodyKnown'] == meta['article:modified_time'][:10] >= s['known'], 'update')
            if s['known'] < s['bodyKnown']:
                require(s['known'] == meta['article:published_time'][:10], 'event time')
        if 'legacyId' in s:
            prior = old[s['legacyId']]
            require((prior['url'], prior['sha256'], prior['publicOn']) ==
                    (s['url'], s['sha256'], s['known']), sid + ' prior identity')
        require(s['passages'] and all(1 <= p['first'] <= p['last'] and p['locator'] and
                re.fullmatch('[0-9a-f]{64}', p['sha256']) for p in s['passages']), sid + ' passage')
        if 'search' in s:
            for match in s['search'].values():
                require(all(n > 0 and i > 0 for i, n in match), 'nonpositive count')
    require(sum('search' in s for s in docs.values()) == 25, 'search denominator')
    require(sum(len(s['passages']) for s in docs.values()) == 108, 'passage denominator')
    require(set(docs) == {r['source'] for r in repeats}, 'repeat denominator')
    exact, changed = 0, []
    for receipt in repeats:
        doc = docs[receipt['source']]
        require(receipt['observedUtc'] >= doc['retrievedUtc'], 'recheck order')
        require(receipt['matchedArchived'] == len(doc['passages']), 'archived match')
        if (receipt['bytes'], receipt['sha256']) == (doc['bytes'], doc['sha256']):
            require(receipt['exact'] == len(doc['passages']), 'exact text')
            exact += receipt['exact']
        else:
            require('exact' not in receipt and receipt['projectionMatches'] and
                    receipt['matchedText'] == len(doc['passages']), 'different body')
            changed.append(receipt['source'])
    require(exact == 103 and set(changed) == {'H100', 'J02', 'APR16'}, 'original and repeat outcomes')
    for n, edge in enumerate(edges, 1):
        doc = docs[edge['source']]
        require(edge['id'] == f'CR-{n:03d}' and edge['status'] == 'documented', 'edge label')
        require(all(edge[k] == doc[k] for k in ('url', 'known', 'issuer', 'sha256', 'root')), edge['id'])
        require(edge['locator'] in {p['locator'] for p in doc['passages']}, 'edge locator')
        require(all(0 < len(edge[k]) <= 240 for k in ('en', 'zh', 'limit', 'limitZh')), 'edge text')
    for m in moments:
        require(m['known'] == max(docs[k]['known'] for k in m['sources']), 'moment cutoff')
        require(all(m[key] for key in ('established', 'review', 'missing', 'kind')), 'incomplete moment')
    require(docs['J29PDF']['root'] == docs['J30']['root'] == docs['J30PAGE']['root'], 'same letter')
    require(docs['APR16']['root'] == docs['MAY01']['root'] == docs['APRPDF']['root'], 'same request')
    for file in ('README.md', 'zh-Hant.md'):
        text = (HERE / file).read_text(encoding='utf-8')
        body, links = text.split('<!-- Links for source IDs -->')
        expected = set(re.findall(r'\[([A-Z][A-Z0-9]+)\](?!\()', body))
        pairs = re.findall(r'^\[([A-Z][A-Z0-9]+)\]: (https://\S+)$', links, flags=re.MULTILINE)
        require(len(pairs) == len(expected) and {sid for sid, _ in pairs} == expected, file)
        require(all(url == docs[sid]['url'] for sid, url in pairs), 'URL differs')
        if file == 'README.md':
            require(expected == set(docs), 'unlinked study document')
    return docs


def periods(balances, docs):
    finance = {r['period']: r for r in json.loads((HERE.parent / 'nv-finance/statements.json').read_bytes())}
    require(len(balances) == 13, 'period count')
    for row in balances:
        other = finance[row['source']]
        require(other['known'] == row['known'] == docs[row['source']]['known'], 'date mismatch')
        require(other['end'] == row['periodEnd'] == docs[row['source']]['reportedDate'], 'close mismatch')
        require(other['USDm']['inventory'][0] == row['stockUSDm'] and
                other['USDm']['excessPurchaseAccrual'][0] == row['excessAccrualUSDm'], 'balance mismatch')
    return finance


def time_tests(reg, balances, edges, moments):
    def view(on):
        return audit.as_of(on, reg, balances, edges, moments)
    boundaries = {audit.START, audit.END}
    for record in reg['records']:
        if record['known']:
            if 'bodyKnown' in record:
                b = audit.day(record['bodyKnown'])
                boundaries.update((record['bodyKnown'], (b - timedelta(days=1)).isoformat()))
            t = audit.day(record['known'])
            boundaries.update((record['known'], (t - timedelta(days=1)).isoformat()))
    for d in boundaries:
        v = view(d)
        require(all(not v[k] for k in ('approve', 'authorize', 'execute', 'release')), 'authority')
        require(v['sources'] == [s['id'] for s in reg['records'] if s['known'] and s['known'] <= d], d)
        require(v['publicationOnly'] == [r['id'] for r in reg['records']
                if 'bodyKnown' in r and r['known'] <= d < r['bodyKnown']], 'modification cutoff')
        require(set(v['search']['documentCounts']) == {r['id'] for r in reg['records']
                if 'search' in r and r.get('bodyKnown', r['known']) <= d}, 'future text scan')
        require(v['mapRecords'] == [e['id'] for e in edges if e['known'] <= d], 'edge date')
        require(v['documentedMoments'] == [e for e in moments if e['known'] <= d], 'moment date')
        require(all(set(r['evidence']) <= set(v['sources']) for r in v['intervals']), 'future end')
        rows = [row for row in balances if row['known'] <= d]
        require(v['latestBalance'] == (rows[-1] if rows else None), 'late balance')
        for key in audit.METRICS:
            tests = v['groupBalanceTests']['alertedSources'][key]
            for threshold in audit.PERCENTS:
                correct = []
                for a, b in zip(rows, rows[1:]):
                    if key == 'supplyUSDbn' and a['definition'] != b['definition']:
                        continue
                    ratio = Fraction(b[key]) / Fraction(a[key])
                    if ratio >= 1 + Fraction(threshold, 100):
                        correct.append(b['source'])
                require(tests[str(threshold)] == correct, 'grid check')
    require('J20' not in view('2025-01-27')['sources'] and
            'J20' in view('2025-01-28')['sources'], 'memorandum backdated')
    require('J29PDF' not in view('2025-01-29')['sources'], 'letter backdated')
    january = view('2025-01-30')
    require(january['search']['tokenAppearsIn'] == ['J29PDF'], 'later reproduction')
    require(january['search']['tokenRoots'] == ['HOUSE-H20-JAN'], 'duplicate signal')
    require(january['latestBalance']['stockUSDm'] == 7654, 'balance hindsight')
    require([i['calendarDays'] for i in january['intervals']] == [63, 61], 'premature reaction')
    require(view('2025-02-25')['latestBalance']['source'] == 'FY2025Q3', 'late accounts')
    require(view('2025-02-26')['latestBalance']['source'] == 'FY2025', 'annual missing')
    for on in ('2025-04-09', '2025-04-14'):
        require('B25' not in view(on)['sources'] and len(view(on)['intervals']) == 2, 'notice leaked')
    require([t['calendarDays'] for t in view('2025-04-15')['intervals']] == [63, 61, 69, 75, 42, 48],
            'public dates')
    latest = view(audit.END)
    require([t['calendarDays'] for t in latest['intervals']] == [63, 61, 69, 75, 42, 48, 43, 14, 15, 5],
            'interval arithmetic')
    s = latest['search']
    require(s['balanceFilings'] == 13 and len(s['substringBalanceFilings']) == 6 and
            s['substringAppearances'] == 13 and s['tokenBalanceFilings'] == [], 'whole-token contrast')
    for key in s['substringBalanceFilings']:
        require(s['documentCounts'][key]['substring'] == s['documentCounts'][key]['H200orGH200'], key)
    require(set(s['tokenAppearsIn']) == {'J29PDF', 'J30', 'B25', 'Q126'}, 'token records')
    require(latest['groupBalanceTests']['intervals'] ==
            {'stockUSDm': 12, 'excessAccrualUSDm': 12, 'supplyUSDbn': 11}, 'caption switch')
    for bad in ('2021-12-31', '2026-12-18', '2025-02-29', '20250130'):
        try:
            view(bad)
        except ValueError:
            continue
        raise ValueError('bad date accepted')
    return len(boundaries)


def demonstrate():
    # The labels are invented conditional costs from the earlier comparison.
    expenses = [sum((20000, 10000 * 2, 100 * 100, 20 * 500)),
                sum((100000, 10000 * 10, 500 * 200, 200 * 500))]
    require(expenses == [60000, 400000], 'incremental costs')
    require([n for n in range(8) if n > 1 and n <= 4] == [2, 3, 4], 'window')
    return expenses


def main():
    pins()
    reg, b, e, m, reloads = [audit.read_one(file + '.json')
                             for file in ('sources', 'balances', 'ecosystem', 'moments', 'rechecks')]
    docs = check_sources(reg, e, m, reloads['records'])
    periods(b, docs)
    dates = time_tests(reg, b, e, m)
    paired = challenge.run(False)
    require(paired == audit.read_one('paired.json'), 'worksheet and comparisons drift')
    opp = opportunities.run(paired)
    require(opp == audit.read_one('opportunities.json'), 'packet narrowing')
    require([opp[str(lag)]['allChanged'] for lag in challenge.LAGS] == [10, 7, 6, 5, 5, 5, 0], 'delay')
    require(opp['0']['distinctExporterPackets'] == 5 and opp['0']['earlierThanLastDay'] == 1 and
            opp['3']['earlierThanLastDay'] == 0, 'sampled margin')
    print(json.dumps(dict(sourceBodies=len(docs), passages=108, wholeBodyRereadsMatched=46,
                          exactRereadPassages=103, periodicBalancesCrossChecked=2 * len(b),
                          datesChecked=dates, moments=len(m), mapObservations=len(e),
                          originalValidPairs=paired['validComparisons'], worksheetAlterations=736,
                          conditionalExpenseUSD=demonstrate(),
                          scope='Offline receipt comparison and worksheet replay. No live trade authority.')))


if __name__ == '__main__':
    main()
