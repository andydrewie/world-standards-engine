"""Supplemental role-binding probes. Synthetic direct and indirect proposals, all manual answers renewed.
Only the native request constructor is used to create native scope digests. No evaluator is called.
"""
from copy import deepcopy as D
from datetime import datetime,timezone
from hashlib import sha256
import json,sys
from pathlib import Path
here=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root))
from wse import atlas
def js(data): return json.dumps(data,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':')).encode()
def h(data): return sha256(js(data)).hexdigest()
def load(rel): return json.loads((root/rel).read_text())
def put(path,data):
    with path.open('xb') as f:f.write(js(data)+b'\n')
seed=load('research/treasury/challenge/buyer-file.json')
assert h([seed])=='c740196b06c228504c33494d6e7d83fe54602e26fc9a34790f8cb0aa8d07b171'
packet=load('research/atlas/advance-reviewed.json')
directory=atlas.catalog()
def p(d):return d['dossiers'][0]['party']
def c(d):return d['dossiers'][0]['capital']
def new(payee='affiliate-39',provider='provider-03',guarantee=True):
    context=D(packet['context']);snap=context['advances'][0]
    snap.update(providerId=provider,beneficiaryId=payee,accountToken='vault-probe',instructionRef='instruction-probe')
    if not guarantee:snap['exposure'].update(guaranteeRef=None,claimedGuaranteeMinor=0)
    native=atlas.start(context,['wse-advance'],directory)
    for r in packet['records']:
        native=atlas.record(native,directory,key=r['key'],lane=r['lane'],state='yes',recorded=r['recorded'],ref='review-probe-'+r['lane']+'-'+r['key'],reviewer='review-probe',valid_through=r.get('validThrough'))
    req=dict(version=load('cases/route/advance.json')['version'],expectedWorkflow='advance',packet=native,expectedPacketSha256=h(native),cutoff='2026-12-14')
    d=dict(version='treasury-request/1',profile='line-7-treasury/1',request=req,dossiers=[D(seed)])
    party=p(d)
    if 'affiliate-39' in (provider,payee):
        party['ownership'].append(dict(party['ownership'][0],ref='file-affiliate-probe',partyId='affiliate-39',ownerIds=['owner-17']))
        for market in ['market-a','market-b']:
            party['restrictions'].append(dict(party['restrictions'][0],ref='review-affiliate-'+market,subjectId='affiliate-39',marketId=market))
    for group in ['accounts','contracts']:
        row=party[group][0]
        for k in ['beneficiaryId','providerId','instructionRef','accountToken']:row['terms'][k]=snap[k]
    party['accounts'][0]['holderId']=payee
    for row in party['providers']:row.update(beneficiaryId=payee,providerId=provider)
    if payee!='vendor-17':
        row=party['contracts'][0]
        row['collection']='agent'
        permit={k:D(row[k]) for k in ('recordedOn','validFrom','validThrough','withdrawnOn','terms','signerId')}
        party['mandates'].append(dict(permit,ref='mandate-probe',limitMinor=2500000,status='signed'))
    return d
P1,P2,P3,P4,P5=('party-'+s for s in ('ownership','restrictions','account','contract','provider'))
C7='capital-recovery'
cases=[]
def record(name,d,why,block=(),gap=(),group='policy',witness=()):
    d=D(d)
    digest=h(dict(profile=d['profile'],packet=d['request']['packet'],dossiers=d['dossiers']))
    d['register']=dict(state='matched',ref='independent-simulated-register',expectedSha256=digest)
    status='hold' if block else 'investigate' if gap else 'human-review'
    handoff='hold-proposal' if block else 'seek-evidence' if gap else 'human-review'
    expected=dict(handoff=handoff,status=status,blocking=sorted(block),open=sorted(gap),staleReasons=[],witness=sorted(witness))
    cases.append(dict(id=name,expectation=expected,rationale=why,group=group,inputSha256=h(d),input=d))
d=new()
record('a01-exact-authority',d,'The appointed affiliate and a matching authority at the exact amount satisfy P4.')
d=new();p(d)['mandates'][0]['terms']['instructionRef']='payment-v1'
record('a02-unbound-authority',d,'The only authority names a different instruction. A shared controller does not suffice.',gap=[P4])
d=new();p(d)['mandates'][0]['signerId']='delegate-19';c(d)['recovery']['supplierId']='vendor-17'
record('a03-independent-exclusions',d,'A different delegate and same-supplier backup each exclude the proposed route.',block=[P4,C7])
d=new();p(d)['mandates'][0]['signerId']=None;p(d)['mandates'][0]['limitMinor']=2499999
record('a04-unknown-signatory-excess',d,'A missing delegate does not cure a known one-cent excess.',block=[P4])
d=new();p(d)['mandates'].append(dict(D(p(d)['mandates'][0]),ref='withdraw-authority',status='revoked',validFrom='2026-12-18'))
record('a05-action-day-revocation',d,'An applicable revocation on the scheduled day overrides the other matching mandate.',block=[P4],witness=['withdraw-authority'])
d=new();p(d)['mandates'].append(dict(D(p(d)['mandates'][0]),ref='expired-revocation',status='revoked',validThrough='2026-12-17'))
record('a06-expired-revocation',d,'A revocation that expires the day before payment does not override surviving support under this policy.')
d=new();p(d)['mandates'].append(dict(D(p(d)['mandates'][0]),ref='supplemental-authority',limitMinor=2500001))
record('a07-compatible-limits',d,'Two independently sufficient signed amounts with the same delegate both authorize this exact collection.')
d=new();p(d)['accounts'][0]['holderId']='vendor-17';p(d)['contacts'][0]['supplierId']='affiliate-39'
record('a08-wrong-holder-wrong-contact',d,'A callback to the payee instead of the supplier cannot cure a known holder mismatch.',block=[P3])
d=new();p(d)['contacts'][0]['supplierId']='affiliate-39'
record('a09-payee-contact-substituted',d,'The payee is not the seller. The prior contact must belong to the seller.',gap=[P3])
d=new();c(d)['recovery']['supplierId']='affiliate-39'
record('a10-distinct-suppliers-shared-owner',d,'C7 tests the supplier and site identifiers only. Shared ownership of the backup and seller remains a separate business question.',group='trust')
d=new('vendor-17','affiliate-39')
record('a11-affiliate-as-provider',d,'The closed buyer roster admits the affiliate only as payee. It cannot establish a complete party and controller population in another role.',gap=[P1,P2],group='interpretation')
d=new('vendor-17','guarantor-08',False)
record('a12-guarantor-as-provider-without-guarantee',d,'The closed roster admits the guarantor only with the named undertaking. Its registration alone does not establish another role.',gap=[P1,P2],group='interpretation')
d=new('vendor-17','affiliate-39');p(d)['restrictions'][-1]['status']='restricted'
record('a13-unknown-role-known-restriction',d,'A known restriction still binds even if an unexpected role makes the ownership roster incomplete.',block=[P2],gap=[P1],group='interpretation')
d=new('vendor-17','provider-03',False);p(d)['restrictions'].append(dict(D(p(d)['restrictions'][0]),ref='irrelevant-owner',subjectId='owner-08',status='restricted'))
record('a14-no-guarantee-no-owner',d,'With no undertaking and the named provider, the guarantor owner is outside scope.')
d=new('vendor-17','provider-03',True);p(d)['restrictions'].append(dict(D(p(d)['restrictions'][0]),ref='involved-owner',subjectId='owner-08',status='restricted'))
record('a15-known-guarantor-owner',d,'Adding the named undertaking makes its owner relevant.',block=[P2],witness=['involved-owner'])
assert len({q['inputSha256'] for q in cases})==len(cases)==len({q['id'] for q in cases})
destination=here/'fixed';destination.mkdir()
for q in cases:put(destination/(q['id']+'.json'),q.pop('input'))
sources=['docs/TREASURY-CAPITAL.md','docs/TREASURY-PARTY.md','docs/standards/advance-policy.md','research/treasury/acceptance.md','research/treasury/challenge/buyer-file.json','research/atlas/advance-reviewed.json','cases/route/advance.json','wse/atlas.py','wse/atlas_advance.py']
lock={'freezeUTC':datetime.now(timezone.utc).isoformat(),'program':sha256(Path(__file__).read_bytes()).hexdigest(),'sources':{f:sha256((root/f).read_bytes()).hexdigest() for f in sources},'cases':cases}
put(here/'fixed.json',lock)
print(len(cases),sha256((here/'fixed.json').read_bytes()).hexdigest())
