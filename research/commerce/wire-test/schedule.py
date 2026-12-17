"""Conventional lender register. Only the earlier independent price worksheet is reused."""
from datetime import datetime, date
import json
import re
from collections import Counter
from copy import deepcopy
import prior

DAY='2026-06-04'
OPEN=('2026-05-27','2026-05-28','2026-05-29','2026-06-01','2026-06-02','2026-06-03')
ALLOWED=('review','private')


def instant(s):
    prior.require(type(s) is str and re.fullmatch('[0-9][0-9]:[0-9][0-9]',s))
    return datetime.strptime(DAY+' '+s,'%Y-%m-%d %H:%M')


def difference(later,earlier):
    return int((instant(later)-instant(earlier)).total_seconds())//60


def read(raw):
    p=json.loads(raw,object_pairs_hook=prior.unique)
    prior.exact(p,'version request at receipts register settlement')
    prior.require(p['version']=='lender-clock/1')
    instant(p['at'])
    req=prior.read(json.dumps(p['request']))
    d=req['draw']
    prior.require(d['drawn'] is False and d['asOf']==DAY)
    keys=[e['id'] for e in d['evidence']+req['statements'] if e['known']==DAY]
    prior.require(type(p['receipts']) is list)
    for r in p['receipts']:
        prior.exact(r,'id minute')
        if r['minute'] is not None:
            instant(r['minute'])
    prior.require(Counter(keys)==Counter(r['id'] for r in p['receipts']) and len(keys)==len(set(keys)))
    ledger=p['register']
    prior.exact(ledger,'openingMinor cutMinor notice effective minute access')
    for col in ('openingMinor','cutMinor'):
        prior.usd(ledger[col],0)
    prior.require(ledger['access'] in ALLOWED)
    if ledger['minute'] is not None:
        instant(ledger['minute'])
    for col in ('notice','effective'):
        if ledger[col] is not None:
            prior.calendar_day(ledger[col],OPEN[0],OPEN[-1])
    w=p['settlement']
    if w is not None:
        prior.exact(w,'wire reported access')
        prior.require(w['access'] in ALLOWED and difference(w['reported'],w['wire'])>=0)
    return p


def to_date(p,mode):
    # All-day and withheld are deliberate extremes of discarding EVERY June 4 observation minute.
    def seen(t):
        if mode=='all-day':
            return True
        if mode=='withheld':
            return False
        prior.require(mode=='timed')
        return t is not None and instant(t)<=instant(p['at'])
    times={r['id']:r['minute'] for r in p['receipts']}
    req=deepcopy(p['request'])
    keep={}
    for group,name in ((req['draw'],'evidence'),(req,'statements')):
        rows=[]
        for entry in group[name]:
            if entry['access']!='review' or entry['known']>DAY:
                continue
            if entry['known']==DAY:
                if not seen(times[entry['id']]):
                    continue
                keep[entry['id']]=times[entry['id']] if mode=='timed' else DAY
            rows.append(entry)
        group[name]=rows
    r=p['register']
    w=p['settlement']
    register=r if r['access']=='review' and seen(r['minute']) else None
    wire=w if w and w['access']=='review' and seen(w['reported']) else None
    if mode!='timed':
        if register:
            register={**register,'minute':DAY}
        if wire:
            wire={**wire,'wire':DAY,'reported':DAY}
    return dict(request=req,at=p['at'],visibleTimes=keep,register=register,settlement=wire)


def residual(ledger):
    start,cut=ledger['openingMinor'],ledger['cutMinor']
    a,b=ledger['notice'],ledger['effective']
    if cut==0:
        return (start,[]) if a is None and b is None else (None,[])
    if a not in OPEN or b not in OPEN:
        return None,[]
    days=[t for t in OPEN if a<t<b]
    if len(days)<3 or cut<100000000 or cut>start or cut%50000000!=0:
        return None,days
    return start-cut,days


def review(p,mode='timed'):
    v=to_date(p,mode)
    terms=prior.terms(v['request'],DAY)
    disputed=terms['blocking'][:]
    gaps=terms['open'][:]
    value,days=None,[]
    if v['register'] is None:
        gaps.append('unreconciled')
    else:
        value,days=residual(v['register'])
        if value is None:
            disputed.append('reduction')
        elif value<v['request']['draw']['amountMinor']:
            disputed.append('register-cap')
        if value is not None and terms['remaining'] is not None and value!=terms['remaining']:
            disputed.append('inconsistent-line')
    output=dict(handoff=prior.desk(disputed,gaps),settlementKnown=v['settlement'] is not None,
                remainingByRegisterMinor=value,minutesToDeadline=difference('13:00',v['at']))
    return output,dict(terms=terms,projection=v,days=days,stops=disputed,questions=gaps,
                       permissions=prior.DENIED.copy())


def retrospective(p):
    # Used only after the replay. The wire and later documents cannot enter the earlier desk.
    e=next(x for x in p['request']['draw']['evidence'] if x['id']=='ALERT')
    t=next(x['minute'] for x in p['receipts'] if x['id']=='ALERT')
    w=p['settlement']['wire']
    if e['access']!='review':
        return dict(status='private',toWire=None,toDeadline=None)
    if t is None:
        return dict(status='date-only',toWire=None,toDeadline=None)
    minutes=difference(w,t)
    return dict(status='early' if minutes>0 else 'tie' if minutes==0 else 'late',
                toWire=minutes,toDeadline=difference('13:00',t))
