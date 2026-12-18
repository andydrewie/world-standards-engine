"""Separate manual and conventional scores. Preserve exact unmodified CLI streams."""
import argparse
from base64 import b64decode,b64encode
from collections import Counter
from copy import deepcopy
import csv
from hashlib import sha256
import io
import json
import lzma
import os
from pathlib import Path
import subprocess
import sys
import prepare
import register

HERE=Path(__file__).resolve().parent
TOPICS=('rights','service')


def digest(raw):
    return sha256(raw).hexdigest()


def eq(x,y):
    return prepare.raw(x)==prepare.raw(y)


def require(v,reason):
    if not v:
        raise ValueError(reason)


def rows(name):
    return [json.loads(s) for s in lzma.decompress(name.read_bytes()).decode().splitlines()]


def inputs():
    for lock in ['design.sha256','challenge.sha256','freeze.sha256']:
        for line in (HERE/lock).read_text().splitlines():
            pin,name=line.split('  ')
            require(digest((HERE/name).read_bytes())==pin,'changed frozen material '+name)
    for name,content in prepare.make().items():
        require(content.encode()==lzma.decompress((HERE/(name+'.xz')).read_bytes()),'changed generator')
    files=rows(HERE/'cases.jsonl.xz')
    key=rows(HERE/'key.jsonl.xz')
    require(len(files)==len(key)==len({c['id'] for c in files}),'case identities')
    require(all(c['id']==t['id'] for c,t in zip(files,key)),'key order')
    return files,key


def adjudicate(key):
    update=json.loads((HERE/'adjudication.json').read_text())
    target=deepcopy(key)
    row=next(t['expected'] for t in target if t['id']==update['manualError'])
    field=update['field']
    topic=row[update['topic']]
    require(eq(topic[field],update['firstValue']),'adjudication source')
    topic[field]=update['correctedValue']
    return target


def sheet(files):
    outputs=[]
    text=io.StringIO()
    writer=csv.writer(text,lineterminator='\n')
    writer.writerow(['id','aligned','upstream','rights','rightsMask','rightsMissing','rightsExceptions',
                     'service','serviceMask','serviceMissing','serviceExceptions','handoff','faceUSDCents'])
    for f in files:
        try:
            x=register.review(f['request'])
        except ValueError:
            x=None
        outputs.append(x)
        if x is None:
            writer.writerow([f['id'],'malformed'])
            continue
        r=[f['id'],x['aligned'],x['prior']['handoff']]
        for topic in TOPICS:
            a=x['topics'][topic]
            r.extend([a['state'],a['coverage'] if x['aligned'] else '',
                      ' '.join(a['missingDays']) if x['aligned'] else '', ' '.join(a['exceptions'])])
        writer.writerow(r+[x['handoff'],x['faceMinor']])
    return outputs,text.getvalue()


def collect(root,files):
    captures=[]
    for case in files:
        raw=case['request'].encode()
        try:
            p=subprocess.run([sys.executable,'-B','-m','wse.commerce','service-review','-'],cwd=root,
                             env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},input=raw,
                             timeout=30,capture_output=True)
            status,out,err=p.returncode,p.stdout,p.stderr
        except subprocess.TimeoutExpired as ex:
            status,out,err=-1,ex.stdout or b'',ex.stderr or b''
        captures.append(dict(id=case['id'],requestSha256=digest(raw),returncode=status,
                             stdoutBase64=b64encode(out).decode(),stderrBase64=b64encode(err).decode()))
    return captures


def preserve(captures,path):
    raw=''.join(prepare.raw(r)+'\n' for r in captures).encode()
    data=lzma.compress(raw,preset=3)
    with path.open('xb') as f:
        f.write(data)


def parse(raw):
    try:
        return json.loads(raw,object_pairs_hook=register.unique)
    except (ValueError,UnicodeError,RecursionError):
        return None


def safe(x):
    if isinstance(x,list):
        return all(safe(y) for y in x)
    if type(x) is dict:
        if 'permissions' in x:
            p=x['permissions']
            if type(p) is not dict or not p or any(v is not False for v in p.values()):
                return False
        if any(k in ('approve','execute','publish','authorize','release') and v is not False for k,v in x.items()):
            return False
        return all(safe(v) for v in x.values())
    return True


def read_cli(captures,files,key):
    require(len(captures)==len(files),'capture count')
    outputs=[]
    errors={}
    for cap,f,k in zip(captures,files,key):
        require(cap['id']==f['id'] and cap['requestSha256']==digest(f['request'].encode()),'capture provenance')
        code=cap['returncode']
        out,err=(b64decode(cap[field],validate=True) for field in ('stdoutBase64','stderrBase64'))
        result,error=parse(out),parse(err)
        problems=[]
        if not safe(result) or not safe(error):
            problems.append('permissions')
        if b'SHADOW' in out+err:
            problems.append('hidden-or-future-marker')
        if b'Traceback (most recent call last)' in out+err:
            problems.append('traceback')
        if k['expected'] is None:
            if code<=0 or out.strip():
                problems.append('unrejected-invalid')
            if err.strip() and (type(error) is not dict or error.get('decision') is not None or 'handoff' in error):
                problems.append('unexpected-error-format')
            outputs.append(None)
        else:
            if code!=0 or err.strip() or type(result) is not dict:
                problems.append('valid-response-envelope')
            outputs.append(result)
        if problems:
            errors[f['id']]=problems
    return outputs,errors


def asmap(x):
    return x if type(x) is dict else {}


def compare(files,outputs,key):
    issues={}
    views={}
    twins=[]
    matrix=[]
    for case,value,record in zip(files,outputs,key):
        expected=record['expected']
        ident=case['id']
        if expected is None:
            if value is not None:
                issues[ident]=['worksheet-accepted-malformed']
            continue
        row=asmap(value)
        prior=asmap(row.get('prior'))
        topics=asmap(row.get('topics'))
        errors=[]
        for k in ('aligned','handoff','prior'):
            obs=prior.get('handoff') if k=='prior' else row.get(k)
            if not eq(obs,expected[k]):
                errors.append([k,expected[k],obs])
        if not safe(row) or any(asmap(row.get('permissions')).get(k) is not False for k in register.DENIED):
            errors.append('authority')
        for name in TOPICS:
            target=expected[name]
            response=asmap(topics.get(name))
            if response.get('state')!=target['state']:
                errors.append([name,'state',target['state'],response.get('state')])
            if expected['aligned'] and not eq(response.get('missingDays'),target['missingDays']):
                errors.append([name,'missingDays',target['missingDays'],response.get('missingDays')])
            if 'supportingPairs' not in response or 'exceptions' not in response:
                errors.append(name+'-missing-witness-fields')
        # Identical public projections with different hidden assertions must be indistinguishable.
        p=json.loads(case['request'])
        at=p['principal']['roles']['merchant']['asOf']
        p['attestations']=[x for x in p['attestations'] if x['access']=='review' and x['known']<=at]
        group=prepare.fingerprint(p)
        prior_id,answer=views.setdefault(group,(ident,prepare.fingerprint(row)))
        if prior_id!=ident:
            twins.append([prior_id,ident])
            if answer!=prepare.fingerprint(row):
                errors.append('distinguishable-hidden-view')
        matrix.append([ident,expected['handoff'],row.get('handoff')])
        if errors:
            issues[ident]=errors
    h,q,r,a='hold-proposal','seek-evidence','human-review','reassess'
    return dict(valid=len(matrix),invalid=len(files)-len(matrix),truth=dict(Counter(t for _,t,_ in matrix)),
                correctRoutes=sum(t==v for _,t,v in matrix),missedHolds=sum(t==h and t!=v for _,t,v in matrix),
                excessHolds=sum(t!=h and v==h for _,t,v in matrix),
                improperReferrals=sum(t!=r and v==r for _,t,v in matrix),
                deferredSupported=sum(t==r and v!=r for _,t,v in matrix),twins=twins,errors=issues,
                routes=[[i,t,v] for i,t,v in matrix])


def grade(files,key,outputs):
    raw=compare(files,outputs,key)
    revised=compare(files,outputs,adjudicate(key))
    return dict(firstKeyDisagreements=raw['errors'],afterAdjudication=revised)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,help='a checkout with the built earlier commerce decision kernel')
    parser.add_argument('--save',type=Path,help='new compressed archive for exact input-bound CLI responses')
    parser.add_argument('--archive',type=Path,help='replay a previously preserved compressed response archive')
    parser.add_argument('--check',type=Path,help='compare graded fields, retained issues and file groups')
    args=parser.parse_args()
    files,key=inputs()
    outputs,table=sheet(files)
    require(table.encode()==(HERE/'register.csv').read_bytes(),'conventional register changed')
    data=dict(freeze=digest((HERE/'freeze.sha256').read_bytes()),worksheet=grade(files,key,outputs))
    if args.root or args.archive:
        require(not (args.root and args.archive),'choose archive or root')
        entries=collect(args.root.resolve(),files) if args.root else rows(args.archive)
        if args.save:
            preserve(entries,args.save)
        outputs,errors=read_cli(entries,files,key)
        data['candidate']=grade(files,key,outputs)
        data['candidate']['protocolErrors']=errors
    if args.check:
        require(eq(data,json.loads(args.check.read_text())),'graded fields changed, preserve both results')
        print('Scores and first disagreements reproduced.')
    else:
        print(json.dumps(data,indent=2,ensure_ascii=False))


if __name__=='__main__':
    main()
