"""Additional scope probes designed after seeing the implementation. No hidden truth is supplied."""

from copy import deepcopy
from pathlib import Path
import sys

from capture import manifest
from deck import change, date, packet
from judge import check, fingerprint
import worksheet


def inputs():
    # One receipt can be granted to another reviewer later. A snapshot of today's
    # readers alone cannot reconstruct a per-actor start date.
    q = packet()
    change(q, 'v7', channel='shared', readers=['supplier'])
    yield 'former-audience', q, date(4), 'C'
    late = deepcopy(q)
    change(late, 'v7', readers=['supplier', 'exporter'])
    yield 'new-audience-backdated', late, date(4), 'C'
    split = deepcopy(q)
    split['events'].append(dict(next(r for r in split['events'] if r['id'] == 'v7'),
                                id='v7later', readers=['exporter'], known=date(7)))
    yield 'per-recipient-receipt-before', split, date(4), 'C'
    yield 'per-recipient-receipt-after', split, date(7), 'C'

    # The envelope ties evidence to a revision by assertion. It cannot detect
    # an upstream failure to change a key or assigned version.
    q = packet()
    yield 'supplied-file', q, date(8), 'A'
    other = deepcopy(q)
    other['id'] = 'otherLot'
    other['lastChangeOn'] = date(7)
    yield 'reassigned-envelope', other, date(8), 'A'
    newer = deepcopy(other)
    newer['revision'] += 1
    yield 'explicit-revision', newer, date(8), 'A'
    q = packet()
    q['commitMinor'] = 90_000
    q['recoverableMinor'] = 88_000
    yield 'optimistic-recovery', q, date(8), 'A'
    q = deepcopy(q)
    q['recoverableMinor'] = 0
    yield 'no-recovery', q, date(8), 'A'

    # A difference in a valid, inaccessible record should leave the whole
    # projection unchanged for this reader. A future revocation must stay hidden.
    q = packet()
    change(q, 'v10', readers=['supplier'])
    yield 'hidden-site', q, date(8), 'D'
    q = deepcopy(q)
    change(q, 'v10', value='other', source='changedSource', roots=['changedRoot'])
    yield 'other-hidden-site', q, date(8), 'D'
    q = packet()
    change(q, 'v10', revoked=date(9))
    yield 'revocation-tomorrow', q, date(8), 'A'
    yield 'revocation-today', q, date(9), 'A'


def run(root):
    sys.path.insert(0, str(root))
    from wse.commerce import intervention
    check(Path(intervention.__file__).resolve() == (root / 'wse/commerce/intervention.py').resolve(),
          'Wrong evaluator')
    stamp = manifest(root)
    out = {}
    for k, p, day, letter in inputs():
        args = [p, day, 'exporter', letter]
        conventional = worksheet.assess(*deepcopy(args))
        result = intervention.assess(*deepcopy(args))
        same = all(sorted(result[field]) == sorted(value) if type(value) is list else result[field] == value
                   for field, value in conventional.items())
        out[k] = {'input': fingerprint(args), 'date': day, 'condition': letter,
                  'matchedWorksheet': same, 'digest': result['digest'], 'handoff': result['handoff'],
                  'blocked': result['blocking'], 'open': sorted(result['open']),
                  'exposureMinor': result['exposureMinor']}
    checks = {}
    for left, right in [('hidden-site', 'other-hidden-site'), ('supplied-file', 'revocation-tomorrow')]:
        checks[left + ' vs ' + right] = out[left]['digest'] == out[right]['digest']
    check(stamp == manifest(root), 'Changing implementation')
    return {'sourceDigest': stamp['sourceDigest'], 'equalProjections': checks, 'cases': out}


if __name__ == '__main__':
    import argparse
    import json
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[3])
    options = p.parse_args()
    print(json.dumps(run(options.root.resolve()), indent=2))
