"""Independent integer-cent cases for facility.md. This module never imports the target."""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import json

SPEC = '93a508e131a4c89ad2cfee6f034f979f73756ca4'
BODY = 'c0870a714678d1306330d9174ab60842ac6d0db26f9da112d8e38706dd4e0f15'
M = 10 ** 12


def pack(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(',', ':'),
                       allow_nan=False) + '\n').encode('ascii')


def pair(n):
    return n, n


def fixture(w, p, cash, gross, first, second, relation, pool):
    return dict(warehouse=w, production=p, cash=cash[0], cashBest=cash[1], gross=gross,
                first=first[0], firstBest=first[1], second=second[0], secondBest=second[1],
                relation=relation, pool=pool[0], poolBest=pool[1])


def answer(state, total, maximum, fixed):
    return dict(state=state, total=total, maximum=maximum, otherAfterWarehouse=fixed)


def grid():
    # Full cross product. Limits are exact, unknown with an upper certificate, or unbounded.
    draws = (0, 1, 2)
    opts = tuple(map(pair, draws)) + tuple((None, b) for b in (*draws, None))
    liquid = opts + (pair(-1), (None, -1))
    gross_set = (*draws, -1, None)
    recoveries = tuple(('shared', b) for b in opts) + (
        ('independent', pair(None)), ('unknown', pair(None)))
    for cash, gross, a, b, (relation, pool) in product(liquid, gross_set, opts, opts, recoveries):
        # Enumerate all feasible allocations. There is no formula for the frontier here.
        known = (relation != 'unknown' and None not in (cash[0], gross, a[0], b[0])
                 and (relation != 'shared' or pool[0] is not None))
        feasible = []
        if known:
            for x, y in product(draws, repeat=2):
                if x > a[0] or y > b[0]:
                    continue
                if x + y > gross or x + y > cash[0]:
                    continue
                if relation == 'shared' and x + y > pool[0]:
                    continue
                feasible.append((x, y))
        capacity = max((x + y for x, y in feasible), default=None)
        for w, p in product(draws, repeat=2):
            if known:
                state = 'supported' if (w, p) in feasible else 'block'
            else:
                # Test only established inequalities. Unknowns have no fabricated values.
                cuts = ((w, a[1]), (p, b[1]), (w + p, cash[1]),
                        (w + p, gross), (w + p, pool[1]))
                exceeded = any(upper is not None and n > upper for n, upper in cuts)
                state = 'block' if exceeded else 'open'
            residual = max((y for x, y in feasible if x == w), default=None)
            group = relation + ('-complete' if known else '-partial')
            yield group, fixture(w, p, cash, gross, a, b, relation, pool), answer(
                state, w + p, capacity, residual)


def hand():
    # Direct labels. Test a balanced split, saturation, one-cent excess, deficits and
    # exact integer range limits without computing a synthetic large-scale optimum.
    yield 'specimen', fixture(2000000, 1500000, pair(3500000), 4000000, pair(4250000),
                             pair(4250000), 'shared', pair(4250000)), answer(
                                 'supported', 3500000, 3500000, 1500000)
    def exact(w, p, c=M, g=M, first=M, second=M, pool=None):
        return fixture(w, p, pair(c), g, pair(first), pair(second),
                       'independent' if pool is None else 'shared', pair(pool))
    for facts, label, n, cap, rest in [
        (exact(M, M), 'block', 2 * M, M, 0),
        (exact(M, 0, pool=M), 'supported', M, M, 0),
        (exact(0, M), 'supported', M, M, M),
        (exact(M - 1, 1, pool=M), 'supported', M, M, 1),
        (exact(M - 1, 2, pool=M), 'block', M + 1, M, 1),
        (exact(M - 1, 0, pool=M - 2), 'block', M - 1, M - 2, None),
        (exact(1, 1, c=-M), 'block', 2, None, None),
        (exact(0, 0, g=-M), 'block', 0, None, None),
        (exact(0, 0, first=127, second=359), 'supported', 0, 486, 359),
        (exact(127, 359, first=127, second=359), 'supported', 486, 486, 359),
        (exact(128, 358, first=127, second=359), 'block', 486, 486, None),
        (exact(126, 360, first=127, second=359), 'block', 486, 486, 359),
        (exact(127, 359, first=127, second=359, pool=485), 'block', 486, 485, 358),
        (exact(127, 358, first=127, second=359, pool=485), 'supported', 485, 485, 358),
        (exact(1, 1, first=1, second=2, pool=1), 'block', 2, 1, 0),
        (exact(0, 0, first=0, second=0, pool=M), 'supported', 0, 0, 0),
    ]:
        yield 'hand-exact', facts, answer(label, n, cap, rest)
    for facts, label, n in [
        (fixture(0, 0, (None, -M), M, pair(M), pair(M), 'unknown', pair(None)), 'block', 0),
        (fixture(M, 1, (None, M), None, pair(M), pair(M), 'unknown', pair(None)), 'block', M + 1),
        (fixture(M, 1, pair(None), None, pair(M), pair(M), 'unknown', pair(None)), 'open', M + 1),
        (fixture(1, 0, pair(M), M, (None, 1), pair(M), 'independent', pair(None)), 'open', 1),
        (fixture(0, 0, pair(M), M, pair(M), (None, 0), 'shared', pair(M)), 'open', 0),
        (fixture(1, 0, (None, 1), None, (None, 1), (None, 0), 'shared', (None, 0)), 'block', 1),
    ]:
        yield 'hand-partial', facts, answer(label, n, None, None)


def malformed():
    normal = fixture(1, 1, pair(2), 2, pair(2), pair(2), 'shared', pair(2))
    for bad in (None, False, 0, 0.5, [], {}, 'data', [normal]):
        yield 'container', bad, 'ValueError'
    for field in normal:
        yield 'missing', {k: v for k, v in normal.items() if k != field}, 'ValueError'
        for bad in (True, False, 1.0, '1', [], {}, [1]):
            yield 'type', {**normal, field: bad}, 'ValueError'
    for key in ('warehouse', 'production', 'relation'):
        yield 'required-null', {**normal, key: None}, 'ValueError'
    for key in ('warehouse', 'production', 'gross', 'cash', 'first', 'second', 'pool'):
        signed = key in ('cash', 'gross')
        for val in (M + 1, -M - 1 if signed else -1, 10 ** 50):
            patch = {key: val}
            if key not in ('warehouse', 'production', 'gross'):
                patch[key + 'Best'] = val
                yield 'bound-range', {**normal, key: None, key + 'Best': val}, 'ValueError'
            yield 'range', {**normal, **patch}, 'ValueError'
    for key in ('cash', 'first', 'second', 'pool'):
        for bad in (None, 1, 3):
            yield 'inconsistent', {**normal, key + 'Best': bad}, 'ValueError'
    for relation in ('unknown', 'independent'):
        for limits in ((None, 1), (0, 0), (1, 1)):
            yield 'pool-shape', {**normal, 'relation': relation, 'pool': limits[0],
                                 'poolBest': limits[1]}, 'ValueError'
    for bad in ('', 'SHARED', 'shared ', 'combined', 'uncertain', 1):
        yield 'relation', {**normal, 'relation': bad}, 'ValueError'
    for key, val in (('date', '2025-02-30'), ('extra', 0), ('approval', True), ('grossBest', 2)):
        yield 'extra', {**normal, key: val}, 'ValueError'


def cases():
    yield from grid()
    yield from hand()
    yield from malformed()


def freeze():
    digest = sha256()
    classes = Counter()
    expected = Counter()
    unique = 0
    for unique, (group, facts, expected_value) in enumerate(cases(), start=1):
        digest.update(pack([unique, group, facts, expected_value]))
        label = expected_value if isinstance(expected_value, str) else expected_value['state']
        classes[group + '/' + label] += 1
        expected[label] += 1
    return dict(specCommit=SPEC, specSha256=BODY, oracleSha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                streamSha256=digest.hexdigest(), rows=unique, labels=dict(expected), groups=dict(classes))


if __name__ == '__main__':
    print(json.dumps(freeze(), sort_keys=True, indent=2))
