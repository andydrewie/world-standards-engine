"""Run the fixed, fictional inputs twice and retain the original responses, including errors."""

import argparse
from copy import deepcopy
from datetime import UTC, datetime
from hashlib import sha256
import json
import lzma
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns

from cases import HERE, ROOT, money_requests, requests, templates
from grade import canon, digest, insist


LOCK = 'b5175ad14d8b05cb619ef7eb8eeb0b7be952e6a2bb279e4f2fa4fe984bbf3666'
FIRST = 'f511c5df269790b799ac92b05b4ad8c5ac8f52f8'
IMPLEMENTATION = '6032543f257331ee8415a0d27bbe1b37167e349bf6e436017cc5069d0b3ab546'
SOURCES = ['wse/commerce/' + k + '.py' for k in
           'wire schema kernel profile evidence economics obligations regulation operations engine findings'.split()]
SOURCES += ['wse/treasury_capital.py', 'wse/atlas_exposure.py', 'research/commerce/record/kernel.sha256']
KERNEL = '.lake/build/bin/wse-commerce'


def locked():
    raw = (HERE / 'lock.json').read_bytes()
    insist(sha256(raw).hexdigest() == LOCK, 'Changed blind lock')
    lock = json.loads(raw)
    for part in (lock, json.loads((HERE / 'concepts.json').read_bytes())):
        for path, value in part['files'].items():
            expected = value['sha256'] if isinstance(value, dict) else value
            insist(sha256((HERE / path).read_bytes()).hexdigest() == expected, path)
    cases, money = requests(), money_requests()
    insist(digest(cases) == lock['inputsAndJudgmentsSha256'], 'Changed judgments')
    insist(digest(money) == lock['fundingInputsSha256'], 'Changed financial inputs')
    insist({r['id']: digest(r['request']) for r in cases} == lock['cases'], 'Changed inputs')
    insist({k: digest(v) for k, v in templates().items()} == lock['templates'], 'Changed example')
    return cases, money


def files(root):
    def hash_file(name):
        return sha256((root / name).read_bytes()).hexdigest()
    # The retained releases predate these evaluator modules.
    paths = SOURCES.copy()
    for module in ('components', 'dossier', 'requirements', 'lineage', 'portfolio'):
        relative = f'wse/commerce/{module}.py'
        if (root / relative).is_file():
            paths.append(relative)
    implementation = {p: hash_file(p) for p in paths}
    lock = (root / SOURCES[-1]).read_text().splitlines()
    definitions = {}
    for row in lock:
        expected, path = row.split(maxsplit=1)
        definitions[path] = hash_file(path)
        insist(definitions[path] == expected, path)
    return dict(sources=implementation, implementationSha256=digest(implementation),
                definitions=definitions, executableSha256=hash_file(KERNEL),
                entryPointSha256=hash_file('wse/commerce/__init__.py'))


def stamp():
    return datetime.now(UTC).isoformat(timespec='seconds')


def record(evaluate, q):
    given = deepcopy(q)
    try:
        result = {'result': evaluate(given)}
    except ValueError as exc:
        result = {'rejection': str(exc)}
    except Exception as exc:
        result = {'error': type(exc).__name__, 'message': str(exc)}
    result['inputPreserved'] = digest(given) == digest(q)
    return result


def capture(root=ROOT, expected=None, *, study=locked, lock=LOCK):
    cases, money = study()
    inputs = [(r['id'], r['request']) for r in cases] + list(money.items())
    before = files(root)
    if expected is not None:
        insist(before['implementationSha256'] == expected, 'Unexpected build')
    sys.path.insert(0, str(root))
    from wse.commerce import evaluate
    import wse.commerce as module
    insist(Path(module.__file__).resolve() == (root / 'wse/commerce/__init__.py').resolve(),
           'Wrong evaluation module')
    head = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=root, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, text=True).stdout.strip() or None
    archive = dict(version='observations/1', lock=lock, startedUtc=stamp(), stamp=before,
                   checkout=head, python=sys.version.split()[0], observations=[])
    start = perf_counter_ns()
    for key, q in inputs:
        a, b = record(evaluate, q), record(evaluate, q)
        sample = dict(id=key, inputSha256=digest(q), first=a, replaySha256=digest(b))
        if digest(a) != digest(b):
            sample['differentReplay'] = b
        archive['observations'].append(sample)
    archive.update(elapsedNs=perf_counter_ns() - start, finishedUtc=stamp(), sameBuild=before == files(root))
    return archive


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--first', action='store_true')
    args = parser.parse_args()
    insist(not args.out.exists(), 'Use a new observation file')
    data = capture(args.root.resolve(), IMPLEMENTATION if args.first else None)
    with args.out.open('xb') as fp:
        fp.write(lzma.compress(canon(data), preset=3))
    print('Locked responses', len(data['observations']), data['sameBuild'], data['checkout'])
    print('SHA-256', sha256(args.out.read_bytes()).hexdigest())
