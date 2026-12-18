"""Synthetic packets and manual labels. No import of either service evaluator."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import gzip
import json

HERE=Path(__file__).resolve().parent
P=json.loads(gzip.decompress((HERE/'principal.json.gz').read_bytes()))
TOPICS={'r':'rights','s':'service','d':'device'}
ROUTES={'H':'hold-proposal','Q':'seek-evidence','A':'reassess','R':'human-review'}
STATES={'S':'supported','O':'open','B':'block','C':'conflict'}
ALL='1234567'


def raw(v):
    return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':'))


def fingerprint(v):
    return sha256(raw(v).encode()).hexdigest()


def scope(p):
    m=p['roles']['merchant']
    f=sorted((x for x in p['roles']['fields'] if x['known']<=m['asOf']),key=lambda x:x['id'])
    return dict(version='principal-file/1',terms=m['proposal'],entities=m['entities'],regulatory=m['regulatory'],
                actionDate=m['actionDate'],fields=f,allocation=p['allocation'])


def sign(x):
    return fingerprint(dict(mandate=x['mandate'],context=scope(x['principal'])))


def day(i):
    return f'2026-12-{2+int(i):02}'


def form(principal=None,**terms):
    m=dict(pool='S-LICE',user='customer',operator='operator',site='CAMPUS-2',agreement='STUDY-9',
           start=day(1),end=day(7))
    return dict(version='service-file/1',principal=deepcopy(P if principal is None else principal),
                mandate={**m,**terms},attestations=[])


def row(x,kind,who='V',interval='',finding='confirmed',**edits):
    m=x['mandate']
    role='operator' if who=='O' else 'reviewer'
    ident='ev'+str(len(x['attestations'])+1)
    start,stop=(day(interval[0]),day(interval[-1])) if interval else (m['start'],m['end'])
    entry=dict(id=ident,binding=sign(x),topic=TOPICS[kind],role=role,
               issuer=m['operator'] if who=='O' else 'examiner-'+kind,
               roots=['basis-'+kind+who],known='2026-12-10',expires='2026-12-15',
               access='review',finding=finding,through=stop,**{'from':start})
    entry.update(edits)
    x['attestations'].append(entry)
    return entry


def both(x,k,interval='',**kw):
    for i in ('O','V'):
        row(x,k,i,interval,**kw)


def confirmed(topics='rs',**terms):
    x=form(**terms)
    for k in topics:
        both(x,k)
    return x


def rebind_principal(p):
    for op in p['opinions']:
        op['binding']=fingerprint(scope(p))


def make():
    if fingerprint(scope(P))!='a32c2c6dc437db1a4747352a18d655c0d484a97a59bb65309fc9786e5900f3dd':
        raise ValueError('old principal changed')
    cases=[]
    keys=[]
    def add(id_,why,x,label='',r='S',s='S',before='R',aligned=True):
        cases.append(dict(id=id_,why=why,request=x if type(x) is str else raw(x)))
        def topic(mask):
            # A digit denotes a missing day, counting December 3 as day 1. '*' denotes the whole week.
            missing=ALL if mask[1:]=='*' else mask[1:]
            return dict(state=STATES[mask[0]],missingDays=[day(i) for i in missing] if aligned else None)
        target=None if not label else dict(handoff=ROUTES[label],prior=ROUTES[before],aligned=aligned,
                                            rights=topic(r),service=topic(s))
        keys.append(dict(id=id_,expected=target))

    # Joint and separate access to the two families. Always the same confirmed operator record.
    worlds=[('0','neither','S','S','QQQR'),('1','idle outside right','B*','S','QHQH'),
            ('2','unentitled service','S','B*','QQHH'),('3','both issues','B*','B*','QHHH')]
    for w,name,r,s,labels in worlds:
        for col,access in enumerate(('','r','s','rs')):
            x=form()
            for k,state in [('r',r),('s',s)]:
                row(x,k,'O')
                row(x,k,finding='confirmed' if state=='S' else 'exception',
                    access='review' if k in access else 'private')
            add('W'+w+str(col),name+' / reviewers '+(access or 'none'),x,labels[col],
                r if 'r' in access else 'O*',s if 's' in access else 'O*')
    clean=confirmed()
    add('I01','All confirmations, clean stipulated history',clean,'R')
    add('I02','Same visible record, hidden idle grant omitted by every source',clean,'R')
    x=confirmed()
    row(x,'r',finding='exception',access='private',id='SHADOW-EX',roots=['SHADOW-ROOT'])
    add('I03','Private adverse record',x,'R')
    x=confirmed()
    row(x,'s',finding='exception',known='2026-12-15',id='SHADOW-LATER')
    add('I04','Future contrary record',x,'R')
    x=confirmed()
    row(x,'d',finding='exception')
    add('I05','Device observation cannot prove an outside customer',x,'R')
    add('I06','Both device opinions and no commercial evidence',confirmed('d'),'Q','O*','O*')
    x=confirmed('s')
    both(x,'d')
    add('I07','Service proof plus equipment leaves the grant open',x,'Q','O*')
    add('I08','Rights alone leave actual service open',confirmed('r'),'Q','S','O*')
    add('I09','No assertions',form(),'Q','O*','O*')

    # Per-day pairing, several independent sources, and overlap of issuer roots.
    x=confirmed('s')
    row(x,'r','O','13'); row(x,'r','O','47')
    row(x,'r','V','12'); row(x,'r','V','37',issuer='review-two')
    add('P01','Staggered records cover the whole interval',x,'R')
    x=confirmed('s')
    for i in ('12','45','7'):
        row(x,'r','O',i)
    row(x,'r')
    add('P02','Two separated holes in operator history',x,'Q','O36')
    x=confirmed('r')
    row(x,'s','O','16'); row(x,'s','V','27')
    add('P03','Union covers all, joint proof misses endpoints',x,'Q','S','O17')
    x=confirmed('r')
    row(x,'s','O'); row(x,'s','V','13',roots=['basis-sO'])
    row(x,'s','V','47',issuer='later',roots=['independent'])
    add('P04','Shared lineage only for the first interval',x,'Q','S','O123')
    row(x,'s','V','12',issuer='earlier')
    add('P05','Alternate report repairs only part of shared interval',x,'Q','S','O3')
    row(x,'s','V','3',issuer='another')
    add('P06','The last independent pair closes the gap',x,'R')
    x['attestations'].reverse()
    add('P07','Source order does not select a privileged report',x,'R')
    x=confirmed()
    x['attestations'][1]['roots']=['operator']
    add('P08','Reviewer relies on operator issuer identifier',x,'Q','O*')
    x=confirmed()
    x['attestations'][0]['roots']=['examiner-r']
    add('P09','Operator relies on reviewer identifier',x,'Q','O*')
    x=confirmed()
    x['attestations'][3]['roots']=['alias','basis-sO']
    row(x,'s','V',issuer='opinion-copy',roots=['basis-sO'])
    add('P10','Repeated copies of a shared source',x,'Q','S','O*')
    x=confirmed()
    x['attestations'][1]['issuer']='operator'
    add('P11','Operator cannot be the reviewer',x,'Q','O*')
    x=confirmed()
    x['attestations'][2]['issuer']='other-operator'
    add('P12','Wrong operator',x,'Q','S','O*')
    x=confirmed('s')
    row(x,'r','V'); row(x,'r','V',issuer='third-review')
    add('P13','Two reviewer reports without operator',x,'Q','O*')
    x=confirmed('s')
    row(x,'r','O'); row(x,'r','V',finding='unknown')
    add('P14','Unknown assertion cannot corroborate',x,'Q','O*')
    x=confirmed()
    row(x,'s',finding='unknown')
    add('P15','Independent pair coexists with an unknown report',x,'R')
    x=confirmed('s')
    row(x,'r','O','13',roots=['U']); row(x,'r','O','47',roots=['V'])
    row(x,'r','V','17',roots=['U']); row(x,'r','V','17',roots=['V'])
    add('P16','Rotating pairs suffice although no single pair covers all days',x,'R')

    # Exceptions and conflicts. Positive evidence on a subinterval cannot place a counterexample.
    x=confirmed()
    row(x,'r','O','24','exception')
    add('E01','Operator reports a dormant outside right over three days',x,'H','C')
    x=confirmed('s')
    both(x,'r','13'); both(x,'r','57')
    row(x,'r','V','35','exception')
    add('E02','One uncovered interior day in objection interval',x,'H','B4')
    row(x,'r','O','1','exception')
    add('E03','Another fully corroborated point conflicts',x,'H','C4')
    x=confirmed('r')
    both(x,'s','12'); both(x,'s','45')
    row(x,'s','V','45','exception')
    add('E04','Fully paired objected subinterval with other holes',x,'H','S','C367')
    x=confirmed('r')
    row(x,'s','V','4','exception')
    add('E05','Reviewer alone can stop an outside service',x,'H','S','B*')
    x=confirmed()
    row(x,'s','V','23','exception',expires=day(4))
    add('E06','Expired exception first known after end of reliance',x,'H','S','C')
    x=confirmed()
    row(x,'s','O','23','exception',expires=day(2))
    add('E07','Expiration during coverage cannot silently clear objection',x,'H','S','C')
    x=confirmed()
    row(x,'r','V','1','exception',issuer='operator')
    row(x,'s','O','1','exception',issuer='wrong-operator')
    add('E08','Unattributable objections do not establish adverse findings',x,'R')
    x=confirmed()
    row(x,'r','V','24','exception',known=day(4))
    add('E09','Objection issued on the last covered day',x,'R')
    x=confirmed()
    row(x,'r','V','24','exception',known='2026-12-14')
    add('E10','Issue at knowledge boundary',x,'H','C')
    x=confirmed()
    row(x,'r','V',finding='exception',binding='d'*64)
    add('E11','A different subject cannot stop this pool',x,'R')
    x=confirmed()
    row(x,'r','V',finding='exception',**{'from':'2026-10-01'})
    row(x,'s','O',finding='exception',through='2026-12-10',known='2026-12-11')
    add('E12','Long left overlap and right overlap cannot locate an exception',x,'R')
    x=confirmed('s')
    row(x,'r','O','24','exception')
    add('E13','Operator alone reports exception in incomplete file',x,'H','B*')
    x=confirmed('s')
    row(x,'r','V','14','exception')
    both(x,'r','12'); both(x,'r','34')
    add('E14','Contiguous pairs jointly contradict the entire exception interval',x,'H','C')

    # Calendar and scoped binding.
    for i,changes in enumerate(({'known':day(7)},{'known':day(6)},{'known':'2026-12-15'},
                                {'expires':'2026-12-14'},{'binding':'a'*64},{'from':'2026-12-02'},
                                {'through':'2026-12-10','known':'2026-12-11'},{'access':'private'}),1):
        x=confirmed()
        x['attestations'][1].update(changes)
        add(f'T{i:02}','Unusable confirmation '+','.join(changes),x,'Q','O*')
    x=confirmed()
    x['attestations'][1]['known']='2026-12-14'
    add('T09','Confirmation issued at cutoff and valid through action',x,'R')
    x=confirmed()
    x['mandate']['pool']='different-pool'
    add('T10','New pool with otherwise identical allocation',x,'Q','O*','O*')
    x=confirmed()
    x['principal']['allocation']['shareBps']=3999
    rebind_principal(x['principal'])
    add('T11','New allocation reviewed by counsel but old service assertions',x,'Q','O*','O*')
    x=confirmed()
    x['attestations'][1]['roots']=[f'family-{n}' for n in range(8)]
    add('T12','Eight independent declared roots allowed',x,'R')
    x=confirmed(start='2026-12-09')
    add('T13','One-day mandate',x,'R')
    p=deepcopy(P)
    p['allocation']['periodFrom']='2026-11-01'
    rebind_principal(p)
    x=form(principal=p,start='2026-11-13',end='2026-12-13')
    for k in 'rs': both(x,k,known='2026-12-14')
    add('T14','Thirty-one calendar days across months',x,'R')

    for i,edits in enumerate(({'operator':'someone-else'},{'user':'owner'},{'site':'ANOTHER'},
                              {'agreement':'NEW'},{'start':'2026-11-30'},{'end':'2026-12-14'},
                              {'end':'2026-12-15'}),1):
        x=confirmed(**edits)
        row(x,'r','O','1','exception')
        add(f'M{i:02}','Inapplicable mandate '+','.join(edits),x,'Q','O','O',aligned=False)

    # Existing principal procedure. Scope intentionally excludes professional judgments.
    x=confirmed()
    x['principal']['opinions'][0]['finding']='covered'
    add('U01','Contrary upstream counsel survives paired confirmations',x,'H',before='H')
    x=confirmed()
    x['principal']['opinions'].pop()
    add('U02','Open independent principal question',x,'Q',before='Q')
    row(x,'s','V','13','exception')
    add('U03','Service objection outweighs open professional question',x,'H','S','C','Q')
    x=confirmed()
    x['principal']['roles']['reviews'].pop()
    add('U04','Required role opinion absent',x,'Q',before='Q')
    row(x,'r','O','6','exception')
    add('U05','Adverse grant outweighs missing prior role review',x,'H','C','S','Q')
    x=confirmed()
    x['principal']['roles']['reviews'][0]['result']='stop'
    add('U06','Underlying role review hold cannot be cleared',x,'H',before='H')
    x=confirmed()
    x['principal']['opinions'][0]['finding']='covered'
    x['mandate']['user']='owner'
    add('U07','Upstream stop survives misalignment',x,'H','O','O','H',False)
    x=confirmed('s')
    x['principal']['roles']['merchant']['asOf']='2026-12-16'
    add('U08','Retrospective with missing rights',x,'A','O*','S','A')
    row(x,'r','O','1','exception')
    add('U09','Retrospective adverse exception',x,'H','B*','S','A')
    x=confirmed()
    x['principal']['roles']['fields'].reverse()
    add('U10','Field order alone does not invalidate the subject',x,'R')
    x=confirmed()
    x['principal']['opinions'][0]['finding']='uncertain'
    add('U11','Uncertain opinion does not invalidate paired history',x,'Q',before='Q')

    # Structural negatives are separate from temporal insufficiency.
    x=confirmed()
    for _ in range(124): row(x,'d',finding='unknown')
    add('V01','Maximum permitted row count',x,'R')
    row(x,'d',finding='unknown')
    add('X01','One row over limit',x)
    x=confirmed()
    x['attestations'].append(deepcopy(x['attestations'][0]))
    add('X02','Duplicate identity',x)
    for i,edits in enumerate(({'roots':[]},{'roots':['A','A']},{'roots':['A'+str(j) for j in range(9)]},
                              {'topic':'usage'},{'binding':'F'*64},{'through':day(1),'from':day(2)},
                              {'access':'public'},{'expires':'2026-02-29'},{'id':'bad token'},
                              {'issuer':'bad issuer','access':'private'},{'extra':True},
                              {'role':'principal'},{'finding':'cancelled'}),3):
        x=confirmed()
        x['attestations'][0].update(edits)
        add(f'X{i:02}','Malformed '+','.join(edits),x)
    add('X16','Reversed mandate',form(start=day(7),end=day(1)))
    add('X17','Thirty-two-day mandate',form(start='2026-11-08',end='2026-12-09'))
    x=form()
    del x['mandate']['pool']
    add('X18','Incomplete mandate fields',x)
    add('X19','Repeated object key',raw(form()).replace('"pool":','"pool":"a","pool":'))
    return {'cases.jsonl':''.join(raw(x)+'\n' for x in cases),
            'key.jsonl':''.join(raw(x)+'\n' for x in keys)}
