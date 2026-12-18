"""Post-inspection criticism. No real-world conclusions or changes to the examined code."""
from construct import *
import hashlib,lzma,json
from collections import Counter
from wse.commerce.wire import canonical
def h(b):return hashlib.sha256(b).hexdigest()
def need(x,why):
    if not x:raise ValueError(why)
def run(live=False):
    for l in (BASE/'controls.sha256').read_text().splitlines():
        hh,n=l.split()
        need(h((BASE/n).read_bytes())==hh,n)
    inputs=json.loads(lzma.decompress((BASE/'requests.json.xz').read_bytes()))
    rows=cases()
    need(len(rows)==len(inputs)==32 and len({r['id'] for r in rows})==32,'count')
    current={};score=[];count=Counter()
    for row in rows:
        k=row['id']; expected=row['expected']
        x=inputs[k]
        need(canonical(x)==canonical(one(k)),k)
        role=parties.assess(x['roles'])
        decision=principal.review(x)
        need(role['handoff']==decision['roleHandoff'],k)
        need(not any(decision['permissions'].values()) and not any(role['permissions'].values()),k)
        current[k]={'role':role,'principal':decision}
        expected_match=None if expected=='review-scope' else expected==decision['handoff']
        count[str(expected_match)]+=1
        if expected_match is False:count[(expected,decision['handoff'])]+=1
        body=dict(case=k,expect=expected,role=role['handoff'],decision=decision['handoff'],
            keyMatch=expected_match,merchantBlocking=decision['earlierIssues']['merchantStops'],
            merchantOpen=decision['earlierIssues']['merchantOpen'],roleBlocking=role['blocking'],roleOpen=role['open'],
            technical={q['id']:q['state'] for q in role['merchant']['checks'] if q['id'].startswith('ofac.') or q['id']=='filing-scope'},
            request=sha(x),principal=sha(decision),roleResult=sha(role))
        score.append(body)
        print(k,body['expect'],body['decision'])
    files={'responses.json.xz':lzma.compress(canonical(current),preset=6),
           'results.json':(json.dumps(dict(records=score,exact=count['True'],disagree=count['False'],diagnostic=count['None'],
              modules={m.__name__:h(Path(m.__file__).read_bytes()) for m in (principal,principal_examples,parties,engine,regulation,examples)}),ensure_ascii=False,indent=1)+'\n').encode()}
    for file,b in files.items():
        p=BASE/file
        if live and not p.exists():p.write_bytes(b)
        else:need(p.read_bytes()==b,'changed '+file)
        print(file,len(b),h(b))
    print(count)
if __name__=='__main__':run('--capture' in sys.argv[1:])
