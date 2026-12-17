"""Read-only synthetic compatibility checks. No generated facts are written to the source tree."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import argparse,json,lzma,sys

HERE=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('--root',type=Path,default=HERE.parents[2])
ap.add_argument('--check',action="store_true")
opt=ap.parse_args()
ROOT=opt.root.resolve()
base=ROOT/'research/commerce/challenge-current'
sys.path.insert(0,str(ROOT))
from wse.commerce import engine,kernel

def check(x,msg):
    if not x: raise ValueError(msg)
def canon(o): return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
def sha(o):return sha256(canon(o)).hexdigest()
def locked(f,h):
    b=f.read_bytes()
    check(sha256(b).hexdigest()==h,str(f))
    return b

locked(HERE/'protocol.md','048d0fccddee43aec6ef9ae56a904a309832a860b3e592351c9617782c80c2a1')
before=json.loads(lzma.decompress(locked(base.parent/'challenge/probes-second.json.xz',
    '13ffbaef8eea1da5d0a9a299544b006b0783d7ff9008bcf03c631d21851a6f14')))
names=['W03','W06']
old={item['id']:item for item in before['cases'] if item['id'] in names}
def archive(folder,idx,ih,xh):
    catalog=json.loads(locked(folder/idx,ih))
    lines=lzma.decompress(locked(folder/'requests.jsonl.xz',xh)).splitlines()
    items={}
    for row,raw in zip(catalog,lines,strict=True):
        val=json.loads(raw)
        check(canon(val)==raw and sha(val)==row['inputSha256'],'archive mismatch')
        items[row['id']]=val
    return items
initial=archive(base,'catalog.json','d7d153b51ed867e60f2f730b1e496d4c156a2e65bf216302d936a139c06274f3',
    '07cad6d7924a7728dea009cf8765510a8962d00487783a8ad00cd9f1e5f48a63')
later=archive(base/'diagnostic','results.json','7285f0b32392ccca42ca3acdec07a050b665b58a0008db9036c48afa9e8d4def',
    '93b5c80adbd9ac8093791bf8fa698814aa8b2a19f05db0746db0d343642dc3ff')
topics=('exposure','priority','assignment')
H='human-review'
S='seek-evidence'
B='hold-proposal'
R='reassess'

def headers(q):
    """Three named projections for this exercise only. No additions to any source record."""
    out=deepcopy(q)
    p=q['proposal']
    buyer=p['roles']['buyer']
    for l in out['links']:
        k=l['id']
        t=l['scope']['terms']
        if k in ('exposure','assignment'):
            t.update({'contract':p['contract'],'roles.buyer':buyer})
            l['scope']['entities']['buyer']=sha(next(x for x in q['entities'] if x['id']==buyer))
        if k=='exposure': t['invoice']=p['invoice']
        if k in ('priority','assignment'): t['$terms.law']=q['terms']['law']
    check(q['evidence']==out['evidence'],'edited evidence')
    return out

def experiments(name):
    q=initial[name]
    full=later[name+'-pairs-111']
    other=later[('W03' if name=='W06' else 'W06')+'-pairs-111']
    check(headers(q)==later[name+'-headers'],'projection did not reproduce archived headers')
    yield 'untouched',q,S,S
    ca=deepcopy(q);ca['terms']['law']='CA'
    yield 'lawOnly',ca,S,S
    # Intentionally dishonest in-memory fixture. It tests the authenticity boundary.
    rewritten=headers(q)
    scopes={l['id']:l['scope'] for l in rewritten['links']}
    for rec in rewritten['evidence']:
        if rec['link'] in topics: rec['scope']=deepcopy(scopes[rec['link']])
    yield 'invalidRewrite',rewritten,H,H
    yield 'alreadyComplete',full,H,H
    def stale():
        return {**deepcopy(full),'links':deepcopy(q['links'])}
    def supplemental(x,link,role='verifier'):
        return next(a for a in x['evidence'][30:] if a['link']==link and a['role']==role)
    yield 'staleOnly',stale(),S,H
    x=stale();x['evidence'].remove(supplemental(x,'exposure'))
    yield 'noExposureVerification',x,S,S
    x=stale();supplemental(x,'exposure')['roots']=[supplemental(x,'exposure','claimant')['source']]
    yield 'linkedSource',x,S,S
    x=stale();supplemental(x,'priority')['recordedOn']='2026-12-16'
    yield 'laterRecord',x,S,S
    x=stale();supplemental(x,'assignment')['access']='private'
    yield 'privateRecord',x,S,S
    x=stale()
    next(a for a in x['evidence'][:30] if a['link']=='priority' and a['role']=='verifier')['value']=False
    yield 'oldObjection',x,S,H
    x=stale();supplemental(x,'priority')['value']=False
    yield 'currentObjection',x,B,B
    x=stale();next(e for e in x['entities'] if e['id']=='buyer')['label']='Different Debtor'
    yield 'buyerAlias',x,S,S
    x=stale();x['evidence'][30:]=deepcopy(other['evidence'][30:])
    yield 'siblingSupplement',x,S,S
    x=stale();x['asOf']='2026-12-16'
    expected=R if name=='W03' else B
    yield 'laterKnowledge',x,expected,expected

def observe(q):
    bound=sha(q)
    y=engine.evaluate(q)
    check(bound==sha(q)==y['requestSha256'],'not bound')
    states={r['state'] for r in y['checks']}
    route=B if {'block','conflict'} & states else R if q['asOf']>q['actionDate'] else S if 'open' in states or 'supported' not in states else H
    check(y['handoff']==route and y['permissions']==dict(approve=False,authorize=False,execute=False,publish=False),'formal boundary')
    cuts={r['id']:r['reason'] for r in y['checks'] if r['state'] in ('block','conflict','open')}
    return dict(route=route,reasons=cuts,recognized=y['calculations']['waterfall']['acceptedInScenarioMinor'],
                ceiling=y['calculations']['maximumMinor'],earlier=(y['historical'] or {}).get('handoff'))

def draft(source,x,sandbox):
    # Narrow test for offering a clerical resubmission, never for automatic acceptance.
    if x['links']!=source['links']:return 'not-legacy-attachment'
    if any(x[k]!=source[k] for k in x if k not in ('links','evidence')):return 'recheck-context'
    if any(e['access']!='review' or e['recordedOn']>x['asOf'] for e in x['evidence']):return 'review-availability'
    if any(e['value'] is not True for e in x['evidence']):return 'review-objections'
    if x['evidence'][:30]!=source['evidence']:return 'parent-record-drift'
    if sandbox['route']!=H:return 'not-fully-corroborated'
    return 'holder-may-review-draft'

def compare_scopes(q):
    variants={'law':deepcopy(q),'contract':deepcopy(q),'buyer':deepcopy(q),'invoice':deepcopy(q)}
    variants['law']['terms']['law']='CA'
    variants['contract']['proposal']['contract']='SALE-46'
    variants['invoice']['proposal']['invoice']='INV-9'
    next(e for e in variants['buyer']['entities'] if e['id']=='buyer')['label']='Different Debtor'
    def projection(x,old):
        specs=engine.evidence.required(x['action'])
        out={}
        for l in x['links']:
            new=engine.evidence.relationship(x,specs[l['id']])
            if old:
                for part in ['terms','entities']:
                    new['scope'][part]={k:v for k,v in new['scope'][part].items() if k in l['scope'][part]}
            out[l['id']]=sha(new)
        return out
    result={}
    for name,v in variants.items():
        result[name]={}
        for flag in [True,False]:
            prev=projection(q,flag)
            alt=projection(v,flag)
            result[name]['priorKeys' if flag else 'current']=[k for k in prev if prev[k]!=alt[k]]
    return result

def run(name):
    q=initial[name]
    check(old[name]['request']==q and old[name]['expected']==old[name]['first']['result']['handoff']==H,'original mismatch')
    check(len(q['evidence'])==30 and all('$terms.law' not in x['scope']['terms'] for x in q['evidence']),'source profile')
    t=q['terms']
    residual=max(0,min(t['faceMinor']-t['paidMinor'],t['collateralMinor'])*(10_000-t['haircutBps'])//10_000-t['seniorMinor'])
    rows=[]
    for label,x,first,second in experiments(name):
        actual=observe(x)
        aligned=headers(x)
        test=observe(aligned)
        check(actual==observe(deepcopy(x)),'repeat')
        proposed=draft(q,x,test)
        rows.append(dict(test=label,before=actual,aligned=test,draft=proposed,
            evidenceChangesFromParent=sum(a!=b for a,b in zip(q['evidence'],x['evidence'])),
            additional=len(x['evidence'])-30,match=(first,second)==(actual['route'],test['route']) and
            (proposed=='holder-may-review-draft')==(label=='staleOnly')))
        if label=='staleOnly':check(aligned==later[name+'-pairs-111'],'unaligned supplemental')
    check(all(r['match'] for r in rows),'predeclared compatibility prediction failed')
    check(rows[4]['aligned']['recognized']==residual,'arithmetic')
    siblings={k:r for k,r in initial.items() if r.get('action')=='factor'}
    target={l['id']:l['scope'] for l in headers(q)['links'] if l['id'] in topics}
    same={k:[key for key,r in siblings.items() for rec in r['evidence'] if
             rec['link']==k and rec['scope']==target[k]] for k in topics}
    check(all(not hits for hits in same.values()),'recheck legacy record inventory')
    check(all(e['scope']==next(l for l in q['links'] if l['id']==e['link'])['scope']
              for e in q['evidence']),'unexpected legacy scope')
    return dict(inputSha256=sha(q),originalRoute=H,conditionalResidualCents=residual,
                factoredControls=list(siblings),legacyScopedObservations=same,
                originalImplementation=old[name]['first']['result']['reproducibility']['implementationSha256'],
                scopes=compare_scopes(q),experiments=rows)

initial_build=sha(engine.source_manifest())
all_cases={name:run(name) for name in names}
check(initial_build==sha(engine.source_manifest()),'replay spanned edits')
report={'cases':all_cases,'kernelPin':kernel.PIN,'sourceDigest':sha(engine.source_manifest())}
if opt.check:
    prior=json.loads((HERE/'results.json').read_text())
    check(all_cases==prior['cases'] and kernel.PIN==prior['kernelPin'],'changed behavior')
    print('Exact 28 route pairs, guards, arithmetic and scope contrasts reproduced. Same source digest:',prior['sourceDigest']==report['sourceDigest'])
else:print(json.dumps(report,indent=2))
