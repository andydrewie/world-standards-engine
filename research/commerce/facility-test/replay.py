"""Compare four agreed fields against the locked stream. Local, offline, no checkout."""
from collections import Counter
from collections.abc import Mapping
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import importlib
import json
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LOCK_SHA = '2271459a8e3a7783348bbecd0826febbcd1a4461f1b7425856855c5a48108631'
ORACLE_SHA = 'b968cc735d698f7c34735d906fc9f434f234e1f901333b9c2e71730550490351'
KEYS = ('state', 'total', 'maximum', 'otherAfterWarehouse')


def demand(ok, why):
    if not ok:
        raise ValueError(why)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def git(root, *args):
    return subprocess.check_output(['git', '--no-replace-objects', '-C', root, *args])


def extract(root, ref, out):
    """Read only the frozen package blobs. No reliance on the current worktree or caches."""
    demand(re.fullmatch('[0-9a-f]{40}', ref), 'provide the full, independently trusted commit')
    tree = git(root, 'rev-parse', '--verify', ref + ':wse').decode().strip()
    manifest = git(root, 'ls-tree', '-rz', ref, '--', 'wse', 'schemas', 'adapters')
    paths = {}
    total = 0
    for item in manifest.split(b'\0'):
        if not item:
            continue
        header, file = item.split(b'\t', 1)
        mode, kind, oid = header.split()
        name = file.decode('ascii')
        dest = (out / name).resolve()
        demand(mode in (b'100644', b'100755') and kind == b'blob' and
               (dest.is_relative_to(out / 'adapters') or
                (dest.is_relative_to(out / 'wse') and name.endswith('.py')) or
                (dest.is_relative_to(out / 'schemas') and name.endswith('.json'))), 'unexpected path')
        raw = git(root, 'cat-file', 'blob', oid.decode())
        total += len(raw)
        demand(total < 8 * 1024 * 1024, 'package too large for this test')
        paths[name] = sha256(raw).hexdigest()
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
    return (tree, paths['wse/commerce/facility.py'],
            git(root, 'rev-parse', ref + ':schemas').decode().strip(),
            git(root, 'rev-parse', ref + ':adapters').decode().strip())


def observe(proc, facts):
    try:
        result = proc(facts)
    except ValueError:
        return 'ValueError'
    except Exception as exc:
        return 'other exception ' + type(exc).__name__
    if not isinstance(result, Mapping):
        return 'unexpected return type ' + type(result).__name__
    if not all(k in result for k in KEYS):
        return 'missing ' + ','.join(k for k in KEYS if k not in result)
    return {k: result[k] if type(result[k]) in (str, int, bool, type(None))
            else 'wrong type ' + type(result[k]).__name__ for k in KEYS}


def matches(expected, got):
    if isinstance(expected, str):
        return [] if got == expected else ['invalidAcceptedOrWrongException']
    if isinstance(got, str):
        return ['missingResult']
    return [k for k in KEYS if type(expected[k]) is not type(got[k]) or expected[k] != got[k]]


def compare(oracle, lock, proc):
    digest_expected, digest_observed = sha256(), sha256()
    by_group = Counter()
    incorrect = Counter()
    confusion = Counter()
    per_field = Counter()
    first = {}
    for row, (group, facts, expected) in enumerate(oracle.cases(), start=1):
        baseline = oracle.pack([row, group, facts, expected])
        digest_expected.update(baseline)
        got = observe(proc, facts)
        digest_observed.update(oracle.pack([row, group, json.loads(baseline)[2], got]))
        expected_state = expected if isinstance(expected, str) else expected['state']
        actual_state = got if isinstance(got, str) else got['state']
        group_id = group + '/' + expected_state
        by_group[group_id] += 1
        confusion[expected_state + '/' + str(actual_state)] += 1
        diffs = matches(expected, got)
        if diffs:
            incorrect[group_id] += 1
            per_field.update(diffs)
            if group_id not in first:
                first[group_id] = dict(row=row, fields=diffs, input=json.loads(baseline)[2],
                                       expected=expected, observed=got)
    demand(by_group == lock['groups'] and row == lock['rows'], 'denominator changed')
    demand(digest_expected.hexdigest() == lock['streamSha256'], 'reference digest differs')
    failed = sum(incorrect.values())
    return dict(rows=row, mismatches=failed, matched=row - failed, expectedObserved=dict(confusion),
                mismatchesByGroup=dict(incorrect), mismatchesByField=dict(per_field), firstByGroup=first,
                observedSha256=digest_observed.hexdigest(), referenceSha256=digest_expected.hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repository', type=Path)
    parser.add_argument('commit', help='40-character commit for the target package')
    args = parser.parse_args()
    demand(sys.flags.isolated and sys.dont_write_bytecode, 'invoke with python3 -I -B')
    demand(digest(HERE / 'oracle.py') == ORACLE_SHA and digest(HERE / 'lock.json') == LOCK_SHA,
           'frozen files differ')
    lock = json.loads((HERE / 'lock.json').read_bytes())
    demand(sha256(git(args.repository, 'show', lock['specCommit'] +
                      ':research/commerce/record/facility.md')).hexdigest() == lock['specSha256'],
           'specification changed')
    sys.path.insert(0, str(HERE))
    oracle = importlib.import_module('oracle')
    demand(oracle.freeze() == lock, 'independent replay differs from ordered lock')
    with TemporaryDirectory(prefix='facility-arithmetic-') as tmp:
        out = Path(tmp).resolve()
        tree, file_sha, schemas, adapters = extract(args.repository, args.commit, out)
        sys.path[0] = str(out)
        module = importlib.import_module('wse.commerce.facility')
        demand(Path(module.__file__).resolve() == out / 'wse/commerce/facility.py', 'import origin')
        report = compare(oracle, lock, module.allocate)
    report.update(commit=args.commit, packageTree=tree, schemaTree=schemas, adapterTree=adapters,
                  targetSha256=file_sha, lockSha256=LOCK_SHA,
                  runnerSha256=digest(Path(__file__)), specCommit=lock['specCommit'])
    print(json.dumps(report, sort_keys=True, indent=2))
    return int(report['mismatches'] != 0)


if __name__ == '__main__':
    sys.exit(main())
