"""Reproduce the incumbent's own common-scope results on the fixed money table."""

import csv
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
LOCK = {
    'funding.csv': '28033322a7aaece2840471e91cc4da01d2472f0d99e354627293ced3f1f5fe9e',
    'funding-reference.csv': '08d4d38650831803718891a85a9d8d9c4cdd9c29165c7d5cbd5c94d714880135',
}
SHARED = ('reserve', 'exposure', 'recovery')


def rows(filename):
    content = (HERE / filename).read_bytes()
    if sha256(content).hexdigest() != LOCK[filename]:
        raise ValueError(f'Changed table {filename}')
    table = list(csv.DictReader(content.decode().splitlines()))
    keys = [r.pop('id') for r in table]
    if keys != [f'M{n:02d}' for n in range(1, 21)]:
        raise ValueError('Changed membership')
    for row in table:
        for k, v in row.items():
            if k not in SHARED and k != 'why':
                row[k] = int(v) if v else None
    return dict(zip(keys, table, strict=True))


def incumbent(case):
    from wse.atlas_exposure import exposure_summary
    from wse.records import ROOT
    from wse.treasury_capital import example, findings

    proposal = json.loads((ROOT / 'research/atlas/advance.json').read_text())
    proposal['exposure'].update(advanceMinor=case['advance'], existingMinor=case['existing'],
                                limitMinor=10_000_000, claimedGuaranteeMinor=0, guaranteeRef=None)
    capital = example(proposal)
    capital['cash']['availableMinor'] = case['cash']
    capital['operating'].update(committedMinor=case['committed'], stressMinor=case['stress'])
    capital['recovery']['restoreDays'] = case['restore']
    existing = exposure_summary(proposal['exposure'])
    checks = findings(proposal, capital, '2026-12-14', '2026-12-15')
    by_id = {r['id']: r['state'] for r in checks}
    return dict(reserve=by_id['capital-stress'], recovery=by_id['capital-recovery'],
                exposure={'exceeded': 'block', 'within': 'supported', 'unknown': 'open'}[existing['limitStatus']],
                gross=existing['grossMinor'])


def compare(results, fields=(*SHARED, 'gross')):
    reference = rows('funding-reference.csv')
    if list(results) != list(reference):
        raise ValueError('Funding case membership')
    counts = {k: 0 for k in fields}
    differences = {}
    for key, row in reference.items():
        observed = results[key]
        errors = {}
        for k in fields:
            if k in observed and type(row[k]) is type(observed[k]) and row[k] == observed[k]:
                counts[k] += 1
            else:
                errors[k] = dict(expected=row[k], observed=observed.get(k), missing=k not in observed)
        if errors:
            differences[key] = errors
    return {'requests': len(reference), 'matchesByField': counts,
            'matchingRequests': len(reference) - len(differences), 'differences': differences}


if __name__ == '__main__':
    answers = {k: incumbent(v) for k, v in rows('funding.csv').items()}
    report = compare(answers)
    print(json.dumps({'results': answers, 'assessment': report}, indent=2))
    raise SystemExit(bool(report['differences']))
