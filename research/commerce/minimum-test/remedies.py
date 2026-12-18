"""After the blind run. Hypothetical choices only. No change to the challenge."""
from argparse import ArgumentParser
import json
from pathlib import Path
from copy import deepcopy
import prepare
import score
import worksheet

HERE=Path(__file__).resolve().parent


def controls():
    data={case['id']:json.loads(case['request']) for case,key in score.inputs() if key['valid']}
    rows=[]
    def save(name,case,expected):
        rows.append((name,deepcopy(case),expected))
    # Start from the case with one cent below the floor and no agreement.
    v=data['M04']
    save('proposed',v,'Q')
    v['draw']['amountMinor']+=1
    save('changedPrincipalOnly',v,'Q')
    for a in v['statements']:
        a['binding']=prepare.signature(v['draw'])
    # Same bytes can represent real new attestations or unsupported copies in this exercise.
    save('reconfirmedAndTimely',v,'R')
    next(a for a in v['statements'] if a['kind']=='received')['value']=prepare.LATE
    save('reconfirmedButLate',v,'H')
    # Confirming extra acceptance can lift the calculated ceiling and leave a denied exception.
    v=data['M10']
    save('partialAcceptance',v,'H')
    next(a for a in v['draw']['evidence'] if a['field']=='acceptance.Z')['state']='yes'
    save('fullAcceptanceSameRequest',v,'H')
    v=data['M11']
    save('specificAgreement',v,'R')
    next(a for a in v['statements'] if a['kind']=='headroom')['value']=89999999
    save('independentCapShortByCent',v,'H')
    # A forward-looking statement at request time and an intervening reduction later.
    v=data['M01']
    for a in v['statements']:
        a['known']='2026-05-27'
    save('noticeTimeProjection',v,'R')
    for k in ('remaining','headroom'):
        prepare.add(v,k,30000000,'2026-06-03')
    save('laterAttestationConflicts',v,'H')
    return rows


def compute(root):
    out=[]
    for name,packet,expected in controls():
        raw=score.canonical(packet)
        row=worksheet.review(raw)['original']
        fields=('handoff',*score.CORE,*score.MORE)
        score.require(row['handoff']==prepare.ROUTE[expected],name+' control')
        chosen={k:row[k] for k in fields}
        out.append(dict(name=name,requestSHA256=score.digest(raw.encode()),**chosen))
        if root:
            issues=[]
            result=score.envelope(score.run(root,'borrowing-review',raw),True,issues)
            actual={k:result['original'][k] for k in fields}
            score.require(not issues and score.equal(chosen,actual),name+' disagreement')
    return out


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,help='optionally test a checkout alongside the worksheet')
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    rows=compute(args.root)
    if args.check:
        score.require(score.equal(rows,json.loads((HERE/'remedies.json').read_text())),'controls differ')
        print('Post hoc remedy controls matched.')
    else:
        print(json.dumps(rows,ensure_ascii=False,indent=2))
