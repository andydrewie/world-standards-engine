"""Finite correspondence to production. This module is separate from vector generation."""
from copy import deepcopy
from vectors import AXES,MAX,pair,normalize,render,make,need
from wse.commerce import balance,allocations,wire

H='human-review'
S='seek-evidence'
B='hold-proposal'

def verify_policy(report):
    need(report['permissions']==dict(approve=False,authorize=False,execute=False,publish=False),'operational permissions')
    need(not report['recordedReservation'] and not report['returnRestoresBalance'],'claim of authority')
    need(report['handoff']==(B if report['blocking'] else S if report['open'] else H),'inconsistent route')

def production(q):
    raw=wire.canonical(q)
    y=balance.check(q)
    need(raw==wire.canonical(q),'input mutation')
    verify_policy(y)
    need(not y['open'],'unexpected incomplete record')
    if any(r['errors'] for r in y['movements']):
        need(y['handoff']==B and y['supportedRemaining'] is None and
             any(k.startswith('reconcile.') for k in y['blocking']),'unresolved illegal movement')
        return 'invalid',y
    logs,_=normalize(q)
    entries=[]
    for (move,events),out in zip(logs,y['movements'],strict=True):
        need(out['move']==events[0]['move'] and out['independent']==[e['id'] for e in events],'movement attribution')
        a,b,c=map(lambda k:pair(out[k]),('reserved','shipped','returned'))
        release=tuple(events[0][k]-a[i]-b[i] for i,k in enumerate(AXES))
        entries.append((move,(a,b,c,release)))
    authorized={r[0]['move'] for _,r in logs}
    collisions=['prior-movement.'+x['move'] for x in q['batch'] if x['move'] in authorized]
    breaches=[]
    for li,out in zip(q['limits'],y['limits'],strict=True):
        need(li['key']==out['key'],'limit identity')
        for k in AXES:
            signed=li[k]-y['used'][k]
            diff=signed-y['requested'][k]
            need(out[k]==dict(limit=li[k],before=signed,after=diff,over=max(0,-diff)),'incorrect deficit detail')
            if diff<0:breaches.append('limit.'+li['key']+'.'+k)
    need(sorted(y['blocking'])==sorted(collisions+breaches),'unexplained stop')
    tight=tuple(min(r[k]['limit'] for r in y['limits']) for k in AXES)
    narrow=tuple(min(r[k]['before'] for r in y['limits']) for k in AXES)
    for i,k in enumerate(AXES):
        need(y['binding'][k]==[r['key'] for r in q['limits'] if r[k]==tight[i]],'missing tie')
    room=narrow if min(narrow)>=0 else None
    reported=dict(zip(AXES,room)) if room is not None and not collisions else None
    need(y['supportedRemaining']==reported,'unsupported balance')
    after=tuple(y['used'][k]+y['requested'][k] for k in AXES) if y['handoff']==H else None
    need([x['move'] for x in y['individually']]==[x['move'] for x in q['batch']],'individual identity')
    return render(pair(y['used']),pair(y['requested']),tight,room,not breaches,after,
                  [x['fitsBoth'] for x in y['individually']],entries),y

def integration_cases():
    """Supplemental controls outside the proved domain. Never treat a receipt digest as authentication."""
    counts={}
    for name in ("shared","alone","quantity","value","converted","released","returned",
                 "second-limit","unconfirmed","unverified-value","stale","overlap","new-user",
                 "restricted","denied"):
        item=allocations.example(name)
        schedule=item['schedule']
        receipt=dict(version='holder-receipt/1',digest=wire.sha(item))
        y=allocations.review(item,receipt)
        need(not any(y['permissions'].values()) and not y['reservedByReview'],'wrapper authority')
        verify_policy(y['balance'])
        counts[name]=[y['balance']['handoff'],y['handoff']]
    return counts

def receipts():
    report={}
    original=allocations.example('alone')
    for case in ['changed-register','not-a-cutoff-snapshot']:
        item=deepcopy(original)
        receipt=dict(version='holder-receipt/1',digest=wire.sha(original))
        if case=='changed-register':
            item['schedule']['limits'][0]['units']+=1
        else:
            item['schedule']['entries'][0]['known']='2026-12-16'
            receipt['digest']=wire.sha(item)
        try: allocations.review(item,receipt)
        except ValueError as e:
            report[case]=str(e)
        else: raise ValueError('unbound whole-batch input accepted')
    return report

def boundaries():
    """Book integrity, term, cutoff and malformed rows are independent production checks."""
    base=make([(2,4)],[[('s',1,2)]],[(1,2)])
    outcomes={}
    def record(name,q,want):
        y=balance.check(q)
        verify_policy(y)
        need(y['handoff']==want,name)
        outcomes[name]=[y['handoff'],y['blocking'],y['open']]
        return y
    def rejected(name,q):
        try: balance.check(q)
        except ValueError:
            outcomes[name]=['rejected']
        else: raise ValueError(name+' accepted')
    original=record('equality',base,H)
    record('stale',dict(base,current=False),S)
    record('incomplete',dict(base,complete=False),S)
    for cls in ['copied','withheld','conflict']:
        x=deepcopy(base)
        x['entries'][0]['proof']=cls
        record(cls,x,B if cls=='conflict' else S)
    x=deepcopy(base)
    x['batch'][0]['units']=3
    x['current']=False
    record('stalePlusBreach',x,B)
    x=deepcopy(base)
    x['entries'][0]['day']='2026-11-30'
    record('beforeGrant',x,B)
    x['entries'][0]['kind']='reserve'
    record('prebooked',x,H)
    future=deepcopy(base)
    future['entries'].append(dict(future['entries'][0],id='later',move='Other',known='2026-12-16'))
    need(original==record('futureNotRead',future,H),'standalone cutoff changed receipt')
    record('newlyKnown',dict(future,asOf='2026-12-16'),B)
    for v in [0,MAX+1,True]:
        a=deepcopy(base)
        a['batch'][0]['units']=v
        rejected('invalid-'+str(v),a)
    rejected('duplicate-id',dict(base,entries=base['entries']*2))
    rejected('repeated-demand',dict(base,batch=base['batch']*2))
    rejected('empty-limits',dict(base,limits=[]))
    rejected('empty-batch',dict(base,batch=[]))
    # An uncertain parent is not a confirmed contradiction.
    x=make([(2,4)],[[('r',1,2),('c',1,2)]],[(1,2)])
    x['entries'][0]['proof']='copied'
    record('unseen-predecessor',x,S)
    return outcomes
