"""Private DN-CW40 control book. Manually assigned answers. No worksheet imports."""
from copy import deepcopy
from pathlib import Path
import json

HOME = Path(__file__).resolve().parent
D, END = "2026-06-04", "2026-08-31"
LO, HI = "2026-03-31", "2026-12-31"
P = [("A",101), ("B",72), ("C",27)]
A, B, C = ["acceptance." + x for x in "ABC"]
I, S, T = "insurance-file", "installation-certificate", "testing-certificate"
U, V, W = "report", "completion", "rack"
M, K = "2026-07-06", "2026-08-03"
common = ["title", I, S]
ordinary = common + ["delivery","power","power-contract","coverage","independent-d"]
accepted = common + [T,A]
cases, key, pairs = {}, {}, []
HAND = dict(H='hold-proposal', Q='seek-evidence', R='human-review')

def mark(field, state='yes', day=D, known=None, access='review', eid=None):
    return dict(id=eid, field=field, state=state, happened=day, known=known or day, access=access)

def negative(field, *a, **kw):
    return mark(field,'no',*a, **kw)

def yes(field, *a, **kw):
    return mark(field,'yes',*a, **kw)

def basis(*, route='accepted', title='credit-party', amount=None, prices=P, skip=(),
          extra=(), asof=END, drawn=False, reverse=False):
    checked = accepted if route == 'accepted' else ordinary
    rows = [yes(f) for f in checked if f not in skip] + deepcopy(list(extra))
    for i, row in enumerate(rows):
        if row['id'] is None:
            row['id'] = 'J'+str(i+1)
    clusters = [dict(id=k,priceMinor=v) for k,v in prices]
    return dict(version='cluster-draw/1',asOf=asof,route=route,title=title,
                amountMinor=(90 if route=='accepted' else 180) if amount is None else amount,
                clusters=clusters[::-1] if reverse else clusters,
                drawn=drawn, evidence=rows[::-1] if reverse else rows)

def encode(value):
    return json.dumps(value, separators=(',',':'), ensure_ascii=True)

def decision(code='R',support=90,possible=180):
    return dict(handoff=HAND[code],supportedMinor=support,possibleMinor=possible)

def clock(label, delivered=None, known=None, lag=None):
    if label in ('timely','late'):
        assert delivered and known and isinstance(lag,bool)
    else:
        assert delivered is known is lag is None
    return dict(state=label, deliveredOn=delivered, knownOn=known, knownAfterDue=lag)

def timeline(*entries):
    names = [W] if len(entries)==1 else [U,V,W]
    assert len(names)==len(entries)
    out = []
    for field, entry in zip(names,entries):
        c = clock(entry) if isinstance(entry,str) else entry
        out.append(dict(id=field,dueOn=K if field==W else M,**c))
    return out

def score(code, rationale, event=None, later=None, follow=None, **kw):
    assert code not in cases and bool(follow)==kw.get('drawn',False)
    cases[code] = encode(basis(**kw))
    key[code] = dict(reason=rationale, original=event or decision(),
                     reconstructed=later or event or decision(),filings=follow or [])

def malformed(code, rationale, package):
    assert code not in cases
    cases[code] = package if isinstance(package,str) else encode(package)
    key[code] = dict(reason=rationale,malformed=True)

def pair(first,second,level):
    assert first in key and second in key
    pairs.append([first,second,level])

def o(code, rationale, first='R', second=None, **kw):
    score(code,rationale,decision(first,180),decision(second or first,180),route='ordinary',**kw)

def g(code, rationale, first='R', second=None, **kw):
    score(code,rationale,decision(first),decision(second or first),**kw)

# The basis 101 + 72 + 27 has hand-computed floors 90, 64, 24, 155, 115, 89 and 180.
g("A01","Exact single accepted share despite uncredited remainder.")
g("A02","One cent above accepted floor while other candidates remain possible.","Q",amount=91)
g("A03","Maximum upper amount requires more evidence.","Q",amount=180)
g("A04","One cent above possible purchases beats missing certificate.","H",amount=181,skip=(T,))
score("A05","Unaccepted residuals with verified refusals are worth zero.",decision('R',90,90),
      extra=[negative(B),negative(C)])
score("A06","Closed pool one cent short.",decision('H',90,90),amount=91,extra=[negative(B),negative(C)])
score("A07","The sum is floored once. Summing separate row floors loses a cent.",
      decision('R',155,155),amount=155,extra=[yes(B),negative(C)])
score("A08","Additional 27 is uncertain. A 156 request may still fit.",
      decision('Q',155),amount=156,extra=[yes(B)])
score("A09","Disputed nonessential share holds. Its price remains possible.",
      decision('H',90),extra=[yes(B),negative(B)])
score("A10","Disputed funded share and two confirmed refusals.",decision('H',0,90),
      extra=[negative(A),negative(B),negative(C)])
score("A11","An empty file has an upper bound, no supported amount.",decision('Q',0),skip=accepted)
score("A12","Only confirmed refusal defeats even one cent.",decision('H',0,0),amount=1,
      skip=(A,),extra=[negative(A),negative(B),negative(C)])
score("A13","B and C together leave a one-cent gap and A is unresolved.",
      decision('Q',89),skip=(A,),extra=[yes(B),yes(C)])
score("A14","Unknown share alone does not obstruct a smaller pool.",
      decision('R',89),amount=89,skip=(A,),extra=[yes(B),yes(C)])
score("A15","Confirmed exclusion of A lowers the possible share to 89.",
      decision('H',89,89),skip=(A,),extra=[negative(A),yes(B),yes(C)])
score("A16","Double confirmation never funds a cluster twice.",
      decision('Q'),amount=91,extra=[yes(A),yes(A,LO)])
score("A17","One cent remains unfundable at a 90 percent component.",
      decision('H',0,0),prices=[('A',1)],amount=1)
score("A18","Two one-cent purchases together cross the cent floor.",
      decision('R',1,1),prices=[('A',1),('B',1)],amount=1,extra=[yes(B)])
score("A19","Maximum request exceeds a single maximum price component.",
      decision('H',900000000000,900000000000),prices=[('A',10**12)],amount=10**12)
big=[("A",10**12)]+[('N'+str(i).zfill(19),10**12) for i in range(1,12)]
bulk=[yes("acceptance."+x,LO) for x,v in big[1:]] + [yes(T) for _ in range(144)]
score("A20","Twelve maximum prices, 160 unique evidence records, 20-character identifiers.",
      decision('R',10800000000000,10800000000000),prices=big,amount=10**12,extra=bulk)
score("A21","Exact floor for a large price ending in 9.",
      decision('R',899999999999,899999999999),prices=[('A',999999999999)],amount=899999999999)
score("A22","Cluster and evidence identifiers occupy independent namespaces.",
      decision(),extra=[yes(T,eid='A')])
score("A23","All supported even while a shared condition is refuted.",
      decision('H',180),extra=[yes(B),yes(C),negative(I)])
score("A24","A refusal by itself changes only the upper bound.",decision('R',90,115),
      extra=[negative(B)])

o("G01","Ordinary complete at exact margin.")
o("G02","Ordinary purchase margin exceeded.","H",amount=181)
o("G03","Ordinary route ignores contested acceptance, wrong-route certificate and inapplicable lien.",
  extra=[yes(A),negative(A),negative(T),negative("lien")])
g("G04","Accepted route ignores ordinary controls and inapplicable lien.",
  extra=[negative(f) for f in ordinary[3:]+["lien"]]+[yes("delivery")])
g("G05","Tax holder has no corresponding priority proof.","Q",title="tax-holder")
g("G06","Tax holder and corresponding priority evidence.",title="tax-holder",extra=[yes("lien")])
o("G07","Third-party title conflict defeats ordinary route.","H",title="tax-holder",
  extra=[yes("lien"),negative("lien")])
o("G08","Ordinary tax holder missing priority proof.","Q",title="tax-holder")
o("G09","Credit-party title must itself be evidenced.","Q",skip=("title",),extra=[yes("lien")])
g("G10","Written acceptance and testing never repair adverse title.","H",skip=("title",),
  extra=[negative("title"),yes("lien"),yes("rack")])
g("G11","Insurance obligation survives the selected route.","Q",skip=(I,))
o("G12","Installation certificate disputed while ordinary delivery remains unconfirmed.","H",
  skip=("delivery",),extra=[negative(S)])
g("G13","Written acceptance cannot replace the testing certificate.","Q",skip=(T,))
g("G14","Verified adverse testing beats missing insurance.","H",skip=(T,I),extra=[negative(T)])
g("G15","No installation certificate despite complete acceptance of requested share.","Q",skip=(S,))
for i,f in enumerate(ordinary[3:],16):
    o('G'+str(i),'Ordinary route still requires '+f+'.','Q',skip=(f,),extra=[yes(T),yes(A)])
o("G21","Failure of the separate ordinary condition beats unestablished power.","H",
   skip=("power","independent-d"), extra=[negative("independent-d")])
o("G22","No ordinary support. Purchase-side bounds still use the selected prices.","Q",skip=ordinary)
o("G23","Ordinary coverage cannot stand in for insurance.","Q",skip=(I,))
o("G24","Ordinary route ignores filing disagreement for an undrawn file.",
  extra=[yes(W),negative(W),yes(U),negative(U)])

NEXT='2026-06-05'
JUL='2026-07-01'
M0='2026-07-04'
M1='2026-07-05'
M2='2026-07-07'
K1='2026-08-02'
K2='2026-08-04'
score("T01","A late-known June 4 confirmation fills the gap.",decision('Q',0),decision(),
      skip=(A,),extra=[yes(A,D,NEXT)],asof=NEXT)
score("T02","Known one day beyond cutoff still unavailable.",decision('Q',0),
      skip=(A,),extra=[yes(A,D,NEXT)],asof=D)
pair("T01","T02","cutoff")
score("T03","Next-day event cannot repair June 4 acceptance.",decision('Q',0),
      skip=(A,),extra=[yes(A,NEXT)])
score("T04","Acceptance disagreement revealed after initial referral.",decision(),decision('H',0),
      extra=[negative(A,LO,END)])
score("T05","First refusal known late closes the insufficient upper pool.",
      decision('Q',90),decision('H',90,90),amount=91,extra=[negative(B,D,NEXT),negative(C,LO,END)])
score("T06","Later confirmation never erases a preexisting denial.",decision('H',0,0),decision('H',0,90),
      skip=(A,),amount=1,extra=[negative(A),negative(B),negative(C),yes(A,LO,NEXT)])
g("T07","Available only after booking. Title becomes disputed.","R","H",extra=[negative("title",LO,JUL)])
o("T08","Late-known coverage proof cures only the desk information gap.","Q","R",
  skip=("coverage",),extra=[yes("coverage",LO,END)])
g("T09","Tax holder correspondence adverse at selected cutoff.","Q","H",
  title="tax-holder",extra=[negative("lien",D,NEXT)],asof=NEXT)
o("T10","Power denial happened after the event. Insurance known after the cutoff.",
  extra=[negative("power",NEXT),negative(I,LO,HI)])
for i,status in enumerate(["yes","no"],11):
    g("T"+str(i),"Private condition state blinded.","Q",skip=(I,),extra=[
        mark(I,status,"2026-04-19","2026-05-11","private","ZPRIVX04")])
pair("T11","T12","private")
for i,status in enumerate(["yes","no"],13):
    score("T"+str(i),"Delayed condition state blinded.",decision('Q',0),skip=(A,),
          extra=[mark(A,status,"2026-05-13","2026-09-19","review","ZLATERX05")])
pair("T13","T14","future")
g("T15","Review authorized. Private opposing claim is invisible.",
  extra=[negative(A,access="private",eid="ZPRIVX04")])
g("T16","Unconditional denial followed by later positive on a different day stays disputed.",
  "H",extra=[negative(T,LO),yes(T)])
o("T17","Earlier adverse power on an otherwise clean ordinary file becomes visible.","R","H",
  extra=[negative("power",LO,NEXT)])
for i,reverse in enumerate([False,True],18):
    score("T"+str(i),"Fixed decisions after reversing all evidence and candidates.",
      decision('Q',90,115),decision('H',115,115),amount=115,
      extra=[negative(B),yes(C,D,JUL),negative(S,LO,END)], reverse=reverse)
pair("T18","T19","ordering")

def f(name, rationale, asof, expected, *, event='R', late=None, **kw):
    g(name,rationale,event,late,asof=asof,drawn=True,follow=timeline(*expected),**kw)

def timely(d,k=None,lag=False):
    return clock('timely',d,k or d,lag)

def late(d,k=None):
    return clock('late',d,k or d,True)

p,d,z,x = 'pending','due','overdue','conflict'
for i,(date,r,c,k) in enumerate([(D,p,p,p),(M0,p,p,p),(M1,p,p,p),(M,d,d,p),
                                  (M2,z,z,p),(K1,z,z,p),(K,z,z,d),(K2,z,z,z)],1):
    f('F'+str(i).zfill(2),'No confirmed deliveries at this cutoff.',date,[r,c,k])
f('F09','Inclusive deadline deliveries and earlier event-day rack evidence.',M,
  [timely(M),timely(M),timely(D)],extra=[yes(U,M),yes(V,M),yes(W,D)])
f('F10','Three timely deliveries. Delay learning of two until after deadline.',END,
  [timely(M0,M2,True),timely(M1,M),timely(K,K2,True)],
  extra=[yes(U,M0,M2),yes(V,M1,M),yes(W,K,K2)])
f('F11','Each delivery objectively late.',END,[late(M2),late(K,END),late(K2)],
  extra=[yes(U,M2),yes(V,K,END),yes(W,K2)])
f('F12','Late-known event absent before it reaches the desk.',M,[d,d,p],
  extra=[yes(U,M,M2),yes(V,M1,M2),yes(W,K)])
f('F13','Negative dates are neither delivered documents nor evidence of default.',K,
  [z,z,d],extra=[negative(U,M),negative(V,M2),negative(W,K)])
f('F14','Only opposition on the same event date counts as a filing conflict.',K2,
  [timely(M),late(M2),timely(K)],extra=[negative(U,M1),yes(U,M),negative(U,M2),
    yes(V,M2),negative(V,M),yes(W,K),negative(W,K2)])
f('F15','Contested day invalidates inference despite another clean delivery.',END,
  [x,x,x],extra=[yes(U,M),yes(U,M2),negative(U,M2),yes(V,D),negative(V,D),yes(V,M),
    yes(W,K),negative(W,K,END),yes(W,D)])
f('F16','Adverse confirmation known tomorrow. Same-day conflict remains out of view.',M,[timely(M),d,p],
  extra=[yes(U,M),negative(U,M,M2)])
f('F17','Conflict known on cutoff.',M2,[x,z,p],extra=[yes(U,M),negative(U,M,M2)])
order=[yes(U,M2),yes(U,M1,END),yes(U,M1,K),yes(U,M1,K2),yes(V,M,M2),yes(V,M,M),
       negative(V,M0),yes(W,K2,K2),yes(W,K,END),yes(W,K1,END)]
for j,reverse in enumerate([False,True],18):
    f('F'+str(j),'Earliest confirmed event, then first knowledge for that event.',END,
      [timely(M1,K,True),timely(M),timely(K1,END,True)],extra=order,reverse=reverse)
pair("F18","F19","ordering")
for j,state in enumerate(["yes","no"],20):
    f('F'+str(j),'Private filing is invisible when same-day refutation is public.',END,
      [z,timely(M),z],extra=[negative(U,M),mark(U,state,M,M,'private','ZPRIVX04'),yes(V,M)])
pair('F20','F21','private')
for j,state in enumerate(["yes","no"],22):
    f('F'+str(j),'Future knowledge cannot alter a filing.',K,
      [z,z,d],extra=[mark(W,state,K,"2026-09-19",'review','ZLATERX05')])
pair('F22','F23','future')
f('F24','Follow-up remains live even though the initial review must hold.',D,
  [timely(D),p,x],event='H',extra=[negative(T),yes(U),yes(W),negative(W)])
f('F25','Independent missing certificate resolves as follow-up worsens.',M2,
  [z,late(M2),p],event='Q',late='R',skip=(T,),extra=[yes(T,D,M2),yes(V,M2)])
o("F26","Ordinary drawing triggers only the rack return.",drawn=True,asof=K,
  follow=timeline('due'),extra=[yes(U),negative(U),yes(V,M2)])
o("F27","Ordinary drawing may have a late rack return.","H",drawn=True,asof=K2,
  follow=timeline(late(K2)),extra=[negative(I),yes(W,K2)])
o("F28","Ordinary filing on Saturday is timely.",drawn=True,asof=K,
  follow=timeline(timely("2026-08-01",K)),extra=[yes(W,"2026-08-01",K)])
g("F29","Stipulated nonoccurrence suppresses every accepted follow-up.",
  extra=[yes(U,D),negative(U,D),yes(W,K),yes(V,M2)])
f("F30","Desk first learns on due date.",M,[timely(D,M),timely(M1,M),timely(D,M)],
  extra=[yes(U,D,M),yes(V,M1,M),yes(W,D,M)])
f("F31","Mixed: visible disagreement leaves the other two deadlines intact.",K,[x,late(M2),d],
  extra=[yes(U,D),negative(U,D, K),yes(V,M2),negative(W,K)])
f("F32","On day 60 a privately contested day remains timely.",K,[z,z,timely(K)],
  extra=[yes(W,K),negative(W,K,access='private',eid='ZPRIVX04')])

# Each malformed case has one intentional invalidity unless identified as a diagnostic pair.
badnum=0
def reject(why, change, source=None):
    global badnum
    badnum+=1
    q = basis() if source is None else deepcopy(source)
    change(q)
    malformed('M'+str(badnum).zfill(2),why,q)

for name,value in [('version','cluster-draw/2'),('asOf','2026-06-03'),('asOf','2026-09-01'),
                   ('asOf','20260604'),('asOf','2026-06-31'),('asOf',None),
                   ('route','Accepted'),('title','third-party'),('drawn',0),('drawn',1),
                   ('drawn','false'),('amountMinor',True),('amountMinor',0),('amountMinor',-1),
                   ('amountMinor',10**12+1),('amountMinor',90.0),('amountMinor','90'),
                   ('clusters',[]),('clusters',{}),('evidence',{}),('unexpected',False),
                   ('route',[]),('title',{}),('version',None)]:
    reject('Invalid '+name+' value or shape.',lambda q:q.update({name:value}))
for name in basis():
    reject('Missing required key '+name+'.',lambda q:q.pop(name))
for name,value in [('id','A'),('id','C-1'),('id',''),('id','1X'),('id','ß'),
                   ('id','B\n'),('id','Ａ'),('id','B'*21),('id',False),
                   ('priceMinor',0),('priceMinor',True),('priceMinor',10**12+1),
                   ('priceMinor',1.5),('priceMinor',-1),('extra',1)]:
    reject('Invalid second cluster '+name+'.',lambda q:q['clusters'][1].update({name:value}))
reject('Missing price.',lambda q:q['clusters'][0].pop('priceMinor'))
reject('Cluster row is not an object.',lambda q:q['clusters'].append(None))
reject('Too many cluster IDs.',lambda q:q['clusters'].append(dict(id='NEW',priceMinor=1)),basis(prices=big))
reject('Too many evidence rows.',lambda q:q['evidence'].append(yes(T,eid='NEW')),basis(prices=big,extra=bulk))
for name,value in [('id','J1'),('id','b'),('id','J\n'),('id','Ω'),('id','Z'*21),
                   ('id',None),('field','acceptance.Z'),('field','acceptance.'),('field','approval'),
                   ('field',{}),('state','pending'),('state',False),('state',[]),
                   ('known','2026-06-03'),('known','2027-01-01'),('known','2026-08-32'),
                   ('known','2026-6-4'),('known',20260604),('happened','2026-03-30'),
                   ('happened','2026-02-29'),('happened','2026-W22-4'),('access','public'),
                   ('access',True),('access',{}),('source',None)]:
    reject('Invalid evidence '+name+'.',lambda q:q['evidence'][1].update({name:value}))
for name in mark(T):
    reject('Missing evidence '+name+'.',lambda q:q['evidence'][0].pop(name))
reject('Evidence row is not an object.',lambda q:q['evidence'].append(3))
for field in [U,V,W]:
    reject('Pre-draw '+field+' delivery prohibited even when undrawn.',
           lambda q:q['evidence'].append(negative(field,'2026-06-03',eid='PRE')))
for i,state in enumerate(['yes','no'],1):
    q=basis(extra=[mark('acceptance.Z',state,'2026-04-19','2026-05-11','private','ZPRIVX04')])
    malformed('X0'+str(i),'Malformed hidden row must fail without echoing its contents.',q)
pair("X01","X02","error")
q=encode(basis())
for j,(old,new) in enumerate([
        ('"drawn":false','"drawn":false,"drawn":false'),
        ('"priceMinor":101','"priceMinor":12,"priceMinor":101'),
        ('"state":"yes"','"state":"no","st\\u0061te":"yes"'),
        ('"amountMinor":90','"amountMinor":NaN'),
        ('"amountMinor":90','"amountMinor":9e1')],3):
    assert old in q
    malformed('X0'+str(j),'Duplicate decoded key or non-integer JSON number.',q.replace(old,new,1))
for j,raw in enumerate(['[]','null',q+' {}',q[:-1]],8):
    malformed('X'+str(j).zfill(2),'Incorrect JSON root, trailing object or incomplete JSON.',raw)

if __name__ == '__main__':
    for fn,obj in [('cases',cases),('answers',key),('pairs',pairs)]:
        with (HOME/(fn+'.json')).open('w',encoding='utf-8') as sink:
            json.dump(obj,sink,indent=1,ensure_ascii=True)
            sink.write('\n')
    print(len(cases),'files;',len(pairs),'pairs')
