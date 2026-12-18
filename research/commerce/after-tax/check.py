"""Recalculate the H20 income bridge offline. Optional pinned HTML reread."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = ('gaap', 'operating', 'equity', 'other', 'pretax', 'tax', 'obbba', 'base')
OLD = ('stockGross', 'stockExpense')
CASES = {
    '26Q1': {'Q1': 9},
    '26Q2': {'Q1': 15, 'Q2': 9, 'H1': 27},
    '26Q3': {'Q3': 9, 'M9': 27},
    '26Q4': {'Q4': 9, 'FY': 27},
    '27Q1': {'Q1': 21},
    '27Q2': {'Q2': 21, 'H1': 33},
    '27Q3': {'Q3': 21, 'M9': 33},
}
DATES = dict(Q1='April 27, 2025', Q2='July 27, 2025', Q3='October 26, 2025',
             H1='July 27, 2025', M9='October 26, 2025', Q4='January 25, 2026',
             FY='January 25, 2026')


def require(test, reason):
    if not test:
        raise ValueError(reason)


def reconcile(data):
    """Verify each published column independently before testing time aggregation."""
    book = data['columns']
    require(book.keys() == CASES.keys(), 'missing or extra edition')
    require(data['sources'].keys() == {'C'+k for k in CASES} | {'R26Q2', 'R27Q1', 'R27Q2', 'R27Q3'}, 'source set')
    component_delta = {}
    for edition, columns in book.items():
        require(columns.keys() == CASES[edition].keys(), edition)
        for period, row in columns.items():
            ref = edition + ' ' + period
            require(all(type(v) is int for v in row.values()), ref)
            difference = row['pretax'] - row['operating'] - row['equity'] - row['other']
            if difference:
                component_delta[ref] = difference
            require(row['base'] == row['gaap'] + row['pretax'] + row['tax'] + row['obbba'], ref + ' base')
    # The first pass found this $1m residual in the original nine-month column.
    require(component_delta == {'26Q3 M9': -1}, 'published pretax residuals changed')
    print('Pretax less operating, equity and other, all nonzero differences', component_delta)
    q1 = book['26Q1']['Q1']
    a = book['26Q2']
    require(all(q1[k] == a['Q1'][k] for k in FIELDS + OLD), 'Q1 comparison')
    for k in ('pretax', 'tax'):
        require(q1['combined' + k.title()] - q1[k] == a['Q1']['h20' + k.title()], 'Q1 ' + k)
    require(q1['adjusted'] == a['Q1']['adjusted'], 'Q1 adjusted')
    gap = {}
    for period, row in a.items():
        gap[period] = row['adjusted'] - row['base']
        require(gap[period] == row['h20Pretax'] + row['h20Tax'], period + ' H20')
    for k in ('base', 'h20Pretax', 'h20Tax', 'adjusted'):
        require(a['Q1'][k] + a['Q2'][k] == a['H1'][k], 'H1 ' + k)
    require(gap == {'Q1': 3741, 'Q2': -188, 'H1': 3553}, 'signed net effects')
    print('USD millions, FY2026 after-tax differences', gap)
    later = {p: row for e in ('27Q1', '27Q2', '27Q3') for p, row in book[e].items()}
    for period in ('Q1', 'Q2', 'H1', 'Q3', 'M9'):
        then = (a if period in a else book['26Q3'])[period]
        now = later[period]
        require(then['gaap'] == now['gaap'], period + ' GAAP comparison')
        require(then['operating'] - now['operating'] == then['stockGross'] - then['stockExpense'],
                period + ' stock compensation comparison')
    h = later['H1']
    mixed = a['H1']['adjusted'] - h['base']
    require((mixed, mixed - gap['H1']) == (5375, 1822), 'basis mismatch')
    print('Rejected mixed-edition result', mixed, 'overstatement', mixed - gap['H1'])
    implied = {}
    for k in FIELDS:
        implied[k] = later['Q1'][k] + later['Q2'][k]
        require(implied[k] == later['M9'][k] - later['Q3'][k], 'second inference ' + k)
    delta = {k: implied[k] - h[k] for k in FIELDS}
    require(delta == dict(gaap=0, operating=1, equity=1, other=0, pretax=2, tax=0,
                          obbba=0, base=2), 'comparison residual')
    require(2 * delta['base'] > 3, 'three nearest-million roundings')
    print('Later FY2026 H1 printed / implied', h['base'], implied['base'])
    print('Inferred less printed', delta)
    # A counterexample in tenths of a million. Each input is 0.4 from its display.
    for field in ('operating', 'equity'):
        x, y, z = [10 * later[p][field] + d for p, d in zip(('Q1', 'Q2', 'Q3'), (-4, -4, 4))]
        for period, value in zip(('Q1', 'Q2', 'H1', 'Q3', 'M9'), (x, y, x+y, z, x+y+z)):
            require(abs(value - 10 * later[period][field]) < 5, 'component rounding ' + period)
    print('Rounding the two components before addition reproduces the residual in a constructed example.')
    require(book['26Q3']['M9']['base'] - book['26Q3']['Q3']['base'] == a['H1']['base'],
            'original FY2026 comparison')
    original_gap = book['26Q4']['FY']['base'] - book['26Q3']['M9']['base'] - book['26Q4']['Q4']['base']
    require(original_gap == 1, 'original full-year printed difference')
    print('Original FY2026 annual less first nine months less Q4', original_gap)


def extract(raw, key):
    """Optional reread of selected rows in a local, hash-matched SEC response."""
    from lxml import html
    doc = html.fromstring(raw)
    text = lambda node: ' '.join(''.join(node.itertext()).split())
    edition = key[1:]
    main = 7 if key[0] == 'R' else {'26Q4': 9, '27Q2': 8, '27Q3': 8}.get(edition, 5)
    tables = doc.xpath('//table')

    def grid(table):
        out = []
        for tr in table.xpath('./tr|./tbody/tr'):
            row = {}
            col = 0
            for td in tr.xpath('./td|./th'):
                if text(td):
                    row[col] = text(td)
                col += int(td.get('colspan', '1'))
            out.append(row)
        return out

    rows = grid(tables[main])
    require('RECONCILIATION OF GAAP TO NON-GAAP' in rows[2][3], key + ' title')
    require('millions' in rows[3][3] and 'Unaudited' in rows[4][3], key + ' units')
    scope = rows + grid(tables[main + 1])
    if edition == '26Q1':
        scope += grid(tables[8])
    if edition.startswith('27'):
        require('updated to include stock-based compensation expense' in text(doc), key + ' basis')
    if edition == '26Q4':
        require('will include stock-based compensation expense' in text(doc), key + ' future basis')
    if edition not in ('26Q1', '26Q2'):
        foot = next(r[0] for r in scope if 'Includes H20 charges/' in r.get(0, ''))
        require('insignificant' in foot, key + ' footnote')
        require(('$4.3 billion' if edition == '27Q3' else '$4.5 billion') in foot, key + ' footnote amount')
    projected = {}
    for period, col in CASES[edition].items():
        require(rows[7][col] + ' ' + rows[8][col] == DATES[period], key + ' end')
        duration = {'H1': 'Six', 'M9': 'Nine', 'FY': 'Twelve'}.get(period, 'Three')
        require(rows[6][27 if col >= 27 else 9] == duration + ' Months Ended', key + ' duration')

        def value(label, n=0):
            candidates = [r for r in scope if r.get(0, r.get(3, '')).startswith(label)]
            row = candidates[n]
            s = row[col + 1] if row[col] == '$' else row[col]
            if s == '—':
                return 0
            return int(s.replace(',', '').replace('(', '-').replace(')', ''))

        equity = next(r[3] for r in rows if 'equity securities' in r.get(3, ''))
        other = 'Interest expense related to amortization' if edition in ('26Q1', '26Q2', '26Q3') else 'Other ('
        fields = dict(
            gaap=value('GAAP net income'), operating=value('Total impact of non-GAAP adjustments to operating'),
            equity=value(equity), other=value(other), pretax=value('Total pre-tax impact of non-GAAP'),
            tax=value('Income tax impact of non-GAAP'),
            obbba=0 if edition.endswith('Q1') else value('Tax expense from OBBBA'),
            base=value('Non-GAAP net income'))
        if edition.startswith('26'):
            fields.update(stockGross=value('Stock-based compensation expense ('),
                          stockExpense=value('Stock-based compensation expense (', 1))
        if edition == '26Q1':
            fields.update(combinedPretax=value('Total pre-tax impact of non-GAAP adjustments and H20'),
                          combinedTax=value('Income tax impact of non-GAAP adjustments and H20'),
                          adjusted=value('Non-GAAP net income (as adjusted to exclude H20'))
        if edition == '26Q2':
            fields.update(h20Pretax=value('Total pre-tax impact of H20'),
                          h20Tax=value('Income tax impact of H20'),
                          adjusted=value('Non-GAAP net income, as adjusted to exclude H20'))
        projected[period] = fields
    return projected


def reread(data, key, raw):
    source = data['sources'][key]
    require(len(raw) == source['bytes'] and hashlib.sha256(raw).hexdigest() == source['sha256'],
            key + ' changed source bytes')
    require(extract(raw, key) == data['columns'][key[1:]], key + ' source difference')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--raw', type=Path, help='directory containing the 11 pinned EDGAR HTML files')
    args = parser.parse_args()
    data = json.loads((HERE / 'facts.json').read_text(encoding='utf8'))
    reconcile(data)
    if args.raw:
        for key, source in data['sources'].items():
            reread(data, key, (args.raw / Path(source['url']).name).read_bytes())
            print(key, 'source match')
