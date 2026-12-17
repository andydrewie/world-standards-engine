"""Separate diagnosis after first dispatch. These inputs never alter frozen cases or labels."""
import argparse
from pathlib import Path
import json
import prepare
import grade
import schedule


def capacity(n,m):
    p=prepare.packet()
    for i in range(5,n):
        prepare.proof(p,f'E{i+1}','title')
    for i in range(3,m):
        prepare.assertion(p,f'S{i+1}','headroom',110000000)
    return p


def diagnose(root):
    result=[]
    for n,m in [(157,3),(158,3),(160,40)]:
        p=capacity(n,m)
        raw=prepare.compact(p)
        desk=schedule.review(schedule.read(raw))[0]
        faults=[]
        candidate,capture=grade.report(root,raw,True,faults)
        result.append(dict(evidence=n,statements=m,receipts=len(p['receipts']),
                           requestSha256=grade.digest(raw.encode()),deskHandoff=desk['handoff'],
                           candidateHandoff=candidate.get('handoff'),issues=faults,capture=capture))
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',required=True,type=Path)
    opts=parser.parse_args()
    print(json.dumps(diagnose(opts.root),indent=2))
