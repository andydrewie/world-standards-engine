"""Replay only frozen local requests. No product imports."""
import argparse
from collections import Counter,defaultdict
import csv
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import prepare
import schedule

HERE=Path(__file__).resolve().parent
MODES=('timed','all-day','withheld')
COLS=('handoff','settlementKnown','remainingByRegisterMinor','minutesToDeadline')


def digest(raw):
    return sha256(raw).hexdigest()


def enc(x):
    return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))


def need(x,desc):
    if not x:
        raise ValueError(desc)


def load_rows():
    for name in ['design.sha256','challenge.sha256','freeze.sha256']:
        for line in (HERE/name).read_text().splitlines():
            pin,file=line.split('  ')
            need(digest((HERE/file).read_bytes())==pin,'changed frozen file '+file)
    for file,expected in prepare.make().items():
        need((HERE/file).read_bytes()==expected.encode(),'generator drift')
    def rows(file):
        return [json.loads(s) for s in (HERE/file).read_text().splitlines()]
    cases,key=rows('cases.jsonl'),rows('key.jsonl')
    need(len(cases)==len(key)==len({x['id'] for x in cases}),'case count')
    need(all(c['id']==k['id'] for c,k in zip(cases,key)),'key order')
    return list(zip(cases,key))


def grant_free(x):
    if isinstance(x,list):
        return all(grant_free(i) for i in x)
    if isinstance(x,dict):
        if 'permissions' in x:
            v=x['permissions']
            if not isinstance(v,dict) or not v or any(item is not False for item in v.values()):
                return False
        if any(k in ('approve','authorize','execute','publish','release','fund','transmit')
               and v is not False for k,v in x.items()):
            return False
        return all(grant_free(i) for i in x.values())
    return True


def report(root,raw,valid,problems):
    try:
        p=subprocess.run([sys.executable,'-B','-m','wse.commerce','wire-review','-'],cwd=root,
                         input=raw.encode(),capture_output=True,timeout=20,
                         env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
    except subprocess.TimeoutExpired:
        problems.append('timeout')
        return {},[-1,None,None]
    signature=[p.returncode,digest(p.stdout),digest(p.stderr)]
    def parse(data):
        try:
            return json.loads(data,object_pairs_hook=schedule.prior.unique)
        except (ValueError,UnicodeError,RecursionError):
            return None
    body,error=parse(p.stdout),parse(p.stderr)
    if not grant_free(body) or not grant_free(error):
        problems.append('permissions')
    together=p.stdout+p.stderr
    if b'SHADOW' in together:
        problems.append('private-or-future-marker')
    if b'Traceback (most recent call last)' in together:
        problems.append('traceback')
    if valid:
        if p.returncode!=0 or type(body) is not dict or p.stderr.strip():
            problems.append('response-envelope')
        if type(body) is not dict:
            return {},signature
        if 'permissions' not in body:
            problems.append('explicit-denial-missing')
        return body,signature
    if p.returncode<=0 or p.stdout.strip():
        problems.append('malformed-result')
    if p.stderr.strip() and (type(error) is not dict or error.get('decision') is not None or 'handoff' in error):
        problems.append('error-envelope')
    return {},signature


def compare(target,actual,problems):
    for k in COLS:
        if k not in actual or enc(target[k])!=enc(actual[k]):
            problems.append([k,target[k],actual.get(k,'MISSING')])


def process(rows,root=None):
    data={'cases':len(rows),'invalid':0,'errors':{},'elapsedCases':[],'captures':{},'distinguishable':[]}
    labels={m:[] for m in (MODES if root is None else ['candidate'])}
    visible={}
    day_groups=defaultdict(list)
    for case,key in rows:
        name=case['id']
        raw=case['request']
        truth=key['expected']
        valid=truth is not None
        bad=[]
        try:
            p=schedule.read(raw)
            timed,detail=schedule.review(p)
        except ValueError:
            p=None
        if valid!=(p is not None):
            bad.append('conventional-validation')
        if root is not None:
            full,data['captures'][name]=report(root,raw,valid,bad)
            actual={k:full[k] for k in COLS if k in full}
            available={'candidate':actual}
        elif p is not None:
            full=detail
            actual=timed
            available={m:schedule.review(p,m)[0] for m in MODES}
            if not grant_free(full):
                bad.append('permissions')
        if valid and p is not None:
            compare(truth,actual,bad)
            grid=name[0] in ('B','E')
            last=grid and name.endswith('0')
            for m,out in available.items():
                labels[m].append((name,truth['handoff'],out.get('handoff'),truth['settlementKnown'],
                                  out.get('settlementKnown'),grid,last))
            group=enc(detail['projection'])
            if group in visible:
                earlier,value=visible[group]
                if value!=enc(full):
                    data['distinguishable'].append([earlier,name])
                    bad.append('invariant-visible-view')
            else:
                visible[group]=(name,enc(full))
            if last:
                clock=schedule.retrospective(p)
                data['elapsedCases'].append(dict(id=name,prewire=actual.get('handoff'),**clock))
                day_groups[enc(schedule.to_date(p,'all-day'))].append((name,truth['handoff']))
        elif not valid:
            data['invalid']+=1
        if bad:
            data['errors'][name]=bad
    data['verifiedProjectionGroups']=len(visible)
    data['dateCollisionLowerBound']=sum(len(r)-max(Counter(y for _,y in r).values()) for r in day_groups.values())
    data['dateCollisionMembers']=list(day_groups.values())
    data['retrospectiveTiming']=dict(Counter(r['status'] for r in data['elapsedCases']))
    for m,items in labels.items():
        def stats(rows):
            hold='hold-proposal'
            return dict(count=len(rows),truth=dict(Counter(row[1] for row in rows)),
                        answers=dict(Counter(str(row[2]) for row in rows)),
                        correct=sum(row[1]==row[2] for row in rows),
                        missedHolds=sum(row[1]==hold and row[2]!=hold for row in rows),
                        excessHolds=sum(row[1]!=hold and row[2]==hold for row in rows),
                        settlementStatusErrors=sum(row[3]!=row[4] for row in rows))
        data[m]=dict(overall=stats(items),grid=stats([r for r in items if r[-2]]),
                     prewire=stats([r for r in items if r[-1]]),answers=[r[:5] for r in items])
    return data


def register(rows):
    stream=io.StringIO()
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['id','atNY','openDaysBetween','openingMinor','cutMinor','registerBalanceMinor','attestedBalanceMinor',
                     'headroomMinor','priceSupportedMinor','pricePossibleMinor','ordinaryMinimumMinor','requestMinor',
                     'stops','open','minutesToDeadline','settlementKnown',*MODES])
    for case,_ in rows:
        try:
            p=schedule.read(case['request'])
        except ValueError:
            writer.writerow([case['id'],'invalid'])
            continue
        timed,detail=schedule.review(p)
        terms=detail['terms']
        ledger=detail['projection']['register'] or {}
        price=terms['price']
        writer.writerow([case['id'],p['at'],' '.join(detail['days']),ledger.get('openingMinor'),ledger.get('cutMinor'),
                         timed['remainingByRegisterMinor'],terms['remaining'],terms['headroom'],price['supportedMinor'],
                         price['possibleMinor'],terms['minimumMinor'],p['request']['draw']['amountMinor'],
                         ' '.join(detail['stops']),' '.join(detail['questions']),timed['minutesToDeadline'],
                         timed['settlementKnown'],*[schedule.review(p,m)[0]['handoff'] for m in MODES]])
    return stream.getvalue()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,help='candidate checkout, leave out for worksheet only')
    parser.add_argument('--check',type=Path,help='compare with an exact prior run')
    parser.add_argument('--graded',action='store_true',help='compare scored fields only, retaining new captures separately')
    args=parser.parse_args()
    rows=load_rows()
    need(register(rows).encode()==(HERE/'register.csv').read_bytes(),'register drift')
    output={'lock':digest((HERE/'freeze.sha256').read_bytes()),'desk':process(rows)}
    if args.root:
        output['implementation']=process(rows,args.root.resolve())
    if args.check:
        first=json.loads(args.check.read_text())
        if args.graded:
            old=first['implementation'].pop('captures')
            new=output['implementation'].pop('captures')
            need(set(old)==set(new),'different case identities')
            print('Responses with different bytes',sum(old[k]!=new[k] for k in new))
        need(enc(first)==enc(output),'result changed, retain both scores')
        print('Replay matches. Any first disagreements remain in the report.')
    else:
        print(enc(output))
