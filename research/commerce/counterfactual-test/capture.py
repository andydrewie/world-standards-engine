"""Run candidate once per case and repeat identically, retaining all first responses."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import lzma
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns

from judge import canon, capture, check, fingerprint
from seal import AGREEMENT, HERE, digest, study


LOCK = '38a72dec631782b66f3d7bba9c3330fb9b6191e5962614417ca700d9d1fd8c0e'
FIRST = 'd3315c6694c6a97b700ae80ac1296285c550bf59'
SCRIPT = 'wse/commerce/intervention.py'
INITIAL_SOURCE = '0ac8547b8afd23f59b7bf3b311ff2cde1cb0b7b7cdf74b07d6ac26cf6757d7c7'
BINARY = '.lake/build/bin/wse-commerce'
KERNEL = 'research/commerce/record/kernel.sha256'
MODULES = ('kernel.py', 'wire.py', 'intervention.py')


def utc():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def manifest(root):
    controls = (AGREEMENT, KERNEL, 'wse/__init__.py', 'wse/commerce/__init__.py')
    sources = {name: digest(root / name) for name in controls}
    reader = {m: digest(root / 'wse/commerce' / m) for m in MODULES}
    sources.update({'wse/commerce/' + k: v for k, v in reader.items()})
    for line in (root / KERNEL).read_text().splitlines():
        expected, path = line.split(maxsplit=1)
        sources[path] = digest(root / path)
        check(sources[path] == expected, 'Kernel declaration mismatch')
    return {'files': sources, 'sourceDigest': fingerprint(reader), 'localExecutable': digest(root / BINARY)}


def verify_git(root, captured, revision):
    for name, expected in captured['files'].items():
        raw = subprocess.check_output(['git', 'show', revision + ':' + name], cwd=root)
        check(sha256(raw).hexdigest() == expected, name + ' differs from commit')


def run(root, *, frozen=False):
    check(digest(HERE / 'study-lock.json') == LOCK, 'Unexpected study lock')
    rows, _, _ = study(root)
    stamp = manifest(root)
    if frozen:
        check(stamp['files'][SCRIPT] == INITIAL_SOURCE, 'Wrong initial candidate')
        verify_git(root, stamp, FIRST)
    sys.path.insert(0, str(root))
    from wse.commerce import intervention
    check(Path(intervention.__file__).resolve() == (root / SCRIPT).resolve(), 'Wrong evaluator')
    started = utc()
    tick = perf_counter_ns()
    results = capture(rows, intervention.assess)
    duration = perf_counter_ns() - tick
    return dict(study=LOCK, revision=FIRST if frozen else None, sources=stamp, start=started, finish=utc(),
                elapsedNs=duration, stable=manifest(root) == stamp, python=sys.version.split()[0],
                observations=results)


def save(root, target, *, frozen=False):
    check(not target.exists(), 'Use a new archive')
    raw = run(root, frozen=frozen)
    with target.open('xb') as fp:
        fp.write(lzma.compress(canon(raw), preset=3))
    print('First and repeated calls', len(raw['observations']), 'stable sources', raw['stable'])
    print('Runtime receipt', raw['start'], raw['finish'], raw['sources']['sourceDigest'], digest(target))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path)
    p.add_argument('--root', type=Path, default=HERE.parents[2])
    p.add_argument('--initial', action='store_true')
    args = p.parse_args()
    save(args.root.resolve(), args.output, frozen=args.initial)
