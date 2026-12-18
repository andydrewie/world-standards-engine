"""Verify the local arithmetic and exploratory comparison. --full reruns both commits."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import argparse
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = 'be3813ad444de0483f3066a72d39d33235e258f0'
NEW = 'b9a6c2b1cae772b17ee70ca78ae11fcaa2484625'


def require(ok, name):
    if not ok:
        raise ValueError(name)


def read(name):
    return json.loads((HERE / name).read_bytes())


def report(full):
    for name, digest in read('pins.json').items():
        require(sha256((HERE / name).read_bytes()).hexdigest() == digest, name)
    sys.path.insert(0, str(HERE))
    import oracle
    import linked

    lock = read('lock.json')
    require(oracle.freeze() == lock, 'case lock')
    require(len(read('harness.json')) == 2 and all(not item['evaluations'] for item in read('harness.json')),
            'runner history')
    jobs = []
    records = []
    for stem, ref in [('first', OLD), ('second', NEW)]:
        row = read(stem + '.json')
        require(row['commit'] == ref and not row['mismatches'] and
                row['matched'] == row['rows'] == lock['rows'], 'arithmetic counts')
        require(row['observedSha256'] == row['referenceSha256'] == lock['streamSha256'], 'answers')
        require(row['expectedObserved'] == {k + '/' + k: n for k, n in lock['labels'].items()},
                'expected states')
        require(row['runnerSha256'] == read('pins.json')['replay.py'] and
                row['lockSha256'] == read('pins.json')['lock.json'], 'runner identity')
        probe = read('linked-' + stem + '.json')
        require(probe['commit'] == ref and probe['targetSha256'] == row['targetSha256'] and
                probe['sha256'] == read('pins.json')['linked.py'], 'probe identity')
        require([r['design'] for r in probe['checks']] == list(linked.plan()), 'scenario identity')
        records.append({r['design']['case']: r for r in probe['checks']})
        require(len(records[-1]) == len(probe['checks']) == probe['rows'], 'duplicate case')
        require(sum(bool(r['failure']) for r in probe['checks']) == probe['flagged'], 'flag count')
        jobs.extend((('replay.py', ref, stem + '.json'), ('linked.py', ref, 'linked-' + stem + '.json')))
    old, new = records
    bad = {k for k in old if old[k]['failure']}
    placed = {'claim.' + k + '.' + a for k in linked.ROLES for a in linked.TARGET if k != a}
    require(bad == placed | {'court-and-claim', 'overpaid.inventory', 'overpaid.po',
                              'deficit', 'withdraw-before', 'withdraw-same'}, 'first flags')
    require(all(not r['failure'] for r in new.values()), 'repaired cases')
    require(all(new[k]['maximum'] is None and not new[k]['ready'] for k in placed), 'adverse ceilings')
    require(all(new[k]['bank']['daysRemaining'] == 4 for k in bad), 'bank deadline')
    shift = read('migration.json')
    require({k for k in old if old[k]['bundleSha256'] != new[k]['bundleSha256']} == {'late'},
            'changed input')
    require(shift['original']['bundleSha256'] == old['late']['bundleSha256'] and
            shift['reissued']['bundleSha256'] == new['late']['bundleSha256'] and
            shift['baseline']['subject'] == shift['reissued']['subject'] and
            shift['original']['verdict'] == 'seek-evidence', 'migration')
    require(all(new[k]['funding'] == old[k]['funding'] for k in old if k not in bad),
            'unexplained change')
    jobs.append(('migration.py', NEW, 'migration.json'))
    if full:
        for script, ref, name in jobs:
            rerun = subprocess.check_output([sys.executable, '-I', '-B', HERE / script, ROOT, ref])
            require(rerun == (HERE / name).read_bytes(), 'output differs from ' + name)
    return dict(arithmeticPerCommit=lock['rows'], labels=lock['labels'], commits=[OLD, NEW],
                linkedRows=len(old), fundingChecks=sum(bool(r['design']['funding']) for r in old.values()),
                firstFlags=dict(Counter(old[k]['design']['category'] for k in sorted(bad))),
                repairedFlags=sum(bool(r['failure']) for r in new.values()),
                unchangedLinkedInputs=sum(old[k]['bundleSha256'] == new[k]['bundleSha256'] for k in old),
                legacyRecheck=shift['original']['verdict'], fullReruns=len(jobs) if full else 0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true')
    print(json.dumps(report(parser.parse_args().full), sort_keys=True))
