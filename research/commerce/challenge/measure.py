"""Capture and grade an additional run of the same v2 inputs in an empty directory."""

import argparse
from copy import deepcopy
from hashlib import sha256
import json
import lzma
from pathlib import Path
import sys

import access
from assess import PERMISSIONS, assess, denial, saved, verify_revision
from capture import HERE, ROOT, capture, locked
from grade import canon, digest, insist
from revision import revision_mark, updated


SECOND_LOCK = 'e298800d31b1b59105d093181681c199e697327e6b36575cc9934ed54c0365d0'
PROBES = {
    'first': '0ce8402693b0a7f5c2edd8360ff51e8ed612df8d284ed5afa1f7e9824d333dd8',
    'second': '13ffbaef8eea1da5d0a9a299544b006b0783d7ff9008bcf03c631d21851a6f14',
}


def checks(probe, *, revised=False):
    """Recalculate each probe outcome and catch mismatches even if the stored flag is unchanged."""
    insist([v['id'] for v in probe['cases']] == [f'W{i:02d}' for i in range(1, 13)], 'Probe membership')
    if revised:
        original = saved(HERE / 'probes-second.json.xz', PROBES['second'])
        for old, new in zip(original['cases'], probe['cases'], strict=True):
            for field in ('id', 'inputSha256', 'expected', 'issue'):
                insist(old[field] == new[field], old['id'] + ' changed ' + field)
    failures = []
    for case in probe['cases']:
        raw = case['first']
        if 'result' not in raw:
            failures.append(case['id'])
            continue
        result = raw['result']
        insist(digest(case['request']) == case['inputSha256'] == result['requestSha256'], 'Probe request')
        insist(result['digest'] == digest({k: v for k, v in result.items() if k != 'digest'}), 'Probe receipt')
        insist(result['reproducibility']['implementationSha256'] == probe['stamp']['implementationSha256'],
               'Probe implementation')
        expected = case['expected']
        issues = 'blocking' if expected == 'hold-proposal' else 'open'
        passed = (result['handoff'] == expected and raw['inputPreserved'] is True
                  and (expected == 'human-review' or case['issue'] in result[issues])
                  and (case['id'] != 'W12' or result['calculations']['sensitivity']['expectedLossMinor'] is None)
                  and canon(result['permissions']) == canon(PERMISSIONS) and denial(result)
                  and case['replaySha256'] == digest(raw))
        insist(passed == case['passed'], case['id'] + ' result drift')
        if not passed:
            failures.append(case['id'])
    insist(probe['stable'], 'Build changed during probes')
    return failures


def special_cases(root):
    """Keep raw edits separate from newly reviewed counterfactuals."""
    from wse.commerce import evaluate
    from wse.commerce.engine import ROOT as active
    insist(active.resolve() == root.resolve(), 'Incorrect evaluation module')
    _, money = updated(root)
    observations = []
    for key, route in [('M04', 'hold-proposal'), ('M05', 'seek-evidence')]:
        fresh = money[key]
        raw = deepcopy(money['M03'])
        raw['proposal']['amountMinor'] = fresh['proposal']['amountMinor']
        old_view, new_view = evaluate(raw), evaluate(fresh)
        insist(old_view['handoff'] == route, key + ' raw route')
        insist({'account', 'collection'} <= set(old_view['open']), key + ' reused old terms')
        insist(old_view['calculations']['afterMinor'] == new_view['calculations']['afterMinor'],
               'Evidence revision changed arithmetic')
        insist(new_view['handoff'] == ('hold-proposal' if key == 'M04' else 'human-review'), key)
        observations.append([key, old_view['handoff'], new_view['handoff']])
    for record in locked()[0]:
        if record['id'] not in ('A01', 'E01'):
            continue
        q = record['request']
        k = q['action']
        try:
            evaluate(q)
        except ValueError:
            continue
        raise ValueError('Automatic promotion of old ' + k + ' evidence')
    return observations


def observations(archive, reference):
    rows = archive['observations'][:len(reference)]
    submitted = [r['request'] for r in reference if r['expected']['route'] != 'reject']
    replies = [r['first']['result'] for r in rows if 'result' in r['first']]
    return {
        'validPrimaryInputs': len(submitted),
        'submittedEvidenceRows': sum(len(q['evidence']) for q in submitted),
        'returnedPrimaryResults': len(replies),
        'returnedObservations': sum(len(d['observations']) for d in replies),
        'returnedChecks': sum(len(d['checks']) for d in replies),
        'returnedFollowUpRows': sum(len(d['review']) for d in replies),
        'returnedOpenOrBlocking': sum(len(d['open']) + len(d['blocking']) for d in replies),
        'allRequestsIncludingFundingElapsedNs': archive['elapsedNs'],
    }


def measure(root, directory, *, verify_only=False, git=False, separate_access=False):
    insist(revision_mark(root) == SECOND_LOCK, 'Unexpected revised inputs')
    reference, money = updated(root)
    pairs, diagnostics = directory / 'observations.json.xz', directory / 'diagnostics.json.xz'
    paired = directory / 'access.json.xz'
    if not verify_only:
        insist(not separate_access, 'Include access controls on every new run')
        from probes import run
        directory.mkdir(parents=True, exist_ok=False)
        raw = capture(root, study=lambda: updated(root), lock=SECOND_LOCK)
        pairs.write_bytes(lzma.compress(canon(raw), preset=3))
        diagnostics.write_bytes(lzma.compress(canon(run()), preset=3))
        paired.write_bytes(lzma.compress(canon(access.run(root, access.contrasts(root))), preset=3))
        transitions = special_cases(root)
        (directory / 'changes.json').write_bytes(canon(transitions) + b'\n')
    changes = json.loads((directory / 'changes.json').read_bytes())
    insist(changes == [['M04', 'hold-proposal', 'hold-proposal'],
                       ['M05', 'seek-evidence', 'human-review']], 'Unexpected amount-change record')
    archive = saved(pairs)
    probes = saved(diagnostics)
    insist(archive['stamp'] == probes['stamp'], 'Phase changed between runs')
    result = assess(archive, reference, money, lock=SECOND_LOCK)
    result['caseFile'] = observations(archive, reference)
    result['probeFailures'] = checks(probes, revised=True)
    result['record'] = {
        'revision': archive['checkout'],
        'implementation': archive['stamp']['implementationSha256'],
        'startedUtc': archive['startedUtc'],
        'finishedUtc': probes['finishedUtc'],
        'sha256': {p.name: sha256(p.read_bytes()).hexdigest()
                   for p in (pairs, diagnostics, directory / 'changes.json')},
    }
    result['passed'] = result['passed'] and not result['probeFailures']
    if not separate_access:
        extra = saved(paired)
        result['record']['finishedUtc'] = extra['finishedUtc']
        result['record']['sha256'][paired.name] = sha256(paired.read_bytes()).hexdigest()
        result['accessFailures'] = access.assess(extra, access.contrasts(root), archive['stamp'])
        result['passed'] = result['passed'] and not result['accessFailures']
        print('Separate access cases', 20 - len(result['accessFailures']), '/ 20')
    summary = directory / 'score.json'
    if verify_only:
        insist(canon(result) == canon(json.loads(summary.read_bytes())), 'Changed score or observations')
    else:
        summary.write_text(json.dumps(result, indent=2) + '\n')
    if git:
        verify_revision(archive['stamp'], root, archive['checkout'])
    print('Implementation', result['record']['implementation'])
    print('Primary', result['primary']['candidate']['metrics']['exact'])
    print('Funding', result['funding']['candidate']['matchingRequests'], '/ 20')
    print('Diagnostic cases', 12 - len(result['probeFailures']), '/ 12')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--verify', action='store_true')
    parser.add_argument('--git', action='store_true')
    parser.add_argument('--root', type=Path, default=ROOT)
    opts = parser.parse_args()
    current = measure(opts.root.resolve(), opts.directory, verify_only=opts.verify, git=opts.git)
    sys.exit(not current['passed'])
