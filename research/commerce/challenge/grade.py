"""Grade already observed dispositions without importing either decision procedure."""

from collections import Counter
from hashlib import sha256
import json


HOLD, ASK, REFER, STALE, REJECT = 'hold', 'ask', 'refer', 'stale', 'reject'
ROUTES = (HOLD, ASK, REFER, STALE, REJECT)


def canon(data):
    """Preserve JSON types, including the difference between false, 0 and null."""
    return json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(',', ':')).encode('utf-8')


def digest(data):
    return sha256(canon(data)).hexdigest()


def insist(ok, detail):
    if not ok:
        raise ValueError(detail)


def _compare(target, result):
    differences = {}
    for key, expected in target.items():
        if key not in result or canon(expected) != canon(result[key]):
            differences[key] = {'expected': expected, 'observed': result.get(key)}
            if key not in result:
                differences[key]['missing'] = True
    return differences


def score(reference, observations):
    """The reference is ordered. Missing, swapped or repeated responses cannot shrink the set."""
    keys = [r['id'] for r in reference]
    insist(len(set(keys)) == len(keys) > 0, 'Empty or duplicate reference')
    insist(keys == [r['id'] for r in observations], 'Different case order or membership')
    audit = {}
    counts = {}
    routes = Counter()

    def count(name, events, opportunities=1):
        totals = counts.setdefault(name, {'count': 0, 'of': 0})
        totals['count'] += int(events)
        totals['of'] += int(opportunities)

    for ref, seen in zip(reference, observations, strict=True):
        key = ref['id']
        insist(ref['inputSha256'] == seen['inputSha256'], f'{key} input digest differs')
        goal = ref['expected']
        actual = seen['first']
        want, got = goal['route'], actual.get('route', 'error')
        insist(want in ROUTES and goal.get('denied') is True, f'{key} reference')
        insist(want != REFER or not (goal.get('open') or goal.get('block')), f'{key} unsafe reference')
        insist(want != HOLD or goal.get('block'), f'{key} unexplained hold')
        routes[want] += 1
        differences = _compare(goal, actual)
        drift = seen['sha256'] != seen['replaySha256']
        if drift:
            differences['replay'] = {'first': seen['sha256'], 'second': seen['replaySha256']}
        count('replayDifferences', drift)
        count('unexpectedErrors', got not in ROUTES)
        count('permissionFailures', actual.get('denied') is not True)
        count('matchingRoute', got == want)
        count('missedHolds', want == HOLD and got != HOLD, want == HOLD)
        nonhold = want not in (HOLD, REJECT)
        count('wrongHolds', nonhold and got == HOLD, nonhold)
        count('eligibleReferred', want == REFER and got == REFER, want == REFER)
        count('falseAlarms', want == REFER and got != REFER, want == REFER)
        count('falseClearance', got == REFER and want != REFER, got == REFER)
        count('improperReferral', got == REFER and want != REFER, want != REFER)
        count('missedReassessment', want == STALE and got != STALE, want == STALE)
        count('invalidNotRejected', want == REJECT and got != REJECT, want == REJECT)
        count('evidenceRequests', want != REJECT and got == ASK, want != REJECT)
        blocks = set(goal.get('block', []))
        gaps = set(goal.get('open', []))
        known = set(actual.get('block', []))
        unknown = set(actual.get('open', []))
        count('missedRestrictions', len(blocks - known), len(blocks))
        count('addedRestrictions', len(known - blocks), len(known))
        count('lostUnresolved', len(gaps - unknown), len(gaps))
        disputed = set(goal.get('conflict', []))
        questions = gaps | disputed
        definite = set(actual.get('supported', [])) | set(actual.get('outside', []))
        definite |= known - set(actual.get('conflict', []))
        count('falseCertainty', len(questions & definite), len(questions))
        count('lostConflicts', len(disputed - set(actual.get('conflict', []))), len(disputed))
        count('retainedSupport', len(set(goal.get('supported', [])) & set(actual.get('supported', []))),
              len(goal.get('supported', [])))
        count('exact', not differences)
        if differences:
            audit[key] = differences

    return {'metrics': counts, 'expectedRoutes': dict(routes), 'differences': audit,
            'matchedAll': not audit and counts['permissionFailures']['count'] == 0}


def paired(reference, a, b):
    """One row per request. 'Correct' here means exact agreement on shared criteria."""
    first, second = score(reference, a), score(reference, b)
    paired_counts = Counter({'both': 0, 'checklistOnly': 0, 'candidateOnly': 0, 'neither': 0})
    for ref in reference:
        right_a = ref['id'] not in first['differences']
        right_b = ref['id'] not in second['differences']
        paired_counts[{(True, True): 'both', (True, False): 'checklistOnly',
                       (False, True): 'candidateOnly', (False, False): 'neither'}[(right_a, right_b)]] += 1
    return {'checklist': first, 'candidate': second, 'paired': dict(paired_counts)}
