"""Read back only the structured identity fields emitted by the receiver."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import gzip,json,sys

here = Path(__file__).resolve().parent
def plain(name):
    return json.loads((here / name).read_bytes())
def packed(name):
    return json.loads(gzip.decompress((here / name).read_bytes()))
def digest(file):
    return sha256((here / file).read_bytes()).hexdigest()
assert digest("receipt-expectations.json") == (here / "receipt-expectations.sha256").read_text().split()[0]
expected = plain("receipt-expectations.json")
assert digest("payment-expected.json") == (here / "payment-expected.sha256").read_text().split()[0]
complete = plain("payment-expected.json")
folder = Path(sys.argv[1])
assert len(folder.parts) == 1
rows = plain(folder / "results.json")
responses = packed(folder / "responses.json.gz")
assert {row['id'] for row in rows if row['actual']=='human-review'} == set(expected["referralsWithNoPaymentOrApprovalRights"])
coverage = Counter()
examined = []
for row in rows:
    if row['actual'] == 'reject':
        continue
    data = responses[row['hashes']['api']]
    key = 'raisedInstruction' if row['id'] in expected['raisedCases'] else 'firstInstruction'
    prior = expected[key]
    wanted = complete["raised"] if key=="raisedInstruction" else complete["first"]
    assert data["savedPayment"] == wanted, (row["id"],data["savedPayment"],wanted)
    matches = []
    def inspect(obj):
        if isinstance(obj,dict):
            for name, value in obj.items():
                if name in prior:
                    assert value == prior[name], (row['id'],name,value,prior[name])
                    matches.append(name)
                else:
                    inspect(value)
        if isinstance(obj,list):
            for value in obj:
                inspect(value)
    inspect(data)
    assert 'beneficiaryId' in matches and 'advanceMinor' in matches, (row['id'],matches)
    coverage.update(set(matches))
    examined.append(row['id'])
assert set(expected['raisedCases'] + expected['staleOriginalDespiteLaterEntries']) <= set(examined)
print(json.dumps(dict(expectedSha256=digest("receipt-expectations.json"), sourceSha256=digest(folder/"responses.json.gz"),
                      cases=examined, coveredFields=coverage,allNineFields=len(examined)*9),indent=2,sort_keys=True))
