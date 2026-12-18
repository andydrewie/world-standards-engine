#!/usr/bin/env python3
"""Exploratory arrival-clock challenge. Frozen comparison left intact. Uses Python stdlib."""
import hashlib
import itertools
from pathlib import Path
from collections import Counter
import compare

HERE=Path(__file__).resolve().parent
FEEDS='OILGD'
METHODS=('receipt','date','version','date+local','both')

def visible(row,slow,t):
    # Synthetic upstream issue = original period. The downstream clock stays current.
    return [(int(x[0]),int(x[0])+(x[1] in slow),x[1:]) for x in row['facts'].split()
            if int(x[0])+(x[1] in slow)<=t]

def adapter(row,slow,t,check_date):
    records=visible(row,slow,t)
    adapted=[]
    for issue,receipt,s in records:
        if check_date and s[0]=='D':
            # A late arrival cannot date an old opinion forward. At this cutoff
            # require the exact review inputs to have existed when it was made.
            needs={'O'+s[1],'I'+s[1],'L1'}
            available={key[:2] for issued,_,key in records if issued<=issue}
            if not needs<=available:
                continue
        # The intentionally lossy variant gives the existing one-clock model
        # the downstream arrival as its only date. Grant intervals stay fixed.
        adapted.append(str(receipt)+s)
    return dict(row, facts=' '.join(adapted))

def current_head(row,t):
    # A separate on-time document register, not available to the receipt-only methods.
    return max((s[1] for _,_,s in visible(row,'',t) if s[0]=='O'),default=None)

def run(rows,slow):
    result={m:['']*len(rows) for m in METHODS}
    for t in range(4):
        # Build access-filtered inputs independently at every cutoff.
        for dated,plain,guard in [(False,'receipt','version'),(True,'date','both')]:
            copies=[adapter(r,slow,t,dated) for r in rows]
            got=compare.evaluate(copies,cut=t)
            for j,(r,c) in enumerate(zip(rows,copies)):
                state=got[int(r['id']),'X'][t]
                result[plain][j]+=state
                latest=current_head(r,t)
                stale=(latest is None or latest!=current_head(c,t))
                result[guard][j]+='Q' if state=='R' and stale else state
                if dated:
                    # No extra feed. A later document reference already visible
                    # in this queue can prompt an inquiry even before order arrival.
                    refs=[s[1] for _,_,s in visible(r,slow,t) if s[0] in 'IGD']
                    seen=current_head(c,t)
                    behind=seen is None or any(q>seen for q in refs)
                    result['date+local'][j]+='Q' if state=='R' and behind else state
    return result

def stats(keys,out):
    missed=[]
    extra=[]
    for i,(aa,bb) in enumerate(zip(keys,out),1):
        for t,(a,b) in enumerate(zip(aa,bb)):
            if a!='R' and b=='R':
                missed.append((i,t))
            if a=='R' and b!='R':
                extra.append((i,t))
    return missed,extra

def at2(pairs):
    return [i for i,t in pairs if t==2]

def main():
    assert __debug__ and hashlib.sha256((HERE/'compare.py').read_bytes()).hexdigest()==(
            '00da85a6c62368cc8cebf8ab111103d2cf156f40ee633fdd91d0f42b5f70658a')
    rows=compare.pinned()
    key=[r['paper'] for r in rows]
    assert all(out==key for out in run(rows,'').values())
    timely=[i for i,x in enumerate(key,1) if x[2]=='R' and set(x[:2]) & set('QH')]
    assert timely==[5,7,9,18,23,26]
    totals={m:[Counter(),Counter()] for m in METHODS}
    n=0
    for bits in itertools.product((0,1),repeat=len(FEEDS)):
        slow=''.join(s for s,b in zip(FEEDS,bits) if b)
        tests=run(rows,slow)
        n+=1
        for m,out in tests.items():
            bad,extra=stats(key,out)
            totals[m][0].update(bad)
            totals[m][1].update(extra)
            if slow in (FEEDS,'D','O') and m in ('receipt','both'):
                print('lag',slow,m,'R despite freeze at 2',at2(bad),
                      'freeze despite R at 2',at2(extra))
        if slow==FEEDS:
            out=tests['receipt']
            confirmed=sum('H' in s[:3] for s in out)
            restored=[i for i in timely if out[i-1][2]=='R']
            print('All delayed. First H by 2',confirmed,'R among six at 2',restored)
            assert (confirmed,restored)==(15,[9])
            assert at2(stats(key,out)[0])==[21,22]
            assert at2(stats(key,tests['both'])[1])==[2,5,7,18,23,26]
        if slow=='D':
            assert at2(stats(key,tests['receipt'])[0])==[20,32]
            assert not stats(key,tests['date'])[0]
    print(n,'arrival patterns,',n*len(rows)*4,'snapshots per variant')
    for m,(a,b) in totals.items():
        print(m,'R despite freeze',sum(a.values()),'freeze despite R',sum(b.values()),
              'first kind by (case,close)',dict(sorted(a.items())))
    assert n==32 and not totals['both'][0]
    print('Post hoc only. These controls still have evidence and timing costs.')

if __name__=='__main__':
    main()
