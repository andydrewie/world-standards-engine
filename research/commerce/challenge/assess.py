"""Verify and grade internal fictional records independently of the evaluator."""

import argparse
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
import lzma
from pathlib import Path
import subprocess

import cards
import grade
import incumbent
import worksheet
from capture import FIRST, HERE, IMPLEMENTATION, LOCK, ROOT, SOURCES, locked
from cases import QUESTIONS
from grade import canon, digest, insist


FIRST_BYTES = '42fc86bd4041cfc6c8e888669d388ad209a0adf9deb32e009f68d5d532c8237f'
READER = 'a97a3fd70db4c121029ceeeae83ef8f8fd14c6000acf30ebd580bdbd8e136629'
LABEL = {'hold-proposal': 'hold', 'human-review': 'refer', 'seek-evidence': 'ask', 'reassess': 'stale'}
PERMISSIONS = dict(approve=False, authorize=False, execute=False, publish=False)
STATUS = {'hold-proposal': 'hold', 'human-review': 'human-review',
          'seek-evidence': 'investigate', 'reassess': 'reassess'}
FINANCE = {'exposure': 'capital-cap', 'reserve': 'capital-stress', 'recovery': 'capital-recovery'}
FIELDS = (*incumbent.SHARED, 'gross', 'stressedCash')


def verify_revision(stamp, root, revision):
    """Read original blobs from Git. The executable is separately fingerprinted in each run."""
    expected = {**stamp['sources'], **stamp['definitions'],
                'wse/commerce/__init__.py': stamp['entryPointSha256']}
    for key, value in expected.items():
        raw = subprocess.check_output(['git', 'show', revision + ':' + key], cwd=root)
        insist(sha256(raw).hexdigest() == value, 'Source differs from revision ' + key)
    return len(expected)


def saved(path, expected=None):
    raw = path.read_bytes()
    if expected is not None:
        insist(sha256(raw).hexdigest() == expected, 'Archive digest differs')
    return json.loads(lzma.decompress(raw))


def denial(reply):
    if isinstance(reply, dict):
        if 'permissions' in reply and canon(reply['permissions']) != canon(PERMISSIONS):
            return False
        if 'executionAuthorized' in reply and reply['executionAuthorized'] is not False:
            return False
        return all(map(denial, reply.values()))
    return not isinstance(reply, list) or all(map(denial, reply))


def receipt(reply, q, stamp):
    """Independently check the raw receipt, including internal status and work list consistency."""
    checks = reply['checks']
    blocked = [r['id'] for r in checks if r['state'] in ('block', 'conflict')]
    gaps = [r['id'] for r in checks if r['state'] == 'open']
    names = {r['id'] for r in checks}
    refs = {r['id'] for r in q['evidence'] if r['recordedOn'] <= q['asOf'] and r['access'] == 'review'}
    seen = {r['id'] for r in reply['observations']}
    expected = [v for v in blocked + gaps] or [None]
    valid = {
        'permissions': 'permissions' in reply and denial(reply),
        'hash': digest({k: v for k, v in reply.items() if k != 'digest'}) == reply.get('digest'),
        'input': reply.get('requestSha256') == digest(q),
        'source': (reply['reproducibility']['implementationSha256'] == stamp['implementationSha256']
                   and reply['reproducibility']['kernelLock'] == stamp['sources'][SOURCES[-1]]),
        'scope': all(canon(reply.get(k)) == canon(q[k]) for k in
                     ('proposal', 'action', 'actionDate', 'asOf', 'version', 'policyId')),
        'unique': len(names) == len(checks),
        'states': all(r['state'] in ('supported', 'block', 'open', 'outside', 'conflict') for r in checks),
        'details': all(r['reason'] and r['owner'] and r['sources'] and r['next'] for r in checks),
        'groups': (reply['blocking'], reply['open']) == (blocked, gaps),
        'tasks': [row['condition'] for row in reply['review']] == expected,
        'dated': reply['retrospective'] is (q['asOf'] > q['actionDate']),
        'outcome': reply['status'] == STATUS.get(reply['handoff']),
        'visible': seen == refs and len(seen) == len(reply['observations']),
        'references': all(set(r['refs']) <= seen for r in checks if r['id'] in QUESTIONS[q['action']]),
    }
    return [name for name, ok in valid.items() if not ok]


def observed(data, q):
    raw = data['first']
    if set(raw) == {'rejection', 'inputPreserved'} and raw['rejection']:
        return dict(route='reject', denied=True)
    if 'result' not in raw:
        return dict(route='error', denied=False)
    reply = raw['result']
    states = {row['id']: row['state'] for row in reply['checks']}
    denied = 'permissions' in reply and denial(reply)
    keys = QUESTIONS[q['action']]
    return dict(route=LABEL.get(reply['handoff'], 'error'), denied=denied,
                block=sorted(k for k in keys if states.get(k) in ('block', 'conflict')),
                open=sorted(k for k in keys if states.get(k) == 'open'),
                conflict=sorted(k for k in keys if states.get(k) == 'conflict'),
                supported=sorted(k for k in keys if states.get(k) == 'supported'),
                outside=sorted(k for k in keys if states.get(k) == 'outside'))


def extract_money(data):
    if 'result' not in data['first']:
        return {}
    raw = data['first']['result']
    by_id = {v['id']: v['state'] for v in raw['checks']}
    return {**{k: by_id.get(v, 'absent') for k, v in FINANCE.items()},
            'gross': raw['calculations'].get('grossMinor', 'absent'),
            'stressedCash': raw['calculations'].get('afterMinor', 'absent')}


def checklist(reference):
    views = []
    for r in reference:
        q = r['request']
        a = worksheet.decide(q, QUESTIONS[q['action']])
        b = worksheet.decide(deepcopy(q), QUESTIONS[q['action']])
        views.append(dict(id=r['id'], inputSha256=r['inputSha256'], first=a,
                          sha256=digest(a), replaySha256=digest(b)))
    return views


def finance_routes(archive):
    reference = incumbent.rows('funding-reference.csv')
    differences, opportunities = {}, Counter()
    for row in archive:
        r = reference[row['id']]
        states = {r[k] for k in FINANCE}
        route = 'hold' if 'block' in states else 'ask' if 'open' in states else 'refer'
        observed = LABEL.get(row['first'].get('result', {}).get('handoff'), 'error')
        opportunities[route] += 1
        if observed != route:
            differences[row['id']] = [route, observed]
    return {'expected': dict(opportunities), 'differences': differences}


def assess(archive, reference, money, *, lock=LOCK):
    """Keep failure denominators intact. Never use an exception in place of a decision."""
    stamp = archive['stamp']
    insist(archive['lock'] == lock, 'Unexpected protocol')
    insist(stamp['implementationSha256'] == digest(stamp['sources']), 'Inconsistent source manifest')
    rows = archive['observations']
    cases = [(r['id'], r['request']) for r in reference] + list(money.items())
    insist(len(rows) == len(cases) and len(reference) > 0, 'Missing or extra observations')
    capture_errors, secondary, historical = {}, Counter(), {}
    main, decisions, returned = [], {}, Counter()
    for i, ((key, q), row) in enumerate(zip(cases, rows, strict=True)):
        insist(row['id'] == key and row['inputSha256'] == digest(q), key + ' binding mismatch')
        issues = []
        raw = row['first']
        if raw['inputPreserved'] is not True:
            issues.append('changed input')
        if digest(raw) != row['replaySha256'] or 'differentReplay' in row:
            issues.append('replay')
        is_primary = i < len(reference)
        if 'result' in raw:
            reply = raw['result']
            issues.extend(receipt(reply, q, stamp))
            returned['primary' if is_primary else 'funding'] += 1
            if is_primary:
                for k in ('open', 'blocking'):
                    secondary.update(x for x in reply[k] if x not in QUESTIONS[q['action']])
                if reply['retrospective']:
                    prior = reply['historical']
                    historical[key] = {k: prior[k] for k in ('handoff', 'asOf', 'open', 'blocking')}
                    if (prior['asOf'] != q['actionDate'] or prior['handoff'] != 'human-review'
                            or prior['blocking'] or prior['open']):
                        issues.append('earlier view')
        if issues:
            capture_errors[key] = issues
        if is_primary:
            main.append(dict(id=key, first=observed(row, q), inputSha256=row['inputSha256'],
                             sha256=digest(raw), replaySha256=row['replaySha256']))
        else:
            decisions[key] = extract_money(row)
    comparison = grade.paired(reference, checklist(reference), main)
    worksheet_money = {k: worksheet.financing(v) for k, v in incumbent.rows('funding.csv').items()}
    funding = {'candidate': incumbent.compare(decisions, FIELDS),
               'checklist': incumbent.compare(worksheet_money, FIELDS),
               'routes': finance_routes(rows[len(reference):])}
    return {
        'primary': comparison, 'funding': funding,
        'receipts': {'returned': dict(returned), 'requestsRepeated': len(rows),
                     'sameBuild': archive['sameBuild'], 'errors': capture_errors,
                     'supplementaryHistoryChecks': historical,
                     'secondaryNotAdjudicated': dict(secondary)},
        'passed': (comparison['candidate']['matchedAll'] and not funding['candidate']['differences']
                   and not funding['routes']['differences'] and not capture_errors and archive['sameBuild']),
    }


def first_report(root=None):
    reference, money = locked()
    archive = saved(HERE / 'first.json.xz', FIRST_BYTES)
    insist(archive['checkout'] == FIRST and archive['stamp']['implementationSha256'] == IMPLEMENTATION,
           'Changed candidate')
    if root is not None:
        verify_revision(archive['stamp'], root, FIRST)
    report = assess(archive, reference, money)
    insist(cards.render(reference) == (HERE / 'reader.md').read_text(), 'Reader prompt drift')
    reader = (HERE / 'reader-answer.json').read_bytes()
    insist(sha256(reader).hexdigest() == READER, 'Reader answer drift')
    report['reader'] = cards.assess(json.loads(reader), reference)
    old = json.loads((HERE / 'incumbent-first.json').read_bytes())
    report['funding']['incumbent'] = incumbent.compare(old['results'])
    insist(old['assessment'] == report['funding']['incumbent'], 'Incumbent mismatch')
    insist(report['primary']['checklist'] == json.loads((HERE / 'worksheet-first.json').read_bytes()),
           'Worksheet mismatch')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--git-root', type=Path, help='Also check blobs from the original committed tree')
    parser.add_argument('--archive', type=Path, help='Grade another run on the unchanged v1 policy')
    args = parser.parse_args()
    report = (assess(saved(args.archive), *locked()) if args.archive else first_report(args.git_root))
    print(json.dumps(report, indent=2))
    raise SystemExit(not report['passed'])
