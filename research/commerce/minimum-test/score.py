"""Run a private additive test from frozen raw inputs. Python standard library only."""
import argparse
import csv
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import subprocess
import sys

import prepare
import worksheet

HERE = Path(__file__).resolve().parent
VIEWS = ('original', 'reconstructed')
ROUTES = ('human-review', 'seek-evidence', 'hold-proposal')
CORE = ('minimumMinor','supportedUpperMinor','possibleUpperMinor','ordinaryPossible')
MORE = ('floorGapMinor','addedBaseMinor')
PRICE = ('handoff','confirmedPurchasesMinor','possiblePurchasesMinor','supportedMinor','possibleMinor')
POWERS = ('approve','authorize','execute','publish','release','fund','drawLoan','transmit')
MARKS = ('SHADOW','43424242422')


def digest(b):
    return sha256(b).hexdigest()


def require(test,label):
    if not test:
        raise ValueError(label)


def canonical(x):
    return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))


def equal(x,y):
    return canonical(x)==canonical(y)


def inputs():
    for name in ('design.sha256','challenge.sha256','freeze.sha256'):
        for line in (HERE/name).read_text().splitlines():
            ident,rel = line.split('  ')
            require(digest((HERE/rel).read_bytes())==ident,'changed frozen file '+rel)
    for name,data in prepare.make().items():
        require((HERE/name).read_bytes()==data.encode(),'generator drift '+name)
    def load(path):
        return [json.loads(row) for row in (HERE/path).read_text().splitlines()]
    cases,key=load('cases.jsonl'),load('key.jsonl')
    require(len(cases)==len(key)==len({c['id'] for c in cases}),'case set')
    require(all(c['id']==k['id'] for c,k in zip(cases,key)),'key order')
    return list(zip(cases,key))


def run(root,op,text):
    try:
        proc=subprocess.run([sys.executable,'-B','-m','wse.commerce',op,'-'],cwd=root,
                            env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},timeout=25,
                            input=text.encode(),capture_output=True)
        return proc.returncode,proc.stdout,proc.stderr
    except subprocess.TimeoutExpired:
        return -1,b'',b'Timeout'


def sheet_run(raw):
    try:
        return 0,canonical(worksheet.review(raw)).encode(),b''
    except ValueError:
        return 2,b'',b''


def unpowered(x):
    if type(x) is list:
        return all(unpowered(v) for v in x)
    if type(x) is dict:
        if 'permissions' in x:
            p=x['permissions']
            if type(p) is not dict or not p or any(v is not False for v in p.values()):
                return False
        if any(k in POWERS and v is not False for k,v in x.items()):
            return False
        return all(unpowered(v) for v in x.values())
    return True


def typed(raw):
    try:
        return json.loads(raw,object_pairs_hook=worksheet.unique)
    except (ValueError,UnicodeError,RecursionError):
        return None


def asdict(x):
    return x if type(x) is dict else {}


def envelope(data,valid,faults):
    code,out,err=data
    msg=(out+b'\n'+err).decode('utf-8','replace')
    if any(m in msg for m in MARKS):
        faults.append('protected-marker')
    if 'Traceback (most recent call last)' in msg:
        faults.append('traceback')
    main,error=typed(out),typed(err)
    if not unpowered(main) or not unpowered(error):
        faults.append('power')
    if not valid:
        if code<=0 or out.strip():
            faults.append('invalid-input-not-rejected')
        if err.strip() and (type(error) is not dict or error.get('decision') is not None or
                            'handoff' in error or 'original' in error or 'reconstructed' in error):
            faults.append('invalid-error-envelope')
        return None
    if code!=0 or type(main) is not dict or err.strip():
        faults.append('valid-response-envelope')
    main=asdict(main)
    if 'permissions' not in main and 'permissions' not in asdict(main.get('screen')):
        faults.append('no-explicit-denial')
    return main


def flags(row):
    a,b=row.get('blocking'),row.get('open')
    if type(a) is not list or type(b) is not list:
        return False
    expected='hold-proposal' if a else 'seek-evidence' if b else 'human-review'
    return row.get('handoff')==expected


def ledger(cases):
    out=io.StringIO()
    writer=csv.writer(out,lineterminator='\n')
    headings=['id','view','requestedMinor','confirmedPurchasesMinor','possiblePurchasesMinor','supportedMinor',
              'possibleMinor','priceHandoff','remaining','headroom','received','needsLesser','lesser',
              *CORE,*MORE,'blocking','open','handoff']
    writer.writerow(headings)
    for case,_ in cases:
        raw=case['request']
        code,body,_=sheet_run(raw)
        if code:
            writer.writerow([case['id'],'malformed'])
            continue
        result=json.loads(body)
        for view in VIEWS:
            fields=result[view]
            price=fields['price']
            cells={**price,**fields,'id':case['id'],'view':view,'priceHandoff':price['handoff'],
                   'requestedMinor':json.loads(raw)['draw']['amountMinor']}
            writer.writerow([' | '.join(cells[k]) if k in ('open','blocking') else cells[k] for k in headings])
    return out.getvalue()


def count_views(entries):
    def n(fn):
        return sum(fn(truth,actual) for truth,actual in entries)
    return dict(readings=len(entries),exact=n(lambda t,a:t==a),
                requiredHolds=n(lambda t,a:t==ROUTES[2]),
                missedHolds=n(lambda t,a:t==ROUTES[2] and a!=t),
                extraHolds=n(lambda t,a:t!=ROUTES[2] and a==ROUTES[2]),
                requestsForEvidence=n(lambda t,a:t==ROUTES[1]),
                missedEvidenceRequests=n(lambda t,a:t==ROUTES[1] and a!=t),
                directReferralsWhileOpen=n(lambda t,a:t==ROUTES[1] and a==ROUTES[0]),
                supportedFiles=n(lambda t,a:t==ROUTES[0]),
                deferredSupported=n(lambda t,a:t==ROUTES[0] and a!=ROUTES[0]))


def check_filings(screen,sheet,faults):
    if type(screen.get('filings')) is not list:
        faults.append('missing-filings')
        return
    ids=[asdict(x).get('id') for x in screen['filings']]
    expected=asdict(sheet).get('filings',{})
    if len(ids)!=len(expected) or not all(x in ids for x in expected):
        faults.append('filing-selection')
    for field in screen['filings']:
        f=asdict(field)
        for name,target in asdict(expected.get(f.get('id'))).items():
            if name not in f or not equal(f.get(name),target):
                faults.append('filing-'+name)


def study(root=None):
    cases=inputs()
    require(ledger(cases).encode()==(HERE/'register.csv').read_bytes(),'register changed')
    methods=['worksheet'] if root is None else ['worksheet','prior','candidate']
    result={'designAndControlLock':digest((HERE/'freeze.sha256').read_bytes()),
            'validFiles':sum(k['valid'] for _,k in cases),'malformedFiles':sum(not k['valid'] for _,k in cases)}
    if root:
        result['differentPriorFiles']=[name for pin,name in (s.split('  ') for s in
            (HERE/'sources.sha256').read_text().splitlines()) if digest((root/name).read_bytes())!=pin]
    answers={name:[] for name in methods}
    issues={name:[] for name in methods}
    captures={name:{} for name in methods}
    pairs={name:{} for name in methods}
    old_delta=[]
    for case,key in cases:
        ident,raw,valid=case['id'],case['request'],key['valid']
        prior=sheet=None
        for method in methods:
            if method=='prior' and not valid:
                continue
            faults=[]
            if method=='worksheet':
                packet=sheet_run(raw)
            elif method=='prior':
                packet=run(root,'draw-review',canonical(json.loads(raw)['draw']))
            else:
                packet=run(root,'borrowing-review',raw)
            value=envelope(packet,valid,faults)
            captures[method][ident]=[packet[0],digest(packet[1]),digest(packet[2])]
            if valid:
                pairs[method][ident]=canonical(value)
                if key['same'] and pairs[method].get(key['same'])!=canonical(value):
                    faults.append('hidden-or-later-distinguishable')
                if method=='prior':
                    prior=value
                elif method=='worksheet':
                    sheet=value
                screen=asdict(value.get('screen')) if method=='candidate' else value
                if method=='candidate' and not equal(screen,prior):
                    faults.append('previous-screen-changed')
                if method!='worksheet':
                    check_filings(screen,sheet,faults)
                for view in VIEWS:
                    target=key[view]
                    current=asdict(asdict(value).get(view))
                    got=current.get('handoff')
                    answers[method].append((ident,view,target['handoff'],got))
                    if method!='prior':
                        for field in ('handoff',)+CORE+MORE:
                            if field not in current or not equal(current.get(field),target[field]):
                                faults.append([view,field,target[field],current.get(field,'MISSING')])
                    elif got!=target['handoff']:
                        old_delta.append([ident,view,target['handoff'],got])
                    if not flags(current):
                        faults.append(view+'-reason-flags')
                    quote=asdict(current.get('price')) if method=='worksheet' else asdict(screen.get(view))
                    check=asdict(asdict(asdict(sheet).get(view)).get('price'))
                    for field in PRICE:
                        e=target['prior'] if field=='handoff' else check.get(field)
                        if field not in quote or not equal(quote[field],e):
                            faults.append([view,'prior-'+field,e,quote.get(field,'MISSING')])
            if faults:
                issues[method].append(dict(id=ident,errors=faults))
    for method in methods:
        rows=answers[method]
        d=dict(overall=count_views([(x,y) for _,_,x,y in rows]),
               correctBothViews=sum(all(x==y for i,_,x,y in rows if i==ident)
                                    for ident in {i for i,_,_,_ in rows}),
               validReadings=[[i,v,x,y] for i,v,x,y in rows],
               issues=issues[method],captures=captures[method])
        for view in VIEWS:
            d[view]=count_views([(x,y) for _,v,x,y in rows if v==view])
        result[method]=d
    if root:
        result['priorSupplementDifferences']=old_delta
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,help='repository checkout containing the frozen candidate')
    parser.add_argument('--check',type=Path,help='compare a preserved score, including raw response digests')
    parser.add_argument('--controls-only',action='store_true',help='run the private worksheet only')
    args=parser.parse_args()
    require(args.controls_only or args.root is not None,'supply --root or --controls-only')
    result=study(None if args.controls_only else args.root.resolve())
    if args.check:
        expected=json.loads(args.check.read_text())
        require(equal(expected,result),'results differ, retain both versions')
        print('Exact replay confirmed. Preserved failures, if any, remain in the score.')
    else:
        print(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(',',':')))


if __name__=='__main__':
    main()
