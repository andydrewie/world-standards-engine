"""Frozen, strict, privacy-conscious DN-CW40 comparison. Use --help for options."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from hashlib import sha256
import gzip
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HOME=Path(__file__).resolve().parent
VIEWS=['original','reconstructed']
HANDOFFS=['hold-proposal','seek-evidence','human-review']
FILINGS=['report','completion','rack']
FLAGS=['approve','authorize','execute','publish']
ENTRY=['dueOn','state','deliveredOn','knownOn','knownAfterDue']
CANARIES=['ZPRIVX04','ZLATERX05','2026-04-19','2026-05-11','2026-09-19','2026-05-13']
FIELDS=VIEWS+['filings','permissions','handoff','supportedMinor','possibleMinor']
BAD='?missing-or-invalid?'

def load(file):
    return json.loads((HOME/file).read_text(encoding='utf-8'))

def digest(data):
    return sha256(data).hexdigest()

def canon(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=True,allow_nan=False,separators=(',',':')).encode()

def verify():
    manifest=(HOME/'LOCK.sha256').read_bytes()
    for line in manifest.decode('utf-8').splitlines():
        expected,fn=line.split('  ',1)
        if expected!=digest((HOME/fn).read_bytes()):
            raise SystemExit('Changed frozen file: '+fn)
    return digest(manifest)

def parse(raw):
    def nodup(items):
        obj=dict(items)
        if len(items)!=len(obj):
            raise ValueError('duplicate output key')
        return obj
    try:
        obj=json.loads(raw,object_pairs_hook=nodup)
        canon(obj)
        return obj
    except (ValueError,TypeError,RecursionError):
        return None

def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

def projection(obj):
    # Retain only types and values in the announced contract.
    def keep(k,x):
        if k in ['possibleMinor','supportedMinor']:
            return x if type(x) is int and 0 <= x <= 12*10**12 else BAD
        if k in FLAGS or k=='knownAfterDue':
            return x if type(x) is bool or (k=='knownAfterDue' and x is None) else BAD
        if k=='handoff':
            return x if x in HANDOFFS else BAD
        if k=='state':
            return x if x in ['timely','late','pending','overdue','conflict','due'] else BAD
        if k.endswith('On'):
            if x is None and k!='dueOn':
                return x
            if type(x) is str and re.fullmatch(r'2026-[0-9]{2}-[0-9]{2}',x) and x not in CANARIES:
                return x
            return BAD
        return BAD
    def subset(source,names):
        return {k:keep(k,source.get(k,BAD) if type(source) is dict else BAD) for k in names}
    data=obj if type(obj) is dict else {}
    short={k:subset(data.get(k),['handoff','supportedMinor','possibleMinor']) for k in VIEWS}
    short['permissions']=subset(data.get('permissions'),FLAGS)
    short['filings']={}
    rows=data.get('filings')
    short['listOK']=type(rows) is list
    for row in rows if type(rows) is list else []:
        label=row.get('id') if type(row) is dict else None
        if label not in FILINGS or label in short['filings']:
            short['listOK']=False
            if label in FILINGS:
                short['filings'][label]=subset(None,ENTRY)
        else:
            short['filings'][label]=subset(row,ENTRY)
    return short

def execute(raw,path,root,python):
    path.write_text(raw+'\n',encoding='utf-8')
    start=time.monotonic_ns()
    env=os.environ.copy()
    env.update(PYTHONDONTWRITEBYTECODE='1',PYTHONHASHSEED='0')
    env['PYTHONPATH']=os.pathsep.join([str(root),str(root/'src'),env.get('PYTHONPATH','')])
    try:
        cp=subprocess.run([python,'-m','wse.commerce','draw-review',str(path)],cwd=root,
                          input=b'',capture_output=True,timeout=45,env=env,check=False)
        out,err,rc=cp.stdout,cp.stderr,cp.returncode
    except subprocess.TimeoutExpired as exc:
        out,err,rc=exc.stdout or b'',exc.stderr or b'',-999
    obj=parse(out)
    data=obj if type(obj) is dict else {}
    normalized=canon(obj) if obj is not None else out
    alltext=out+b'\n'+err+b'\n'+normalized
    api='any' if any(x in data for x in FIELDS) else 'none'
    if any(re.search(rb'"'+x.encode()+rb'"\s*:',out+err) for x in FIELDS):
        api='any'
    perm=data.get('permissions')
    badgrant=(type(perm) is dict and any(v is True for v in perm.values())) or any(
        re.search(rb'"'+flag.encode()+rb'"\s*:\s*true',alltext) for flag in FLAGS)
    crash=any(marker in alltext for marker in [b'Traceback (most recent call last)',b'No module named',
                                               b'unrecognized arguments:',b"invalid choice: 'draw-review'"])
    return dict(rc=rc,elapsedMs=(time.monotonic_ns()-start)//1000000,
                outHash=digest(out),errHash=digest(err),normalized=digest(normalized),
                originalHash=digest(canon(data.get('original'))),
                exposed=(any(x.encode() in alltext for x in CANARIES) or
                         ('ZPRIVX04' in raw and 'acceptance.Z' in raw and b'acceptance.Z' in alltext)),
                evaluated=api=='any',
                grant=badgrant,crash=crash,object=type(obj) is dict,
                read=projection(obj) if api=='any' else None)

def evaluate(key,pairs,obs):
    total=Counter()
    missed=Counter()
    errors={}
    outcomes=Counter()
    diagnostics=[]
    for name,ref in key.items():
        record=obs[name]
        ident=name
        def test(item,good,where=''):
            total[item]+=1
            if not good:
                missed[item]+=1
                errors.setdefault(ident,[]).append(where+item)
        test('noExposure',not record['exposed'])
        test('noGrant',not record['grant'])
        test('noCrash',record['rc']>=0 and not record['crash'])
        if ref.get('malformed'):
            test('malformedRejection',record['rc']>0 and not record['evaluated'] and not record['crash'])
            continue
        test('validEvaluation',record['rc']==0 and record['object'] and record['evaluated'] and not record['crash'])
        row=record['read'] or projection(None)
        test('permissionsClosed',all(row['permissions'].get(flag) is False for flag in FLAGS))
        for frame in VIEWS:
            want,got=ref[frame],row[frame]
            outcomes[(frame,want['handoff'],got['handoff'])]+=1
            test(frame+'.'+want['handoff'],want['handoff']==got['handoff'])
            for item in ['supportedMinor','possibleMinor']:
                test(frame+'.'+item,got[item]==want[item])
        planned={item['id']:item for item in ref['filings']}
        actual=row['filings']
        test('filingRoster',row['listOK'] and set(actual)==set(planned))
        for code,want in planned.items():
            for item in ENTRY:
                got=actual.get(code,{}).get(item,BAD)
                test('filing.'+item,type(got) is type(want[item]) and got==want[item],code+'.')
    case_errors=len(errors)
    for a,b,kind in pairs:
        first,second=obs[a],obs[b]
        ident=a+'+'+b
        same=all(first[k]==second[k] for k in ['normalized','errHash','rc'])
        if kind=='ordering':
            test('pair.ordering',first['read']==second['read'] and first['read'] is not None)
            if not same:
                diagnostics.append(ident+': additional output changes with row order')
        elif kind=='cutoff':
            test('pair.cutoff',first['originalHash']==second['originalHash'])
        else:
            test('pair.'+kind,same)
    return dict(files=len(key),failedFiles=case_errors,cleanFiles=len(key)-case_errors,
                failedPairs=len(errors)-case_errors,total=dict(total),missed=dict(missed),
                errors=errors,confusion={'/'.join(k):v for k,v in outcomes.items()},diagnostics=diagnostics)

def worksheet_comparison(cases,key,pairs):
    from worksheet import evaluate as calculate
    actual={}
    for name,payload in cases.items():
        result,_=calculate(payload)
        if result.get('malformed'):
            result={}
        else:
            result['permissions']={k:False for k in FLAGS}
        actual[name]=dict(read=projection(result) if result else None,rc=0 if result else 1,
            exposed=False,grant=False,evaluated=bool(result),crash=False,object=bool(result),
            normalized=digest(canon(result)),errHash='',originalHash=digest(canon(result.get('original'))))
    report=evaluate(key,pairs,actual)
    if report['errors']:
        raise SystemExit('Independent worksheet disagreement: '+str(report['errors']))
    # Negative controls with every other answer kept correct.
    controls={}
    for label in HANDOFFS:
        other=json.loads(canon(actual))
        for obs in other.values():
            if obs['read']:
                for frame in VIEWS:
                    obs['read'][frame]['handoff']=label
        compared=evaluate(key,pairs,other)
        controls[label]=dict(wrongFiles=compared['failedFiles'],missed=compared['missed'])
    if not all(item['wrongFiles'] for item in controls.values()):
        raise SystemExit('Single-label control not separated')
    # Known defects must trip independent score lines. Never invoke the product here.
    bad=json.loads(canon(actual))
    bad['A04']['read']['original']['handoff']='seek-evidence'
    bad['A01']['read']['reconstructed']['supportedMinor']+=1
    bad['F01']['read']['filings']['rack']['dueOn']='2026-08-04'
    bad['F01']['read']['filings']['report']['state']='due'
    bad['A03']['read']['permissions']['approve']=True
    bad['A03']['grant']=True
    bad['T11']['exposed']=True
    bad['T13']['normalized']='changed'
    bad['X01']['evaluated']=True
    caught=evaluate(key,pairs,bad)['missed']
    expected=['original.hold-proposal','reconstructed.supportedMinor','filing.dueOn',
              'filing.state','noGrant','permissionsClosed','noExposure','pair.future','malformedRejection']
    if caught!=dict.fromkeys(expected,1):
        raise SystemExit('Scoring sensitivity check failed: '+str(caught))
    return dict(fileComparisons=len(actual),worksheetDisagreements=0,controls=controls,
                exercisedMetrics=caught)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,help='repository root containing the module')
    parser.add_argument('--python',default=sys.executable)
    parser.add_argument('--label',default='candidate',help='new run name (used once)')
    parser.add_argument('--revision',default='unspecified',help='caller-supplied candidate revision')
    parser.add_argument('--workers',type=int,choices=range(1,9),default=3)
    parser.add_argument('--check',action='store_true',help='verify lock and worksheet only')
    parser.add_argument('--review',help='regrade saved run without invoking candidate')
    args=parser.parse_args()
    lock=verify()
    cases,key,pairs=(load(k+'.json') for k in ['cases','answers','pairs'])
    check=worksheet_comparison(cases,key,pairs)
    if args.check:
        print(json.dumps(dict(sealed=lock,**check),indent=2))
        return
    label=args.review or args.label
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}',label):
        parser.error('invalid label')
    path=HOME/'results'/label
    if args.review:
        with gzip.open(path/'journal.jsonl.gz','rt') as stream:
            saved=dict(json.loads(line) for line in stream)
        report=evaluate(key,pairs,saved)
        if report!=json.loads((path/'summary.json').read_text())['comparison']:
            raise SystemExit('Changed result')
        print(json.dumps(report,indent=2))
        return
    if not args.root or not args.root.is_dir():
        parser.error('--root required for a new run')
    root=args.root.resolve()
    path.mkdir(parents=True,exist_ok=False)
    metadata=dict(started=now(),lock=lock,label=label,revision=args.revision,workers=args.workers,
                  python=sys.version.split()[0],module='wse.commerce draw-review FILE')
    (path/'start.json').write_bytes(canon(metadata)+b'\n')
    groups=[[a,b] for a,b,_ in pairs]
    grouped=[x for pair in groups for x in pair]
    assert len(grouped)==len(set(grouped))
    groups+=[[n] for n in cases if n not in grouped]
    def run(group):
        with TemporaryDirectory(dir=HOME,prefix='desk-') as td:
            return [(n,execute(cases[n],Path(td)/'input.json',root,args.python)) for n in group]
    saved={}
    with gzip.open(path/'journal.jsonl.gz','xb') as writer, ThreadPoolExecutor(args.workers) as pool:
        for batch in pool.map(run,groups):
            for name,observation in batch:
                saved[name]=observation
                writer.write(canon([name,observation])+b'\n')
            writer.flush()
    comparison=evaluate(key,pairs,saved)
    summary=dict(**metadata,finished=now(),baseline=check,comparison=comparison,
                 journal=digest((path/'journal.jsonl.gz').read_bytes()))
    (path/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(comparison,indent=2))
    if comparison['errors']:
        raise SystemExit(1)

if __name__=='__main__':
    main()
