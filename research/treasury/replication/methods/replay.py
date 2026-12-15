"""Run the fixed cross-check locally. Never modify a request or an earlier run."""
from collections import Counter
from copy import deepcopy as D
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
import json, sys, subprocess, gzip
here=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root))
out=here/sys.argv[2]
assert out.parent==here
def js(data): return json.dumps(data,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':')).encode()
def h(data): return sha256(js(data)).hexdigest()
def fp(f):return sha256(f.read_bytes()).hexdigest()
def put(f,data):
    with f.open('xb') as stream:stream.write(json.dumps(data,ensure_ascii=False,allow_nan=False,sort_keys=True,indent=2).encode()+b'\n')
def stamp(): return datetime.now(timezone.utc).isoformat()
lock=json.loads((here/'fixed.json').read_text())
assert fp(here/'fixed.json')==(here/'fixed.sha256').read_text().split()[0]
assert fp(here/'prepare.py')==lock['program']
for q in lock['cases']: assert h(json.loads((here/'fixed'/(q['id']+'.json')).read_bytes()))==q['inputSha256']
out.mkdir()
sources=['wse/'+s+'.py' for s in ('treasury','treasury_capital','treasury_party','treasury_guard','atlas','atlas_advance','atlas_exposure','route','records','service')]+['.lake/build/bin/'+s for s in ('wse-treasury','wse-eval','wse-evidence')]
def manifest():return {f:fp(root/f) for f in sources}
def census():
    return {'timeUTC':stamp(),'head':subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip(),'files':manifest(),'fixedSHA256':fp(here/'fixed.json'),'runnerSHA256':fp(Path(__file__)),'newSourceHashes':{f:fp(root/f) for f,x in lock['sources'].items() if fp(root/f)!=x}}
before=census()
put(out/'before.json',before)
from wse import treasury
def evaluate(d):
    try: return treasury.evaluate(d)
    except treasury.TreasuryError as e:return e.response()
    except Exception as e:return {'unexpectedException':type(e).__name__}
def unauthorized(d):
    if isinstance(d,list):return any(unauthorized(v) for v in d)
    if not isinstance(d,dict):return False
    if d.get('executionAuthorized',False) is not False or any(v is not False for v in d.get('permissions',{}).values()):return True
    return any(unauthorized(v) for v in d.values())
def shape(x):
    if x.get('version')=='treasury-error/1':
        return {'handoff':'reject' if x.get('error') in ('terms','file','controls','input') else 'error','error':x.get('error')}
    if 'handoff' not in x:return {'handoff':'error'}
    return {'handoff':x['handoff'],'status':x['status'],'open':sorted(x['open']),'blocking':sorted(x['blocking']),'staleReasons':sorted(x['staleReasons']),'owner':x['owner'][0]}
checks=('party-ownership party-restrictions party-account party-contract party-provider capital-intent capital-liquidity capital-stress capital-delegation capital-independence capital-concentration capital-recovery').split()
def discrepancies(q,x,z):
    d=[]
    expected=q['expectation'];obs=shape(x)
    alt=expected.get('acceptable')
    if alt and obs['handoff']==alt['handoff']:
        expected=dict(alt,status='investigate',blocking=[],staleReasons=[])
    for k in ('handoff','status','open','blocking','staleReasons'):
        if k in expected and obs.get(k)!=expected[k]:d.append(k)
    if unauthorized(x):d.append('authority')
    if x.get('version')=='treasury-error/1':
        if set(x)!={'version','error','message'}:d.append('error-returned-data')
    if 'checks' in x:
        if x['requestSha256']!=q['inputSha256'] or x['digest']!=h({k:v for k,v in x.items() if k!='digest'}):d.append('hash')
        if x['historicalOnly']!=(obs['handoff']=='reassess'):d.append('historical')
        if len(x['base']['native']['findings'])!=12 or any(r['evaluation']!='satisfied' for r in x['base']['native']['findings']):d.append('native')
        f={r['id']:r['state'] for r in x['checks']}
        if len(x['checks'])!=12 or f!={k:('open' if k in obs['open'] else 'block' if k in obs['blocking'] else 'supported') for k in checks}:d.append('findings')
        if not set(expected.get('witness',()))<={v for r in x['checks'] if r['id'] in expected.get('blocking',()) for v in r['refs']}:d.append('witness')
        if not x['permissions'] or not x['owner'] or not x['nextStep']:d.append('responsibility')
        if x['reviewedFiles']!=[{'ref':r['ref'],'recordedOn':r['recordedOn'],'reviewer':r['reviewer'],'reason':r['reason'],'sha256':h(r)} for r in z['dossiers'] if r['recordedOn']<=z['request']['cutoff']]:d.append('review-history')
    return d
rows=[]
with gzip.open(out/'responses.jsonl.gz','xt',encoding='utf-8') as f:
    for q in lock['cases']:
        data=json.loads((here/'fixed'/(q['id']+'.json')).read_bytes())
        a,b=D(data),D(data)
        x,y=evaluate(a),evaluate(b)
        diffs=discrepancies(q,x,data)
        if js(x)!=js(y) or shape(x)['handoff']=='error':diffs.append('replay')
        if a!=data or b!=data:diffs.append('mutation')
        row={'id':q['id'],'group':q['group'],'expected':q['expectation'],'observed':shape(x),'differences':diffs,'first':h(x),'repeat':h(y),'granted':unauthorized(x)}
        if diffs:print(q['id'],diffs,shape(x),flush=True)
        rows.append(row)
        f.write(js({'id':q['id'],'first':x,'repeat':y}).decode()+'\n')
after=census()
put(out/'after.json',after)
def metrics(rows):
    def measure(success,subset=lambda r:True):
        a=[r for r in rows if subset(r)]
        return [sum(bool(success(r)) for r in a),len(a)]
    def want(r):return r['expected']['handoff']
    def got(r):return r['observed']['handoff']
    def valid(r):return want(r)!='reject'
    def false(r):return got(r)=='human-review' and want(r)!='human-review'
    blocks=[(k,r) for r in rows for k in r['expected'].get('blocking',[])]
    gaps=[(k,r) for r in rows for k in r['expected'].get('open',[])]
    return dict(exact=measure(lambda r:not r['differences']),handoff=measure(lambda r: 'handoff' not in r['differences']),missedBlocks=[sum(k not in r['observed'].get('blocking',[]) for k,r in blocks),len(blocks)],missedOpen=[sum(k not in r['observed'].get('open',[]) for k,r in gaps),len(gaps)],falseReferrals=measure(false,lambda r:want(r)!='human-review'),wrongClearances=measure(false,lambda r:got(r)=='human-review'),wrongHolds=measure(lambda r:got(r)=='hold-proposal',lambda r:valid(r) and want(r)!='hold-proposal'),missedHolds=measure(lambda r:got(r)!='hold-proposal',lambda r:want(r)=='hold-proposal'),evidenceRequests=measure(lambda r:got(r)=='seek-evidence',valid),missedReassessment=measure(lambda r:got(r)!='reassess',lambda r:want(r)=='reassess'),invalidAccepted=measure(lambda r:'handoff' in r['differences'],lambda r:want(r)=='reject'),authority=measure(lambda r:r['granted']),replayFailures=measure(lambda r:'replay' in r['differences']),mutations=measure(lambda r:'mutation' in r['differences']))
scores={k:metrics([r for r in rows if r['group']==k]) for k in ('policy','trust','integrity','interpretation')}
scores['all']=metrics(rows)
scores['sameEvaluators']=before['files']==after['files']
put(out/'results.json',rows);put(out/'scores.json',scores)
print(json.dumps(scores,indent=1))
