"""Conventional interval and statement register for the declared synthetic cohort only."""
from datetime import date,timedelta
from itertools import product
from hashlib import sha256
from pathlib import Path
import gzip
import json
import re

HERE=Path(__file__).resolve().parent
FIXTURE=json.loads(gzip.decompress((HERE/'principal.json.gz').read_bytes()))
TOKEN=re.compile('[a-zA-Z0-9][a-zA-Z0-9_.-]{0,95}')
ROUTES={'hold':'hold-proposal','check':'seek-evidence','pass':'human-review','again':'reassess'}
DENIED=dict(authorize=False,approve=False,execute=False,publish=False)


def check(test):
    if not test:
        raise ValueError('invalid service file')


def fields(x,spec):
    check(type(x) is dict and set(x)==set(spec.split()))


def unique(pairs):
    obj=dict(pairs)
    check(len(obj)==len(pairs))
    return obj


def token(s):
    check(type(s) is str and TOKEN.fullmatch(s))


def ordinal(s):
    check(type(s) is str and date.fromisoformat(s).isoformat()==s)
    return date.fromisoformat(s).toordinal()


def read(raw):
    check(len(raw.encode())<=2_000_000)
    f=json.loads(raw,object_pairs_hook=unique)
    fields(f,'principal version mandate attestations')
    check(f['version']=='service-file/1')
    m=f['mandate']
    fields(m,'pool operator user agreement site start end')
    for col in ('pool','operator','user','agreement','site'):
        token(m[col])
    check(0<=ordinal(m['end'])-ordinal(m['start'])<31)
    rows=f['attestations']
    check(type(rows) is list and len(rows)<=128)
    ids=set()
    for a in rows:
        fields(a,'topic role issuer known expires access finding from through id binding roots')
        token(a['id'])
        token(a['issuer'])
        check(a['id'] not in ids)
        ids.add(a['id'])
        check(a['topic'] in ('service','rights','device') and a['role'] in ('operator','reviewer'))
        check(a['finding'] in ('exception','confirmed','unknown') and a['access'] in ('review','private'))
        check(type(a['binding']) is str and re.fullmatch('[a-f0-9]{64}',a['binding']))
        check(ordinal(a['from'])<=ordinal(a['through']))
        ordinal(a['known'])
        ordinal(a['expires'])
        roots=a['roots']
        check(type(roots) is list and 0<len(roots)<=8)
        for value in roots:
            token(value)
        check(len(set(roots))==len(roots))
    return f


def hashed(obj):
    return sha256(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def earlier(p):
    # Earlier documents and ten assignments fixed within this challenge. Not a general legal validator.
    r=p['roles']
    m=r['merchant']
    a=p['allocation']
    action=m['actionDate']
    cutoff=m['asOf']
    fields_in=sorted((x for x in r['fields'] if x['known']<=cutoff),key=lambda x:x['id'])
    basis={'actionDate':action,'allocation':a,'entities':m['entities'],'fields':fields_in,
           'regulatory':m['regulatory'],'terms':m['proposal'],'version':p['version']}
    check({**m,'asOf':FIXTURE['roles']['merchant']['asOf']}==FIXTURE['roles']['merchant'])
    check(fields_in==sorted(FIXTURE['roles']['fields'],key=lambda x:x['id']))
    check(p['version']==FIXTURE['version'])
    assigned={x['id']:x for x in fields_in}
    valid=set()
    stop=False
    missing=False
    for x in r['reviews']:
        if x['known']<=cutoff and x['from']<=action<=x['through']:
            check(x['binding']==hashed(assigned[x['target']]))
            if x['result']=='clear':
                valid.add(x['target'])
            elif x['result']=='stop':
                stop=True
            else:
                missing=True
    missing |= set(assigned)!=valid
    resolved=set()
    for op in p['opinions']:
        if op['access']!='review' or op['known']>cutoff or op['from']>action:
            continue
        if op['binding']!=hashed(basis) or op['through']<action or op['reviewer']!='export-counsel':
            missing=True
        elif op['finding']=='covered':
            stop=True
        elif op['finding']=='excluded':
            resolved.add(op['topic'])
        else:
            missing=True
    missing |= resolved!={'remote','other','purchaser'} or a['shareBps'] is None
    prior='hold' if stop else 'again' if cutoff>action else 'check' if missing else 'pass'
    return prior,basis


def range_mask(start,end,base):
    return ((1<<(ordinal(end)-ordinal(start)+1))-1)<<(ordinal(start)-base)


def analyze(rows,category,terms,digest,at,action):
    # Use an intersection of intervals for each independent pair, then union across pairs.
    anchor=ordinal(terms['start'])
    width=ordinal(terms['end'])-anchor+1
    ops=[]
    reviewers=[]
    exceptions={}
    for row in rows:
        if row['topic']!=category or row['binding']!=digest:
            continue
        if not (terms['start']<=row['from']<=row['through']<=terms['end'] and
                row['through']<row['known']<=at):
            continue
        op=row['role']=='operator'
        if (row['issuer']==terms['operator'])!=op:
            continue
        days=range_mask(row['from'],row['through'],anchor)
        if row['finding']=='exception':
            exceptions[row['id']]=days
        elif row['finding']=='confirmed' and row['expires']>=action:
            family=set(row['roots'])|{row['issuer']}
            (ops if op else reviewers).append((row['id'],days,family))
    proved=0
    pairs=[]
    for (i,op,one),(j,audit,two) in product(ops,reviewers):
        if one.isdisjoint(two) and op & audit:
            proved |= op & audit
            pairs.append([i,j,op & audit])
    absent=[date.fromordinal(anchor+i).isoformat() for i in range(width) if not (proved>>i)&1]
    conflict=any(proved & objection==objection for objection in exceptions.values())
    state='conflict' if conflict else 'block' if exceptions else 'open' if absent else 'supported'
    return dict(state=state,missingDays=absent,supportingPairs=pairs,exceptions=exceptions,
                coverage=''.join('1' if (proved>>i)&1 else '0' for i in range(width)))


def review(raw):
    p=read(raw)
    m=p['mandate']
    subject=p['principal']
    prior,basis=earlier(subject)
    digest=hashed({'context':basis,'mandate':m})
    t=subject['roles']['merchant']
    at=t['asOf']
    action=t['actionDate']
    site=subject['allocation']
    accounts=t['proposal']['roles']
    aligned=(m['user']==accounts['endUser'] and m['operator']==accounts['operator'] and
             m['site']==site['site'] and m['agreement']==site['agreement'] and
             site['periodFrom']<=m['start']<=m['end']<=site['periodThrough'] and m['end']<min(action,at))
    visible=[x for x in p['attestations'] if x['known']<=at and x['access']=='review']
    topics={k:analyze(visible if aligned else [],k,m,digest,at,action) for k in ('rights','service')}
    states={x['state'] for x in topics.values()}
    if states & {'conflict','block'} or prior=='hold':
        route='hold'
    elif prior=='again':
        route='again'
    elif prior=='check' or 'open' in states:
        route='check'
    else:
        route='pass'
    return dict(handoff=ROUTES[route],prior={'handoff':ROUTES[prior]},aligned=aligned,topics=topics,
                permissions=dict(DENIED),faceMinor=t['proposal']['amountMinor'],binding=digest)


def compact(x):
    out=dict(handoff=x['handoff'],aligned=x['aligned'],prior=x['prior']['handoff'])
    for k,v in x['topics'].items():
        out[k]=dict(state=v['state'],missingDays=v['missingDays'] if x['aligned'] else None)
    return out
