"""Post hoc semantic checks on retained reports. No new decisions or changes to the key."""
import argparse
from collections import Counter
from datetime import date,timedelta
import json
from pathlib import Path
import register
import score

HERE=Path(__file__).resolve().parent


def inspect(archive):
    files,key=score.inputs()
    sheet,_=score.sheet(files)
    candidate,protocol=score.read_cli(score.rows(archive),files,key)
    rows={}
    exceptions=points=pairs=matched=uncovered=total=0
    worlds={k:[] for k in ('neither','rights','service','both')}
    faults=[]
    stale=[]
    for case,exp,actual in zip(files,sheet,candidate):
        if exp is None:
            continue
        f=json.loads(case['request'])
        ident=case['id']
        if not actual:
            faults.append([ident,'missing'])
            continue
        a=f['principal']['roles']['merchant']
        m=f['mandate']
        def verify(condition,label):
            if not condition:
                faults.append([ident,label])
        v=[x for x in f['attestations'] if exp['aligned'] and x['access']=='review' and x['known']<=a['asOf']]
        visible=sorted((x['id'] for x in v))
        verify(sorted(r['id'] for r in actual['records'])==visible,'visible identifiers')
        verify(actual['currency']=='USD' and actual['orderFaceMinor']==exp['faceMinor'] and
               actual['lossEstimateMinor'] is None,'face and loss')
        verify(actual['reproducibility']['binding']==exp['binding'],'scope digest')
        if ident.startswith('W'):
            worlds[list(worlds)[int(ident[2])]].append(actual['handoff'])
        if not exp['aligned']:
            continue
        matched+=1
        for k in ('rights','service'):
            earlier=exp['topics'][k]
            topic=actual['topics'][k]
            verify(bool(topic['owner']),'owner')
            days=[(date.fromisoformat(m['start'])+timedelta(days=n)).isoformat()
                  for n in range(len(earlier['coverage']))]
            expected=[day for day in days if day not in earlier['missingDays']]
            shown=topic['supportingPairs']
            verify([r['day'] for r in shown]==expected,k+' day coverage')
            pairs+=len(shown)
            total+=len(days)
            uncovered+=len(earlier['missingDays'])
            for row in shown:
                bit=1<<days.index(row['day'])
                verify(any(i==row['operator'] and j==row['reviewer'] and mask & bit
                           for i,j,mask in earlier['supportingPairs']),k+' valid pair')
            issues={r['id']:r for r in topic['exceptions']}
            verify(set(issues)==set(earlier['exceptions']),k+' exceptions')
            exceptions+=len(issues)
            for issue in issues.values():
                orig=next(x for x in v if x['id']==issue['id'])
                determinate=orig['from']==orig['through']
                points+=determinate
                verify((issue['from'],issue['through'])==(orig['from'],orig['through']),k+' interval bounds')
                contradicted=all(d in expected for d in days if orig['from']<=d<=orig['through'])
                verify(issue['contradicted']==contradicted,k+' full-interval contradiction')
        if any(x['finding']=='exception' and x['expires']<a['actionDate'] for x in v):
            dropped={**f,'attestations':[x for x in v if x['expires']>=a['actionDate']]}
            if register.review(score.prepare.raw(dropped))['handoff']!=exp['handoff']:
                stale.append(ident)
        rows[ident]=actual['handoff']
    return dict(matched=matched,daysAcrossTopics=total,pairedDays=pairs,missingDays=uncovered,
                retainedExceptions=exceptions,singleDayExceptions=points,multiDayExceptions=exceptions-points,
                familyOutcomes=worlds,answerChangesIfExpiredObjectionsDeleted=stale,
                protocol=protocol,witnessDisagreements=faults)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive',type=Path,default=HERE/'raw-first.jsonl.xz')
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    output=inspect(args.archive)
    if args.check:
        score.require(score.eq(output,json.loads((HERE/'witness.json').read_text())),'witness changes')
        print('Post hoc witness checks reproduced.')
    else:
        print(json.dumps(output,indent=2))
