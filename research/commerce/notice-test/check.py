"""Offline integrity and counts. --full executes the two historical candidates again."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import argparse
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
JOBS = {
    'first.json': ('trial.py',),
    'repaired.json': ('repeat.py', 'trial'),
    'docket.json': ('comparison.py',),
    'docket-repaired.json': ('repeat.py', 'docket'),
    'exchange.json': ('exchange.py',),
}


def check(value, condition):
    if not value:
        raise ValueError(condition)


def read(name):
    return json.loads((HERE / name).read_bytes())


def rerun(name):
    script, *args = JOBS[name]
    raw = subprocess.check_output([sys.executable, '-I', '-B', HERE / script, *args])
    check(raw == (HERE / name).read_bytes(), 'different result for ' + name)
    return name


def summarize(full):
    for file, expected in read('pins.json').items():
        check(sha256((HERE / file).read_bytes()).hexdigest() == expected, file)
    sys.path.insert(0, str(HERE))
    import repeat
    import trial
    check(read('pins.json')['expectations.md'] == trial.PLAN_HASH ==
          (HERE / 'plan.sha256').read_text().split()[0], 'plan')
    exchange = read('exchange.json')
    results = []
    for short, general, version, ref in [
        ('first.json', 'docket.json', 'original', trial.FIRST),
        ('repaired.json', 'docket-repaired.json', 'repaired', repeat.REPAIR),
    ]:
        main, docket, swap = read(short), read(general), exchange[version]
        check(main['candidate'] == docket['commit'] == swap['commit'] == ref, 'revision')
        check(main['moduleSha256'] == docket['moduleSha256'], 'module')
        t = main['traces']
        check(not t['issues'] and t['firstDayRepeats'] == len(t['rows']) == 16, 'trace issues')
        check(len({(r['name'], r['actor']) for r in t['rows']}) == 16, 'duplicate desk')
        check(not docket['differences'] and len(docket['independent']) == 21, 'docket')
        for r in t['rows']:
            check(docket['independent'][r['name']][r['actor']] == r['day'], 'comparison')
            check(r['positiveDays'] == r['day'].count('R'), 'positive count')
        sequences = [s for c in docket['independent'].values() for s in c.values()]
        for summary, seq, all_key, total in [
                (t, [r['day'] for r in t['rows']], 'totals', t['observations']),
                (docket, sequences, 'total', docket['matched'])]:
            check(sum(map(len, seq)) == total, 'denominator')
            check(Counter(''.join(seq)) == summary[all_key] and
                  Counter(r[-1] for r in seq) == summary['deadline'], 'outcome counts')
        challenges = main['challenges']
        check([c['id'] for c in challenges] == [f'R{i:02d}' for i in range(9, 15)], 'probes')
        check(all(c['noAuthority'] and c['internal'] != 'human-review' for c in challenges), 'probe')
        check(all(c['stops'] and c['internal'] == 'hold-proposal' for c in challenges[-2:]), 'stop')
        available = Counter(r['public'].split(':')[0] for r in challenges)
        check(available == {'unavailable': 3, 'rejected': 3}, 'outer probe accounting')
        matrix = swap['matrix']
        cross = sum(row['accepted'] for row in matrix if row['fromCase'] != row['toCase'])
        proper = sum(row['accepted'] for row in matrix if row['fromCase'] == row['toCase'])
        check(proper == 26 and cross == (26 if ref == trial.FIRST else 0), 'receipt mismatch')
        if ref == repeat.REPAIR:
            check(all(row['priorAccepted'] == 0 for row in matrix), 'unmigrated extract accepted')
        results.append(dict(candidate=ref, locked=t['totals'], terminal=t['deadline'],
                            publicProbes=available, docketComparisons=docket['matched'],
                            matchedOwn=proper, acceptedAcross=cross,
                            wrongRevisionAtDeadline=swap['crossScopeDeadline']['accepted']))
    check(read('docket.json')['independent'] == read('docket-repaired.json')['independent'],
          'changed handoff')
    runs = []
    if full:
        with ThreadPoolExecutor(max_workers=2) as pool:
            runs = list(pool.map(rerun, JOBS))
    return dict(versions=results, freshReruns=runs)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--full', action='store_true')
    print(json.dumps(summarize(p.parse_args().full), sort_keys=True))
