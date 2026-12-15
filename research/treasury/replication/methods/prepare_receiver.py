"""Build independent synthetic transfer expectations. This script never imports an evaluator."""
from copy import deepcopy as copy
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
import json,gzip,sys
here=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
def encoded(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(',',':')).encode()
def h(v):return sha256(encoded(v)).hexdigest()
def day(n):return f'2026-12-{n:02d}'
def write(name,b):
    with (here/name).open('xb') as f:f.write(b)
source='cases/treasury/limit.json'
limit=json.loads((root/source).read_bytes())
inputs={}
def snapshot(label,cutoff=16,history=1,mod=None):
    q=copy(limit)
    r=q['request']
    r['cutoff']=day(cutoff)
    r['packet']['context']['advances']=r['packet']['context']['advances'][:history]
    if mod:mod(q)
    r['expectedPacketSha256']=h(r['packet'])
    q['register']['expectedSha256']=h(dict(profile=q['profile'],packet=r['packet'],dossiers=q['dossiers']))
    inputs[label]=q
def mixed(q):
    f=q['dossiers'][0]
    f['party']['accounts'][0]['status']='denied'
    f['party']['contracts'][0]['discharge']='conflict'
    f['capital']['cash']['availableMinor']=0
    f['capital']['delegation']['checker']='manager-3'
    f['capital']['recovery']['qualified']=False
snapshot('ready');snapshot('due',18);snapshot('late',19);snapshot('limit',16,3);snapshot('early',14,3)
snapshot('mixed',mod=mixed)
snapshot('gap',mod=lambda q:q['dossiers'][0]['party'].update(accounts=[]))
snapshot('absent',mod=lambda q:q.update(dossiers=[]))
snapshot('unknown',mod=lambda q:q['register'].update(state='unknown'))
snapshot('newer',mod=lambda q:q['register'].update(state='newer'))
snapshot('comparison',mod=lambda q:q['request'].update(previous=day(14)))
snapshot('reviewer',mod=lambda q:q['request']['packet']['records'][0].update(reviewer='keeper-4'))
snapshot('reconciled',mod=lambda q:q['dossiers'][0].update(reason='documented-restatement'))
inputs['mismatch']=copy(inputs['ready']);inputs['mismatch']['register']['expectedSha256']='2'*64
assert inputs['limit']==limit
def record(label):
    q=inputs[label]
    ctx=q['request']['packet']['context']
    return dict(version='treasury-register/1',profile=q['profile'],checkedOn=q['request']['cutoff'],
                subjectSha256=h({k:ctx[k] for k in ('proposal','entity','site','period','actionDate')}),
                actionDate=ctx['actionDate'],ref='transfer-reg-15',state='matched',custodian='keeper-4',
                fileSha256=h(dict(profile=q['profile'],packet=q['request']['packet'],dossiers=q['dossiers'])))
ready,ask,hold,redo,invalid='human-review','seek-evidence','hold-proposal','reassess','reject'
tests=[]
def add(name,which,want,why,*,on=None,stmt='normal',edits=None,issues='',saved=None,change=None,kind='contract',error=None,process=False):
    item=record(which) if stmt=='normal' else None if stmt in ('none','null-file') else record(stmt)
    if edits:item.update(edits)
    tests.append(dict(id=name,request=which,saved=saved or which,editSaved=change,on=on or inputs[which]['request']['cutoff'],
                      statement=item,statementNullFile=stmt=='null-file',category=kind,why=why,
                      expected=dict(handoff=want,reasons=sorted(issues.split()),error=error),subprocess=process))
add('r01','ready',ready,'Same day, proposal, revision, policy, payment and a separate declared reviewer.',process=True)
add('r02','gap',ask,'A matching dated statement cannot supply the missing callback.',process=True)
add('r03','mixed',hold,'Current adverse evidence wins over a separate gap. Retain all five vetoes and the open contract.',process=True)
add('r04','absent',ask,'An absent dossier remains a distinct buyer-file gap.')
add('r05','due',ready,'Payment day itself is within the review window.')
add('r06','late',redo,'The payment day has already passed. Keep just one past-action reason.',issues='past-action')
add('r07','ready',redo,'A later statement cannot renew an earlier favorable result.',on=day(17),edits={'checkedOn':day(17)},issues='different-review-day',process=True)
add('r08','ready',redo,'A current statement at a cutoff earlier than the saved result cannot support that saved result.',on=day(15),edits={'checkedOn':day(15)},issues='different-review-day')
add('r09','ready',redo,'Keeping the older statement on a later day gives two distinct stale reasons.',on=day(17),issues='different-review-day different-statement-day')
add('r10','ready',redo,'Future statement even if still before payment.',edits={'checkedOn':day(18)},issues='different-statement-day')
add('r11','mixed',redo,'No statement on a date after payment. Preserve the prior barriers.',on=day(19),stmt='none',issues='different-review-day no-independent-statement past-action')
add('r12','ready',redo,'An absent statement with a favorable register simulation never suffices.',stmt='none',issues='no-independent-statement',process=True)
add('r13','early',redo,'A file version including later changes must not permit a referral on an earlier day.',issues='later-in-file')
add('r14','unknown',redo,'An explicit unresolved marker on the request survives a fresh statement.',issues='register-unknown')
add('r15','newer',redo,'A conflicting changed-file marker must survive a fresh statement.',issues='register-newer')
add('r16','mismatch',redo,'A mismatched in-file declaration survives a matching external statement.',issues='file-mismatch')
add('r17','ready',redo,'The requested amount and beneficiary are different in this other same-day statement.',stmt='limit',issues='different-revision')
add('r18','limit',redo,'A stale statement for the lower amount cannot remove a known gross hold.',stmt='ready',issues='different-revision')
add('r19','ready',redo,'A different dossier reason alone changes the revision.',stmt='reconciled',issues='different-revision')
add('r20','ready',redo,'Independent problems with date, proposal, policy and custodian must all remain visible.',on=day(19),edits={'profile':'line-8-treasury/1','actionDate':day(17),'state':'newer','subjectSha256':'0'*64,'custodian':'reviewer-2'},issues='different-review-day past-action different-statement-day different-buyer-policy different-proposal different-action-date statement-newer reviewer-is-custodian')
add('r21','reviewer',redo,'A native assertion author is also the custodian, even though the dossier reviewer differs.',issues='reviewer-is-custodian')
add('r22','gap',redo,'Unknown statement and the missing callback remain separate.',edits={'state':'unknown'},issues='statement-unknown')
add('r23','comparison',ready,'A different comparison start alone does not change the register revision. A new exact saved record is used.',stmt='ready')
add('r24','ready',invalid,'The prior comparison view was transferred with the wrong request, despite the same file digest.',saved='comparison',error='receipt',process=True)
add('r25','limit',invalid,'A favorable transfer for the first amount was paired with the later request.',saved='ready',error='receipt')
add('r26','ready',invalid,'A different but also favorable dossier was paired with this request.',saved='reconciled',error='receipt')
add('r27','ready',invalid,'A copied receipt has an approval flag from an unrelated worksheet.',change='nested-right',error='receipt')
add('r28','mixed',invalid,'The transferred summary omits its first follow-up even though the finding remains.',change='drop-followup',error='receipt')
add('r29','limit',invalid,'The saved gross finding retains the identifier but links to a different simulation field.',change='gross-link',error='receipt')
add('r30','ready',invalid,'The saved execution receipt describes a different buyer module.',change='module',error='receipt')
add('r31','ready',invalid,'Unsupported version of the supplied external register.',edits={'version':'treasury-register/2'})
add('r32','ready',invalid,'The comparison day must exist.',on='2026-02-29')
add('r33','ready',invalid,'An impossible proposed date is malformed even if the expected outcome is otherwise stale.',edits={'actionDate':'2026-11-31','state':'newer'})
add('r34','ready',invalid,'A present JSON file containing only null is not a register object. Distinguish a malformed supplied document from no document.',stmt='null-file',kind='document',process=True)
add('r35','ready',invalid,'The buyer checks explicitly treat na as a placeholder. A missing custodian is insufficient to establish separate custody.',edits={'custodian':'na'},kind='integrity',process=True)
add('r36','ready',invalid,'A standard unknown placeholder is not an independent identity.',edits={'custodian':'unknown'})
add('r37','ready',ready,'The custodian is also the transaction maker. The statement only tests review authors. Appointment and channel must be independently established.',edits={'custodian':'maker-02'},kind='trust')
add('r38','ready',ready,'Replacing only the statement reference with another well-formed token cannot be independently authenticated here.',edits={'ref':'alternate-file-owner-record'},kind='trust')
add('r39','ready',ready,'A different well-formed custodian declaration is not externally authenticated by the matching digest.',edits={'custodian':'keeper-5'},kind='trust')
add('r40','ready',invalid,'An inconsistent saved result and absent statement still require rejecting the failed reproduction.',stmt='none',saved='mixed',error='receipt')
assert len(tests)==len(set(r['id'] for r in tests))
cases=encoded(inputs)
write('requests.json.gz',gzip.compress(cases,compresslevel=9,mtime=0))
manifest={'frozen':datetime.now(timezone.utc).isoformat(),'requestFingerprints':{k:h(v) for k,v in inputs.items()},
          'builderSha256':sha256(Path(__file__).read_bytes()).hexdigest(),'sourceHashes':{k:sha256((root/k).read_bytes()).hexdigest() for k in (source,'research/treasury/hardening.md','docs/treasury-v1.json')},
          'cases':tests}
write('expected.json',json.dumps(manifest,ensure_ascii=False,sort_keys=True,indent=2).encode()+b'\n')
print('Frozen',len(tests),sha256((here/'expected.json').read_bytes()).hexdigest())
