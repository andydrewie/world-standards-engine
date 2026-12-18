#!/usr/bin/env python3
"""Compare local SQL policies to a frozen, handwritten paper key. No vendor system invoked."""
import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path
import re
import sqlite3

HERE = Path(__file__).resolve().parent

DDL = """
CREATE TABLE chain(c INT PRIMARY KEY,customer TEXT NOT NULL);
CREATE TABLE packet(c INT,t INT,kind TEXT,rev INT,value TEXT,site TEXT,start INT,stop INT);
CREATE TABLE tick(t INT PRIMARY KEY);
INSERT INTO tick VALUES (0),(1),(2),(3);
CREATE TABLE method(m TEXT PRIMARY KEY,site INT,second INT,reconcile INT);
INSERT INTO method VALUES ('S',0,0,0),('A',1,0,0),('B',1,1,0),('X',1,1,1);
"""

# The facts table contains neither the key nor the descriptions of the underlying worlds.
# One latest order revision, one instruction for that revision, list version by receipt.
SQL = """
WITH visible AS (
    SELECT tick.t AS snapshot, packet.* FROM tick JOIN packet ON packet.t<=tick.t
), book AS (
    SELECT c,customer,snapshot,max(CASE WHEN kind='O' THEN rev END) ver,
           max(CASE WHEN kind='L' THEN rev ELSE 0 END) edition,
           max(CASE WHEN kind='L' THEN t ELSE 0 END) list_at
    FROM chain CROSS JOIN (SELECT t snapshot FROM tick)
    LEFT JOIN visible USING(c,snapshot)
    GROUP BY c,customer,snapshot
), state AS (
    SELECT b.*,o.value AS named,o.site,
           i.value AS instructed,
           EXISTS(SELECT 1 FROM visible g WHERE g.c=b.c AND g.snapshot=b.snapshot
             AND g.kind='G' AND g.value=b.customer AND g.rev=b.ver
             AND b.snapshot BETWEEN g.start AND g.stop) covered,
           EXISTS(SELECT 1 FROM visible d WHERE d.c=b.c AND d.snapshot=b.snapshot
             AND d.kind='D' AND d.rev=b.ver AND d.t >= max(b.list_at,o.t,i.t)
             AND b.edition=1 AND o.value IN ('u','v') AND i.value IN ('u','v')) resolved
    FROM book b LEFT JOIN visible o ON o.c=b.c AND o.snapshot=b.snapshot
             AND o.rev=b.ver AND o.kind='O'
    LEFT JOIN visible i ON i.c=b.c AND i.snapshot=b.snapshot
             AND i.rev=b.ver AND i.kind='I'
), gate AS (
    SELECT state.*,m,method.site AS want_site,second,reconcile,
           coalesce(named='p',0) OR (second AND coalesce(instructed='p',0)) AS p_seen
    FROM state CROSS JOIN method
)
SELECT c,m,snapshot,
  CASE
    WHEN reconcile AND named IN ('u','v','p') AND instructed<>named THEN 'H'
    WHEN edition=1 AND p_seen AND NOT covered THEN 'H'
    WHEN ver IS NULL OR named='?' OR (snapshot>0 AND edition=0) THEN 'Q'
    WHEN second AND instructed IS NULL THEN 'Q'
    WHEN want_site AND site='?' THEN 'Q'
    WHEN want_site AND edition=1 AND site='+' AND NOT p_seen AND NOT resolved THEN 'Q'
    ELSE 'R'
  END AS route
FROM gate ORDER BY c,m,snapshot
"""

def pinned():
    pin = HERE / 'DESIGN.sha256'
    assert hashlib.sha256(pin.read_bytes()).hexdigest() == 'be0848f0e320ec9afced9eff9646ba1a6063e6bbb207ec50d36331a20b6d2a5d'
    for line in pin.read_text().splitlines():
        sha, filename = line.split()
        assert hashlib.sha256((HERE / filename).read_bytes()).hexdigest() == sha
    with (HERE / 'paper.tsv').open() as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    assert [int(row['id']) for row in rows] == list(range(1,33))
    assert all(re.fullmatch('[RQH]{4}',row['paper']) for row in rows)
    return rows

def pack(c,s):
    # This tiny decoder targets the frozen grammar only. No free text or real identities.
    assert re.fullmatch(r'[0-3](O[01][uvp?][+.?]|I[01][uvp]|L[12]|D[01]|G[01][AB][0-3][0-3])',s)
    k=s[1]
    return (c,int(s[0]),k,int(s[2]),s[3:4] or None,s[4] if k=='O' else None,
            int(s[4]) if k=='G' else None,int(s[5]) if k=='G' else None)

def evaluate(rows,cut=3,reverse=False):
    facts = [pack(int(x['id']),token) for x in rows for token in x['facts'].split()
             if int(token[0])<=cut]
    if reverse:
        facts.reverse()
    conn=sqlite3.connect(':memory:')
    try:
        conn.executescript(DDL)
        conn.executemany('INSERT INTO chain VALUES (?,?)',[(int(x['id']),x['customer']) for x in rows])
        conn.executemany('INSERT INTO packet VALUES (?,?,?,?,?,?,?,?)',facts)
        got={}
        for c,method,t,value in conn.execute(SQL):
            trace=got.setdefault((c,method),'')
            assert len(trace)==t
            got[c,method]=trace+value
        assert len(got)==4*len(rows)
        return got
    finally:
        conn.close()

def first(trace,wanted):
    return next((t for t,value in enumerate(trace) if value in wanted),4)

def summary(rows,got):
    lines=['chain\tpaper\tS\tA\tB\tX']
    for x in rows:
        lines.append('\t'.join([x['id'],x['paper']]+[got[int(x['id']),m] for m in 'SABX']))
    keys=[x['paper'] for x in rows]
    flat=''.join(keys)
    print('Paper',dict(sorted(Counter(flat).items())))
    print('Methods: missed_freeze / needless_freeze / total_disagreements, then first-freeze and first-H timing vs paper')
    for m in 'SABX':
        trials=[got[int(x['id']),m] for x in rows]
        pairs=list(zip(flat,''.join(trials)))
        print(m, sum(x!='R' and y=='R' for x,y in pairs),
              sum(x=='R' and y!='R' for x,y in pairs),sum(x!=y for x,y in pairs),end=' ')
        for wanted in ['QH','H']:
            dates=[(first(x,wanted),first(y,wanted)) for x,y in zip(keys,trials)]
            print('on-time/late-or-never/earlier/absent-both',
                  (sum(x==y<4 for x,y in dates),sum(x<y for x,y in dates),
                   sum(x>y for x,y in dates),sum(x==y==4 for x,y in dates)),end=' ')
        print()
        print('  snapshot 2, paper->method',dict(sorted(Counter(x[2]+y[2] for x,y in zip(keys,trials)).items())))
    print('Paper first H dates',dict(sorted(Counter(first(x,'H') for x in keys).items())))
    print('Delay sensitivity (work is completed after N periods, with no decision credited until then)')
    for lag in (0,1,2):
        print('  lag',lag,'first H completed by 2',sum(first(x,'H')+lag<=2 for x in keys),
              'unblocked after earlier stop by 2',sum(any(t+lag<=2 and v=='R' and set(x[:t])&set('HQ')
              for t,v in enumerate(x)) for x in keys))
    return '\n'.join(lines)+'\n'

def main():
    arg=argparse.ArgumentParser()
    arg.add_argument('--table',action='store_true',help='print the compact case table')
    p=arg.parse_args()
    assert __debug__, 'Use ordinary Python without -O'
    rows=pinned()
    got=evaluate(rows)
    errors=[(x['id'],x['paper'],got[int(x['id']),'X']) for x in rows
            if x['paper']!=got[int(x['id']),'X']]
    print('X first disagreements',errors)
    out=summary(rows,got)
    if p.table:print(out,end='')
    assert got==evaluate(rows,reverse=True)
    for cut in range(3):
        clipped=evaluate(rows,cut=cut)
        assert all(v[:cut+1]==clipped[k][:cut+1] for k,v in got.items())
    for m in 'SABX':
        assert got[28,m]==got[29,m]
    assert not errors
    print('Verified design, paper key, reversed input, three future truncations and observational twins.')

if __name__=='__main__':
    main()
