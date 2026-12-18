"""Frozen receipt candidate, locked daily traces and six one-change checks. No live messages."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import importlib
import json
import subprocess
import sys
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PLAN = '8106b9fff0de038fc3d9b58b404404e3249a7e87'
FIRST = '568502e49b9fcd309229352c80106e9091b6f427'
PLAN_HASH = 'ffb5fb9eade7d9a579f0fc2e2a6c2bb5c18db22cdd1c4b520b3b270604d737fc'
SPEC_HASH = '477547667a1debbd71dff38a6d2dc8e797490b073bc24ae391c7424ece23e184'
BINARY = 'e422abf63658d1db3dc19980d8ea2ba53e782b6e40375b15e0cf26018b01e321'
LABELS = {'hold-proposal': 'H', 'seek-evidence': 'E', 'human-review': 'R'}
NAMES = ('sent', 'delivered', 'acknowledged', 'complete', 'corrected', 'late', 'hidden', 'merchant-hold')
ACTORS = ('exporter', 'distributor')
DAYS = tuple(f'2026-12-{i:02d}' for i in range(1, 16))
FINAL = DAYS[-1]


def digest(data):
    return sha256(data).hexdigest()


def need(ok, detail):
    if not ok:
        raise ValueError(detail)


def git(*args):
    return subprocess.check_output(['git', '--no-replace-objects', '-C', ROOT, *args])


def load(out, ref=FIRST):
    """The only external executable is the already built local decision kernel."""
    need(sys.flags.isolated and sys.dont_write_bytecode, 'invoke with python3 -I -B')
    plan = git('show', PLAN + ':research/commerce/notice-test/expectations.md')
    need(digest(plan) == PLAN_HASH and plan == (HERE / 'expectations.md').read_bytes(), 'plan')
    need(digest(git('show', ref + ':research/commerce/record/receipt.md')) == SPEC_HASH, 'agreement')
    paths = ['wse', 'adapters', 'schemas', 'research/commerce/notice/pins.json',
             'research/commerce/record/kernel.sha256', 'engine/Wse/Commerce.lean',
             'engine/Wse/CommerceTargets.lean', 'engine/CommerceMain.lean', 'lean-toolchain']
    archive = git('archive', '--format=tar', ref, '--', *paths)
    with tarfile.open(fileobj=BytesIO(archive), mode='r:') as tar:
        need(all(m.isdir() or m.isfile() for m in tar) and
             sum(m.size for m in tar) < 8 * 1024 * 1024, 'unexpected archive')
        tar.extractall(out, filter='data')
    exe = '.lake/build/bin/wse-commerce'
    need(digest((ROOT / exe).read_bytes()) == BINARY, 'built kernel differs')
    (out / exe).parent.mkdir(parents=True, exist_ok=True)
    (out / exe).symlink_to(ROOT / exe)
    sys.path.insert(0, str(out))
    n = importlib.import_module('wse.commerce.notice')
    need(Path(n.__file__).resolve() == out / 'wse/commerce/notice.py', 'wrong candidate')
    return n


def check_day(name, actor, day, r, merchant):
    issues = []
    def want(ok, reason):
        if not ok:
            issues.append(reason)
    want((r['actor'], r['asOf'], r['actionDate']) == (actor, day, FINAL), 'cutoff or desk')
    want(r['merchant'] == merchant and r['merchantDigest'] == merchant['digest'], 'merchant differs')
    want(bool(r['permissions']) and not any(r['permissions'].values()) and
         not any(merchant['permissions'].values()), 'authority')
    code = LABELS[r['handoff']]
    tasks = {t['id']: t['state'] for t in r['agreementSteps']}
    receipt = r['receipt']
    if merchant['handoff'] == 'hold-proposal':
        want(code == 'H', 'lost local hold')
    if code == 'R':
        want(merchant['handoff'] == 'human-review' and
             all(v == 'supported' for v in tasks.values()), 'missing step')
    want(not receipt or receipt['received'] <= day, 'future receipt')
    want(code == 'R' or bool(r['challenge']), 'no challenge path')
    # Read the fixed synthetic timetable independently of the decision code.
    if name in ('sent', 'delivered', 'acknowledged', 'corrected', 'late'):
        informed = (day >= DAYS[1] if actor == 'exporter' else name != 'sent' and day >= DAYS[2])
        resolved = name == 'corrected' and day == FINAL
        if informed and not resolved:
            want(code == 'H' and bool(r['stops']), 'unresolved stop')
        if not informed:
            want(not r['stops'] and not receipt and code != 'H', 'inferred alert')
        if not resolved:
            want(code != 'R', 'premature referral')
    if name in ('complete', 'hidden') and day < DAYS[6]:
        want(code != 'R', 'before local closure')
    if name == 'sent':
        want(not receipt and tasks['delivery'] != 'supported', 'undelivered')
    if name == 'delivered':
        want(tasks['acknowledgement'] != 'supported', 'assumed acknowledgement')
    if name == 'acknowledged':
        want(tasks['disposition'] != 'supported', 'assumed disposition')
    if name == 'late':
        want(tasks['closure'] != 'supported', 'late closure')
    if day == FINAL:
        if name in ('complete', 'corrected'):
            want(code == 'R', 'positive missing')
        if name == 'merchant-hold':
            want(merchant['handoff'] == 'hold-proposal' and code == 'H', 'merchant control missing')
    return issues


def traces(n):
    labels, observed, cache, reference = [], sha256(), {}, {}
    issues, replays, decisions = [], 0, 0
    for i, name in enumerate(NAMES, start=1):
        tid = f'R{i:02d}'
        for actor in ACTORS:
            first = None
            calls, merchant_calls, receipt = [], [], []
            for day in DAYS:
                r = n.demo(name, on=day, actor=actor)
                decisions += 1
                base = 'opposed' if name == 'merchant-hold' else 'export'
                if (base, day) not in cache:
                    packet = {**n.library.case(base), 'asOf': day}
                    cache[base, day] = n.engine.evaluate(packet)
                bad = check_day(name, actor, day, r, cache[base, day])
                if name == 'complete':
                    reference[actor, day] = r['digest']
                if name == 'hidden' and reference[actor, day] != r['digest']:
                    bad.append('hidden information altered visible result')
                if bad:
                    issues.append([tid, actor, day, bad])
                if day == DAYS[0]:
                    first = r
                calls.append(LABELS[r['handoff']])
                merchant_calls.append(LABELS[r['merchant']['handoff']])
                receipt.append((r['receipt'] or {}).get('notice', '-')[:1])
                observed.update((r['digest'] + '\n').encode('ascii'))
            if first != n.demo(name, on=DAYS[0], actor=actor):
                issues.append([tid, actor, DAYS[0], ['earlier answer changed']])
            replays += 1
            labels.append(dict(id=tid, name=name, actor=actor, day=''.join(calls),
                               merchant=''.join(merchant_calls), receipt=''.join(receipt),
                               positiveDays=calls.count('R')))
    return dict(observations=decisions, firstDayRepeats=replays, separateMerchantChecks=len(cache),
                digestStream=observed.hexdigest(), rows=labels, issues=issues,
                traceIssues=len(set(i[0] for i in issues)), totals=dict(Counter(''.join(
                    row['day'] for row in labels))), deadline=dict(Counter(row['day'][-1] for row in labels)))


def probes(n):
    rows = []
    for i in range(9, 15):
        name = 'corrected' if i in (13, 14) else 'complete'
        book = n.register(name)
        packet = n.library.case('export')
        packet['asOf'] = FINAL
        events = book['entries'][-1]['events']
        nodes = {e['step']: e for e in events}
        # Changes are synthetic only. No pins, identities or documentary evidence are reissued.
        if i == 9:
            nodes['acknowledgement']['by'] = 'other-bank'
        if i == 10:
            packet['proposal']['quantity'] += 1
        if i == 11:
            packet['proposal']['roles']['endUser'] = 'operator'
        if i == 12:
            packet['proposal']['revision'] += 1
        if i == 13:
            events.remove(nodes['verification'])
        if i == 14:
            nodes['dispatch']['corrects'] = None
        case = dict(id=f'R{i:02d}', base=name, bookDigest=n.sha(book), packetDigest=n.sha(packet))
        if i in (10, 11, 12):
            case['public'] = 'unavailable: no packet argument'
        else:
            try:
                result = n.review(name, deepcopy(book), FINAL, 'distributor')
            except ValueError as err:
                case['public'] = 'rejected: ' + str(err)
            else:
                case['public'] = result['handoff']
        # Direct diagnostic below the trust check. This is never an admitted submission.
        n._validate(book)
        view = n._project(book, packet, FINAL, 'distributor')
        detail = n._result(view, n.engine.evaluate(packet))
        states = {t['id']: t['state'] for t in detail['agreementSteps']}
        case.update(internal=detail['handoff'], internalMerchant=detail['merchant']['handoff'],
                    stops=detail['stops'], incomplete={k: v for k, v in states.items() if v != 'supported'},
                    noAuthority=not any(detail['permissions'].values()))
        rows.append(case)
    return rows


def trial():
    with TemporaryDirectory(prefix='receipt-') as tmp:
        n = load(Path(tmp).resolve())
        return dict(candidate=FIRST, plan=PLAN, planSha256=PLAN_HASH, agreementSha256=SPEC_HASH,
                    moduleSha256=digest(Path(n.__file__).read_bytes()), kernelSha256=BINARY,
                    traces=traces(n), challenges=probes(n))


if __name__ == '__main__':
    print(json.dumps(trial(), indent=2, sort_keys=True))
