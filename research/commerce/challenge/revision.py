"""A separate retest on freshly issued, invented v2 forms. No live record migration."""

from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import lzma

from capture import HERE, ROOT, LOCK, capture, locked
from cases import adjudication, specs, variation
from grade import canon, digest, insist
from incumbent import rows

TEMPLATES = {'export': '56587f1f8641138d70581a9175c7700968f3abdf668e74f9703490b94c6a61c0',
             'advance': '874c77236fa8a680ca44c2489f79a11ce9ae48255089ac190f3c67d57b6d6b47'}
IMPLEMENTATION_V2 = '98c32406899e88bcabefe80984e80a4290812eaea9c4d47c1ad98c891fe02c8e'


def check_terms(earlier, later):
    for r in (earlier, later):
        insist(set(r) == set(earlier), 'Unexpected top-level key')
    insist(later['policyId'] == 'merchant/2' and earlier['policyId'] == 'merchant/1', 'Wrong edition')
    for k in earlier.keys() - {'links', 'policyId', 'evidence'}:
        insist(canon(earlier[k]) == canon(later[k]), k + ' terms changed')
    for group in ('links', 'evidence'):
        for a, b in zip(earlier[group], later[group], strict=True):
            old = {k: v for k, v in a.items() if k != 'scope'}
            new = {k: v for k, v in b.items() if k != 'scope'}
            insist(canon(old) == canon(new), group + ' facts changed')
            for k in ('terms', 'entities'):
                x, y = a['scope'][k], b['scope'][k]
                insist(all(j in y and canon(v) == canon(y[j]) for j, v in x.items()),
                       group + ' shared scope changed')
            insist(b['scope']['policy'] == 'merchant/2', group + ' wrong scope')


def updated(root):
    v1, original_money = locked()
    originals = {k: json.loads((root / 'cases/commerce' / (k + '.json')).read_bytes()) for k in TEMPLATES}
    insist({k: digest(q) for k, q in originals.items()} == TEMPLATES, 'Unexpected v2 examples')
    reference = []
    for spec, old in zip(specs(), v1, strict=True):
        q = variation(originals[spec['action']], spec['link'], spec['variation'])
        check_terms(old['request'], q)
        insist(adjudication(spec) == old['expected'], 'Changed label')
        reference.append(dict(id=spec['id'], request=q, inputSha256=digest(q), expected=old['expected']))
    money = {}
    for key, values in rows('funding.csv').items():
        q = deepcopy(originals['advance'])
        q['proposal']['amountMinor'] = values['advance']
        updates = {'cashMinor': values['cash'], 'stressMinor': values['stress'],
                   'committedMinor': values['committed'], 'restoreDays': values['restore'],
                   'outstandingMinor': values['existing']}
        q['finance'].update(updates)
        for row in q['links'] + q['evidence']:
            scope = row['scope']['terms']
            for field, value in updates.items():
                if '$finance.' + field in scope:
                    scope['$finance.' + field] = value
            if 'amountMinor' in scope:
                scope['amountMinor'] = values['advance']
        check_terms(original_money[key], q)
        money[key] = q
    return reference, money


def revision_mark(root):
    reference, money = updated(root)
    return digest(dict(original=LOCK, templates=TEMPLATES, reference=digest(reference),
                       funding=digest(money), variations=sha256((HERE / 'probes.py').read_bytes()).hexdigest()))


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--initial-retest', action='store_true')
    args = parser.parse_args()
    root = args.root.resolve()
    print('Revised study SHA-256', revision_mark(root))
    insist(not args.output.exists(), 'Provide a new output file')
    data = capture(root, expected=IMPLEMENTATION_V2 if args.initial_retest else None,
                   study=lambda: updated(root), lock=revision_mark(root))
    with args.output.open('xb') as f:
        f.write(lzma.compress(canon(data), preset=3))
    print('SHA-256', sha256(args.output.read_bytes()).hexdigest())
    print('Source revision', data['checkout'], data['sameBuild'])
