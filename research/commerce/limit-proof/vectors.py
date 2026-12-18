"""No production imports. A separate price-lot construction and exact rational reference."""
from collections import defaultdict
from copy import deepcopy
from fractions import Fraction
from itertools import product
from random import Random

MAX = 10**12
KINDS = {'r':'reserve','s':'ship','c':'cancel','b':'return'}
AXES = ('units','cents')

def need(ok,what):
    if not ok: raise ValueError(what)

def amount(u,c):
    return dict(units=u,cents=c)

def pair(row):
    return tuple(row[k] for k in AXES)

def make(caps,streams,requests,overlap=None):
    """Each stream is one physical movement on this line. Entries interleave by day."""
    rows=[]
    for move,log in enumerate(streams,1):
        for i,(k,u,v) in enumerate(log):
            d=f'2026-12-{i+1:02d}'
            rows.append(dict(id=f'E{len(rows)+1}',move=f'M{move:03d}',kind=KINDS[k],
                             proof='independent',day=d,known=d,**amount(u,v)))
    return dict(asOf='2026-12-15',effective='2026-12-01',through='2026-12-31',
        complete=True,current=True,
        limits=[dict(key=f'C{i}',**amount(*a)) for i,a in enumerate(caps)],
        entries=sorted(rows,key=lambda x:x['day']),
        batch=[dict(move=f'M{overlap:03d}' if i==0 and overlap else f'R{i:03d}',**amount(*a))
               for i,a in enumerate(requests)])

def cases():
    """Small grid, price-sensitive streams, complementary caps, stale snapshots and extremes."""
    ledgers=[[],[[('r',2,2)]],[[('r',2,2),('s',1,1),('c',1,1)]],
             [[('s',1,2),('b',1,2)]]]
    for u,v,ledger,asks in product(range(1,8),range(1,8),ledgers,
                                    [[(1,1)],[(2,1),(1,2)],[(2,2),(2,1),(1,2)]]):
        yield 'grid',make([(u,8),(8,v)],ledger,asks)
    endings=[('r',1,2),('s',1,2),('s',2,4),('s',1,3),('s',3,6),('c',1,2),('c',2,4),('b',1,2),('b',2,4)]
    for origin,follow in product('rs',product(endings,repeat=2)):
        yield 'order',make([(3,6)],[[ (origin,2,4),*follow ]],[(1,2)])
    for k in 'cb':
        yield 'order',make([(5,10)],[[ (k,2,4) ]],[(1,2)])
    thirds=[('s',1,2),('s',2,4),('c',1,2),('c',2,4),('b',1,2),('b',2,4)]
    for steps in product(thirds,repeat=3):
        yield 'order',make([(4,8)],[[('r',3,6),*steps]],[(1,2)])
    for n,d in [(3,2),(1,7),(100001,101),(MAX//9,1)]:
        for u,v in product((-1,0,1),repeat=2):
            yield 'adjacent',make([(9*d+u,MAX),(MAX,9*n+v),(9*d+u,9*n+v)],
                [[('r',6*d,6*n),('s',2*d,2*n),('b',d,n),('c',4*d,4*n)]],
                [(3*d,3*n),(4*d,4*n)])
    # Fractional per-unit price cannot be rounded at shipment or cancellation.
    for k,u,v in product('scb',(1,2,4,6),(1,2,3,4,5,6,8,9)):
        yield 'fraction',make([(8,12)],[[('r',6,9),('s',2,3),(k,u,v)]],[(2,3)])
    for log in [[('r',2,4)],[('s',2,4)],[('s',2,4),('b',2,4)],[('r',2,4),('c',2,4)]]:
        yield 'reuse',make([(10,20)],[log],[(1,2)],1)
    for n in [1,2,15,16]:
        for m in [0,1,2,128]:
            yield 'maximum',make([(MAX,MAX)]*4,[[('s',MAX,MAX)]]*m,[(MAX,MAX)]*n)
    for a,b in [(1,MAX),(MAX,1),(MAX-1,MAX-1),(MAX-1,MAX-2),(MAX,MAX-1)]:
        yield 'maximum',make([(MAX,MAX)],[[('r',a,b),('s',a,b),('b',a,b)]],[(1,1)])
    # Orders on the same stated day retain their supplied sequence.
    for events in [[('r',2,4),('s',1,2),('c',1,2)],[('r',2,4),('c',1,2),('s',1,2)]]:
        row=make([(2,4)],[events],[(1,2)])
        for item in row['entries']:item.update(day='2026-12-02',known='2026-12-02')
        yield 'sameDay',row
    # Late knowledge removes a record only from that day's standalone balance view.
    for stream in [[('r',2,4),('c',2,4)],[('s',2,4)],[('s',2,4),('b',1,2)]]:
        for date in ('2026-12-15','2026-12-16'):
            item=make([(2,4)],[stream],[(1,2)])
            item['entries'][-1]['known']='2026-12-16'
            item['asOf']=date
            yield 'cutoff',item
    # Non-vacuous stale-read fork from the theorem, then both serialized orderings.
    for groups,asks in [([[('s',1,3)]],[(4,8)]),([[('s',1,3)]],[(1,2)]),
                        ([[('s',1,3)]],[(4,8),(1,2)]),
                        ([[('s',1,3)],[('r',4,8)]],[(1,2)]),
                        ([[('s',1,3)],[('r',1,2)]],[(4,8)])]:
        yield 'fork',make([(5,11)],groups,asks)
    r=Random(640106)
    for z in range(360):
        # Build movement lots that may have a nonintegral per-device value.
        # Choose each cap near the known true aggregate to exercise both sides.
        streams=[]
        declared=[]
        for _ in range(1+z%7):
            d=r.randint(1,7)
            n=r.randint(1,9999)
            count=r.randint(1,60)
            sent=r.randint(0,count)
            seq=[('r',count*d,count*n)]
            a=r.randint(0,sent)
            for block in [a,sent-a]:
                if block:seq.append(('s',block*d,block*n))
            if sent:
                ret=r.randint(0,sent)
                if ret:seq.append(('b',ret*d,ret*n))
            if sent<count and r.choice((False,True)):
                seq.append(('c',(count-sent)*d,(count-sent)*n))
                count=sent
            declared.append((count*d,count*n))
            streams.append(seq)
        asked=[(r.randint(1,16),r.randint(1,800)) for _ in range(1+z%16)]
        total=tuple(sum(a[k] for a in declared+asked) for k in (0,1))
        limits=[tuple(max(1,v+r.choice((-1,0,1,9,111))) for v in total) for _ in range(1+z%4)]
        yield 'mixed',make(limits,streams,asked,1 if z%11==0 else None)

def normalize(q):
    """One authorized stream per movement. Identity labels become local positive integers."""
    groups=defaultdict(list)
    for e in q['entries']:
        if e['known']<=q['asOf']:
            need(e['proof']=='independent','outside reviewed-input projection')
            groups[e['move']].append(e)
    for log in groups.values(): log.sort(key=lambda e:e['day'])
    keys={name:i for i,name in enumerate(sorted(set(groups)|{a['move'] for a in q['batch']}),1)}
    return [(keys[name],groups[name]) for name in sorted(groups)],keys

def fmt(values):
    return '.'.join(map(str,values))

def encode(q):
    logs,ids=normalize(q)
    actions={v:k for k,v in KINDS.items()}
    data=[fmt([key]+[f for e in events for f in [actions[e['kind']],*pair(e)]]) for key,events in logs]
    return '|'.join([','.join(fmt(pair(r)) for r in q['limits']),','.join(data) or '-',
                     ','.join(fmt((ids[e['move']],*pair(e))) for e in q['batch'])])

def reference(log):
    """Independent lot calculation. Derive all dollar amounts once, using Fraction."""
    first=log[0]
    if first['kind'] not in ('reserve','ship'):return None
    cap=first['units']
    price=Fraction(first['cents'],cap)
    deliveries=cap if first['kind']=='ship' else 0
    released=received=0
    for e in log[1:]:
        k,u=e['kind'],e['units']
        if price*u!=e['cents']:return None
        if k=='ship':
            deliveries+=u
        elif k=='cancel':
            if deliveries+u!=cap or released:return None
            released=u
        elif k=='return':
            received+=u
        else:return None
        if deliveries+released>cap or received>deliveries:return None
    counts=(cap-deliveries-released,deliveries,received,released)
    need(all((price*n).denominator==1 for n in counts),'non-integral derived value')
    return tuple((n,int(price*n)) for n in counts)

def render(used,asked,tight,room,fits,post,individual,moves):
    return '|'.join([fmt(used),fmt(asked),fmt(tight),fmt(room) if room is not None else '-',
                 str(int(fits)),fmt(post) if post is not None else '-',
                 ''.join(str(int(v)) for v in individual),
                 ','.join(fmt((key,*[x for a in parts for x in a])) for key,parts in moves)])

def expected(q):
    logs,_=normalize(q)
    moves=[(key,reference(events)) for key,events in logs]
    if any(a is None for _,a in moves):return 'invalid'
    caps=list(map(pair,q['limits']))
    offers=list(map(pair,q['batch']))
    used=tuple(sum(a[0][j]+a[1][j] for _,a in moves) for j in (0,1))
    asked=tuple(sum(r[j] for r in offers) for j in (0,1))
    # A per-cap matrix, including signed deficits. Deliberately do not use serial insertion.
    matrix=[tuple(row[j]-used[j] for j in (0,1)) for row in caps]
    fit=lambda x: all(d[j]>=x[j] for d in matrix for j in (0,1))
    leftovers=tuple(map(min,zip(*matrix)))
    room=leftovers if fit((0,0)) else None
    keys=[e['move'] for e in q['batch']]
    distinct=len(keys)==len(set(keys)) and not set(keys).intersection(e['move'] for e in q['entries'] if e['known']<=q['asOf'])
    added=tuple(sum(v) for v in zip(used,asked)) if fit(asked) and distinct else None
    return render(used,asked,tuple(map(min,zip(*caps))),room,fit(asked),added,list(map(fit,offers)),moves)
