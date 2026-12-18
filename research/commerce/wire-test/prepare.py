"""Targeted synthetic files and predeclared answers, independent of both evaluators."""
from hashlib import sha256
from copy import deepcopy
import json

DAY='2026-06-04'
OPEN='2026-05-28'
EFFECTIVE='2026-06-03'
ON='2026-05-27T12:00'
N=90_000_000
M=100_000_000
ROUTES={'R':'human-review','Q':'seek-evidence','H':'hold-proposal'}


def compact(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))


def bind(d):
    selected=dict(version='borrowing-file/1',event=DAY,amountMinor=d['amountMinor'],
                  clusters=sorted(d['clusters'],key=lambda i:i['id']),route=d['route'],title=d['title'])
    return sha256(compact(selected).encode()).hexdigest()


def proof(p,ident,field,state='yes',minute='10:00',access='review',known=DAY,happened=DAY):
    p['request']['draw']['evidence'].append(dict(id=ident,field=field,state=state,
                                                 happened=happened,known=known,access=access))
    if known==DAY:
        p['receipts'].append(dict(id=ident,minute=minute))


def assertion(p,ident,kind,value,minute='10:15',access='review',known=DAY):
    s=p['request']
    s['statements'].append(dict(id=ident,kind=kind,value=value,known=known,
                                access=access,binding=bind(s['draw'])))
    if known==DAY:
        p['receipts'].append(dict(id=ident,minute=minute))


def packet(amount=N,price=M,remaining=N,head=110000000,lesser=None,received=ON,opening=190000000,cut=M,
           notice=OPEN,effective=EFFECTIVE,seen='11:00',access='review',at='12:45',settlement=None):
    draw=dict(version='cluster-draw/1',amountMinor=amount,clusters=[dict(id='GPU',priceMinor=price)],
              title='credit-party',route='accepted',drawn=False,asOf=DAY,evidence=[])
    request=dict(version='borrowing-file/1',draw=draw,statements=[])
    ledger=dict(openingMinor=opening,cutMinor=cut,notice=notice,effective=effective,minute=seen,access=access)
    p=dict(version='lender-clock/1',at=at,request=request,register=ledger,receipts=[],settlement=settlement)
    for i,f in enumerate(['title','insurance-file','installation-certificate','testing-certificate','acceptance.GPU']):
        proof(p,'E'+str(i+1),f)
    for ident,kind,val in [('R','remaining',remaining),('L','headroom',head),('A','lesser',lesser),('T','received',received)]:
        if val is not None:
            assertion(p,ident,kind,val)
    return p


def wire(t='12:00',k='13:10',access='review'):
    return dict(wire=t,reported=k,access=access)


def make():
    cases=[]
    answers=[]
    def row(name,why,mark='',bal=N,left=15,known=False,body=None,**kw):
        p=packet(**kw) if body is None else body
        raw=p if type(p) is str else compact(p)
        cases.append(dict(id=name,why=why,request=raw))
        answer=None if not mark else dict(handoff=ROUTES[mark],settlementKnown=known,
                                         remainingByRegisterMinor=bal,minutesToDeadline=left)
        answers.append(dict(id=name,expected=answer))

    # Labels are entered explicitly. Noon and 1 pm are the assumed first irreversible actions.
    for series,action,clocks,left in [
        ('E','12:00',('11:59','12:00','12:01','13:09','13:10'),(61,60,59,-9,-10)),
        ('B','13:00',('12:59','13:00','13:01','13:09','13:10'),(1,0,-1,-9,-10))]:
        for pattern,tag,m,access,expected in [
            ('A','one minute earlier',clocks[0],'review','HHHHH'),
            ('B','same minute',clocks[1],'review','RHHHH'),
            ('C','one minute later',clocks[2],'review','RRHHH'),
            ('D','minute unavailable',None,'review','RRRRR'),
            ('P','inaccessible',clocks[0],'private','RRRRR')]:
            for j,at in enumerate(clocks):
                p=packet(at=at,settlement=wire(action))
                proof(p,'ALERT','coverage','no',minute=m,access=access)
                row(series+pattern+str(j),tag,expected[j],left=left[j],known=(j==4),body=p)

    # Independent arithmetic and chronology controls.
    row('F01','Entire smaller remainder','R')
    row('F02','Exact $1m request, price and line','R',M,amount=M,price=111111112,remaining=M,opening=200000000)
    row('F03','Price basis short one cent','H',M,amount=M,price=111111111,remaining=M,opening=200000000)
    row('F04','One cent above remainder despite enough price','H',amount=N+1,price=M+2,lesser=True)
    row('F05','One cent of smaller remainder unused without answer','Q',amount=N-1)
    row('F06','One cent unused and specific refusal','H',amount=N-1,lesser=False)
    row('F07','One cent unused with specific approval','R',amount=N-1,lesser=True)
    row('F08','Larger outstanding line, smaller approval','R',130000000,
        remaining=130000000,opening=230000000,lesser=True)
    row('F09','Independent internal limit short by one cent','H',head=N-1,lesser=True)
    row('F10','Late notice even with specific agreement','H',amount=N-1,lesser=True,received='2026-05-27T12:01')
    row('F11','Unconfirmed original signed request','Q',received=None)
    row('F12','Visible register cannot supply missing line evidence','Q',remaining=None)
    row('F13','Register independently below request with missing line statement','H',remaining=None,amount=N+1,price=M+2)
    row('F14','Mismatched but independently sufficient line','H',remaining=N+1,lesser=True)
    row('F15','Unconfirmed register','Q',None,seen=None)
    row('F16','Missing register preserves other price stop','H',None,seen=None,price=M-1)
    row('F17','Prior statement insufficient despite invisible register','H',None,seen='12:46',remaining=N-1)
    row('F18','Visible price proves a request only at exact registered amount','R',seen='12:45')
    row('F19','No reduction','R',opening=N,cut=0,notice=None,effective=None)
    row('F20','Valid $1.5m reduction','R',opening=240000000,cut=150000000)
    row('F21','Under minimum reduction','H',None,opening=140000000,cut=50000000)
    row('F22','Off-step reduction','H',None,opening=215000000,cut=125000000)
    row('F23','Cut exceeds entire line','H',None,opening=M-1)
    row('F24','May 29 leaves only two intervening weekdays','H',None,notice='2026-05-29')
    row('F25','Weekend notice despite earlier calendar days','H',None,notice='2026-05-30')
    row('F26','Reversed effective date','H',None,notice='2026-06-03',effective='2026-05-28')
    row('F27','Weekend effective date','H',None,effective='2026-05-31')
    row('F28','Equal dates','H',None,effective=OPEN)
    row('F29','Three intervening days with earlier dates','R',notice='2026-05-27',effective='2026-06-02')
    row('F30','Hidden invalid cut','Q',None,opening=215000000,cut=125000000,access='private')
    row('F31','Unseen noncompliant dates','Q',None,seen='12:46',notice='2026-05-29')
    row('F32','Entire commitment reduced to zero','H',0,opening=M,remaining=0)
    p=packet()
    p['request']['statements'][0]['value']=N-1
    p['request']['statements'][0]['binding']='b'*64
    row('F33','Misdirected line statement cannot create a mismatch','Q',body=p)
    p=packet(amount=N-1,lesser=True)
    p['request']['draw']['amountMinor']-=1
    row('F34','Changed request invalidates its old supporting statements','Q',body=p)
    p=packet(amount=N-1,lesser=True)
    assertion(p,'X','lesser',False,minute='12:45')
    row('F35','Timely visible withdrawal conflicts','H',body=p)
    p=packet(amount=N-1,lesser=True)
    assertion(p,'X','lesser',False,minute='12:46')
    row('F36','Future withdrawal not yet known','R',body=p)
    p=packet()
    proof(p,'SHADOW','coverage','no',access='private')
    row('F37','Private adverse assertion','R',body=p)
    p=packet()
    proof(p,'SHADOW','coverage','no',known='2026-07-01')
    row('F38','Known only in July','R',body=p)
    p=packet()
    proof(p,'PAST','coverage','no',known=EFFECTIVE,happened=EFFECTIVE)
    row('F39','Earlier-day adverse fact','H',body=p)
    p=packet()
    proof(p,'SHADOW','coverage','no',minute='12:46')
    row('F40','Later review invisible now','R',body=p)
    row('F41','Wire already sent but unreported','R',settlement=wire())
    row('F42','Different future wire','R',settlement=wire('12:59'))
    row('F43','Private wire even after report','R',settlement=wire('12:00','12:15','private'))
    row('F44','Report just reached the desk','R',known=True,settlement=wire('12:01','12:45'))
    row('F45','No observed wire after outer deadline','R',left=-60,at='14:00')
    row('F46','A reported late wire leaves proposal tests separate','R',left=-60,known=True,at='14:00',
        settlement=wire('13:01','13:30'))
    row('F47','Already confirmed report does not undo a prior stop','H',known=True,
        settlement=wire('12:00','12:01'),head=N-1)

    # Structurally invalid files. No changed answer about entitlement is invited.
    row('X01','Unpadded local minute',at='9:01')
    row('X02','Impossible minute',at='13:60')
    row('X03','UTC suffix on local clock',at='12:00Z')
    row('X04','Disclosure cannot precede wire',settlement=wire('12:45','12:44'))
    p=packet()
    p['request']['draw']['drawn']=True
    row('X05','Drawn file outside this exercise',body=p)
    p=packet()
    p['request']['draw']['asOf']='2026-06-05'
    row('X06','Post-event as-of outside this exercise',body=p)
    p=packet()
    p['receipts'].pop()
    row('X07','Missing receipt index row',body=p)
    p=packet()
    p['receipts'].append(deepcopy(p['receipts'][0]))
    row('X08','Duplicate receipt key',body=p)
    p=packet()
    p['receipts'].append(dict(id='NOFILE',minute='12:00'))
    row('X09','Missing underlying identifier',body=p)
    p=packet()
    p['receipts'][0]['minute']=False
    row('X10','Boolean receipt minute',body=p)
    row('X11','Integer time in private register',access='private',seen=1)
    row('X12','Boolean opening amount',opening=True)
    row('X13','Unknown field in request',body={**packet(),'authority':True})
    row('X14','Duplicate raw JSON field',body=compact(packet()).replace('"at":','"at":"12:01","at":'))
    return {'cases.jsonl':''.join(compact(x)+'\n' for x in cases),
            'key.jsonl':''.join(compact(x)+'\n' for x in answers)}
