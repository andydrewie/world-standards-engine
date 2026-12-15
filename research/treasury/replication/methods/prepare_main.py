"""Synthetic tests fixed without importing the evaluator. All terms and people are invented."""
from copy import deepcopy as D
from datetime import datetime,timezone
from hashlib import sha256
import json,sys
from pathlib import Path

here=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
def js(data): return json.dumps(data,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':')).encode()
def h(data): return sha256(js(data)).hexdigest()
def load(rel): return json.loads((root/rel).read_text())
def day(d): return f'2026-12-{d:02d}'
def put(path,data):
    with path.open('xb') as f:f.write(js(data)+b'\n')
seed=load('research/treasury/challenge/buyer-file.json')
assert h([seed])=='c740196b06c228504c33494d6e7d83fe54602e26fc9a34790f8cb0aa8d07b171'
packet=load('research/atlas/advance-reviewed.json')
request=dict(version=load('cases/route/advance.json')['version'],expectedWorkflow='advance',packet=packet,expectedPacketSha256=h(packet),cutoff=day(14))
def new(on=14):
    q=D(request);q['cutoff']=day(on)
    return dict(version='treasury-request/1',profile='line-7-treasury/1',request=q,dossiers=[D(seed)])
def filehash(d):
    return h(dict(profile=d['profile'],packet=d['request']['packet'],dossiers=d['dossiers']))
def reg(d): return dict(state='matched',ref='simulated-current-copy',expectedSha256=filehash(d))
def p(d):return d['dossiers'][-1]['party']
def c(d):return d['dossiers'][-1]['capital']
def nextfile(d,on):
    last=d['dossiers'][-1]
    row=dict(D(last),recordedOn=day(on),reason='reconciliation',reviewer='reviewer-next',ref='log-'+str(on),previousSha256=h(last))
    d['dossiers'].append(row);d['request']['cutoff']=day(on)
    return row
def add(d,group,**edits):
    records=p(d)[group]
    records.append(dict(D(records[0]),ref='another-'+group,**edits))
    return records[-1]
def replace(d,group,**edits):
    c(d)[group].update(ref='next-'+group+str(len(d['dossiers'])),recordedOn=d['dossiers'][-1]['recordedOn'],**edits)
def grant(d):
    prov=p(d)['providers'][0];prov['status']='exception'
    waiver=dict(ref='grant-1',recordedOn=day(14),validFrom=day(14),validThrough=day(18),withdrawnOn=None,terms=D(p(d)['accounts'][0]['terms']),providerRef=prov['ref'],marketId=prov['marketId'],status='granted',limitMinor=2500000)
    p(d)['exceptions']=[waiver];return waiver
P1,P2,P3,P4,P5=('party-'+s for s in ('ownership','restrictions','account','contract','provider'))
C1,C2,C3,C4,C5,C6,C7=('capital-'+s for s in ('intent','liquidity','stress','delegation','independence','concentration','recovery'))
cases=[]
def record(name,d,why,*,block=(),gap=(),stale=(),reject=False,group='policy',witness=(),variant=None):
    d=D(d);d.setdefault('register',reg(d))
    status='hold' if block else 'investigate' if gap else 'human-review'
    handoff='reject' if reject else 'reassess' if stale else 'hold-proposal' if block else 'seek-evidence' if gap else 'human-review'
    expected={'handoff':handoff}
    if not reject: expected.update(status=status,blocking=sorted(block),open=sorted(gap),staleReasons=sorted(stale),witness=sorted(witness))
    if variant:expected['acceptable']=variant
    cases.append(dict(id=name,expectation=expected,rationale=why,group=group,inputSha256=h(d),input=d))

# Every valid case has 12 supported original A findings. Every undeclared P/C finding must stay supported.
d=new(16);p(d)['accounts'][0].update(validFrom=day(16),validThrough=day(18));c(d)['cash'].update(validFrom=day(16),validThrough=day(18))
record('v01-inclusive',d,'P3 and C2-C3 cover the cutoff and action inclusively.')
d=new(16);p(d)['accounts'][0].update(validFrom=day(17));c(d)['cash']['validFrom']=day(17)
record('v02-effective-tomorrow',d,'No current basis for the account or balances even though the positive records cover payment.',gap=[P3,C2,C3])
d=new(16);p(d)['accounts'][0].update(validFrom=day(17),status='denied');c(d)['cash'].update(validFrom=day(17),availableMinor=0)
record('v03-asymmetric-policies',d,'P3 counts a known payment-date denial. C2 and C3 require an effective balance at both dates.',block=[P3],gap=[C2,C3])
d=new(16);p(d)['accounts'][0].update(validThrough=day(17),status='denied');c(d)['cash'].update(validThrough=day(17),availableMinor=0)
record('v04-lapsed-negatives',d,'An expired item cannot support or veto this payment.',gap=[P3,C2,C3])
d=new();add(d,'contracts',discharge='none',validFrom=day(18))
record('v05-due-day-adverse',d,'A known second contract leaving the debt outstanding becomes effective exactly at payment.',block=[P4],witness=['another-contracts'])
d=new();add(d,'contracts',discharge='none',validFrom=day(19))
record('v06-next-day-adverse',d,'The debt clause applies only after payment. Keep the live covering contract.')
d=new();add(d,'contracts',discharge='none',validThrough=day(17));p(d)['contracts'][0]['validFrom']=day(18)
record('v07-disjoint-spans',d,'Separate coverage at review and action cannot be stitched into one valid contract.',gap=[P4])
d=new();p(d)['contacts'][0]['validFrom']=day(14)
record('v08-contact-starts-on-event',d,'A previously recorded contact whose validity starts on instruction day does not predate it.',gap=[P3])
d=new();p(d)['contacts'][0]['validFrom']=day(13);p(d)['contacts'][0]['validThrough']=day(18)
record('v09-contact-one-day-prior',d,'Earlier recording and preceding-day validity suffice through payment.')
d=new();nextfile(d,15);add(d,'contacts',recordedOn=day(15),validFrom=day(15))
record('v10-confirming-directory-copy',d,'The same contact already had a covering pre-instruction listing. A second identical affirmation does not unlist the original.',group='interpretation')
d=new();nextfile(d,15);add(d,'contacts',recordedOn=day(15),validFrom=day(15),status='revoked')
record('v11-directory-revocation',d,'A revocation applying on payment day independently vetoes use of the previously listed contact.',block=[P3],witness=['another-contacts'])
d=new();nextfile(d,15);e=add(d,'accounts',status='denied',recordedOn=day(15));e['terms']['contractRef']='contract-elsewhere'
record('b01-wrong-contract-denial',d,'A denial addressing another contract is irrelevant to this exact instruction.')
d=new();nextfile(d,15);e=add(d,'accounts',status='denied',recordedOn=day(15));e['terms']['snapshotOn']=day(15)
record('b02-wrong-version-denial',d,'A later-dated putative instruction is outside the exact current terms.')
d=new();add(d,'contacts',supplierId='affiliate-39',status='revoked')
record('b03-revocation-other-supplier',d,'A contact revocation for a different seller cannot veto the bound callback.')
d=new();add(d,'restrictions',status='restricted',subjectId='owner-08',marketId='market-b');p(d)['ownership']=[r for r in p(d)['ownership'] if r['partyId']!='guarantor-08']
record('b04-missing-guarantor-chain',d,'The fixed roster still identifies a restricted guarantor owner despite missing ownership evidence.',block=[P2],gap=[P1],witness=['another-restrictions'])
d=new();add(d,'restrictions',status='restricted',subjectId='affiliate-39',marketId='market-a')
record('b05-shared-owner-distinct-entities',d,'A restriction on the uninvolved affiliate does not automatically bind the seller through its shared owner.')
d=new();r=grant(d);r['terms']['accountToken']='vault-elsewhere';add(d,'providers',status='denied',providerId='other-provider')
record('b06-wrong-waiver-different-denial',d,'Neither another account grant nor a refusal by another provider resolves this exception.',gap=[P5])
d=new();r=grant(d);add(d,'exceptions',status='denied',validFrom=day(18))
record('b07-conflicting-grants',d,'The same provider, market and instruction have a known denial that takes effect on payment day.',block=[P5],witness=['another-exceptions'])
d=new();r=grant(d);add(d,'exceptions',status='denied',marketId='market-b')
record('b08-other-market-waiver',d,'The other market has ordinary service permission. An unrelated waiver decision cannot override the matched grant.')
d=new();p(d)['accounts'][0]['requesterId']=None;c(d)['delegation'].update(maker=None,checker='manager-3')
record('x01-partial-roles',d,'Unknown request and preparer IDs cannot cure the checker ceiling.',block=[C4],gap=[P3,C5])
d=new();p(d)['accounts'][0]['holderId']='affiliate-39';c(d)['intent']['purpose']='discount';c(d)['supply']['shareBps']=6001
record('x02-independent-vetoes',d,'Account holder, purpose and allocation are independently decisive.',block=[P3,C1,C6])
d=new();c(d)['intent'].update(owner='sales-director',appetite=None);c(d)['recovery']['qualified']=False;p(d)['accounts'][0]['status']='conflict'
record('x03-partial-mandate',d,'Missing risk values leave dependent comparisons open. Wrong owner and failed qualification still bind.',block=[C1,C7],gap=[C2,C3,C6,P3])
d=new();c(d)['intent']['appetite']='guarded';c(d)['supply'].update(shareBps=4500,stockDays=9);p(d)['contracts'][0]['signerId']=None
record('x04-exact-policy-intersection',d,'All three guarded limits are met at equality. Direct payment has no delegated collection signer requirement.')
d=new();c(d)['cash']['availableMinor']=5499999;c(d)['operating']['state']='missing'
record('x05-absent-schedule-bound',d,'Nonnegative outflows can only worsen a known one-cent immediate deficit. Both C2 and the C3 upper bound fail.',block=[C2,C3])
d=new();c(d)['cash']['availableMinor']=5499999;c(d)['operating'].update(committedMinor=None,stressMinor=None)
record('x06-empty-schedule-bound',d,'The upper bound is unchanged if both expense amounts are explicitly unknown.',block=[C2,C3])
d=new();c(d)['cash']['availableMinor']=5500000;c(d)['operating']['state']='withdrawn'
record('x07-absent-schedule-on-floor',d,'When the present balance equals the floor a withdrawn schedule leaves stress unresolved.',gap=[C3])
d=new();c(d)['supply'].update(shareBps=6001,stockDays=None);c(d)['recovery']['supplierId']='vendor-17';p(d)['providers'][0]['status']='conflict'
record('x08-outage-independent-failure',d,'An unknown stock duration does not prevent a same-supplier determination or suppress concentration.',block=[C6,C7],gap=[P5])
d=new();c(d)['supply'].update(site=None);c(d)['recovery']['restoreDays']=11
record('x09-missing-site-known-outage',d,'The known uncovered gap is excessive even without confirming site independence.',block=[C7])
d=new();c(d)['intent'].update(owner=None);c(d)['recovery']['operationsRef']='other-sites';c(d)['recovery']['tested']=False
record('x10-irrelevant-drill-failure',d,'A failed drill for a different site network cannot establish a failure here.',gap=[C1,C7])
d=new();c(d)['cash']['availableMinor']=0;nextfile(d,15);replace(d,'cash',state='conflict');nextfile(d,16);replace(d,'cash',availableMinor=15000000,state='current')
record('m01-reconciled-cash',d,'A fresh complete and current cash statement resolves a disputed statement while preserving both earlier files.')
d['request']['cutoff']=day(15)
record('m02-disputed-as-of',d,'The intermediate view may not use a subsequent cash correction.',gap=[C2,C3],stale=['later-buyer-review'])
d['request']['cutoff']=day(14)
record('m03-original-as-of',d,'Original cash shortfall remains a dated hold while the current handoff is reassessment.',block=[C2,C3],stale=['later-buyer-review'])
d=new();nextfile(d,15);replace(d,'cash',availableMinor=0);nextfile(d,16);replace(d,'cash',availableMinor=15000000);c(d)['cash']['ref']=seed['capital']['cash']['ref']
record('m04-recycled-capital-reference',d,'A return to the prior balance still requires a new independent reference.',reject=True)
d=new();nextfile(d,15);replace(d,'cash',availableMinor=0);c(d)['cash']['recordedOn']=day(14)
record('m05-backdated-capital-change',d,'A capital replacement cannot have the prior statement date.',reject=True)
d=new();nextfile(d,15);replace(d,'cash',availableMinor=0);c(d)['cash']['recordedOn']=day(16)
record('m06-knowledge-after-dossier',d,'A replacement is invalid if it claims a record from after its own publication date.',reject=True)
d=new();nextfile(d,15);c(d)['delegation']['checker']='manager-3';c(d)['delegation']['recordedOn']=day(15)
record('m07-unreferenced-delegation',d,'A silently changed checker cannot reuse the prior reference.',reject=True)
d=new();d['register']=reg(d);nextfile(d,15);replace(d,'cash',availableMinor=0)
record('r01-old-register-new-deficit',d,'An old register comparison cannot authenticate the new file. Preserve the dated cash deficit.',block=[C2,C3],stale=['file-mismatch'])
d=new();c(d)['cash']['availableMinor']=0;d['register']=reg(d);nextfile(d,15);replace(d,'cash',availableMinor=15000000)
record('r02-old-register-favorable',d,'A favorable update still needs a current register comparison.',stale=['file-mismatch'])
d=new();grant(d);d['register']=dict(reg(d),state='unknown');d['request']['cutoff']=day(17)
record('r03-unconfirmed-register',d,'An unchanged digest cannot turn an unconfirmed register into current support.',stale=['register-unknown'])
d=new();grant(d);d['register']=dict(reg(d),state='newer');d['request']['cutoff']=day(17)
record('r04-newer-register',d,'An explicit newer declaration controls even on an unchanged file.',stale=['register-newer'])
d=new();grant(d);d['register']=reg(d);d['request']['cutoff']=day(17)
record('r05-undated-claim-reused',d,'The model only receives a present assertion about the same file. It cannot identify an old matched assertion reused at a later cutoff.',group='trust')
d=new();grant(d);d['register']=reg(d);d['request']['cutoff']=day(17);d['register']['checkedOn']=day(14)
record('r06-unsupported-dated-declaration',d,'Version 1 has no field recording when the register was actually checked.',reject=True,group='trust')
for idx,(section,group,key,value) in enumerate([('party','accounts','verifierId','undefined'),('party','accounts','requesterId','nan'),('party','accounts','verifierId','unspecified'),('capital','recovery','supplierId','unspecified'),('capital','recovery','site','nan')],1):
    d=new()
    if section=='party':p(d)[group][0][key]=value
    else:c(d)[group][key]=value
    record('i0'+str(idx)+'-placeholder-'+key,d,'An explicit placeholder rejected by the native identity contract cannot demonstrate a separate named person, supplier or site. Reject the file or open only the affected finding.',reject=True,group='integrity',variant={'handoff':'seek-evidence','open':[P3 if section=='party' else C7]})
d=new();p(d)['accounts'][0]['requesterId']='controller-2'
record('i06-requester-checker-collision',d,'The account requester equals the assigned checker. A12 independently calls for someone else to review. The buyer must decide whether the two roles use the same ID space.',group='interpretation',gap=[C5])
d=new();p(d)['accounts'][0]['verifierId']='controller-2'
record('i07-verifier-checker-same',d,'A separate verifier may also check. Neither role matches the requester or the preparer.',group='interpretation')
d=new();p(d)['contacts']=[];nextfile(d,15);p(d)['contacts']=[D(seed['party']['contacts'][0])]
record('i08-late-prior-directory',d,'A prior directory entry can be produced late. Its claimed original recording date is not independently verified.',group='trust')
d['request']['cutoff']=day(14)
record('i09-earlier-directory-gap',d,'Even a late copy showing prior listing must never rewrite the old view.',gap=[P3],stale=['later-buyer-review'])
assert len({q['inputSha256'] for q in cases})==len(cases)==len({q['id'] for q in cases})
destination=here/'fixed'
destination.mkdir()
for q in cases: put(destination/(q['id']+'.json'),q.pop('input'))
source_paths=['docs/TREASURY-CAPITAL.md','docs/TREASURY-PARTY.md','docs/standards/advance-policy.md','research/treasury/acceptance.md','research/treasury/challenge/buyer-file.json','research/atlas/advance-reviewed.json','cases/route/advance.json','wse/atlas.py']
lock={'freezeUTC':datetime.now(timezone.utc).isoformat(),'program':sha256(Path(__file__).read_bytes()).hexdigest(),'sources':{f:sha256((root/f).read_bytes()).hexdigest() for f in source_paths},'cases':cases}
put(here/'fixed.json',lock)
print(len(cases),sha256((here/'fixed.json').read_bytes()).hexdigest())
