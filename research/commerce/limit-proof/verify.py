"""Fresh Lean replay, adversarial type check and finite production comparison. Local files only."""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
from shutil import which
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
GOALS='jointBound residualExact edge replace release noRestoration conservation closed batchExactly once staleSnapshots actualFork'.split()
VERSION='797c613eb9b6d4ec95db23e3e00af9ac6657f24b'
FREEZE='bca27d1923fb95b2905502a86ba4c651b38c65cd5fad6932d5488359c5c382d3'
LOCAL={
    'LineAudit.lean':'eed969ae8102f507f8068f7c3879185d7ef89872ec30222dfe2a50d33d7bb785',
    'LineProofs.lean':'35f82c3e0f2253c3278532ac0c6c07cec06372900add15a1d07a87232cb2b4fe',
    'LineRuntime.lean':'8d2ef65d7a9786cc7234bdfda1cd8d0aac7a97c1998ecd3ca536b03350fa7ca5',
    'vectors.py':'d7a678eaf67e8d99cf7d94332c1e73c9c31043b50bbe035b698c1f45000df2bc',
    'comparison.py':'732ceefe7b0f16dba2bbb10fac5fc1c4282aa3b105a7c2b818317926361b3a17'}
def need(ok,msg):
    if not ok: raise ValueError(msg)

def digest(b):
    return sha256(b).hexdigest()

def canonical(q):
    return json.dumps(q,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()

def files():
    lock=(HERE/'frozen.sha256').read_bytes()
    need(digest(lock)==FREEZE,'frozen manifest changed')
    spec={row.split()[1]:row.split()[0] for row in lock.decode('ascii').splitlines()}
    need(set(spec)=={'LineModel.lean','LineTargets.lean'},'wrong freeze')
    raw={p:(HERE/p).read_bytes() for p in spec|LOCAL}
    for path,h in (spec|LOCAL).items():
        need(digest(raw[path])==h,'changed study file '+path)
    return raw

def command(cmd,area,data=b'',code=0):
    env={k:v for k,v in os.environ.items() if not k.startswith('LEAN_')}
    env.update(LEAN_PATH=str(area),TMPDIR=str(area),HOME=str(area))
    p=subprocess.run(cmd,cwd=area,input=data,capture_output=True,timeout=80,env=env)
    need(p.returncode==code,f'command {cmd!r} exited {p.returncode} with {p.stdout[-900:]!r} {p.stderr[-900:]!r}')
    return p

def build(area,lean,src):
    version=command([lean,'--version'],area).stdout.decode()
    need('version 4.24.0,' in version and VERSION in version,'Expected Lean 4.24.0 release')
    for name,body in src.items():
        if name.endswith('.lean'):(area/name).write_bytes(body)
    def compile_one(name,build_c=False):
        opts=['-c',name+'.c'] if build_c else []
        proc=command([lean,'-o',name+'.olean',*opts,name+'.lean'],area)
        need(not proc.stdout and not proc.stderr,'unexpected Lean warnings '+name)
    compile_one('LineModel',True)
    compile_one('LineTargets')
    compile_one('LineProofs')
    audit=json.loads(command([lean,'--run','LineAudit.lean'],area).stdout)
    need(audit['targets']==GOALS and audit['transitiveAxioms']==[] and
         audit['targetDeclarations']==12 and audit['generatedSplitters']==2,'incomplete proof audit')
    compile_one('LineRuntime',True)
    command([lean.with_name('leanc'),'-O1','-o','line','LineModel.c','LineRuntime.c'],area)
    # A perfectly valid theorem of the wrong type must fail the separate audit.
    # Only the disposable proof copy is altered. No assumptions or holes are inserted.
    prefix=src['LineProofs.lean'].decode().split('theorem actualFork :')[0]
    (area/'LineProofs.lean').write_text(prefix+'theorem actualFork : True := True.intro\nend LineProofs\n')
    compile_one('LineProofs')
    refused=command([lean,'--run','LineAudit.lean'],area,code=2)
    need(b'wrong theorem type actualFork' in refused.stderr,'wrong-type control was not detected as such')
    return audit

def finite(area,lean):
    from vectors import cases,encode,expected
    from comparison import production,integration_cases,receipts,boundaries
    items=list(cases())
    lines=[encode(q) for _,q in items]
    data=('\n'.join(lines)+'\n').encode('ascii')
    a=command([lean,'--run','LineRuntime.lean'],area,data).stdout
    b=command([area/'line'],area,data).stdout
    need(a==b,'interpreter versus native executable mismatch')
    summary=defaultdict(Counter)
    samples=defaultdict(list)
    stress=Counter()
    requests=[canonical(q) for _,q in items]
    for i,((group,q),res) in enumerate(zip(items,b.decode('ascii').splitlines(),strict=True)):
        want=expected(q)
        found,out=production(q)
        need(res==found==want, f'row {i} {group} {lines[i]}: Lean={res}, Python={found}, expected={want}')
        cnt=summary[group]
        cnt['tested']+=1
        if res=='invalid':
            cnt['invalidTransition']+=1
        else:
            used,asked,caps,room,joint,post,individual,states=res.split('|')
            if joint=='0':cnt['overLimit']+=1
            elif post=='-':cnt['withinButReused']+=1
            else:cnt['withinAndFresh']+=1
            if joint=='0' and '0' not in individual:stress['separateReadsMissJointBreach']+=1
            if room=='-':stress['priorDeficit']+=1
            if any(len(x)>1 for x in out['binding'].values()):stress['tiedCeiling']+=1
            if set(out['binding']['units']).isdisjoint(out['binding']['cents']):stress['differentBindingLimits']+=1
            if any(k.startswith('prior-movement.') for k in out['blocking']):stress['priorIdReuse']+=1
        if group in ('sameDay','fork','cutoff'):
            samples[group].append(dict(vector=lines[i],known=q['asOf'],inputSha256=digest(requests[i]),
                output=res,blocking=out['blocking'],route=out['handoff']))
    total=sum(summary.values(),Counter())
    need(total['tested']==sum(v for k,v in total.items() if k!='tested'),'unclassified vector')
    return dict(total=total,sections=dict(summary),overlappingCounts=stress,examples=dict(samples),
        scheduleSha256=digest(b'\n'.join(requests)),distinctSchedules=len(set(requests)),
        modelInputSha256=digest(data),distinctModelRows=len(set(lines)),modelOutputSha256=digest(b),
        boundaryOnly=boundaries(),batchOnly=integration_cases(),receiptOnly=receipts())

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--root',type=Path,default=HERE.parents[2])
    p.add_argument('--lean',type=Path,default=Path(which('lean') or 'lean'))
    p.add_argument('--temp',type=Path,help='existing private directory for temporary build')
    p.add_argument('--check',action='store_true',help='compare with the stored observation')
    p.add_argument('--proof-only',action='store_true',help='replay proofs without the production kernel')
    args=p.parse_args()
    src=files()
    sys.path[:0]=[str(HERE),str(args.root.resolve())]
    # Retain the command name when a version manager uses symbolic links.
    lean=args.lean.absolute()
    with TemporaryDirectory(dir=args.temp,prefix='line-check-') as d:
        area=Path(d).resolve()
        report=dict(freeze=FREEZE,localSources=LOCAL,lean=VERSION,
                    audit=build(area,lean,src),wrongTypeRefused=True)
        if not args.proof_only:
            names=['wse/commerce/balance.py','wse/commerce/allocations.py','wse/commerce/wire.py','wse/commerce/kernel.py']
            def current():
                return {name:digest((args.root/name).read_bytes()) for name in names}
            report['capturedProduction']=current()
            report['test']=finite(area,lean)
            from wse.commerce import balance
            need(Path(balance.__file__).resolve()==(args.root/names[0]).resolve(),'unexpected production import')
            need(current()==report['capturedProduction'],'production changed during replay')
    need(src==files(),'study changed during replay')
    if args.check:
        stored=json.loads((HERE/'replay.json').read_text())
        for name,value in report.items():
            if name=='capturedProduction':
                if stored[name]!=value:print('Production bytes changed since capture. Comparing behavior independently.')
            else:need(stored[name]==value,'replay drift '+name)
        print('12 exact theorems, no transitive axioms in the replay, wrong-type control rejected.')
        if not args.proof_only:
            print(report['test']['total']['tested'],'schedules match both Lean runs, the rational reference and production.')
            print('Production-only controls:',len(report['test']['boundaryOnly']),len(report['test']['batchOnly']),len(report['test']['receiptOnly']))
    else:print(json.dumps(report,sort_keys=True,indent=2))

if __name__=='__main__': main()
