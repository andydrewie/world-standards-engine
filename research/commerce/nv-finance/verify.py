"""Validate the finance evidence, source joins and counterfactual calculations offline."""
import argparse
import json
import re
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path
from urllib.parse import urlsplit

from evidence import Document, digest
from model import BASE, LAST, day, read, report


def require(condition, label):
    if not condition:
        raise ValueError(label)


def index(rows, name):
    result = {r['id']: r for r in rows}
    require(len(result) == len(rows) and all(result), name + ' IDs')
    return result


def sha(text):
    return bool(re.fullmatch(r'[0-9a-f]{64}', text))


def provenance(sources, spans):
    earlier = json.loads((BASE.parent / 'nvidia' / 'sources.json').read_text(encoding='utf-8'))['sources']
    prev = index(earlier,'prior sources')
    shared = 0
    for k,s in sources.items():
        uri = urlsplit(s['url'])
        require(uri.scheme == 'https' and not uri.username and not uri.password, k+' URI')
        require(s['rights'] in ('IR','ED') and sha(s['sha256']) and s['bytes'] > 0, k+' receipt')
        fetched = datetime.fromisoformat(s['retrievedUtc'].replace('Z','+00:00')).date().isoformat()
        require(day(s['known']) <= day(fetched), k+' retrieval')
        if s['rights'] == 'ED':
            require(uri.netloc == 'www.sec.gov' and uri.path.startswith('/Archives/edgar/data/'), k+' EDGAR')
            require(s['accession'].replace('-','') in uri.path, k+' accession')
            require(day(s['known']) == max(day(s['filed']),day(s['acceptedUtc'][:10])), k+' knowledge')
        else:
            require(uri.netloc in ('openai.com','nvidianews.nvidia.com'), k+' issuer')
        if 'sameBodyAsNvidiaStudy' in s:
            original = prev[s['sameBodyAsNvidiaStudy']]
            require((s['url'],s['sha256']) == (original['url'],original['sha256']), k+' prior')
            shared += 1
    require(set(sources) == {v['source'] for v in spans.values()}, 'unrepresented originals')
    require(len(set(r['sha256'] for r in sources.values())) == len(sources), 'duplicate origin')
    for sid,v in spans.items():
        require(0 <= v['start'] < v['stop'] <= sources[v['source']]['bytes'] and sha(v['sha256']) and v['locator'], sid+' interval')
    return shared


def joins(data, sources, spans, graph):
    for family in ('events','earnings','releases'):
        for row in data[family]:
            tokens = [row['anchor']] if family == 'earnings' else row['anchors']
            ids = {spans[k]['source'] for k in tokens}
            require(day(row['known']) == max(sources[k]['known'] for k in ids), family+' date')
            if family != 'events':
                require(ids == {row['source']}, family+' attribution')
    require(len(index(data['events'], 'events')) == 55, 'event count')
    keys = set('id known period from to relationship status en zh limit limitZh source issuer url locator sha256 root'.split())
    loc = {(s['source'],s['locator']) for s in spans.values()}
    for key,r in index(graph,'ecosystem').items():
        require(set(r) == keys and all(type(v) is str and v.strip() for v in r.values()), key+' fields')
        require(re.fullmatch('FN-[0-9]{3}', key) and r['status'] == 'documented', key+' status')
        doc = sources[r['source']]
        require(all(r[k] == doc[k] for k in ('known','url','issuer','root','sha256')),key+' root')
        require((r['source'],r['locator']) in loc,key+' locator')
        require(all(len(r[k])<=240 for k in ('en','zh','limit','limitZh')),key+' length')
        require(all(re.search('[\u3400-\u9fff]',r[k]) for k in ('zh','limitZh')),key+' Chinese')


def observations(row):
    """Yield the point, concept family, measurement unit, date requirement and expected dimension."""
    for key,t in row['USDm'].items():
        dates = [row['end']]
        if key.endswith('YTD'):
            dates.insert(0,row['ytdStart'])
        elif key in ('revenue','cost','grossProfit','operatingIncome','writeDown'):
            dates.insert(0,row['flowStart'])
        yield t,key,'USDm',dates,None
    for region,t in row['geoUSDm'].items():
        yield t,'geography','USDm',[row['flowStart'],row['end']],region
    for t in row['arPct']:
        yield t,'shares','pct',None,'ar'
    for t in row['customerSalesPct']:
        yield t,'shares','pct',[row['flowStart'],row['end']],'revenue'


def check_row(row, concepts, doc=None):
    unique = set()
    for (value,n,precision),key,unit,dates,dim in observations(row):
        require(all(type(v) is int for v in (value,n,precision)), 'numeric type')
        label = f"{row['period']} {n} {key}"
        require(n>0 and n not in unique and key in concepts, label+' locator')
        unique.add(n)
        require((unit=='pct' and precision==2 and 0<value<=100) or (unit=='USDm' and precision in (-6,-7,-8)), label+' units')
        if not doc:
            continue
        f,c = doc.at(n)
        require(f.tag in concepts[key] and int(f.decimals)==precision, label+' concept/precision')
        require(f.amount(unit)==value,label+' reported amount')
        require(c.dates[-1]==row['end'] and (dates is None or c.dates==dates),label+' context dates')
        dims = str(c.dimensions)
        if dim is None:
            require(not c.dimensions,label+' unexpected segment')
        elif dim=='ar':
            require('AccountsReceivable' in dims,label+' A/R benchmark')
        elif dim=='revenue':
            require('AccountsReceivable' not in dims and 'StatementGeographicalAxis' not in dims and 'CloudServiceProviderMember' not in dims,label+' sales benchmark')
        else:
            match = dict(CN_HK=['CN','ChinaIncludingHongKongMember'],Other=['OtherCountriesMember','AllOtherCountriesNotSeparatelyDisclosedMember'])
            require(len(c.dimensions)==1 and 'StatementGeographicalAxis' in dims and
                    c.dimensions[0][1].split(':')[-1] in match.get(dim,[dim]),label+' geographic member')
    return len(unique)


def panels(data,sources,concepts):
    points = 0
    rows = data['statements']
    for j,(r,early,cfo) in enumerate(zip(rows,data['earnings'],data['releases'],strict=True)):
        q = 'FY'+str(2022+(j+3)//4)+('' if j%4==0 else 'Q'+str(j%4))
        require(r['period']==early['period']==cfo['period']==q, 'period alignment')
        require(day(r['end'])==early['end']==cfo['end']==sources[r['source']]['coverDate'],q+' period end')
        require(r['end']<=cfo['known']==early['known']<=r['known']==sources[r['source']]['known'],q+' availability')
        require(r['flow']==('year' if j%4==0 else 'quarter'),q+' period type')
        require(r['geoBasis']==('billing' if j<15 else 'direct-HQ'),q+' geographic basis')
        require(day(r['ytdStart'])<=day(r['flowStart'])<r['end'],q+' duration')
        require(r['arGroups']==([2] if j in (0,2) else [1]*len(r['arPct'])),q+' AR grouping')
        require(sum(t[0] for t in r['arPct'])<=100 and sum(t[0] for t in r['customerSalesPct'])<=100,q+' concentration')
        points += check_row(r,concepts)
        x = {k:v[0] for k,v in r['USDm'].items()}
        y = early['USDm']
        require(sum(v[0] for v in r['geoUSDm'].values())==x['revenue'],q+' geography')
        require(x['inventory']==sum(x[k] for k in ('finished','wip','raw')),q+' stock')
        for f in (x,y):
            require(f['revenue']==f['grossProfit']+f['cost'],q+' gross profit')
        for k in set(x)&set(y):
            if j%4==0 and k in ('revenue','grossProfit','cost'):
                continue
            require(x[k]==y[k],q+' release for '+k)
        if j<=16:
            require(x['cash']+x['marketable']==y['cashAndMarketable'],q+' liquid assets')
        else:
            require('marketable' not in x and 'marketDebt' in x and 'marketEquity' in x,q+' separate presentation')
        require(round(D(y['ar'])*91/y['revenue'])==cfo['dsoDays'],q+' DSO cross-check')
        if j<=13:
            require(round(D(y['inventory'])*91/y['cost'])==cfo['dsiDays'],q+' DSI cross-check')
        else:
            require(cfo['dsiDays'] is None,q+' DSI unavailable in series')
    return points


def economics(data,output):
    ev = {r['id']:r.get('values',{}) for r in data['events']}
    fs = {r['period']:{k:v[0] for k,v in r['USDm'].items()} for r in data['statements']}
    bridge = output['reconciliations']
    for k,q in [('basis25','FY2025'),('mixed26','FY2026Q2')]:
        require(sum(ev[k]['mixedUSDm']) == fs[q]['allPurchaseObligations'], k+' schedule')
    require(ev['prior']['onHandUSDm']+ev['prior']['ordersUSDm']==ev['prior']['inventoryUSDm'],'2022 inventory charge')
    require(bridge['h20q1']['furtherAdjustedGrossProfitUSDm']==ev['h20q1']['adjustedProfitUSDm'],'H20 adjusted margin')
    require(bridge['h20h1']['netUSDm']==ev['h20h1']['h1NetUSDm']==4358,'H20 first-half net')
    require(ev['h200-h1']['chargeRoundedUSDm']==ev['h200-nine']['chargeRoundedUSDm']==400,'H200 overlapping amounts')
    geo=bridge['geoFY26H1']
    require(sum(geo['billingUSDm'].values())==sum(geo['impliedHqUSDm'].values())==90805 and geo['chinaHkDifferenceUSDm']==5353,'geography bridge')
    require(sum(ev['geo']['nineMonthsHQUSDm'].values())==ev['geo']['nineMonthsTotalUSDm'],'geography total')
    for k in ('commit-july','commit-oct'):
        s=ev[k]
        components=[s[v+'USDb'] for v in ('supply','cloud','equity','leases','capex')]
        require([sum(z) for z in zip(*components,strict=True)]==s['headlineUSDb'],k+' columns')
        require(sum(s['headlineUSDb'])==s['totalUSDb'],k+' headline')
    j,o = ev['commit-july'],ev['commit-oct']
    require(sum(j['leasesUSDb']+j['cloudUSDb']+j['separateLeaseUSDb'])==o['cloudAndLeasePriorUSDb'],'July comparable scope')
    require(sum(o['leasesUSDb']+o['cloudUSDb'])==o['cloudAndLeaseUSDb'],'October comparable scope')
    require(sum(o['additionalCloudUSDb'])==32 and sum(j['additionalCloudUSDb'])==36,'conditional cloud terms')
    require(sum(j['grossGuaranteesUSDm'])==108500 and sum(o['grossGuaranteesUSDm'])==118000,'guarantees')
    require(j['grossGuaranteesUSDm'][1]==o['grossGuaranteesUSDm'][1]==ev['ports']['capUSDm'],'SB cap')
    l=ev['obligations-oct']
    require(l['leaseNominalUSDm']-l['imputedInterestUSDm']==l['leasePvUSDm']==l['shortPortionUSDm']+l['longPortionUSDm'],'lease PV')
    issue=bridge['issue']
    require(issue['spreadsBp']==ev['price26']['spreadBp'], 'Treasury spreads')
    require([sum(map(D,col)) for col in zip(*ev['offer26']['faceUSDm'].values(),strict=True)]==ev['price26']['principalUSDm'],'allocations')
    require(D(issue['issuerBeforeOtherExpensesUSDm'])==D(ev['price26']['netBeforeExpensesUSDm']),'proceeds')
    require(fs['FY2027Q2']['debtProceedsYTD']==ev['debt-july']['netIssuanceUSDm'],'net issuance')
    require(fs['FY2027Q3']['debtCarrying']==bridge['debtOctober']['carryingUSDm'],'notes')
    require(fs['FY2027Q3']['debtRepaidYTD']==ev['debt-oct']['maturityUSDm'],'maturity')
    require(round(bridge['balance']['equityCrossFootUSDm'],-3)==ev['equity-oct']['reportedRoundedUSDm'],'equity cross-foot')
    for key,field in [('advanceAddsRoundedUSDm','customerAdvanceAddsYTD'),('advanceRevenueRoundedUSDm','customerAdvanceRevenueYTD')]:
        require(ev['advances'][key]==fs['FY2027Q3'][field],key)
    require(ev['cw27']['ddtl40DebtUSDm']<ev['loan40']['limitUSDm'] and ev['cw27']['ddtl55DebtUSDm']<ev['loan55']['limitUSDm'],'loan balances')
    require(sum(len(x['outcomes']) for x in output['conditionalTests'].values())==100,'scenario count')


def check_original(source, path, spans, rows, concepts):
    raw=path.read_bytes()
    require(len(raw)==source['bytes'] and digest(raw)==source['sha256'],source['id']+' raw bytes')
    doc=Document(raw)
    intervals=points=0
    for span in spans.values():
        if span['source']!=source['id']:
            continue
        require(doc.span_hash(span['start'],span['stop'])==span['sha256'],span['id']+' text')
        intervals+=1
    for r in rows:
        if r['source']==source['id']:
            points+=check_row(r,concepts,doc)
    return dict(id=source['id'],passages=intervals,inlineFacts=points)


def check_dir(directory,sources,spans,rows,concepts):
    # Only direct regular *.body files from an already obtained collection. No recursion, archive extraction or network.
    files={}
    for path in directory.glob('*.body'):
        if not path.is_symlink() and path.is_file() and path.stat().st_size<=max(s['bytes'] for s in sources.values()):
            files[digest(path.read_bytes())]=path
    missing=[s['id'] for s in sources.values() if s['sha256'] not in files]
    require(not missing, 'missing originals '+', '.join(missing))
    return [check_original(s,files[s['sha256']],spans,rows,concepts) for s in sources.values()]


def validate():
    registry=read('sources')
    require(registry['asOf']==LAST,'selection date')
    sources=index(registry['sources'],'sources')
    spans=index(read('passages'),'passages')
    concepts=read('concepts')
    graph=read('ecosystem')
    output=report()
    data=output['published']
    shared=provenance(sources,spans)
    joins(data,sources,spans,graph)
    points=panels(data,sources,concepts)
    economics(data,output)
    return sources,spans,data,concepts,dict(originalsInRegister=len(sources),overlapWithPriorRegister=shared,
        passageLocators=len(spans),inlineObservations=points,periods=len(data['statements']),
        datesWithEarlierResults=sum(e['known']<s['known'] for e,s in zip(data['earnings'],data['statements'])),
        eventRows=len(data['events']),mapRows=len(graph),conditionalRows=100)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--originals',type=Path,metavar='DIRECTORY')
    g.add_argument('--one',nargs=2,metavar=('SOURCE','LOCAL_FILE'))
    a=p.parse_args()
    sources,spans,data,concepts,summary=validate()
    require(read('results')=={k:v for k,v in report().items() if k!='published'},'results differ')
    receipts=read('receipts')
    require(receipts['counts']==summary,'verification counts')
    for fname,value in read('pins').items():
        require(re.fullmatch('[a-z_]+[.](json|py)',fname) and digest((BASE/fname).read_bytes())==value,'pin '+fname)
    checked=[]
    if a.originals:
        checked=check_dir(a.originals,sources,spans,data['statements'],concepts)
        require(checked==receipts['originalChecks'],'re-extraction differs')
    if a.one:
        k,path=a.one
        checked=[check_original(sources[k],Path(path),spans,data['statements'],concepts)]
        require(checked[0] in receipts['originalChecks'],'individual re-extraction differs')
    print(json.dumps(dict(verified=summary,rawBodiesReopenedThisRun=len(checked),
                          rawPassagesReopenedThisRun=sum(x['passages'] for x in checked),
                          rawInlineFactsReopenedThisRun=sum(x['inlineFacts'] for x in checked)),indent=2))


if __name__=='__main__':
    main()
