"""Fictional supplemental inputs. No actual organization, permission or adverse review."""
from pathlib import Path
from copy import deepcopy
import sys,os,csv
BASE=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('WSE_REVIEW_ROOT','.') ).resolve()
sys.path.insert(0,str(ROOT))
sys.dont_write_bytecode=True
from wse.commerce import principal_examples,principal,parties,examples,engine,regulation
from wse.commerce.wire import sha
def cases():
    with (BASE/'key.tsv').open() as src:
        return list(csv.DictReader(src,delimiter='\t'))
def one(k):
    x=principal_examples.example('cleared')
    if k=='base':return x
    f=x['roles']; m=f['merchant']; g=m['regulatory']
    o=g['ownership']
    org={p['id']:p for p in m['entities']}
    fields={r['field']:r for r in f['fields']}
    reviews={r['target']:r for r in f['reviews']}
    recv=fields['move.deliverTo']
    opinion=reviews[recv['id']]
    def party(row,name):
        row.update(party=name,identity=sha(org[name]) if name is not None else None)
    def seed(name):
        o['blocked']=[name]
        o['stakes'][0]['bps']=9900
        o['stakes'].append(dict(owner=name,entity='customer',bps=100))
    if k in ['reseller','operator','depot','intake','package','resource-client']:seed(k)
    elif k=='billed':
        party(fields['invoice.billTo'],'buyer')
        seed('buyer')
    elif k in ['tier50','tier4999','controlConcern','tierAggregate']:
        actor='package' if k=='tierAggregate' else 'intake'
        seed(actor)
        low=k in ['tier4999','controlConcern']
        tier={'buyer':4999 if low else 5000,'affiliate':5001 if low else 5000}
        o['blocked']=['buyer']
        if k=='tierAggregate':
            o['blocked']=['buyer','backup']
            tier={'buyer':2500,'backup':2500,'affiliate':5000}
        for name,n in tier.items():o['stakes'].append(dict(owner=name,entity=actor,bps=n))
        if k=='controlConcern':g['ofacControl']=None
    elif k=='nameOnly':
        org['buyer']['label']=org['intake']['label']
        seed('buyer')
    elif k in ('ofacCustomer','customerNoLicense'):
        g.update(ofacDirect=True,ofacAuthorization=k=='ofacCustomer')
    elif k=='unscopedGrant':
        seed('resource-client')
        g.update(ofacDirect=True,ofacAuthorization=True)
    elif k=='unknownGrant':
        seed('package')
        g['ofacAuthorization']=None
    elif k=='currentStop':opinion.update(result='stop')
    else:
        seed('intake')
        if k=='newIdentity':org['intake']['label']='Updated fictional label'
        elif k in ('nullParty','otherHold'):party(recv,None)
        elif k=='wrongOrder':recv['scope']=sha({'other':'order'})
        elif k in ['inactiveOnly','survivor','conflict']:
            if k!='conflict':
                for r in [recv,opinion]:r['through']='2026-12-14'
            if k!='inactiveOnly':
                field=deepcopy(recv); rev=deepcopy(opinion)
                party(field,'buyer')
                field.update(id='new-instruction',known='2026-12-09',**{'from':'2026-12-15','through':'2026-12-31'})
                rev.update(id='new-review',known='2026-12-10',target=field['id'],**{'from':'2026-12-15','through':'2026-12-31'})
                f['fields'].append(field);f['reviews'].append(rev)
        elif k in ['futureOnly','atReceipt']:
            for r in [recv,opinion]:r['known']='2026-12-15'
            if k=='atReceipt':
                m['asOf']='2026-12-15'
                for r in x['opinions']:r['known']='2026-12-15'
        elif k=='question':opinion['result']='question'
        elif k=='missingOpinion':f['reviews'].remove(opinion)
        elif k=='bisLicense':g.update(licenseMatches=True,licenseFrom='2026-12-01',licenseThrough='2026-12-31',licenseConditions=True)
        elif k=='expiredClear':opinion['through']='2026-12-14'
        elif k=='notYetEffective':
            for r in (recv,opinion):r['from']='2026-12-16'
        else:raise ValueError(k)
    examples.document(m,issue='2026-12-02')
    if k=='otherHold':examples.observation(m,'end-use')['value']=False
    by_id={r['id']:r for r in f['fields']}
    for r in f['reviews']:r['binding']=sha(by_id[r['target']])
    material=sha(principal.context(f,x['allocation']))
    for r in x['opinions']:r['binding']=material
    return x
if __name__=='__main__':
    import hashlib,lzma,json
    body={r['id']:one(r['id']) for r in cases()}
    p=BASE/'requests.json.xz'
    comp=lzma.compress(json.dumps(body,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode(),preset=6)
    if p.exists():
        if p.read_bytes()!=comp:raise ValueError('input drift')
    else:p.write_bytes(comp)
    print(len(body),len(comp),hashlib.sha256(comp).hexdigest())
