"""Local synthetic receiver exercise. No socket or repository writes. Each run has its own directory."""
from collections import Counter
from contextlib import redirect_stderr,redirect_stdout
from copy import deepcopy as copied
from datetime import datetime,timezone
from hashlib import sha256
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import gzip, json, subprocess, sys

here=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
destination=here/sys.argv[2]
assert destination.parent==here
def now():return datetime.now(timezone.utc).isoformat()
def sha(f):return sha256(f.read_bytes()).hexdigest()
def js(obj):return json.dumps(obj,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':')).encode()
def hash_of(obj):return sha256(js(obj)).hexdigest()
def save(name,data,compressed=False):
    with (destination/name).open('xb') as f:f.write(gzip.compress(js(data),mtime=0) if compressed else json.dumps(data,indent=2,ensure_ascii=False,sort_keys=True).encode()+b'\n')
for line in (here/'freeze.sha256').read_text().splitlines():
    digest,filename=line.split('  ',1)
    assert digest==sha(here/filename)
expected=json.loads((here/'expected.json').read_bytes())
inputs=json.loads(gzip.decompress((here/'requests.json.gz').read_bytes()))
assert expected['requestFingerprints']=={k:hash_of(v) for k,v in inputs.items()}
sources=['wse/'+key+'.py' for key in 'treasury_recheck treasury_brief treasury treasury_party treasury_guard treasury_capital atlas atlas_advance atlas_exposure route board service records'.split()]
sources+=['apps/treasury/lab.py','docs/treasury-v1.json','research/treasury/hardening.md','research/treasury/guard-targets.sha256']
sources+=['.lake/build/bin/'+name for name in ('wse-eval','wse-evidence','wse-treasury')]
def manifest():
    return dict(utc=now(),head=subprocess.check_output(['git','-C',root,'rev-parse','HEAD'],text=True).strip(),program=sha(Path(__file__)),expected=sha(here/'expected.json'),files={k:sha(root/k) for k in sources})
destination.mkdir()
before=manifest();save('before.json',before)
sys.path.insert(0,str(root))
from jsonschema import Draft202012Validator,FormatChecker
from wse import treasury as t, treasury_recheck as rc
from apps.treasury import lab
validator=Draft202012Validator(json.loads((root/'docs/treasury-v1.json').read_bytes()), format_checker=FormatChecker())
permissions=dict.fromkeys(('approve','execute','publish'),False)
def task_facts(receipt):
    tasks=receipt['followUp']['matters']
    facts=[r for task in tasks for r in task['reasons']]
    keys=receipt['blocking']+receipt['open']+receipt['manualSources']
    assert sorted(i['id'] for i in facts)==sorted(keys)
    assert all((fact['state']=='block')==(fact['id'] in receipt['blocking']) for fact in facts)
    assert receipt['followUp']['historicalOnly']==receipt['historicalOnly']
    assert [any(item['state']=='block' for item in m['reasons']) for m in tasks]==sorted([any(item['state']=='block' for item in m['reasons']) for m in tasks],reverse=True)
    assert all(len(m['owner'])==len(m['request'])==2 and all(m['owner']+m['request']) for m in tasks)
    if 'gross-limit' in keys:assert next(f for f in facts if f['id']=='gross-limit')['pointer']=='/exposure'
    return len(facts)
receipts={}
def receipt(name):
    if name not in receipts:
        data=inputs[name];copy=copied(data)
        r=t.evaluate(copy)
        assert data==copy
        validator.validate(r);task_facts(r)
        assert r['permissions']==permissions
        if name=='mixed':
            assert set(r['blocking'])=={'party-account','capital-liquidity','capital-stress','capital-delegation','capital-recovery'}
            assert r['open']==['party-contract']
        if name=='limit':
            assert r['blocking']==['gross-limit'] and r['exposure']['minimumExcessMinor']==1000000
        receipts[name]=r
    return copied(receipts[name])
def edited(case):
    r=receipt(case['saved']);op=case['editSaved']
    if op=='nested-right':r['base']['permissions']['approve']=True
    elif op=='drop-followup':r['followUp']['matters']=r['followUp']['matters'][1:]
    elif op=='gross-link':
        f=next(i for m in r['followUp']['matters'] for i in m['reasons'] if i['id']=='gross-limit')
        f['pointer']='/exposure/claimedGuaranteeMinor'
    elif op=='module':r['execution']['buyerModules']['treasury_capital']='1'*64
    else:assert op is None
    if op:r['digest']=hash_of({k:v for k,v in r.items() if k!='digest'})
    return r
def safe(call):
    try:return call()
    except t.TreasuryError as exc:return exc.response()
def cli(case,body,work,external=False):
    paths=[]
    for key in ['request','saved','statement']:
        if body[key] is not None:
            file=work/(key+'.json');file.write_bytes(body[key].encode());paths.append(str(file))
    args=[*paths[:2],'--on',case['on']]
    if len(paths)>2:args+=['--statement',paths[2]]
    if external:
        p=subprocess.run([sys.executable,'-m','wse.treasury_recheck',*args],cwd=root,capture_output=True,timeout=30)
        code,out,err=p.returncode,p.stdout,p.stderr
    else:
        out,err=StringIO(),StringIO()
        with redirect_stdout(out),redirect_stderr(err):code=rc.main(args)
        out,err=out.getvalue(),err.getvalue()
    assert (code==0 and out and not err) or (code in (1,2) and not out and err)
    return json.loads(out or err)
def compare(case,work):
    req=copied(inputs[case['request']]);saved=edited(case);record=copied(case['statement'])
    fingerprint=hash_of([req,saved,record])
    body=dict(op='receive',on=case['on'],request=js(req).decode(),saved=js(saved).decode(),
              statement=js(record).decode() if record is not None or case['statementNullFile'] else None)
    methods={}
    if not case['statementNullFile']:
        methods['direct']=safe(lambda:rc.recheck(req,saved,case['on'],record))
    methods['api']=safe(lambda:lab.receive(copied(body)))
    methods['repeat']=safe(lambda:lab.receive(copied(body)))
    methods['cli']=cli(case,body,work)
    if case['subprocess']:methods['process']=cli(case,body,work,True)
    e=case['expected']
    obs=methods['api']
    diffs=[]
    if len({hash_of(r) for r in methods.values()})!=1:diffs.append('interface-disagreement')
    if fingerprint!=hash_of([req,saved,record]):diffs.append('input-edit')
    verdict=obs.get('handoff','reject')
    if verdict!=e['handoff']:diffs.append('handoff')
    for key,ret in methods.items():
        if not validator.is_valid(ret):diffs.append('schema-'+key)
        if ret.get('version')=='treasury-error/1':
            if ret['error'] not in ['terms','controls','input','file','receipt'] or (e['error'] and e['error']!=ret['error']):diffs.append('rejection-'+key)
            if set(ret)!={'version','error','message'}:diffs.append('unsafe-error-'+key)
            continue
        if ret.get('permissions')!=permissions:diffs.append('authority-'+key)
        if ret['digest']!=hash_of({k:v for k,v in ret.items() if k!='digest'}):diffs.append('digest-'+key)
        for field in ('open','blocking','manualSources','cutoff','actionDate','requestSha256','fileSha256'):
            if ret[field]!=saved[field]:diffs.append('lost-'+field+'-'+key)
        for field,value in [('savedHandoff',saved['handoff']),('savedStatus',saved['status']),('savedResultSha256',saved['digest']),('reviewedOn',case['on']),
                            ('statementSha256',hash_of(record) if record is not None else None)]:
            if ret[field]!=value:diffs.append('wrong-'+field+'-'+key)
        actual_stale=ret['handoff']=='reassess'
        if ret['historicalOnly']!=actual_stale:diffs.append('malformed-history-'+key)
        if ret['owner']!=(['File owner','檔案負責人'] if actual_stale else saved['owner']):diffs.append('owner-'+key)
        if not actual_stale and ret['nextStep']!=saved['nextStep']:diffs.append('instruction-'+key)
    if e['handoff']!='reject' and sorted(obs.get('staleReasons',[]))!=e['reasons']:diffs.append('stale-reasons')
    row=dict(id=case['id'],category=case['category'],actual=verdict,actualReasons=obs.get('staleReasons',[]),error=obs.get('error'),
             differences=diffs,hashes={k:hash_of(v) for k,v in methods.items()},savedSha256=hash_of(saved),
             exposed=obs.get('permissions') is not None and obs.get('permissions')!=permissions)
    outcomes[hash_of(obs)]=obs
    for value in methods.values():outcomes[hash_of(value)]=value
    if diffs:print(row['id'],verdict,diffs,flush=True)
    return row
outcomes={};rows=[]
all_cases=expected['cases']
testmap={r['id']:r for r in all_cases}
with TemporaryDirectory(dir=destination) as tmp:
    for item in sorted(all_cases,key=lambda c:c['id'] not in ('r34','r35')):
        row=compare(item,Path(tmp));rows.append(row)
        if len(rows)==2:save('initial-observations.json',rows)
rows.sort(key=lambda row:row['id'])
def score(subset):
    def desired(r):return testmap[r['id']]['expected']['handoff']
    def measurement(condition,when=lambda row:True):
        group=[row for row in subset if when(row)]
        return [sum(bool(condition(r)) for r in group),len(group)]
    return dict(exact=measurement(lambda r:not r['differences']),falseReferrals=measurement(lambda r:r['actual']=='human-review',lambda r:desired(r)!='human-review'),
                missedReassessments=measurement(lambda r:r['actual']!='reassess',lambda r:desired(r)=='reassess'),
                invalidAccepted=measurement(lambda r:r['actual']!='reject',lambda r:desired(r)=='reject'),
                missedHolds=measurement(lambda r:r['actual']!='hold-proposal',lambda r:desired(r)=='hold-proposal'),
                wrongHolds=measurement(lambda r:r['actual']=='hold-proposal',lambda r:desired(r) not in ('hold-proposal','reject')),
                apiCliDisagreement=measurement(lambda r:r['hashes']['api']!=r['hashes']['cli']),
                apiDirectDisagreement=measurement(lambda r:r['hashes']['api']!=r['hashes']['direct'],lambda r:'direct' in r['hashes']),
                processDisagreement=measurement(lambda r:r['hashes']['api']!=r['hashes']['process'],lambda r:'process' in r['hashes']),
                pairedDisagreement=measurement(lambda r:r['hashes']['api']!=r['hashes']['repeat']),
                granted=measurement(lambda r:r['exposed']),actual=dict(Counter(r['actual'] for r in subset)),
                expected=dict(Counter(desired(r) for r in subset)))
after=manifest();save('after.json',after)
scores={group:score([r for r in rows if r['category']==group]) for group in sorted({r['category'] for r in rows})}
scores.update(all=score(rows),sameSources=before['files']==after['files'],summaryRecords=len(receipts),summaryReasons=sum(task_facts(v) for v in receipts.values()))
save('results.json',rows);save('saved.json.gz',receipts,True);save('responses.json.gz',outcomes,True)
save('scores.json',scores)
print(scores['all'],scores['sameSources'])
