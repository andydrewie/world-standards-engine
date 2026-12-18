"""Recreate the original committed adapter in memory, using the local immutable kernel.

From this folder, with an already built local checkout
  python3 -B replay.py --root /path/to/checkout
  python3 -B replay.py --root /path/to/checkout --full

Only use a trusted checkout. Git operations read one local blob. No checkout is
changed. A different executable build is reported even if all output matches.
"""
from argparse import ArgumentParser
import importlib
import json
from pathlib import Path
import re
import subprocess
import sys
import types

from score import SEAL, evaluate, digest


HERE = Path(__file__).resolve().parent
SECOND = "6eedd6f063d320b977cec13fc3d6ea1107f4757d"
FIRST = "f5c2af1bd70ad123c1a89f581cfa9197c64da693"
BIN = "e422abf63658d1db3dc19980d8ea2ba53e782b6e40375b15e0cf26018b01e321"
SCORE_SHA = "3c259c3570561b84abd8bfdd351ef3f068c45cae68f1d3b5e6ee39ebad1bb113"
PINS = {
    SECOND: ("4756936be92084742453d3116da2316cbb31a59735b712d382481441dd9a710f", "second.json",
             "5f9aba687de864b42e0a73df0f40f3a458c475bcbcef975663566a851b33d811"),
    FIRST: ("b4900d3e69759c08c67ccd27eb52c00340a36dc92c6ad7f1cb671f99ee887e5c", "first.json",
            "6fcf102f603671e3a8a78c7c37673dc41f582205672d673d66fa6ee6bba4a558"),
}


def adapter(root, revision):
    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("Full lowercase commit ID required")
    relative = "wse/commerce/balance.py"
    source = subprocess.check_output(["git", "-C", str(root), "show", revision + ":" + relative])
    if revision in PINS and digest(source) != PINS[revision][0]:
        raise ValueError("Adapter digest mismatch")
    # All imports other than this one adapter, and the binary, use the supplied build.
    sys.path.insert(0, str(root))
    package = importlib.import_module("wse.commerce")
    mod = types.ModuleType("wse.commerce.balance")
    mod.__package__ = package.__name__
    mod.__file__ = str(root / relative)
    sys.modules[mod.__name__] = mod
    package.balance = mod
    exec(compile(source, mod.__file__, "exec"), vars(mod))
    return mod.check, digest(source)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--revision", choices=(FIRST, SECOND), default=FIRST)
    parser.add_argument("--full", action="store_true", help="emit exactly the score.py report")
    args = parser.parse_args()
    if digest((HERE / "score.py").read_bytes()) != SCORE_SHA:
        raise ValueError("Scorer changed")
    root = args.root.resolve()
    binary = digest((root / ".lake/build/bin/wse-commerce").read_bytes())
    function, source = adapter(root, args.revision)
    result = evaluate(function)
    result.update(revision=args.revision, seal=SEAL)
    raw = (json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()
    if args.revision in PINS:
        _, filename, expected = PINS[args.revision]
        captured = (HERE / filename).read_bytes()
        if digest(captured) != expected:
            raise ValueError("Saved result differs from its lock")
        if captured != raw:
            if args.full:
                sys.stdout.buffer.write(raw)
            raise ValueError("Replay differs from the original, re-run with --full for raw output")
    if binary != BIN:
        print("Different binary build. SHA-256 " + binary, file=sys.stderr)
    if args.full:
        sys.stdout.buffer.write(raw)
    else:
        print(json.dumps(dict(revision=args.revision, binary=binary, adapter=source,
                              correct=result["correct"], n=result["n"], result=digest(raw),
                              byteIdentical=args.revision in PINS), indent=2))


if __name__ == "__main__":
    main()
