"""Check retained service challenge, raw evidence, register and separate post hoc tests."""
from pathlib import Path
import json
import score
import witness
import cautions

HERE=Path(__file__).resolve().parent
FIRST='708f01b86e8616a44a83352d40026ec66dd6bd79d4d5d3ea63c290222566cffd'


def load(file):
    return json.loads((HERE/file).read_text())


def main():
    score.require(score.digest((HERE/'first.sha256').read_bytes())==FIRST,'first digest')
    for file in ('first.sha256','supplement.sha256'):
        for row in (HERE/file).read_text().splitlines():
            pin,path=row.split('  ')
            score.require(score.digest((HERE/path).read_bytes())==pin,'changed material '+path)
    cases,key=score.inputs()
    desk,table=score.sheet(cases)
    baseline=score.grade(cases,key,desk)
    score.require(table.encode()==(HERE/'register.csv').read_bytes(),'register')
    archive=HERE/'raw-first.jsonl.xz'
    responses,errors=score.read_cli(score.rows(archive),cases,key)
    candidate=score.grade(cases,key,responses)
    candidate['protocolErrors']=errors
    score.require(score.eq(baseline,load('first.json')['worksheet']),'worksheet score')
    score.require(score.eq(candidate,load('first.json')['candidate']),'candidate score')
    score.require(score.eq(witness.inspect(archive),load('witness.json')),'witness check')
    score.require(score.eq(cautions.compare(HERE/'raw-cautions.jsonl.xz'),load('cautions.json')),'cautions')
    print('Prior key, first disagreement, adjudication, independent register and exact archived scores verified.')


if __name__=='__main__':
    main()
