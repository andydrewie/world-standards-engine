"""Post hoc limits of the internal interpretation. These are separate from the frozen scores."""
from argparse import ArgumentParser
from pathlib import Path
from copy import deepcopy
from collections import Counter
import json
import score

HERE=Path(__file__).resolve().parent


def cases():
    packets={f['id']:f for f in score.inputs()[0]}
    result=[]
    for ident,party in [('accountAsReviewer','customer'),('accountAffiliateReviewer','owner')]:
        p=json.loads(packets['I01']['request'])
        for row in p['attestations']:
            if row['role']=='reviewer':
                row['issuer']=party
        result.append(dict(id=ident,request=score.prepare.raw(p)))
    p=json.loads(packets['I01']['request'])
    p['principal']['roles']['merchant']['asOf']='2026-12-16'
    p['attestations'][1]['known']='2026-12-16'
    result.append(dict(id='retrospectiveKnownAfterExpiry',request=score.prepare.raw(p)))
    return result


def summaries(files,archive):
    data=score.rows(archive)
    numbered={f['id']:f for f in files}
    result={}
    for cap in data:
        ident=cap['id']
        if ident not in numbered:
            continue
        f=numbered[ident]
        p=json.loads(f['request'])
        score.require(cap['requestSha256']==score.digest(f['request'].encode()),'request changed')
        report=json.loads(score.b64decode(cap['stdoutBase64']))
        result[ident]=dict(handoff=report['handoff'],prior=report['prior']['handoff'],
                           rights=report['topics']['rights']['state'],service=report['topics']['service']['state'],
                           rightsReviewer=p['attestations'][1]['issuer'],
                           known=p['attestations'][1]['known'],expires=p['attestations'][1]['expires'],
                           asOf=report['asOf'],actionDate=report['actionDate'],
                           scope=report['reproducibility']['binding'],records=len(p['attestations']))
    return result


def compare(extra):
    originals=[f for f in score.inputs()[0] if f['id'] in ('I01','I02','E01')]
    result=summaries(originals,HERE/'raw-first.jsonl.xz')
    result.update(summaries(cases(),extra))
    return result


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path)
    p.add_argument('--save',type=Path)
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    extra=args.save or HERE/'raw-cautions.jsonl.xz'
    if args.root:
        score.preserve(score.collect(args.root,cases()),extra)
    output=compare(extra)
    if args.check:
        score.require(score.eq(output,json.loads((HERE/'cautions.json').read_text())),'post hoc changes')
        print('Post hoc interpretations reproduced.')
    else:
        print(json.dumps(output,ensure_ascii=False,indent=2))
