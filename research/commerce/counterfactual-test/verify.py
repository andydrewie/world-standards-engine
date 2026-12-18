"""Recompute the blinded comparison, inspect archived receipts, optionally rerun WSE."""

import argparse
from collections import Counter
from datetime import date
import json
import lzma
from pathlib import Path

from capture import FIRST, INITIAL_SOURCE, KERNEL, LOCK, MODULES, SCRIPT, run, verify_git
from deck import KEYS
from judge import canon, check, fingerprint, grade, paired
from seal import HERE, digest, study


ARCHIVE = '736394b3b7d5ea85624fa3f97600b35021957c097bba8a6538c3f77999122897'
EXTRA = 'f9398488b59df0b13ec928dc442712128a82e82e03b898902d6dfdc10fea4bd7'


def receipt(row, output, stamp):
    """Additional post-run checks of the fields beyond the common locked score."""
    q, day, actor, alternative = row['input']
    expected = row['target']
    if 'rejected' in expected:
        return
    result = output['first']['answer']
    check(result['digest'] == fingerprint({k: v for k, v in result.items() if k != 'digest'}), 'Result digest')
    check(result['sourceDigest'] == stamp['sourceDigest'] and
          result['kernelLock'] == stamp['files'][KERNEL], 'Source statement')
    check((result['id'], result['version'], result['actor'], result['condition'], result['asOf']) ==
          (q['id'], q['version'], actor, alternative, day), 'Proposal or audience differs')
    scope = {k: v for k, v in q.items() if k not in ('id', 'version', 'events')}
    check(canon(scope) == canon(result['scope']), 'Terms differ')
    deadline = q['optionThrough']
    margin = (date.fromisoformat(deadline) - date.fromisoformat(day)).days if deadline else None
    check(canon(margin) == canon(result['daysToOption']), 'Deadline margin')
    check(canon(q['commitMinor'] - q['releasedMinor']) == canon(result['unreleasedMinor']), 'Release math')
    risk, limit = expected['exposureMinor'], q['riskLimitMinor']
    room = None if risk is None or limit is None else limit - risk
    check(canon(room) == canon(result['roomMinor']), 'Limit margin')
    # Check all rows and embedded references, not only the visible ID list.
    lookup = {e['id']: e for e in q['events']}
    check(sorted(e['id'] for e in result['events']) == expected['visible'], 'Embedded evidence set')
    active = set()
    for event in result['events']:
        source = lookup[event['id']]
        allowed = {k: v for k, v in source.items() if k != 'readers'}
        if allowed['revoked'] and allowed['revoked'] > day:
            allowed['revoked'] = None
        allowed['roots'] = sorted(source['roots'])
        if allowed['revoked']:
            status = 'withdrawn'
        elif source['from'] > day:
            status = 'not-effective'
        elif source['through'] < day:
            status = 'expired'
        elif source['revision'] not in (0, q['revision']):
            status = 'other-revision'
        elif source['channel'] == 'public' and source['key'] in KEYS:
            status = 'general-only'
        else:
            status = 'current'
            active.add(event['id'])
        check(canon(event) == canon(dict(allowed, status=status)), 'Projection ' + event['id'])
    findings = result['checks']
    names = sorted(KEYS + ['permission', 'restriction', 'alert', 'operating', 'exposure'])
    check(sorted(f['id'] for f in findings) == names, 'Missing or duplicated finding')
    for f in findings:
        check(set(f['used']) <= set(f['considered']) <= active, 'Unsafe reference')
        key = f['id']
        state = ('block' if key in expected['blocking'] else 'open' if key in expected['open'] else
                 'outside' if key in ('alert', 'operating') else 'supported')
        check(f['state'] == state, 'Finding drift ' + key)
    signals = [max(lookup[i]['known'], lookup[i]['from']) for i in active
               if lookup[i]['key'] == 'watch' and lookup[i]['value'] == 'change']
    check(result['refreshFrom'] == max(signals, default=None), 'Wrong refresh date')


def contrasts(rows, replies):
    """Summarize observed dates and interventions. No prevented-loss estimate."""
    entries = [(r, o['first']['answer']) for r, o in zip(rows, replies, strict=True)
               if 'rejected' not in r['target']]
    result = {}
    for series in ('arrival', 'simultaneous', 'refresh', 'substitutes', 'complements'):
        result[series] = {}
        for letter in 'ABCD':
            trials = [(r, o) for r, o in entries if r['series'] == series and r['input'][-1] == letter]
            changes = []
            for r, o in trials:
                signal = [r['input'][1], o['handoff'], o['option'], len(o['open'])]
                if not changes or changes[-1][1:] != signal[1:] or series in ('substitutes', 'complements'):
                    changes.append(signal)
            result[series][letter] = changes
    return result


def transitions(rows, observations):
    groups = {}
    for row, out in zip(rows, observations, strict=True):
        if 'rejected' in row['target']:
            continue
        groups.setdefault(row['id'][:-1], {})[row['input'][-1]] = out['first']['answer']
    summary = {}
    for a, b in ('AB', 'AC', 'AD', 'CD'):
        totals = Counter()
        for group in groups.values():
            totals[group[a]['handoff'] + ' to ' + group[b]['handoff']] += 1
        summary[a + b] = dict(totals)
    return summary


def composition(rows, replies):
    valid = [(r, o['first']['answer']) for r, o in zip(rows, replies, strict=True)
             if 'rejected' not in r['target']]
    grouped = [r for r, _ in valid if r['input'][-1] == 'A']
    out = {'audienceGroups': dict(Counter(r['input'][2] for r in grouped)),
           'distinctPacketsIgnoringId': len({fingerprint(dict(r['input'][0], id='none')) for r in grouped})}
    for letter in 'ABCD':
        s = [o for _, o in valid if o['condition'] == letter]
        out[letter] = {'rowAppearances': dict(Counter(e['channel'] for o in s for e in o['events'])),
                       'blockingIssues': dict(Counter(k for o in s for k in o['blocking'])),
                       'gaps': dict(Counter(k for o in s for k in o['open']))}
    return out


def evaluate(rows, original, raw):
    check(raw['stable'] and raw['study'] == LOCK, 'Inconsistent study or source change')
    stamp = raw['sources']
    files = stamp['files']
    declared = fingerprint({n: files['wse/commerce/' + n] for n in MODULES})
    check(declared == stamp['sourceDigest'], 'Source hash')
    obs = raw['observations']
    result = grade(rows, obs)
    out = {'worksheet': original, 'candidate': result, 'paired': paired(rows, original, result)}
    if not result['differences']:
        for row, answer in zip(rows, obs, strict=True):
            receipt(row, answer, stamp)
        out['additionalReceiptChecks'] = sum('rejected' not in r['target'] for r in rows)
        out['dateSequences'] = contrasts(rows, obs)
        out['transitions'] = transitions(rows, obs)
        out['composition'] = composition(rows, obs)
    return out


def review(root, *, git=False, live=False, output=None):
    path = HERE / 'first.json.xz'
    check(digest(path) == ARCHIVE and digest(HERE / 'study-lock.json') == LOCK, 'Capture or lock changed')
    check(digest(HERE / 'limits.json') == EXTRA, 'Additional diagnostics changed')
    raw = json.loads(lzma.decompress(path.read_bytes()))
    check(raw['revision'] == FIRST and raw['sources']['files'][SCRIPT] == INITIAL_SOURCE, 'Wrong candidate')
    check(json.loads((HERE / 'limits.json').read_bytes())['sourceDigest'] == raw['sources']['sourceDigest'],
          'Different diagnostic source')
    rows, baseline, original = study(root)
    report = evaluate(rows, original, raw)
    check(not report['candidate']['differences'], 'Historical findings changed')
    if git:
        verify_git(root, raw['sources'], FIRST)
        print(len(raw['sources']['files']), 'files matched the original source revision')
    if output is not None:
        with output.open('x') as f:
            json.dump(report, f, indent=2)
            f.write('\n')
    else:
        check(canon(report) == canon(json.loads((HERE / 'score.json').read_bytes())), 'Score changed')
    print('Pairs by condition', report['paired'])
    print('Supplementary receipt checks', report['additionalReceiptChecks'])
    print('Malformed requests', report['candidate']['malformedRejected'])
    if live:
        import limits
        current = run(root)
        fresh = evaluate(rows, original, current)
        check(not fresh['candidate']['differences'], fresh['candidate']['differences'])
        print('Current source digest', current['sources']['sourceDigest'])
        if current['sources']['sourceDigest'] == raw['sources']['sourceDigest']:
            check(canon(current['observations']) == canon(raw['observations']), 'Changed first observations')
            check(canon(limits.run(root)) == canon(json.loads((HERE / 'limits.json').read_bytes())),
                  'Changed additional diagnostics')
            print('Original decisions, repeated calls and separate scope probes replay exactly')
        else:
            print('New build on retained inputs. No assertion of identical output bytes across versions.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=HERE.parents[2])
    p.add_argument('--git', action='store_true')
    p.add_argument('--live', action='store_true')
    p.add_argument('--save', type=Path)
    opt = p.parse_args()
    review(opt.root.resolve(), git=opt.git, live=opt.live, output=opt.save)
