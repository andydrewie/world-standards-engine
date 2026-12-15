"""Exercise the three supplemental amount scenarios on the installed receiver."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import gzip, json, sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root))
from wse import treasury, treasury_recheck
from apps.treasury import lab

def canon(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(',', ':'))
def digest(value):
    return sha256(canon(value).encode()).hexdigest()
def fp(path):
    return sha256(path.read_bytes()).hexdigest()
assert fp(here / 'payment-expected.json') == (here / 'payment-expected.sha256').read_text().split()[0]
spec = json.loads((here / 'payment-expected.json').read_bytes())
inputs = json.loads(gzip.decompress((here / 'requests.json.gz').read_bytes()))
assert digest(inputs['limit']) == json.loads((here / 'expected.json').read_bytes())['requestFingerprints']['limit']
rows = []
for case in spec['boundaries']:
    q = deepcopy(inputs['limit'])
    packet = q['request']['packet']
    packet['context']['advances'][-1]['exposure'].update(case['exposure'])
    q['request']['expectedPacketSha256'] = digest(packet)
    file_hash = digest(dict(profile=q['profile'], packet=packet, dossiers=q['dossiers']))
    q['register']['expectedSha256'] = file_hash
    date = q['request']['cutoff']
    statement = dict(version='treasury-register/1', profile=q['profile'], checkedOn=date, ref='readback-case',
                     subjectSha256=q['dossiers'][0]['subjectSha256'], actionDate=packet['context']['actionDate'],
                     state='matched', custodian='keeper-4', fileSha256=file_hash)
    saved = treasury.evaluate(q)
    a = treasury_recheck.recheck(q, saved, date, statement)
    b = lab.receive(dict(op='receive', on=date, request=canon(q), saved=canon(saved), statement=canon(statement)))
    wanted = {**spec['raised'], **case['fields']}
    rows.append(dict(id=case['id'], request=digest(q), saved=digest(saved), response=digest(a),
                     handoff=a['handoff'], savedPayment=a['savedPayment'], permissions=a['permissions'],
                     exact=(a==b and a['savedPayment']==wanted and a['handoff']==case['handoff']
                            and a['permissions']==dict(approve=False, execute=False, publish=False))))
print(json.dumps(dict(program=fp(Path(__file__)), source=fp(here / 'payment-expected.json'),
                      receiver=fp(root / 'wse/treasury_recheck.py'), cases=rows,
                      exact=[sum(row['exact'] for row in rows),len(rows)]), indent=2, sort_keys=True))
