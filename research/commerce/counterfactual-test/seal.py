"""Lock the exact fictional prompts, worksheet, answer key and assessment before evaluation."""

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
import lzma
from pathlib import Path

from deck import cases
from judge import canon, capture, check, fingerprint, grade
import worksheet


HERE = Path(__file__).resolve().parent
AGREEMENT = 'research/commerce/record/nv-trial.md'
FILES = ['concepts.tsv', 'design.md', 'concept-lock.json', 'translation.md', 'deck.py', 'judge.py',
         'worksheet.py', 'seal.py', 'test_grade.py', 'key.tsv', 'worksheet.json.xz']
CONCEPT = 'b1fad967706024d368f815b74b109020d1fbb410d57234f1b2180c5ef48013d7'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def render(rows):
    columns = ['key', 'family', 'actor', 'date', 'condition', 'handoff', 'blocking', 'open', 'riskCents',
               'option', 'visibleCount', 'inputSha256', 'concept', 'note']
    table = ['\t'.join(columns)]
    for r in rows:
        _, day, actor, condition = r['input']
        target = r['target']
        line = [r['id'], r['family'], actor, day, condition, target.get('handoff', 'reject'),
                ' '.join(target.get('blocking', [])), ' '.join(target.get('open', [])),
                str(target.get('exposureMinor', '')), target.get('option', ''),
                str(len(target.get('visible', []))), fingerprint(r['input']), ' '.join(r['concepts']), r['note']]
        table.append('\t'.join(line))
    return ('\n'.join(table) + '\n').encode()


def study(root, *, lock=False):
    record = HERE / 'study-lock.json'
    check(digest(HERE / 'concept-lock.json') == CONCEPT, 'Concept lock changed')
    for k, expected in json.loads((HERE / 'concept-lock.json').read_bytes())['digests'].items():
        check(digest(HERE / k) == expected, k)
    inputs = cases()
    key = render(inputs)
    reference = capture(inputs, worksheet.assess)
    measured = grade(inputs, reference)
    check(not measured['differences'], 'Worksheet and labels differ')
    if lock:
        with (HERE / 'key.tsv').open('xb') as f:
            f.write(key)
        with (HERE / 'worksheet.json.xz').open('xb') as f:
            f.write(lzma.compress(canon(reference), preset=3))
    check((HERE / 'key.tsv').read_bytes() == key, 'Changed key')
    stored = json.loads(lzma.decompress((HERE / 'worksheet.json.xz').read_bytes()))
    check(canon(stored) == canon(reference), 'Changed worksheet observations')
    generated = {
        'version': 'supplement/2',
        'agreement': digest(root / AGREEMENT),
        'files': {name: digest(HERE / name) for name in FILES},
        'inputsSha256': fingerprint([r['input'] for r in inputs]),
        'adjudicationsSha256': fingerprint(inputs),
        'worksheetScoreSha256': fingerprint(measured),
        'counts': dict(Counter(r['family'] for r in inputs)),
        'limits': 'Local clock, assessor-authored cases and worksheet, no practitioner approval. '
                  'Candidate identifier received before lock, no candidate source or outputs reviewed.',
    }
    if lock:
        with record.open('x') as f:
            json.dump(dict(generated, capturedUtc=datetime.now(timezone.utc).isoformat(timespec='seconds')),
                      f, indent=2)
            f.write('\n')
    expected = json.loads(record.read_bytes())
    expected.pop('capturedUtc')
    check(canon(generated) == canon(expected), 'Changed study')
    return inputs, reference, measured


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=HERE.parents[2])
    parser.add_argument('--seal', action='store_true')
    options = parser.parse_args()
    inputs, _, measured = study(options.root.resolve(), lock=options.seal)
    print('Count', len(inputs), 'study lock SHA-256', digest(HERE / 'study-lock.json'))
    print(json.loads((HERE / 'study-lock.json').read_bytes())['capturedUtc'])
    print('Distinct valid inputs', measured['distinctValidInputs'])
