"""Regrade all retained studies, preserving failed probes and intermediate regressions."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import access
from assess import FIRST_BYTES, assess, first_report, saved, verify_revision
from capture import FIRST, HERE, KERNEL, ROOT, capture, locked
from cases import templates
from grade import canon, insist
from measure import PROBES, SECOND_LOCK, checks, measure, special_cases
from revision import IMPLEMENTATION_V2, revision_mark, updated


SECOND = '599a2b72ca19f4cbea94b63699cf14c012a43a86'
SECOND_BYTES = '1ef5a5e774c242701fbbfb72914d3feb1c78b470a4ea3947e626e048c49d4ba6'
ADDITIONAL = {
    'interim': ('318eff89b4ee1ca481b6d8600e029751e99686dfdf7916cd91b8635072e8b093', {'E16', 'A16'}),
    'repair': ('d0b9f180e8355259d0adaf4aaf30f0232e9e5298f666d7190db1b0b27d705aa8', set()),
}
ACCESS = {
    'second': ('e2753c64b3752d81a5379f5f9a762f01798049bcbda38e8cd74b0ce77fc0ee32', ['same', 'replacement']),
    'interim': ('9f6745cd280d70e5aa51a968dbac7154e03acc1958355ee9baa7e0d9a1aead89', ['separate']),
    'repair': ('97018337e7c0e37ac904b66e5bdb8270d4403a93b52edde0cc59436734a35d15', []),
}


def isolated(root, stamp, revision, script, *args):
    """Isolate a committed reader with its dependencies and the matching built kernel."""
    verify_revision(stamp, root, revision)
    insist(sha256((root / KERNEL).read_bytes()).hexdigest() == stamp['executableSha256'],
           'For exact historical replay provide the original kernel. Archive checks still work.')
    files = set(stamp['definitions']) | set(stamp['sources'])
    files |= {'wse/commerce/__init__.py', 'wse/commerce/examples.py', 'schemas/records-v1.json',
              'adapters/company_ixbrl/__init__.py', 'adapters/company_ixbrl/manifest.json',
              'adapters/xbrl/__init__.py'}
    files |= {'wse/' + m + '.py' for m in ('__init__ records atlas_advance board_history evidence review '
                                         'service portfolio board_money board_rules board atlas').split()}
    if script == 'access.py':
        files |= {'cases/commerce/advance.json', 'cases/commerce/export.json'}
    with TemporaryDirectory() as temp:
        directory = Path(temp)
        for path in sorted(files):
            filename = directory / path
            filename.parent.mkdir(parents=True, exist_ok=True)
            filename.write_bytes(subprocess.check_output(['git', 'show', revision + ':' + path], cwd=root))
        (directory / KERNEL).parent.mkdir(parents=True)
        (directory / KERNEL).symlink_to((root / KERNEL).resolve())
        output = directory / 'frozen.xz'
        subprocess.run([sys.executable, '-B', str(HERE / script), '--root', str(directory),
                        *args, str(output)], cwd=directory, check=True, stdout=subprocess.DEVNULL)
        return saved(output)


def historical(root):
    raw = saved(HERE / 'first.json.xz', FIRST_BYTES)
    repeat = isolated(root, raw['stamp'], FIRST, 'capture.py', '--first')
    insist(canon(raw['observations']) == canon(repeat['observations']) and raw['stamp'] == repeat['stamp'],
           'Historical replay differs')
    return len(repeat['observations'])


def review(root, *, check_git=False, live=False, replay=False):
    initial = first_report(root if check_git else None)
    recorded = saved(HERE / 'first.json.xz', FIRST_BYTES)
    initial_sources = json.loads((root / 'research/commerce/record/first-candidate.json').read_bytes())
    insist(initial_sources == {'files': recorded['stamp']['sources'],
                               'implementationSha256': recorded['stamp']['implementationSha256']},
           'Independent first manifest differs from candidate receipt')
    for name in ('export', 'advance'):
        old = root / 'cases/commerce/v1' / (name + '.json')
        if check_git:
            original = subprocess.check_output(['git', 'show', FIRST + ':cases/commerce/' + name + '.json'],
                                               cwd=root)
            insist(old.read_bytes() == original, name + ' historical bytes changed')
        insist(canon(json.loads(old.read_bytes())) == canon(templates()[name]), name + ' example drift')
    insist(revision_mark(root) == SECOND_LOCK, 'Changed retest cases')
    second = saved(HERE / 'second.json.xz', SECOND_BYTES)
    insist(second['checkout'] == SECOND and second['stamp']['implementationSha256'] == IMPLEMENTATION_V2,
           'Changed retest build')
    if check_git:
        verify_revision(second['stamp'], root, SECOND)
    revised = assess(second, *updated(root), lock=SECOND_LOCK)
    for name, report in [('first', initial), ('second', revised)]:
        insist(report == json.loads((HERE / (name + '-summary.json')).read_bytes()), name + ' score drift')
        insist(report['passed'], name + ' primary results')
        print(name, 'primary:', report['primary']['candidate']['metrics']['exact'],
              'funding:', report['funding']['candidate']['matchingRequests'], '/ 20')
        archive = saved(HERE / ('probes-' + name + '.json.xz'), PROBES[name])
        failures = checks(archive)
        insist(failures == (['W01', 'W04', 'W06', 'W09', 'W10'] if name == 'first' else []), 'Probe drift')
        print(name, 'separate probes:', 12 - len(failures), '/ 12', failures)
    releases = {'second': second}
    for name, (score_digest, mismatches) in ADDITIONAL.items():
        directory = HERE / name
        insist(sha256((directory / 'score.json').read_bytes()).hexdigest() == score_digest, name + ' score')
        print('Retained run', name)
        outcome = measure(root, directory, verify_only=True, git=check_git, separate_access=True)
        releases[name] = saved(directory / 'observations.json.xz')
        actual = set(outcome['primary']['candidate']['differences'])
        insist(actual == mismatches and outcome['passed'] is (not mismatches), name + ' outcome')
        if actual:
            print('Preserved disagreements', sorted(actual))
    if check_git:
        print('The four source manifests match their Git objects')
    contrasts = access.contrasts(root)
    for name, (file_digest, failed_types) in ACCESS.items():
        evidence = saved(HERE / ('access-' + name + '.json.xz'), file_digest)
        candidate = releases[name]
        failures = access.assess(evidence, contrasts, candidate['stamp'])
        expected = [f'{case}-{kind}-{v}' for case in ('E16', 'A16') for kind in failed_types for v in (0, 1)]
        insist(failures == expected, name + ' changed access judgments')
        print(name, 'separate access cases', len(contrasts) - len(failures), '/', len(contrasts))
        if replay:
            again = isolated(root, candidate['stamp'], candidate['checkout'], 'access.py')
            insist(canon(evidence['observations']) == canon(again['observations']), name + ' access replay changed')
    if replay:
        print('Historical response pairs matched:', historical(root))
    if live:
        from probes import run
        import incumbent

        new = capture(root, study=lambda: updated(root), lock=SECOND_LOCK)
        now = assess(new, *updated(root), lock=SECOND_LOCK)
        insist(now['passed'], json.dumps(now))
        insist(not checks(run(), revised=True), 'Live probe regression')
        current = access.run(root, contrasts)
        insist(not access.assess(current, contrasts, new['stamp']), 'Live access regression')
        old = {k: incumbent.incumbent(v) for k, v in incumbent.rows('funding.csv').items()}
        insist(old == json.loads((HERE / 'incumbent-first.json').read_bytes())['results'], 'Incumbent drift')
        print('New v2 checks passed on', new['stamp']['implementationSha256'])
        print('Raw change, fresh scope:', special_cases(root))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--git', action='store_true', help='Read the four source revisions with git show')
    parser.add_argument('--live', action='store_true', help='Also run the local evaluator')
    parser.add_argument('--historical', action='store_true', help='Replay original study and three sets of access controls')
    opts = parser.parse_args()
    review(opts.root.resolve(), check_git=opts.git, live=opts.live, replay=opts.historical)
