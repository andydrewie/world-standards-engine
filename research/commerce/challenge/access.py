"""Post-hoc paired checks for restricted evidence. They do not change the original labels."""

import argparse
from copy import deepcopy
import lzma
from pathlib import Path

from assess import receipt
from capture import ROOT, capture
from grade import canon, digest, insist
from revision import updated


def contrasts(root):
    """Vary the private value while holding the accessible facts and metadata fixed."""
    eligible = ('human-review', 'supported')
    ask = ('seek-evidence', 'open')
    stop = ('hold-proposal', 'block')
    base = {v['id']: v['request'] for v in updated(root)[0]}
    entries = []
    for key, link in [('E16', 'end-user'), ('A16', 'ownership')]:
        for change, label in [('separate', eligible), ('same', ask), ('replacement', ask),
                              ('later', eligible), ('active-stop', stop)]:
            for bit in (False, True):
                q = deepcopy(base[key])
                claim, verifier, private = [r for r in q['evidence'] if r['link'] == link]
                private['value'] = bit
                if change in ('same', 'later'):
                    private['source'] = verifier['source']
                if change == 'later':
                    private['recordedOn'] = '2026-12-16'
                if change in ('replacement', 'active-stop'):
                    private['supersedes'] = [verifier['id']]
                    private['recordedOn'] = '2026-12-14'
                if change == 'active-stop':
                    verifier['value'] = claim['value'] = False
                entries.append(dict(id=f'{key}-{change}-{int(bit)}', request=q, link=link, expected=label))
    return entries


def run(root, inputs):
    return capture(root, study=lambda: (inputs, {}), lock=digest(inputs))


def assess(raw, inputs, source):
    insist(raw['lock'] == digest(inputs) and raw['sameBuild'], 'Access tests changed')
    insist(raw['stamp'] == source, 'Access tests ran on a different build')
    labels = {}
    failures = []
    for row, case in zip(raw['observations'], inputs, strict=True):
        result = row['first']['result']
        key = case['id']
        insist(row['id'] == key and row['inputSha256'] == digest(case['request']), 'Access case differs')
        insist(row['first']['inputPreserved'] and digest(row['first']) == row['replaySha256'], key + ' repeat')
        insist(not receipt(result, case['request'], source), key + ' receipt')
        state = next(c for c in result['checks'] if c['id'] == case['link'])
        actual = (result['handoff'], state['state'])
        labels[key] = actual
        if actual != case['expected']:
            failures.append(key)
    for k in labels:
        if k.endswith('-0'):
            insist(labels[k] == labels[k[:-1] + '1'], 'Hidden value affected routing or state in ' + k)
    return failures


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    location = args.root.resolve()
    inputs = contrasts(location)
    with args.output.open('xb') as f:
        raw = run(location, inputs)
        f.write(lzma.compress(canon(raw), preset=3))
    print('Post-hoc access disagreements', assess(raw, inputs, raw['stamp']))
