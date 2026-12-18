"""Post hoc observations only. These rows never enter the frozen scores."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import score

HERE=Path(__file__).resolve().parent


def evaluate(root,raw):
    code,out,err=score.run(root,'borrowing-review',raw)
    if code or err:
        raise ValueError('accepted diagnostic rejected')
    return json.loads(out)


def selected(x):
    fields=('handoff','minimumMinor','supportedUpperMinor','possibleUpperMinor','ordinaryPossible',
            'floorGapMinor','addedBaseMinor','coverageObjections','blocking','open','specificAgreement')
    return {name:x[name] for name in fields}


def examine(root):
    result={}
    cases=score.inputs()
    for case,key in cases:
        if not key['valid']:
            continue
        v=key['original']
        w=key['reconstructed']
        if v==w and case['id'] not in ('M01','M16','M17','M19','M20'):
            continue
        raw=case['request']
        x=evaluate(root,raw)
        comparison=dict(reason=case['why'], changed=x.get('changed'),
                        reconsidered=x['screen'].get('reconsidered'), original=selected(x['original']),
                        reconstructed=selected(x['reconstructed']))
        result[case['id']]=comparison
    # Additional stress. No changed values or credentials, move knowledge of both limits earlier.
    first=json.loads(cases[0][0]['request'])
    for r in first['statements']:
        if r['kind'] in ('headroom','remaining'):
            r['known']='2026-03-31'
    x=evaluate(root,score.canonical(first))
    result['earlyLimitEvidence']=dict(original=selected(x['original']), changed=x.get('changed'))
    return result


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--check',type=Path)
    args=p.parse_args()
    x=examine(args.root)
    if args.check:
        score.require(score.equal(x,json.loads(args.check.read_text())),'diagnostics differ')
        print('Post hoc observations reproduced.')
    else:
        print(json.dumps(x,indent=2,sort_keys=True))
