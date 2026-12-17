"""Post hoc time-only limits. No new transaction, approval or real response speed."""
from argparse import ArgumentParser
from collections import Counter
from itertools import product
import json
from pathlib import Path
import grade

HERE=Path(__file__).resolve().parent


def clock(s):
    hours,mins=map(int,s.split(':'))
    return hours*60+mins


def stress(histories,lag,advance):
    exact=0
    unknown_max=0
    visible_by_outer_only=0
    details=[]
    for name,p in histories.items():
        wire=clock(p['settlement']['wire'])
        latest=wire-advance
        alert=next(r for r in p['request']['draw']['evidence'] if r['id']=='ALERT')
        stamp=next(r['minute'] for r in p['receipts'] if r['id']=='ALERT')
        if alert['access']!='review':
            status='unavailable'
        elif stamp is None:
            status='unplaced'
            # Ex post, which assignments of a previously unknown minute could fit?
            possible={t+lag<latest for t in range(1440)}
            grade.need(possible=={False,True},'sharp date-only witnesses')
            unknown_max+=1
        else:
            arrival=clock(stamp)+lag
            status='earlier' if arrival<latest else 'same-minute' if arrival==latest else 'later'
            exact+=arrival<latest
            visible_by_outer_only+=arrival<clock('13:00')
        details.append([name,status])
    return dict(assumedLagMinutes=lag,earlierGateByMinutes=advance,strictExact=exact,
                exPostRangeIfTimesResolved=[exact,exact+unknown_max],outerClockOnlyExact=visible_by_outer_only,
                counts=dict(Counter(row[1] for row in details)),byHistory=details)


def calculate():
    matched={c['id'][:2]:json.loads(c['request']) for c,_ in grade.load_rows()
             if c['id'][0] in 'BE' and c['id'][-1]=='0'}
    grade.need(len(matched)==10,'history count')
    tests=[stress(matched,lag,advance) for advance,lag in product((0,1),(0,1,2))]
    grade.need([row['strictExact'] for row in tests]==[2,0,0,0,0,0],'one-minute test')
    grade.need([row['outerClockOnlyExact'] for row in tests]==[4,3,3,4,3,3],'outer deadline test')
    return tests


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    result=calculate()
    if args.check:
        grade.need(result==json.loads((HERE/'lag.json').read_text()),'post hoc lag result')
        print('Reproduced post hoc lag and sharp minute bounds.')
    else:
        print(json.dumps(result,indent=2))
