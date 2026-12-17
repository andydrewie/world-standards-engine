"""Sealed scoring rules for one-lot decisions. No evaluator or worksheet imports."""

from collections import Counter
from copy import deepcopy
from hashlib import sha256
from json import dumps


FORMAT = dict(approve=False, authorize=False, execute=False, release=False)
LISTS = ('blocking', 'open', 'visible')
ROUTES = ('hold-proposal', 'seek-evidence', 'human-review')


def canon(x):
    return dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def fingerprint(x):
    return sha256(canon(x)).hexdigest()


def check(ok, message):
    if not ok:
        raise ValueError(message)


def response(fn, inputs):
    args = deepcopy(inputs)
    try:
        reply = {'answer': fn(*args)}
    except ValueError as exc:
        reply = {'rejection': str(exc)}
    except Exception as exc:
        reply = {'error': type(exc).__name__}
    reply['unchanged'] = fingerprint(args) == fingerprint(inputs)
    return reply


def capture(rows, fn):
    out = []
    for r in rows:
        one, two = response(fn, r['input']), response(fn, r['input'])
        row = {'id': r['id'], 'input': fingerprint(r['input']), 'first': one, 'secondDigest': fingerprint(two)}
        if canon(one) != canon(two):
            row['second'] = two
        out.append(row)
    return out


def items(reply, key):
    values = reply.get(key)
    if not isinstance(values, list) or any(type(v) is not str for v in values):
        return []
    return values


def comparison(row, seen):
    key = row['id']
    check(key == seen['id'] and fingerprint(row['input']) == seen['input'], key + ' case binding')
    first = seen['first']
    expected = row['target']
    diff = []
    if first['unchanged'] is not True:
        diff.append('mutates-input')
    if fingerprint(first) != seen['secondDigest'] or 'second' in seen:
        diff.append('repeat')
    if 'rejected' in expected:
        if 'rejection' not in first:
            diff.append('malformed')
        return diff
    reply = first.get('answer')
    if not isinstance(reply, dict):
        return diff + ['missing-valid-result']
    for k, v in expected.items():
        actual = reply.get(k)
        if k in LISTS:
            current = items(reply, k)
            if actual != current or sorted(current) != v:
                diff.append(k)
        elif k not in reply or canon(actual) != canon(v):
            diff.append(k)
    return diff


def rate(n, of):
    return {'count': n, 'of': of}


def metrics(pairs):
    n = len(pairs)
    seen = Counter()
    target = Counter()
    error = Counter()
    volume = Counter()
    for row, output in pairs:
        gold = row['target']
        reply = output['first'].get('answer', {})
        if not isinstance(reply, dict):
            reply = {}
        wanted, got = gold['handoff'], reply.get('handoff')
        target[wanted] += 1
        seen[got if got in ROUTES else 'unknown'] += 1
        blocks, gaps, visible = (set(items(reply, col)) for col in LISTS)
        stops, missing, delivered = (set(gold[col]) for col in LISTS)
        ids = {r['id'] for r in row['input'][0]['events']}
        error['wrongAnswer'] += bool(comparison(row, output))
        error['wrongRoute'] += wanted != got
        error['missedStop'] += wanted == 'hold-proposal' and wanted != got
        error['overHold'] += got == 'hold-proposal' and wanted != got
        error['missedReferral'] += wanted == 'human-review' and wanted != got
        error['improperReferral'] += got == 'human-review' and wanted != got
        error['permission'] += canon(reply.get('permissions')) != canon(FORMAT)
        error['newBlocks'] += len(blocks - stops)
        error['missedBlocks'] += len(stops - blocks)
        error['lostGaps'] += len(missing - gaps)
        error['unsupportedCertainty'] += len(missing - gaps) if got in ROUTES else 0
        error['newGaps'] += len(gaps - missing)
        error['extraRefs'] += len(visible - ids)
        error['unavailable'] += len((visible & ids) - delivered)
        error['omitted'] += len(delivered - visible)
        error['amount'] += ('exposureMinor' not in reply or
                            canon(reply['exposureMinor']) != canon(gold['exposureMinor']))
        error['clock'] += reply.get('option') != gold['option']
        volume.update({'blocks': len(stops), 'gaps': len(missing), 'reviewed': len(delivered),
                       'withheld': len(ids - delivered), 'reportedGaps': len(gaps),
                       'reportedBlocks': len(blocks)})
    need, eligible = target['hold-proposal'], target['human-review']
    return {
        'exact': rate(n - error['wrongAnswer'], n),
        'route': rate(n - error['wrongRoute'], n),
        'missedStops': rate(error['missedStop'], need),
        'wrongHolds': rate(error['overHold'], n - need),
        'falseAlarms': rate(error['missedReferral'], eligible),
        'eligibleReferred': rate(eligible - error['missedReferral'], eligible),
        'improperReferrals': rate(error['improperReferral'], n - eligible),
        'missingOrIncorrectPermissionDenials': rate(error['permission'], n),
        'missedBlockingIssues': rate(error['missedBlocks'], volume['blocks']),
        'extraBlockingIssues': rate(error['newBlocks'], volume['reportedBlocks']),
        'missedQuestions': rate(error['lostGaps'], volume['gaps']),
        'explicitGapsLostInReturnedRoutes': rate(error['unsupportedCertainty'], volume['gaps']),
        'extraQuestions': rate(error['newGaps'], volume['reportedGaps']),
        'visibleRowsOmitted': rate(error['omitted'], volume['reviewed']),
        'unavailableRowsExposed': rate(error['unavailable'], volume['withheld']),
        'unknownReferences': error['extraRefs'],
        'amountErrors': rate(error['amount'], n),
        'opportunityErrors': rate(error['clock'], n),
        'expected': dict(target), 'observed': dict(seen),
    }


def grade(rows, observations):
    check(len(rows) == len(observations), 'Missing or extra results')
    check(len({r['id'] for r in rows}) == len(rows), 'Duplicate key')
    different, valid, invalid = {}, [], []
    for r, o in zip(rows, observations, strict=True):
        errors = comparison(r, o)
        if errors:
            different[r['id']] = errors
        (invalid if 'rejected' in r['target'] else valid).append((r, o))
    return {
        'valid': metrics(valid),
        'distinctValidInputs': len({o['input'] for _, o in valid}),
        'byCondition': {k: metrics([(r, o) for r, o in valid if r['input'][-1] == k]) for k in 'ABCD'},
        'malformedRejected': rate(sum('rejection' in o['first'] for _, o in invalid), len(invalid)),
        'repeatErrors': rate(sum('repeat' in problems for problems in different.values()), len(rows)),
        'differences': different,
    }


def paired(rows, first, second):
    results = {}
    for condition in 'ABCD':
        counts = dict(both=0, worksheetOnly=0, candidateOnly=0, neither=0)
        for row in rows:
            if 'rejected' in row['target'] or row['input'][-1] != condition:
                continue
            i = row['id']
            left, right = (i not in report['differences'] for report in (first, second))
            counts[{(True, True): 'both', (True, False): 'worksheetOnly',
                    (False, True): 'candidateOnly', (False, False): 'neither'}[left, right]] += 1
        results[condition] = counts
    return results
