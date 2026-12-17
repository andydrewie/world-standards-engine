#!/usr/bin/env python3
"""Unweighted synthetic rights histories. No logs, identities, device data or network."""
import collections
from datetime import date
from hashlib import sha256
from itertools import product
from pathlib import Path

HERE=Path(__file__).resolve().parent
DESIGN='1d3ae8f91637ce5aa8f43d0f7f2c55a342659e7fb9875f8bde157be5077d6b68'
# Uppercase = active. Lowercase = idle. Dash = positively unallocated, never missing.
WORLDS=[''.join(x) for x in product('AaBb-',repeat=4)]
VIEWS=['device','echo','active','current','combined','all','internal','scoped']
DATES=(date(2026,12,15),date(2026,12,16))
CUTOFF=date(2026,12,17)
assert DATES[0]<DATES[1]<CUTOFF

def truth(w):
    return (w.lower()=='aaaa','B' not in w)

def observation(w,view):
    activity=tuple(s.isupper() for s in w)
    active=''.join(s if s.isupper() else '.' for s in w)
    now=w[2:].lower()
    if view=='device':return (activity,)
    if view=='echo':return activity,activity
    if view=='active':return activity,active
    if view=='current':return activity,now
    if view=='combined':return activity,active,now
    if view=='all':return activity,w.lower()
    if view=='internal':return activity,tuple(s.casefold() for s in w)
    if view=='scoped':return activity,truth(w)[0]
    raise ValueError(view)

def answer(options):
    return ('Y' if True in options else 'N') if len(options)==1 else '?'

def worksheet(w,view):
    """Alternative desk rule using only facts available to that desk."""
    busy=[i for i,c in enumerate(w) if c.isupper()]
    owners={}
    if view in ['active','combined']:
        owners.update((i,w[i].lower()) for i in busy)
    if view in ['current','combined']:
        owners.update({2:w[2].lower(),3:w[3].lower()})
    if view in ['all','internal']:
        owners.update(enumerate(w.lower()))
    if view=='scoped':
        # The answer to E only, never a disclosure of the detailed rights ledger.
        exclusive=all(s in 'Aa' for s in w)
        if exclusive:return 'Y','Y'
        # If every cell is busy, failure of E requires a busy b in this closed world.
        return 'N',('Y' if not busy else 'N' if len(busy)==4 else '?')
    e='N' if set(owners.values())-{'a'} else 'Y' if len(owners)==4 else '?'
    u='N' if any(owners.get(i)=='b' for i in busy) else 'Y' if all(i in owners for i in busy) else '?'
    return e,u

def identify(view):
    groups=collections.defaultdict(list)
    for w in WORLDS:
        groups[observation(w,view)].append(w)
    table={}
    for cells in groups.values():
        e,u=(answer(set(values)) for values in zip(*(truth(w) for w in cells)))
        for w in cells:
            table[w]=(e,u)
            assert worksheet(w,view)==(e,u),(view,w,(e,u))
    return len(groups),table

def evidence(w,base,supplied,received=CUTOFF,*,permitted=True,complete=True,
             in_scope=True,independent=True,disputed=False,corrected=False):
    """Synthetic professional disposition of E. An open, visible challenge stops use.
    Prior opinions are not erased by a late revision. No simulated grant is a permission.
    """
    if received>CUTOFF: return '!' if disputed else base
    if not (permitted and complete and in_scope and independent):
        return '!' if disputed else base
    if disputed and not corrected:return '!'
    # Validate only against the timely incumbent facts (active users and current rights).
    busy,users,now=observation(w,'combined')
    if now!=supplied[2:] or any(busy[i] and c.lower()!=supplied[i] for i,c in enumerate(users)):
        return '!'
    return 'Y' if supplied=='aaaa' else 'N'

def stress(tables):
    trials=0
    late=date(2026,12,18)
    for w in WORLDS:
        base=tables['combined'][w][0]
        supplied=w.lower()
        for attr in ('permitted','complete','in_scope','independent'):
            assert evidence(w,base,supplied,**{attr:False})==base
            trials+=1
        assert evidence(w,base,supplied,late)==base
        assert evidence(w,base,supplied)==tables['all'][w][0]
        assert evidence(w,base,supplied,disputed=True)=='!'
        assert evidence(w,base,supplied,disputed=True,corrected=True)==tables['all'][w][0]
        assert evidence(w,base,supplied,late,disputed=True,corrected=True)=='!'
        trials+=5
    aligned='AaAa'
    outside='AbAa'
    unassigned='A-Aa'
    assert len({observation(w,'combined') for w in [aligned,outside,unassigned]})==1
    assert [truth(w) for w in (aligned,outside,unassigned)]==[(True,True),(False,True),(False,True)]
    # A superficially valid but wrong full register can reverse E when only an idle
    # entitlement is misdescribed. A visible contradiction receives separate review.
    assert evidence(outside,'?','aaaa')=='Y' and not truth(outside)[0]
    assert evidence(aligned,'?','abaa')=='N' and truth(aligned)[0]
    assert evidence('BAAa','N','aaaa')=='!'
    # An unobserved downstream user can benefit from the same job under an unchanged
    # entitlement record. No view of this toy holder model distinguishes those worlds.
    hidden=collections.defaultdict(set)
    for w in WORLDS:
        for ultimate_purpose in (True,False):
            hidden[observation(w,'all')].add(ultimate_purpose)
    assert len(hidden)==625 and all(answer(s)=='?' for s in hidden.values())
    print('Evidence and correction checks',trials)
    print('Counterexamples: wrong hidden idle grant reverses E both ways. Purpose open in all 625 pairs.')

def follow_up(tables):
    # Post hoc. Ask only on the combined desk's undecidable files. The answer
    # concerns earlier idle rights alone. No detailed register needs to travel.
    requests=collections.Counter()
    for w,pair in tables['combined'].items():
        e,u=pair
        if e=='?':
            earlier_idle=[i for i in [0,1] if not w[i].isupper()]
            assert earlier_idle and all(w[i].lower()=='a' for i in range(4) if i not in earlier_idle)
            e='Y' if all(w[i]=='a' for i in earlier_idle) else 'N'
            requests[e]+=1
        assert (e,u)==tables['all'][w]
    assert requests=={'Y':12,'N':48}
    print('Post hoc focused earlier-idle inquiry. New Y and N:',requests['Y'],requests['N'])

def main():
    assert __debug__ and sha256((HERE/'design.md').read_bytes()).hexdigest()==DESIGN
    assert len(WORLDS)==len(set(WORLDS))==625
    tables={}
    print('view\tgroups\tE yes/no/open\tU yes/no/open')
    for v in VIEWS:
        n,tab=identify(v)
        tables[v]=tab
        counts=['/'.join(str(sum(x[i]==c for x in tab.values())) for c in 'YN?') for i in (0,1)]
        print(v,n,*counts,sep='\t')
    assert tables['device']==tables['echo']
    assert tables['all']==tables['internal']
    assert all(tables['scoped'][w][0]==tables['all'][w][0] for w in WORLDS)
    for v in ['device','active','current','combined','all']:
        n=sum(tables[v][w][0]=='?' and tables['all'][w][0]!='?' for w in WORLDS)
        print('New E resolutions with complete rights versus',v,n)
    stress(tables)
    follow_up(tables)

if __name__=='__main__':
    main()
