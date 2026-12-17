"""Post hoc private sensitivity. No product writes, operations or live data."""
from argparse import ArgumentParser
from copy import deepcopy
from datetime import date,timedelta
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv,json,sys

here=Path(__file__).resolve().parent
args=ArgumentParser()
args.add_argument('--root',type=Path,required=True)
root=args.parse_args().root.resolve()
base=root/'research/commerce'
for name,h in [('design.md','3e8de0c3db1814752981ea0ecc4080998d6394bde5d2592c9747800c5c21a58a'),
               ('inputs.sha256','36b35592e4cdd180ab00cae19d94fd80df6f7ae02baa01e57cefe958208bfe15')]:
    if sha256((here/name).read_bytes()).hexdigest()!=h:raise SystemExit(name+' drift')
for row in (here/'inputs.sha256').read_text().splitlines():
    h,fn=row.split('  ')
    digests={h}
    if fn=='wse/commerce/borrowing_examples.py':
        # Post-check c5ff5bf added an equivalent missing-acceptance public fixture.
        digests.add('a1f858c1be86bd394698edcf03a0fcb35abca143d4218f2ecd8bef5236dd5f18')
    if sha256((root/fn).read_bytes()).hexdigest() not in digests:raise SystemExit(fn+' drift')
sys.path.insert(0,str(root))
from wse.commerce import ledger,scenarios,borrowing,borrowing_examples
from wse.commerce.wire import sha
def load(fn):
    return json.loads((base/fn).read_text())
results=load('experiments/observations.json')
pins=json.loads(scenarios.PIN.read_text())['materials']
budget=load('incumbents/assumptions.json')
observed=results['daily']['scenes']

def review(scene,remove=(),expedite=False):
    book=scenarios.synthetic(scene)
    if sha(book)!=pins[scene]:raise SystemExit('Journal mismatch')
    # All alternative records are in-memory diagnostic copies only.
    known={x['id'] for x in book['entries']}
    assert set(remove)<=known
    book['entries']=[x for x in book['entries'] if x['id'] not in remove]
    if expedite:
        e=next(x for x in book['entries'] if x['id']=='access')
        g=next(y for y in e['grants'] if y['reader']=='exporter' and y['channel']=='shared')
        g['arrived']=g['available']='2026-12-04'
    h=sha(book)
    out={}
    first,last=book['case']['lastChangeOn'],book['case']['optionThrough']
    for c in 'CD':
        rows={}
        charged=0
        for day in scenarios.dates(first,last):
            r=ledger.run(book,h,day,'exporter',c)
            assert r['matched'] and not any(r['permissions'].values())
            p=r['report']
            charged+=sum(x['costMinor'] for x in r['admission']['deliveries'] if x['firstUse']==day)
            assert 'operator' not in p['blocking']
            rows[day]=p['handoff']
            if p['handoff']=='hold-proposal':
                assert p['blocking']==['user' if scene=='tenant' else 'recipient']
        def initial(kind):
            return next((d for d,v in rows.items() if v==kind),None)
        out[c]=dict(firstReferral=initial('human-review'),firstHold=initial('hold-proposal'),
                    feeMinor=charged,sequence=''.join({'human-review':'R','hold-proposal':'H','seek-evidence':'Q'}[x] for x in rows.values()))
        if not (remove or expedite):
            history=observed[scene]['exporter'][c]
            assert out[c]['firstHold']==history['first']['hold-proposal'] and rows[last]==history['decision']
    return out

ids=['device','access','check-serial']
tenant={','.join(x) or 'intact':review('tenant',x) for m in range(4) for x in combinations(ids,m)}
extra=review('tenant',expedite=True)
receipt=review('receipt')
for c in 'CD':
    assert tenant['intact'][c]==tenant['device'][c]
    assert tenant['intact'][c]['firstReferral']=='2026-11-30'
    assert tenant['access'][c]['firstHold'] is None
    assert tenant['check-serial'][c]['firstReferral']=='2026-12-01'
    assert tenant['device,check-serial'][c]['firstReferral'] is None
assert extra['C']['sequence']==tenant['intact']['D']['sequence']
assert extra['D']['feeMinor']==extra['C']['feeMinor']==15000

def windows(scene,entries):
    cutoff=date.fromisoformat(scenarios.SCENES[scene][2])
    stakes=load('option/assumptions.json')['default']['stakeMinor']
    out={}
    for week in [False,True]:
        def staffed(d):
            return not week or d.weekday()<5
        def finish(start,work):
            later=start
            while work>0 or not staffed(later):
                later+=timedelta(days=1)
                if staffed(later) and work>0:work-=1
            return later
        first={c:date.fromisoformat(entries[c]['firstHold']) for c in 'CD'}
        fee={c:entries[c]['feeMinor'] for c in 'CD'}
        assert fee==dict(C=15000,D=23000)
        times={}
        for n in range(6):
            on={c:finish(first[c],n) for c in 'CD'}
            before,after=(on[c]<=cutoff for c in 'CD')
            times[n]=dict(C=str(on['C']),D=str(on['D']),
                          effectiveDMinusCMinor=(after-before)*stakes-fee['D']+fee['C'],
                          effectiveDMinusSkipMinor=after*stakes-fee['D'])
        block=dict(commonWorkdays=times)
        if scene=='receipt':
            assert budget['source']['on']==str(cutoff) and budget['officers'][0]==1
            orders=list(dict.fromkeys(budget['ordersInReferenceOrder']))
            assert len(orders)==3 and 2 in budget['responseDays']
            dates=[finish(first['D'],2*i) for i in range(1,len(orders)+1)]
            block['twoDayQueue']={'finish':[str(d) for d in dates],
                                   'timely':sum(d<=cutoff for d in dates),
                                   'secondMarginalMinorIfDistinct':(dates[1]<=cutoff)*stakes-fee['D']}
        out['weekday' if week else 'calendar']=block
    rows=list(csv.DictReader((base/'option/sensitivity.tsv').read_text().splitlines(),delimiter='\t'))
    ref=next(x for x in rows if x['scene']==scene and x['at']=='deadline' and x['from']=='C')
    for lag,methods in out['calendar']['commonWorkdays'].items():
        assert methods['effectiveDMinusCMinor']==int(ref['effectiveNetMinorLag'+str(lag)])
    return out

def arithmetic():
    p=results['thresholds']['reference']['assumed']
    assert (p['access_bps'],p['false_bps'],p['effectiveness_bps'])==(8000,100,5000)
    fee=F(p['fee'],100)
    gain=F(p['downside'],100)
    mistake=F(p['per_day']*p['days'],100)
    def dollars(t,n):
        return (n*gain-F(80000-t,100)*mistake)/100000-fee
    cross=-dollars(0,0)/(dollars(1000,500)-dollars(0,0))
    assert cross==F(655,1251) and dollars(523,F(523,2))<0<dollars(524,262)
    def band(m):
        new=sorted(400-i for i in range(251) if 400+250-i<=m)
        return [str(dollars(800,x)) for x in [new[0],new[-1]]]
    waits={}
    for c in 'ABCD':
        rows=[observed[n]['exporter'][c] for n in ('clerical','clean','missing','circular')]
        waits[c]=[sum(x['delayDays'] for x in rows),sum(x['delayDays']-x['censored'] for x in rows)]
    assert waits=={'A':[6,4],'B':[12,8],'C':[2,2],'D':[2,2]}
    return dict(threshold=str(cross),fullPopulationNetUSD=band(1000),restrictedNetUSD=band(500),
                unreadyChecksVsElapsed=waits)

def minimum():
    file=borrowing_examples.example('partial')
    out={}
    for omit in [False,True]:
        copy=deepcopy(file)
        if omit:
            copy['draw']['evidence']=[r for r in copy['draw']['evidence'] if r['field']!='acceptance.B']
        v=borrowing.review(copy)['original']
        if omit and 'unconfirmed' in borrowing_examples.CASES:
            assert borrowing_examples.example('unconfirmed')==copy
        out['missing' if omit else 'reviewedNo']={k:v[k] for k in
          ('handoff','minimumMinor','supportedUpperMinor','possibleUpperMinor','ordinarySupported','ordinaryPossible')}
    assert out['missing']['ordinaryPossible'] and not out['reviewedNo']['ordinaryPossible']
    return out
output=dict(units='Fictional USD cents unless a field says USD. Paired methods use the same projection.',
    tenant=tenant,earlyBilateral=extra,receipt=receipt,tenantPolicy=windows('tenant',tenant['intact']),
    receiptPolicy=windows('receipt',receipt),arithmetic=arithmetic(),minimum=minimum())
print(json.dumps(output,indent=2))
