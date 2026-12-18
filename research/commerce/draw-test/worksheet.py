"""Standalone conventional worksheet: read cases only and produce an auditable TSV."""
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path
import csv
import json
import re

HOME = Path(__file__).resolve().parent
DAY = date(2026,6,4)
ORDINARY = ('delivery','power','power-contract','coverage','independent-d')
SHARED = ('title','insurance-file','installation-certificate')
ACCEPTED = ('testing-certificate',)
FOLLOW = dict(report=30,completion=30,rack=60)
GATES = SHARED + ('lien',) + ORDINARY + ACCEPTED

class Rejected(ValueError):
    pass

def need(truth, condition):
    if not truth:
        raise Rejected(condition)

def keys(row, fields):
    need(type(row) is dict and set(row)==set(fields.split()),'object fields')

def allowed(s, pool):
    need(type(s) is str and s in pool,'vocabulary')

def identifier(s,book):
    need(type(s) is str and re.fullmatch(r'[A-Z][A-Z0-9]{0,19}',s)
         and s not in book,'unique ID')
    book.add(s)

def usd(x):
    need(type(x) is int and 1<=x<=1_000_000_000_000,'positive integer minor units')

def sheetdate(value,first,last):
    need(type(value) is str and re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}',value),'ISO day')
    t = date.fromisoformat(value)
    need(first <= t <= last,'date range')
    return t

def no_duplicate(pairs):
    obj=dict(pairs)
    need(len(obj)==len(pairs),'duplicate key')
    return obj

def bad_number(_):
    raise Rejected('nonfinite number')

def validate(raw):
    q = json.loads(raw,object_pairs_hook=no_duplicate,parse_constant=bad_number)
    keys(q,'version asOf route title amountMinor clusters drawn evidence')
    need(q['version']=='cluster-draw/1','version')
    check=sheetdate(q['asOf'],DAY,date(2026,8,31))
    allowed(q['route'], ('accepted','ordinary'))
    allowed(q['title'], ('credit-party','tax-holder'))
    usd(q['amountMinor'])
    need(type(q['drawn']) is bool,'draw occurrence')
    equipment=q['clusters']
    docs=q['evidence']
    need(type(equipment) is list and 1<=len(equipment)<=12,'group limit')
    need(type(docs) is list and len(docs)<=160,'record limit')
    groups,records = set(),set()
    for item in equipment:
        keys(item,'id priceMinor')
        identifier(item['id'],groups)
        usd(item['priceMinor'])
    vocabulary=set(GATES).union(FOLLOW, ('acceptance.'+k for k in groups))
    usable=[]
    for evidence in docs:
        keys(evidence,'id field state happened known access')
        identifier(evidence['id'],records)
        which=evidence['field']
        allowed(which,vocabulary)
        allowed(evidence['state'],('yes','no'))
        allowed(evidence['access'],('review','private'))
        earliest=DAY if which in FOLLOW else date(2026,3,31)
        event=sheetdate(evidence['happened'],earliest,date(2026,12,31))
        learned=sheetdate(evidence['known'],event,date(2026,12,31))
        if learned <= check and evidence['access']=='review':
            usable.append((which,evidence['state'],event,learned))
    return q, check, usable

def disposition(q, docs, cutoff):
    # Pivot visible documents by criterion, then enter one of four categories.
    def cell(field):
        evidence = {state for f,state,day,info in docs
                    if f==field and day<=DAY and info<=cutoff}
        return {(): '?', ('yes',):'+', ('no',):'-', ('no','yes'):'!'}[tuple(sorted(evidence))]
    is_normal=q['route']=='ordinary'
    names=SHARED + (('lien',) if q['title']=='tax-holder' else ()) + (ORDINARY if is_normal else ACCEPTED)
    checks={k:cell(k) for k in names}
    pool={i['id']:(i['priceMinor'],'+' if is_normal else cell('acceptance.'+i['id']))
          for i in q['clusters']}
    supported=sum(cents for cents,flag in pool.values() if flag=='+')
    possible=sum(cents for cents,flag in pool.values() if flag!='-')
    rate=Fraction(9,10)
    qualification= q['amountMinor']<=supported*rate
    room= q['amountMinor']<=possible*rate
    blocked=any(sign in ('!','-') for sign in checks.values()) or any(sign=='!' for _,sign in pool.values())
    if not room or blocked:
        handoff='hold-proposal'
    elif not qualification or '?' in checks.values():
        handoff='seek-evidence'
    else:
        handoff='human-review'
    result=dict(handoff=handoff,supportedMinor=int(supported*rate),possibleMinor=int(possible*rate))
    trace=dict(gates=' '.join(k+v for k,v in checks.items()),
               purchases=' '.join(k+'='+str(c)+v for k,(c,v) in sorted(pool.items())),
               supportedPrice=supported,possiblePrice=possible,request=q['amountMinor'],**result)
    return result,trace

def diary(name, records, cutoff):
    base=DAY+timedelta(days=FOLLOW[name])
    due=base
    while due.isoweekday()>5:
        due+=timedelta(days=1)
    confirmed=[(delivery,learned) for f,state,delivery,learned in records if f==name and state=='yes']
    denied={delivery for f,state,delivery,_ in records if f==name and state=='no'}
    delivered=known=after=None
    if any(day in denied for day,info in confirmed):
        status='conflict'
    elif confirmed:
        event, info=min(confirmed)
        delivered,known=event.isoformat(),info.isoformat()
        after=info>due
        status='late' if event>due else 'timely'
    else:
        status='due' if cutoff==due else 'overdue' if cutoff>due else 'pending'
    value=dict(id=name,dueOn=due.isoformat(),state=status,deliveredOn=delivered,
               knownOn=known,knownAfterDue=after)
    return value,dict(rawDue=base.isoformat(),**value)

def evaluate(raw):
    try:
        q,until,docs=validate(raw)
    except ValueError as exc:
        label=str(exc) if isinstance(exc,Rejected) else 'JSON or calendar syntax'
        return dict(malformed=True),[dict(line='rejected',check=label)]
    output=dict(filings=[])
    ledger=[]
    for read, cutoff in [('original',DAY),('reconstructed',until)]:
        output[read],data=disposition(q,docs,cutoff)
        ledger.append(dict(line=read,asOf=cutoff,**data))
    if q['drawn']:
        for item in (['rack'] if q['route']=='ordinary' else list(FOLLOW)):
            value,summary=diary(item,docs,until)
            output['filings'].append(value)
            ledger.append(dict(line='calendar',asOf=until,**summary))
    return output,ledger

if __name__=='__main__':
    cases=json.loads((HOME/'cases.json').read_text())
    columns=('case line check asOf gates purchases supportedPrice possiblePrice request '
             'handoff supportedMinor possibleMinor id rawDue dueOn state deliveredOn knownOn knownAfterDue').split()
    with (HOME/'worksheet.tsv').open('w',encoding='utf-8',newline='') as file:
        writer=csv.DictWriter(file,columns,delimiter='\t',lineterminator='\n')
        writer.writeheader()
        for name,raw in cases.items():
            _, details=evaluate(raw)
            writer.writerows(dict(case=name,**entry) for entry in details)
