"""Separate receipt test. Keep extracts in memory and report counts and identifiers of tests only."""
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repeat
import trial

ANCHORS = ('complete', 'merchant-hold')


def match(n, record, target, day, request):
    try:
        return n.check_receipt(target, record, on=day, request=request, recipient='reseller',
                               purpose='distribution-review', used=[]) is True
    except ValueError:
        return False


def run(ref, old=None):
    with TemporaryDirectory(prefix='notice-request-') as tmp:
        n = trial.load(Path(tmp).resolve(), ref)
        records = {}
        namespace = defaultdict(set)
        scopes = {}
        for name in sorted(n.CASES):
            book = n.register(name)
            scopes[name] = book['scope']
            for slot in book['entries']:
                namespace[slot['request']].add(book['scope'])
            records[name] = {}
            for cutoff in (trial.DAYS if name in ANCHORS else [trial.FINAL]):
                r = n.demo(name, on=cutoff, actor='distributor')
                records[name][cutoff] = dict(request=r['key'], receipt=r['receipt'])
        trial.need(scopes[ANCHORS[0]] != scopes[ANCHORS[1]] and len(set(scopes.values())) == 2,
                   'assumed two document scopes')
        trial.need(all(records[k][d]['receipt'] is None for k in ANCHORS for d in trial.DAYS[:2]),
                   'receipt before day three')
        cross = Counter()
        matrix = []
        for src in ANCHORS:
            for dst in ANCHORS:
                accepted, legacy = 0, 0
                for day in trial.DAYS[2:]:
                    target = records[dst][day]['request']
                    row = records[src][day]['receipt']
                    trial.need(row is not None, 'missing anchor receipt')
                    accepted += match(n, row, dst, day, target)
                    if old:
                        legacy += match(n, old[src][day]['receipt'], dst, day, target)
                matrix.append(dict(fromCase=src, toCase=dst, attempts=len(trial.DAYS[2:]),
                                   accepted=accepted, priorAccepted=legacy if old else None))
        # Each of the 21 terminal cases can be the relying desk, even if no
        # receipt exists there. As presenters include only cases with an extract.
        wrong = []
        for src, data in records.items():
            row = data[trial.FINAL]['receipt']
            if not row:
                continue
            for dst in records:
                if scopes[src] == scopes[dst]:
                    continue
                cross['attempts'] += 1
                if match(n, row, dst, trial.FINAL, records[dst][trial.FINAL]['request']):
                    cross['accepted'] += 1
                    wrong.append([src, dst])
        # A caller who already knows the exact expected public fields can
        # construct equivalent bytes. No signer is authenticated in this model.
        target = records['merchant-hold'][trial.FINAL]['request']
        rebuilt = dict(records['complete'][trial.FINAL]['receipt'], request=target)
        results = dict(commit=ref, distinctScopes=len(set(scopes.values())), cases=len(records),
                       repeatedAcrossScopes=sum(len(s) > 1 for s in namespace.values()), matrix=matrix,
                       crossScopeDeadline=dict(attempts=cross['attempts'], accepted=cross['accepted'],
                                               pairs=wrong),
                       rebuiltPublicFieldsAccepted=match(n, rebuilt, 'merchant-hold', trial.FINAL, target))
        return results, records


if __name__ == '__main__':
    if sys.argv[1:] == ['--first-process']:
        # Only the parent comparison consumes these synthetic extracts.
        print(json.dumps(run(trial.FIRST)))
    else:
        first, prior = json.loads(subprocess.check_output(
            [sys.executable, '-I', '-B', __file__, '--first-process']))
        latest, _ = run(repeat.REPAIR, prior)
        print(json.dumps(dict(original=first, repaired=latest), indent=2, sort_keys=True))
