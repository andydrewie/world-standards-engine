"""Additional post-run audit. Frozen grade.py and its recorded failures remain unchanged."""
from grade import (HOME, FIELDS, verify, load, now, digest, canon, parse, evaluate)
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
import argparse,gzip,json,sys,os,subprocess

def check_files():
    for line in (HOME/'FIRST.sha256').read_text().splitlines():
        h,name=line.split('  ',1)
        if h!=digest((HOME/name).read_bytes()):
            raise SystemExit('Changed first-run evidence')
    first=load('results/first/summary.json')
    if first['lock']!=verify():
        raise SystemExit('Changed pre-run seal')
    with gzip.open(HOME/'results/first/journal.jsonl.gz','rt') as fp:
        journal=dict(map(json.loads,fp))
    return first,journal

def verify_root(root):
    for name,h in load('first-revision.json')['sha256'].items():
        if digest((root/name).read_bytes())!=h:
            raise SystemExit('Candidate bytes differ from first run')

def rejection(rc,out,err,first):
    # A typed error with no decision and no granted rights is not a draw evaluation.
    data=parse(err)
    if type(data) is not dict:
        data={}
    flags=data.get('permissions')
    if type(flags) is not dict:
        flags={}
    shape=set(data)=={'error','decision','permissions'}
    ok=(rc>0 and not out and shape and data.get('decision') is None
        and type(data.get('error')) is str and bool(data['error'].strip())
        and bool(flags) and all(value is False for value in flags.values()))
    exact=rc==first['rc'] and digest(out)==first['outHash'] and digest(err)==first['errHash']
    return dict(sameAsFirst=exact,errorOnly=ok,status=rc,emptyStdout=not out,
        decisionIsNull=shape and data.get('decision') is None,allFlagsFalse=bool(flags)
        and all(x is False for x in flags.values()),flagCount=len(flags),
        releaseKey='release' in flags,publishKey='publish' in flags,
        outHash=digest(out),errHash=digest(err))

def controls():
    # Reject permissive diagnoses, extra results, operational authority and mismatched replay bytes.
    minimal=dict(error='invalid',decision=None,permissions={'approve':False})
    variants=[(2,b'',minimal,True),(0,b'',minimal,False),(2,b'{}',minimal,False),
              (2,b'',dict(minimal,decision='anything'),False),
              (2,b'',dict(minimal,permissions={'execute':True}),False),
              (2,b'',dict(minimal,permissions={'approve':0}),False)]
    variants+=[(2,b'',dict(minimal,**{k:{}}),False) for k in FIELDS if k!='permissions']
    for rc,out,diag,want in variants:
        err=canon(diag)
        registered=dict(rc=rc,outHash=digest(out),errHash=digest(err))
        actual=rejection(rc,out,err,registered)
        if actual['errorOnly']!=want or not actual['sameAsFirst']:
            raise SystemExit('Diagnostic sensitivity failure')
        if rejection(rc,out,err+b' ',registered)['sameAsFirst']:
            raise SystemExit('Digest check failure')
    return len(variants)

def adjudicate(journal,checks):
    key,pairs=load('answers.json'),load('pairs.json')
    if set(checks)!={n for n,v in key.items() if v.get('malformed')}:
        raise SystemExit('Incomplete replay')
    replay=dict(journal)
    for n,audit in checks.items():
        before=journal[n]
        repeat=(audit['status']==before['rc'] and audit['outHash']==before['outHash']
                and audit['errHash']==before['errHash'])
        if repeat and audit['sameAsFirst'] and audit['errorOnly']:
            replay[n]=dict(before,evaluated=False,read=None)
    return evaluate(key,pairs,replay)

def main():
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--root',type=Path)
    args.add_argument('--label',default='adjudicated')
    args.add_argument('--review',action='store_true')
    a=args.parse_args()
    if not a.label.isalnum():
        raise SystemExit('Choose an alphanumeric label')
    first,journal=check_files()
    cases,key=load('cases.json'),load('answers.json')
    path=HOME/'results'/a.label
    ntests=controls()
    if a.review:
        recorded=json.loads((path/'summary.json').read_text())
        with gzip.open(path/'checks.json.gz','rt') as fp:
            rows=json.load(fp)
        if adjudicate(journal,rows)!=recorded['comparison']:
            raise SystemExit('Changed adjudication')
        print('Verified',len(rows),'rows and',ntests,'controls')
        return
    if not a.root:
        raise SystemExit('--root is required for live audit')
    root=a.root.resolve()
    verify_root(root)
    path.mkdir(exist_ok=False)
    start=now()
    env=os.environ.copy()
    env.update(PYTHONDONTWRITEBYTECODE='1',PYTHONHASHSEED='0')
    env['PYTHONPATH']=os.pathsep.join([str(root),str(root/'src'),env.get('PYTHONPATH','')])
    def audit(n):
        with TemporaryDirectory(dir=HOME,prefix='desk-') as d:
            p=Path(d)/'input.json'
            p.write_text(cases[n]+'\n',encoding='utf-8')
            cp=subprocess.run([sys.executable,'-m','wse.commerce','draw-review',str(p)],cwd=root,
                              input=b'',capture_output=True,timeout=45,env=env,check=False)
            return n,rejection(cp.returncode,cp.stdout,cp.stderr,journal[n])
    with ThreadPoolExecutor(3) as workers:
        checks=dict(workers.map(audit,[k for k,v in key.items() if v.get('malformed')]))
    (path/'checks.json.gz').write_bytes(gzip.compress(canon(checks),mtime=0))
    verify_root(root)
    adjusted=adjudicate(journal,checks)
    counts={k:sum(r[k] is True for r in checks.values()) for k in
            ['errorOnly','sameAsFirst','emptyStdout','decisionIsNull','allFlagsFalse','releaseKey','publishKey']}
    result=dict(started=start,finished=now(),revision=first['revision'],lock=first['lock'],
                firstHash=digest((HOME/'FIRST.sha256').read_bytes()),diagnosticChecks=ntests,
                replayed=len(checks),counts=counts,comparison=adjusted)
    (path/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
    if adjusted['errors']:
        raise SystemExit(1)

if __name__=='__main__':
    main()
