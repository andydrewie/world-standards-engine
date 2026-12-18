"""Capture the actual two CLIs on fixed, fictional inputs. Never replace a capture."""
import argparse
import hashlib
import json
import lzma
import os
from pathlib import Path
import subprocess
import sys

BASE = Path(__file__).resolve().parent
MANIFEST = '15eaf0b387a70eadbca934155b4e25c848d8dfac59f1a698b928f7c21c85ba62'
SLOTS = 'a8dffbeafa4884455c81588f46dd9a24e3b4e3522ef7695264d189177770afbc'


def require(test, message):
    if not test:
        raise ValueError(message)


def raw(data):
    return hashlib.sha256(data).hexdigest()


def canonical(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()


def digest(data):
    return raw(canonical(data))


def checked(path, expected):
    data = path.read_bytes()
    require(raw(data) == expected, 'digest mismatch: ' + path.name)
    return data


def archive():
    index = checked(BASE / 'capture.sha256', MANIFEST)
    checked(BASE / 'slots.tsv', SLOTS)
    for line in index.decode().splitlines():
        hashval, name = line.split()
        checked(BASE / name, hashval)
    def unpack(name):
        data = lzma.decompress((BASE / (name + '.json.xz')).read_bytes())
        obj = json.loads(data)
        require(canonical(obj) == data, name + ' format')
        return obj
    requests, responses = unpack('requests'), unpack('responses')
    require(len(requests) == 32 and requests.keys() == responses.keys(), 'case set')
    return requests, responses, json.loads((BASE / 'results.json').read_bytes())


def pins(root, original):
    names = set(original['modules']) | {'wse.commerce.__main__', 'wse.commerce.wire'}
    return {name: raw((root / (name.replace('.', '/') + '.py')).read_bytes()) for name in sorted(names)}


def collect(root, directory, requests, original):
    require((root / 'wse/commerce/__main__.py').is_file(), 'expected a project root')
    require(not directory.exists(), 'output path must be new')
    directory.mkdir(mode=0o700)
    before = pins(root, original)
    env = dict(os.environ, PYTHONPATH=str(root), PYTHONDONTWRITEBYTECODE='1')
    responses = {}
    for k, request in sorted(requests.items()):
        pair = responses[k] = {}
        for app, body in [('role', request['roles']), ('principal', request)]:
            command = [sys.executable, '-B', '-m', 'wse.commerce', app + '-review', '-']
            run = subprocess.run(command, input=canonical(body), capture_output=True, cwd=root, env=env)
            try:
                require(run.returncode == 0 and not run.stderr, 'CLI did not produce a clean response')
                pair[app] = json.loads(run.stdout)
            except (ValueError, UnicodeError):
                pair[app] = dict(returncode=run.returncode, stdout=run.stdout.decode(errors='replace'),
                                 stderr=run.stderr.decode(errors='replace'))
    after = pins(root, original)
    response_data = lzma.compress(canonical(responses), preset=6)
    meta = dict(inputManifestSha256=MANIFEST, worksheetSha256=SLOTS, cliCount=2*len(requests),
                modules=before, changes={k: after[k] for k in before if before[k] != after[k]},
                outputSha256=raw(response_data))
    for name, data in [('responses.json.xz', response_data), ('receipt.json', canonical(meta)+b'\n')]:
        with (directory / name).open('xb') as output:
            output.write(data)
    print('Response SHA-256', meta['outputSha256'])
    print('Receipt SHA-256', raw((directory / 'receipt.json').read_bytes()))
    require(not meta['changes'], 'the implementation changed during capture')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    requests, _, original = archive()
    collect(args.project.resolve(), args.output.resolve(), requests, original)
