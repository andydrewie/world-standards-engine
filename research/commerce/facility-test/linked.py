"""Exploratory integration challenges after the first arithmetic comparison.

Only synthetic packets from the named local revision are constructed or reissued.
The model expectations here do not decide anyone's rights.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import importlib
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import replay

FIRST = 'be3813ad444de0483f3066a72d39d33235e258f0'
BIN_SHA = 'e422abf63658d1db3dc19980d8ea2ba53e782b6e40375b15e0cf26018b01e321'
HUMAN = 'human-review'
STOP = 'hold-proposal'
OPEN = 'seek-evidence'
TARGET = {'inventory': 'LOT-08', 'po': 'PO-800'}
ROLES = ('inventory', 'po', 'export', 'credit')


def load(root, ref, out):
    tree, target, _, _ = replay.extract(root, ref, out)
    lock = 'research/commerce/record/kernel.sha256'
    body = replay.git(root, 'show', ref + ':' + lock)
    for path in [lock] + [row.split(maxsplit=1)[1] for row in body.decode().splitlines()]:
        file = (out / path).resolve()
        replay.demand(file.is_relative_to(out), 'bad kernel path')
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(replay.git(root, 'show', ref + ':' + path))
    exe = '.lake/build/bin/wse-commerce'
    replay.demand(replay.digest(root / exe) == BIN_SHA, 'this replay requires the pinned built binary')
    (out / exe).parent.mkdir(parents=True, exist_ok=True)
    (out / exe).symlink_to(root / exe)
    sys.path[0] = str(out)
    f, fx, examples = [importlib.import_module('wse.commerce.' + k)
                       for k in ('facility', 'facility_examples', 'examples')]
    replay.demand(Path(f.__file__).resolve() == out / 'wse/commerce/facility.py', 'module path')
    return f, fx, examples, tree, target


def plan():
    # Responses are conditional on the synthetic agreement. None means observe only.
    def check(name, category, funding, bank=HUMAN, deadline='2026-11-24'):
        return dict(case=name, category=category, funding=funding, bank=bank, deadline=deadline)
    yield check('balanced', 'base', HUMAN)
    for line in TARGET:
        for dossier in ROLES:
            yield check(f'claim.{dossier}.{line}', 'current adverse', STOP)
    for mode in ('late', 'future', 'other', 'released'):
        yield check(mode, 'claim controls', HUMAN)
    yield check('duplicate', 'claim controls', STOP)
    yield check('clash', 'claim controls', STOP)
    yield check('court-and-claim', 'joint adverse', STOP, STOP)
    for name in ('overpaid.inventory', 'overpaid.po', 'deficit'):
        yield check(name, 'derived range', STOP)
    for name, result in [('action', HUMAN), ('withdraw-before', OPEN),
                         ('withdraw-same', OPEN), ('withdraw-after', HUMAN)]:
        yield check(name, 'scheduled withdrawal', result)
    for name, result, date_ in [
            ('deadline-none', OPEN, None), ('deadline-passed', OPEN, '2026-11-19'),
            ('deadline-today', HUMAN, '2026-11-20'), ('court', STOP, '2026-11-24'),
            ('documents', STOP, '2026-11-24')]:
        yield check(name, 'bank only', None, result, date_)
    yield check('dispute', 'sale dispute', STOP)
    for name in ('trapped', 'relation-only', 'separate', 'repriced', 'restored',
                 'credit-cash', 'sale-face', 'unbound'):
        yield check(name, 'interpretation', None)


def build(name, f, fx, examples):
    base = name if name in ('dispute', 'trapped', 'separate', 'repriced', 'restored') else 'balanced'
    bundle = fx.fixture('trapped' if name == 'relation-only' else base)
    packets = bundle['packets']
    terms = {k: p['terms'] for k, p in packets.items()}
    opinion = bundle['review']
    changed = set()
    original = deepcopy(fx.fixture('other-claim')['packets']['inventory']['terms']['claims'][0])
    if name.startswith('claim.'):
        _, dossier, line = name.split('.')
        terms[dossier]['claims'] = [{**original, 'asset': TARGET[line]}]
        changed.add(dossier)
    if name in ('late', 'future', 'other', 'released', 'duplicate', 'clash', 'court-and-claim'):
        claim = dict(original)
        if name == 'late':
            claim['recordedOn'] = '2026-11-21'
        elif name == 'future':
            claim['effective'] = '2026-11-21'
        elif name == 'other':
            claim['asset'] = 'UNRELATED'
        elif name == 'released':
            claim['state'] = 'released'
        elif name in ('duplicate', 'clash'):
            terms['inventory']['claims'] = [dict(original)]
            changed.add('inventory')
            if name == 'clash':
                claim['state'] = 'released'
        elif name == 'court-and-claim':
            terms['credit']['injunction'] = True
            changed.add('credit')
        terms['po']['claims'] = [claim]
        changed.add('po')
    if name.startswith('overpaid.'):
        line = name.split('.')[1]
        terms[line]['paidMinor'] = terms[line]['faceMinor'] + 1
        changed.add(line)
    if name == 'deficit':
        for k in TARGET:
            packets[k]['finance'].update(cashMinor=0, committedMinor=10**12, stressMinor=10**12)
            changed.add(k)
    if name in ('action', 'withdraw-before', 'withdraw-same', 'withdraw-after'):
        for k in ROLES:
            packets[k]['actionDate'] = '2026-11-22'
            changed.add(k)
        opinion['withdrawn'] = {'withdraw-before': '2026-11-21', 'withdraw-same': '2026-11-22',
                                'withdraw-after': '2026-11-23'}.get(name)
    bank_change = {'deadline-none': dict(bankDeadline=None),
                   'deadline-passed': dict(bankDeadline='2026-11-19'),
                   'deadline-today': dict(bankDeadline='2026-11-20'),
                   'court': dict(injunction=True), 'documents': dict(documents='discrepant')}
    if name in bank_change:
        terms['credit'].update(bank_change[name])
        changed.add('credit')
    if name == 'relation-only':
        bundle['pool'] = None
        opinion.update(relation='independent', productionRight='insurance-escrow')
    if name == 'credit-cash':
        packets['credit']['finance']['cashMinor'] = 0
        changed.add('credit')
    if name == 'sale-face':
        packets['export']['proposal']['amountMinor'] = 1
        terms['export'].update(faceMinor=1, limitMinor=1)
        changed.add('export')
    if name == 'unbound':
        bundle['pool']['valueMinor'] += 1
        return bundle
    # Synthetic constructions only. A changed claim requires newly issued documents.
    for k in sorted(changed):
        examples.document(packets[k], issue=packets[k]['asOf'])
    opinion['subject'] = f.common_basis(packets, bundle['pool'], opinion)
    return bundle


def evaluate(case, b, f):
    from datetime import date
    ans = dict(design=case, bundleSha256=f.sha(b))
    try:
        rec = f.review(b)
    except ValueError as err:
        return dict(**ans, failure=['no joint report'], exception=str(err))
    bank = rec['independentInstrument']
    due = case['deadline']
    days = (date.fromisoformat(due) - date.fromisoformat('2026-11-20')).days if due else None
    stock = rec['stockStress']
    bank_seen = {k: bank[k] for k in ('handoff', 'daysRemaining', 'responseDeadline',
                                     'preserveExamination', 'honorDetermination')}
    bank_expected = dict(handoff=case['bank'], daysRemaining=days, responseDeadline=due,
                         preserveExamination=True, honorDetermination=None)
    bad = []
    if case['funding'] and rec['proposedFundingHandoff'] != case['funding']:
        bad.append('funding disposition')
    if bank_seen != bank_expected:
        bad.append('separate bank examination')
    if any(rec['permissions'].values()) or any(any(c['permissions'].values()) for c in rec['components'].values()):
        bad.append('authority')
    return dict(**ans, failure=bad, funding=rec['proposedFundingHandoff'], bank=bank_seen,
                ready=rec['readyForIndependentDecision'], review=rec['reviewState'],
                binding=rec['allocation']['binding'], maximum=rec['allocation']['maximum'],
                conditionalExitCash=rec['conditionalExitCashMinor'],
                grossCashIfRequired=stock['grossCashIfPerformanceRequiredMinor'],
                nonsupport={k: v for k, v in rec['tests'].items() if v != 'supported'})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repository', type=Path)
    parser.add_argument('commit')
    args = parser.parse_args()
    replay.demand(sys.flags.isolated and sys.dont_write_bytecode, 'invoke with python3 -I -B')
    with TemporaryDirectory(prefix='facility-check-') as tmp:
        f, fx, ex, tree, target = load(args.repository.resolve(), args.commit, Path(tmp).resolve())
        results = [evaluate(case, build(case['case'], f, fx, ex), f) for case in plan()]
    print(json.dumps(dict(kind='Exploratory policy challenges after the blinded numerical test',
                          sha256=replay.digest(Path(__file__)), commit=args.commit, packageTree=tree,
                          targetSha256=target, binarySha256=BIN_SHA, rows=len(results),
                          flagged=sum(bool(r['failure']) for r in results), checks=results),
                     indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
