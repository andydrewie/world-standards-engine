"""Pass the original fourteen receipts to a different installed evaluator."""
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
import gzip,json,sys

folder=Path(__file__).resolve().parent
repo=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(repo))
def fingerprint(f):return sha256(f.read_bytes()).hexdigest()
def js(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
for line in (folder/'rollover.sha256').read_text().splitlines():
    expected,path=line.split('  ',1)
    assert fingerprint(folder/path)==expected
lock=json.loads((folder/'rollover-expected.json').read_text())
requests=json.loads(gzip.decompress((folder/'requests.json.gz').read_bytes()))
records=json.loads(gzip.decompress((folder/lock['source']).read_bytes()))
assert sorted(records)==lock['cases']
from wse import treasury as t
from apps.treasury import lab
prior=records['ready']['execution']['buyerModules']
assert prior!=t._LOADED,'This test requires a different evaluator'
rows=[]
for label in lock['cases']:
    q=requests[label];r=records[label]
    day=r['cutoff']
    statement=dict(version='treasury-register/1',profile=q['profile'],checkedOn=day,subjectSha256=t._subject(q['request']),
                   actionDate=r['actionDate'],ref='archive-check',state='matched',custodian='other-keeper',fileSha256=r['fileSha256'])
    payload=dict(op='receive',on=day,request=js(q),saved=js(r),statement=js(statement))
    try:
        out=lab.receive(payload)
    except t.TreasuryError as e:
        out=e.response()
    ok=(out.get('version')=='treasury-error/1' and out.get('error')==lock['expected']['error']
        and set(out)=={'version','error','message'})
    rows.append(dict(name=label,exact=ok,code=out.get('error'),handoff=out.get('handoff')))
report=dict(utc=datetime.now(timezone.utc).isoformat(),script=fingerprint(Path(__file__)),changedModules=sorted(k for k in prior if t._LOADED.get(k)!=prior[k]),
            current=t._LOADED,exact=[sum(q['exact'] for q in rows),len(rows)],cases=rows)
with (folder/'rollover-results.json').open('x') as f:json.dump(report,f,indent=2)
print(report['exact'],report['changedModules'])
