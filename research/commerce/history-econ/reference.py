"""Closed synthetic register. Run from this directory. Only the Python standard library."""
from pathlib import Path
from collections import Counter, namedtuple
import csv, hashlib, json

Event = namedtuple("Event", "ticket known effective subject kind ref cents payee account proof")
Review = namedtuple("Review", "id day through subject request claimed payee account reports")
Result = namedtuple("Result", "face used headroom notices changes payee verified account code")

def inputs():
    for line in Path("design.sha256").read_text().splitlines():
        digest, file = line.split()
        if hashlib.sha256(Path(file).read_bytes()).hexdigest() != digest:
            raise ValueError("Predeclared input drift: " + file)
    def rows(name):
        with open(name + ".csv", newline="") as f:
            for row in list(csv.reader(f))[1:]:
                yield [int(i) if i.isdigit() else i for i in row]
    events = [Event(*r) for r in rows('event')]
    rows_with_labels = list(rows('cases'))
    cases = [Review(*r[:9]) for r in rows_with_labels]
    labels = {r[0]:r[9] for r in rows_with_labels}
    if len(labels)!=len(cases):
        raise ValueError("Bad case ID")
    return events,cases,labels

def valid(condition):
    if not condition:
        raise ValueError("Invalid bounded register")

def replay(events,r):
    """Per-identity ledgers. No credit from proposed reviews, only register events."""
    subjects = {}
    proofs = set()
    day = 0
    try:
        valid(0 < r.through <= len(events) and 1 <= r.day <= 30)
        valid(r.request > 0 and r.claimed >= 0 and r.reports in (0,1))
        for i,e in enumerate(events[:r.through],1):
            valid(e.ticket==i and day<=e.known<=r.day and 1<=e.effective<=e.known)
            valid(e.proof and e.proof not in proofs)
            proofs.add(e.proof)
            day=e.known
            money=e.kind in ('OPEN','DRAW','RESTORE','CORRECT','MEMO')
            valid((0<e.cents<=5000000) if money else (e.cents==0))
            valid((0<e.ref<i) if e.kind in ('RESTORE','CORRECT','CLEAR','CALL','CANCEL') else (e.ref==0))
            pair=(e.payee,e.account)
            if e.kind in ('OPEN','CALL','CHANGE','CANCEL'):
                valid('-' not in pair)
            elif e.kind in ('NOTICE','RIGHT','CLEAR'):
                valid(e.payee!='-' and e.account=='-')
            else:
                valid(pair==('-','-'))
            if e.kind=='OPEN':
                valid(e.subject not in subjects and e.cents==5_000_000)
                subjects[e.subject]=dict(face=e.cents, used=0, payee=e.payee, bank=pair,
                    draws={}, claims={}, changes={}, adverse=False, peak=0)
                continue
            s=subjects[e.subject]
            if e.kind=='DRAW':
                s["draws"][i]=e.cents
                s["used"]+=e.cents
            elif e.kind=='MEMO':
                s["used"]+=e.cents
            elif e.kind in ('RESTORE','CORRECT'):
                valid(s['draws'][e.ref]>=e.cents)
                s['draws'][e.ref]-=e.cents
                s['used']-=e.cents
            elif e.kind=='NOTICE':
                s['claims'][i]=e.payee
            elif e.kind=='CLEAR':
                valid(s['claims'].pop(e.ref)==e.payee)
            elif e.kind=='CHANGE':
                s['changes'][i]=pair
            elif e.kind in ('CALL','CANCEL'):
                valid(s['changes'].pop(e.ref)==pair)
                if e.kind=='CALL':
                    s['bank']=pair
            elif e.kind=='RIGHT':
                s['payee']=e.payee
            else:
                raise ValueError()
            s['adverse'] |= bool(s['claims'] or s['changes'])
            s['peak']=max(s['peak'],s['used'])
        s=subjects[r.subject]
        headroom=s['face']-s['used']
        n,c=len(s["claims"]),len(s["changes"])
        checks=(r.claimed!=s['used'],r.request>headroom,n,c,r.payee!=s['payee'],
                (r.payee,r.account)!=s['bank'],r.reports and not(n or c))
        code="".join(k for k,b in zip('BLNCPAD',checks) if b) or 'OK'
        return Result(s["face"],s["used"],headroom,n,c,s["payee"],*s["bank"],code),s
    except (ValueError,KeyError):
        return Result(*([None]*8),'STOP'),None

def comparisons(events,cases,labels):
    methods={k:{"miss":[],"excess":[]} for k in ["current","two","permanent","replay"]}
    detailed=[]
    prior={}
    sticky=set()
    for r in cases:
        state,s = replay(events,r)
        if s is None:
            raise ValueError("Unexpected invalid register " + r.id)
        p=prior.get(r.subject,r)
        if r.reports:
            sticky.add(r.subject)
        ok={
            "current": not r.reports and r.request+r.claimed<=s["face"],
            "two": not(r.reports or p.reports) and r.request+max(r.claimed,p.claimed)<=s["face"]
                    and (p.payee,p.account)==(r.payee,r.account),
            "permanent": state.code=='OK' and not s["adverse"] and r.subject not in sticky
                       and r.request+s["peak"]<=s["face"],
            "replay": state.code=='OK'}
        for method,v in ok.items():
            if v!=(labels[r.id]=='OK'):
                methods[method]['miss' if v else 'excess'].append(r.id)
        prior[r.subject]=r
        detailed.append(dict(id=r.id,expected=labels[r.id],**state._asdict(),**ok))
    return dict(methods=methods,events=dict(Counter(e.kind for e in events)),reviews=len(cases),
                ok=sum(v=='OK' for v in labels.values()),label_errors=[x['id'] for x in detailed if x['expected']!=x['code']]),detailed

def probes(events,cases):
    """One targeted substitution at a time. The final two remove trust assumptions."""
    case={r.id:r for r in cases}
    def change(i,**kw):
        return events[:i-1]+[events[i-1]._replace(**kw)]+events[i:]
    yield "short",events[:6],case["C3"],"STOP"
    yield "backdate",change(12,known=10),case["A6"],"STOP"
    yield "cross_subject",change(9,subject="B02.I8"),case["A5"],"STOP"
    yield "over_return",change(9,cents=1_500_002),case["A5"],"STOP"
    yield "same_draw_twice",events[:14]+[events[13]._replace(ticket=15,proof="BOOK015")],case["A7"]._replace(through=15),"STOP"
    yield "wrong_claimant",change(11,payee="BANKV"),case["C4"],"STOP"
    yield "second_release",change(15,ref=6,payee="BANKU"),case["C5"],"STOP"
    yield "wrong_route",change(18,account="V2"),case["C7"],"STOP"
    yield "duplicate_proof",change(14,proof="BOOK012"),case["A7"],"STOP"
    yield "later_correction_ignored",change(14,cents=1),case["A6"],"BL"
    yield "missing_feed_and_count",events[:20],case["B6"]._replace(through=20),"OK"
    yield "false_clear",change(6,payee="BANKV")[:6]+[events[6]._replace(kind='CLEAR',ref=6,proof='LEGAL007')],case["C3"],"OK"

if __name__=="__main__":
    a,b,c=inputs()
    summary,rows=comparisons(a,b,c)
    print(json.dumps(summary,indent=2))
    for name,es,r,want in probes(a,b):
        print(name,r.id,want,replay(es,r)[0].code)
