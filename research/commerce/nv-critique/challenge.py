"""Exploratory comparisons on the frozen, fictional commitment study. Local only."""
from collections import Counter
from copy import deepcopy
from datetime import date, timedelta
from hashlib import sha256
import argparse
import csv
import json
import lzma
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TRIAL = HERE.parent / 'counterfactual-test'
ROOT = HERE.parents[2]
BASE = {
    'design.md': '6a77c64fbf665f84f849b6db7d09bedb9c963c8933d09b2347e99adbb85cf4aa',
    'first.json.xz': '736394b3b7d5ea85624fa3f97600b35021957c097bba8a6538c3f77999122897',
    'worksheet.json.xz': 'b5567a5330f96a2905ce176324cead6e34f6af9315a826171af7975476ac2fa3',
    'key.tsv': '16657c8c91a79bae84b21574bee74d9dd32411523e90a179fcabcf233b12ef1e',
    'study-lock.json': '38a72dec631782b66f3d7bba9c3330fb9b6191e5962614417ca700d9d1fd8c0e',
    'deck.py': 'fc2b99f5bb0531dae1b277a5891a9d5d1fc7a0b527389f8e64e18a88c113c441',
    'worksheet.py': 'a3b5fe2aaa3b9419edfa70b8a492aa58e698b894a27d99ecbce36e3d16986d66',
}
METHOD = '0ac8547b8afd23f59b7bf3b311ff2cde1cb0b7b7cdf74b07d6ac26cf6757d7c7'
FIELDS = ('handoff', 'blocking', 'open', 'exposureMinor', 'option', 'permissions', 'visible')
LAGS = (0, 1, 2, 3, 4, 5, 7)


def require(claim, detail):
    if not claim:
        raise ValueError(detail)


def digest(obj):
    body = json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)
    return sha256(body.encode()).hexdigest()


def read_originals():
    for name, value in BASE.items():
        folder = HERE if name == 'design.md' else TRIAL
        require(sha256((folder / name).read_bytes()).hexdigest() == value, name)
    blobs = [json.loads(lzma.decompress((TRIAL / name).read_bytes()))
             for name in ('first.json.xz', 'worksheet.json.xz')]
    archives = [{r['id']: r for r in group} for group in (blobs[0]['observations'], blobs[1])]
    with (TRIAL / 'key.tsv').open(encoding='utf-8') as stream:
        rows = {r['key']: r for r in csv.DictReader(stream, delimiter='\t')}
    require(len(rows) == 344 and all(rows.keys() == arch.keys() for arch in archives), 'roster')
    for key, source in rows.items():
        for arch in archives:
            require(arch[key]['input'] == source['inputSha256'], key + ' packet digest')
    return rows, archives


def common(ans):
    values = {k: sorted(ans[k]) if k in ('open', 'blocking', 'visible') else ans[k] for k in FIELDS}
    require(values['permissions'] == dict(approve=False, authorize=False, execute=False, release=False),
            'authority')
    return values


def history(rows, archives):
    out = {}
    for case, row in rows.items():
        if row['handoff'] == 'reject':
            continue
        left, right = (common(arc[case]['first']['answer']) for arc in archives)
        require(left == right, case + ' baseline difference')
        require(left['handoff'] == row['handoff'] and left['blocking'] == sorted(row['blocking'].split())
                and left['open'] == sorted(row['open'].split()), case + ' key mismatch')
        out[case] = left
    require(len(out) == 324, 'baseline denominator')
    return out


def name(i, arm):
    return f'K{i:03d}{arm}'


def changes(left, right, groups):
    routes = Counter()
    different, issues, same_scope = [], [], []
    for i in groups:
        a, b = left[i], right[i]
        routes[a['handoff'] + ' => ' + b['handoff']] += 1
        if a['handoff'] != b['handoff']:
            different.append(i)
        if (a['open'], a['blocking']) != (b['open'], b['blocking']):
            issues.append(i)
        if a == b:
            same_scope.append(i)
    return dict(transitions=dict(routes), changedRoutes=different, changedIssues=issues,
                identicalIncludingVisible=len(same_scope))


def collate(baseline):
    arms = {a: {n: baseline[name(n, a)] for n in range(1, 82)} for a in 'ABCD'}
    pairs = {k: changes(arms[k[0]], arms[k[1]], range(1, 82)) for k in ('BA', 'AC', 'CD', 'AD')}
    for k, result in pairs.items():
        result['routeChanges'] = len(result['changedRoutes'])
        result['issueChanges'] = len(result['changedIssues'])
    return arms, pairs


def design_probes(deck):
    # Only the submitted fields differ. The real-world premise is given separately in the paper.
    q = deck.packet()
    q['events'].append(deck.event('letter', 'alert', 'reported', channel='public', known=deck.date(4)))
    yield 'request-flag', q, 'D'
    q = deepcopy(q)
    deck.change(q, 'letter', key='restriction', value='barred')
    yield 'request-as-prohibition', q, 'D'
    q = deck.packet()
    q['events'].append(deck.event('watch', 'watch', 'change', channel='public',
                                  known=deck.date(4), **{'from': deck.date(4)}))
    yield 'reviews-known-on-second', q, 'D'
    q = deepcopy(q)
    for key in ('p', 'r'):
        deck.change(q, key, known=deck.date(7))
    yield 'reviews-received-on-seventh', q, 'D'
    q = deepcopy(q)
    for key in ('p', 'r'):
        deck.change(q, key, known=deck.date(4))
    yield 'reviews-same-day', q, 'D'
    q = deck.packet()
    deck.change(q, 's10', roots=['origin'])
    deck.change(q, 'v10', roots=['origin'])
    yield 'shared-original', q, 'D'
    q = deepcopy(q)
    deck.change(q, 'v10', roots=['apparentlyDifferent'])
    yield 'hidden-original', q, 'D'


def test_pairs(deck, worksheet, engine, rows, arms):
    def compare(packet, when, actor, arm):
        args = [packet, when, actor, arm]
        left = common(worksheet.assess(*deepcopy(args)))
        if engine:
            right = common(engine.assess(*deepcopy(args)))
            require(left == right, 'different procedures, ' + digest(args))
        return left

    generated = {row['id']: row['input'] for row in deck.cases()}
    require(generated.keys() == rows.keys(), 'generated roster')
    for code, args in generated.items():
        require(digest(args) == rows[code]['inputSha256'], code + ' source drift')
    results = {}
    steps = {lag: {} for lag in LAGS}
    switches = {arm: {} for arm in ('A', 'C')}
    changed = Counter()
    for i in range(1, 82):
        original, day, actor, _ = generated[name(i, 'D')]
        require(all(generated[name(i, arm)][:3] == [original, day, actor] for arm in 'ABC'),
                name(i, 'D') + ' changed packet')
        for arm, channels in [('A', ('shared', 'network')), ('C', ('network',))]:
            packet = deepcopy(original)
            ids = [e['id'] for e in packet['events'] if e['channel'] in channels]
            changed[arm + '-input'] += bool(ids)
            changed[arm + '-visible'] += bool(set(ids) & set(arms['D'][i]['visible']))
            for e in packet['events']:
                if e['channel'] in channels:
                    e['channel'] = 'local' if arm == 'A' else 'shared'
            switches[arm][i] = compare(packet, day, actor, arm)
        for lag in LAGS:
            packet = deepcopy(original)
            cutoff = date.fromisoformat(day)
            packet['events'] = [e for e in packet['events'] if e['channel'] != 'network' or
                                date.fromisoformat(e['known']) + timedelta(days=lag) <= cutoff]
            steps[lag][i] = compare(packet, day, actor, 'D')
    require(steps[0] == arms['D'], 'zero lag did not restore archived decisions')
    results['alternativeDelivery'] = {k: changes(arms['D'], v, range(1, 82)) for k, v in switches.items()}
    results['groupsWithModifiedChannel'] = dict(changed)
    for i in range(58, 67):
        q, day, _, _ = generated[name(i, 'D')]
        require(q['optionThrough'] == '2025-06-08' and day == f'2025-06-{i-56:02d}', 'sequence')
    results['networkDelay'] = []
    for lag, outcomes in steps.items():
        diff = changes(arms['C'], outcomes, range(1, 82))
        sequence = {i: outcomes[i]['handoff'] for i in range(58, 67)}
        first = next((i - 56 for i, ans in sequence.items() if ans == 'hold-proposal'), None)
        results['networkDelay'].append(dict(calendarDays=lag, changedRoutesVsC=diff['changedRoutes'],
                                           changedIssuesVsC=diff['changedIssues'],
                                           changedRoutesVsD=changes(arms['D'], outcomes, range(1, 82))['changedRoutes'],
                                           firstJuneDayOfHold=first,
                                           marginDays=None if first is None else 8 - first))
    probes = {}
    for label, packet, arm in design_probes(deck):
        ans = compare(packet, deck.date(8), 'exporter', arm)
        probes[label] = {k: ans[k] for k in ('handoff', 'blocking', 'open')}
        probes[label]['inputSha256'] = digest([packet, deck.date(8), 'exporter', arm])
    results['representation'] = probes
    return results


def run(both):
    rows, archives = read_originals()
    arms, pairs = collate(history(rows, archives))
    sys.path[:0] = [str(TRIAL), str(ROOT)]
    import deck
    import worksheet
    engine = None
    if both:
        from wse.commerce import intervention as engine
        require(sha256(Path(engine.__file__).read_bytes()).hexdigest() == METHOD,
                'method changed. Keep the archived run separate.')
    require(Path(deck.__file__).resolve() == (TRIAL / 'deck.py').resolve(), 'different case builder')
    require(Path(worksheet.__file__).resolve() == (TRIAL / 'worksheet.py').resolve(), 'different worksheet')
    extra = test_pairs(deck, worksheet, engine, rows, arms)
    return {'edition': 'nvidia-critique-pairs/1', 'base': BASE, 'methodAtTest': METHOD,
            'validComparisons': 324, 'validGroups': 81, 'original': pairs, 'additional': extra}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--both', action='store_true', help='also execute WSE on each changed packet, needs Lean binary')
    parser.add_argument('--show', action='store_true', help='output the full comparison')
    args = parser.parse_args()
    result = run(args.both)
    if args.show:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        require(json.loads((HERE / 'paired.json').read_text(encoding='utf-8')) == result, 'result drift')
        print('Archived pairs and additional comparisons match with ' +
              ('both procedures.' if args.both else 'the independent worksheet only.'))
