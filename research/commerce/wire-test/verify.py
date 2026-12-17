"""Quick local checks on retained observations and the post hoc correction."""
import argparse
from pathlib import Path
import json
import edge
import grade
import lag

HERE=Path(__file__).resolve().parent
LOCK='824e629f5763d250b2276d6deec7a27455242e7e504846fdbb865006f0afa842'


def read(name):
    return json.loads((HERE/name).read_text())


def check(root=None):
    grade.need(grade.digest((HERE/'first.sha256').read_bytes())==LOCK,'first lock')
    for name in ('first.sha256','supplement.sha256'):
        for line in (HERE/name).read_text().splitlines():
            pin,file=line.split('  ')
            grade.need(grade.digest((HERE/file).read_bytes())==pin,'retained file '+file)
    records=grade.load_rows()
    grade.need(grade.register(records).encode()==(HERE/'register.csv').read_bytes(),'worksheet rows')
    a,b=read('first.json'),read('fixed.json')
    raw_a=a['implementation'].pop('captures')
    raw_b=b['implementation'].pop('captures')
    grade.need(grade.enc(a)==grade.enc(b),'score preservation')
    grade.need(sum(raw_a[i]!=raw_b[i] for i in raw_a)==97,'response digest changes')
    grade.need(grade.enc(grade.process(records))==grade.enc(a['desk']),'independent register')
    grade.need(lag.calculate()==read('lag.json'),'time bounds')
    x,y=read('edge-first.json'),read('edge-fixed.json')
    grade.need([r['capture'][0] for r in x]==[0,2,2],'prior cap failures')
    grade.need([r['capture'][0] for r in y]==[0,0,0],'cap correction')
    if root:
        current=edge.diagnose(root)
        fields=('evidence','statements','receipts','requestSha256','deskHandoff','candidateHandoff','issues')
        grade.need(len(current)==len(y) and all(a[k]==b[k] for a,b in zip(current,y) for k in fields),
                   'new cap behavior')
    print('Original scores preserved. Independent schedule, lag bounds and separate cap correction checked.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,help='also check the corrected receipt ranges in a checkout')
    args=p.parse_args()
    check(args.root)
