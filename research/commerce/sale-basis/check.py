"""Sales and cost-basis sensitivity. No network. Optional reread from pinned HTML files."""
from pathlib import Path
from hashlib import sha256
import json, argparse, re
FILES = Path(__file__).with_name('facts.json')
DATA = json.loads(FILES.read_text(encoding='utf8'))

def require(value, message):
    if not value:
        raise ValueError(message)

def columns():
    f = DATA['filings']
    old, new = f['2025']['paragraph_digests'], f['2026']['paragraph_digests']
    require(old['893'] != new['938'] and old['1028'] != new['1095'], 'change in wording')
    require((old['894'], old['895']) == (new['939'], new['940']), 'auditor comparison')
    print('Consecutive annual reports share the same two normalized auditor paragraphs.')
    h = DATA['h20_usdm']
    r = h['outside_sale_approx']
    w = h['release']
    require(w < h['all_product_releases'], 'separate scopes')
    imp = DATA['statement_usdm']
    sales, costs, gp = [imp[k] for k in ('Revenue', 'Cost of revenue', 'Gross profit')]
    require(sales - costs == gp, 'issuer gross profit')
    print('USD millions. Original cost / sale basis / sale-period GP / cumulative GP / other costs / total GP')
    results = []
    for original in (500, 800):
        basis = original - w
        period = r - basis
        cumulative = period - w
        other = costs - basis
        other_gp = (sales - r) - other
        require(cumulative == r - original and period + other_gp == gp, 'gross comparison')
        require(min(basis, other, other_gp) > 0, 'range')
        results.append(cumulative)
        print(original, basis, period, cumulative, other, period + other_gp)
    require(results == [150, -150], 'opposite signs')

def verify(k, data):
    from lxml import html
    p = DATA['filings'][k]
    require(len(data) == p['bytes'] and sha256(data).hexdigest() == p['sha256'], k+' source')
    doc = html.fromstring(data)
    def text(node):
        return ' '.join(''.join(node.itertext()).split())
    rows = [None]+[text(e) for e in doc.xpath('//body//div[not(.//div)]')]
    for num, expected in p['paragraph_digests'].items():
        require(sha256(rows[int(num)].encode()).hexdigest() == expected, k+' paragraph '+num)
    if k in ('2025','2026'):
        a, n = (893,1028) if k == '2025' else (938,1095)
        for i in a,n:
            require(('regulatory export restrictions' in rows[i]) == (k == '2026'), k+' demand wording')
        require('new cost basis for the inventory that is not subsequently written-up' in rows[n], k+' policy')
    else:
        require('no material changes to our significant accounting policies' in rows[152 if k=='2026Q1' else 173], k+' Note 1')
    if k == '2026Q2':
        table = doc.xpath('//table')[7]
        require('Three Months Ended' in text(table) and 'Jul 27, 2025' in text(table), 'period')
        cells = [[text(t) for t in row.xpath('./td') if text(t) not in ('$', '')] for row in table.xpath('.//tr')]
        for label, amount in DATA['statement_usdm'].items():
            require(any(row[:2] == [label, format(amount, ',')] for row in cells), label)
        h = DATA['h20_usdm']
        require(f"${h['outside_sale_approx']} million of H20 revenue" in rows[454], 'sale')
        require(f"${h['release']} million release of previously reserved H20 inventory" in rows[470], 'release')
        require(f"release of ${h['all_product_releases']} million" in rows[524], 'all products')
        require(f"release of ${h['release']} million upon the sale of H20" in rows[524], 'sale linkage')
    print(k, 'pinned filing matches')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--raw', type=Path)
    opts = parser.parse_args()
    columns()
    if opts.raw:
        for k, p in DATA['filings'].items():
            verify(k, (opts.raw / Path(p['url']).name).read_bytes())
