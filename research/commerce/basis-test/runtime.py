"""Use only a trusted local checkout. Load a single historical adapter with git show."""
from importlib import import_module
import json
from pathlib import Path
import re
import subprocess
import sys
from types import ModuleType

from score import digest, HERE, evaluate, encode


CHALLENGE = "04e2078cc5ec7c9d5f10dbe6fe72736d8144110e5e0efca04a49f9516b4e0614"
FIRST = "618ee57a24ccb16010fdefc6443d54e3544bf8f3"
KERNEL = "e422abf63658d1db3dc19980d8ea2ba53e782b6e40375b15e0cf26018b01e321"
SHARED = {
    "wse/commerce/balance.py": "4756936be92084742453d3116da2316cbb31a59735b712d382481441dd9a710f",
    "wse/commerce/kernel.py": "336628d6146ebf9f1e18c867a2b1811dc14cfcab1e58d1b6ea74e98f0a6719ff",
    "wse/commerce/wire.py": "f318b6b22dd448c69ba3ab810c2d9f2e69c76762dd1d103fbc48f1360219644d",
}
PINNED = {
    FIRST: ("cc0a6e8c788fdab114b808e863758d7ae5a7e85f63ee05d667639cff62665e08",
            "first.json", "3cb7663bac70611caaac318b48ef3783d54869169d4a463b47c94ef7eb7b8e96"),
}


def require(test, detail):
    if not test:
        raise ValueError(detail)


def runtime(root, revision):
    require(re.fullmatch("[a-f0-9]{40}", revision), "full revision required")
    root = root.resolve()
    for file, sha in SHARED.items():
        require(digest((root / file).read_bytes()) == sha, "changed shared module " + file)
    build = digest((root / ".lake/build/bin/wse-commerce").read_bytes())
    if build != KERNEL:
        print("Different local binary " + build, file=sys.stderr)
    adapter = "wse/commerce/basis.py"
    raw = subprocess.check_output(["git", "-C", str(root), "show", revision + ":" + adapter])
    if revision in PINNED:
        require(digest(raw) == PINNED[revision][0], "adapter identity")
    sys.path.insert(0, str(root))
    package = import_module("wse.commerce")
    mod = ModuleType("wse.commerce.basis")
    mod.__package__, mod.__file__ = package.__name__, str(root / adapter)
    sys.modules[mod.__name__] = mod
    package.basis = mod
    exec(compile(raw, mod.__file__, "exec"), vars(mod))
    return mod


def rerun(module, revision):
    report = encode(evaluate(module.check, revision))
    if revision in PINNED:
        _, name, expected = PINNED[revision]
        require(digest(report) == expected and report == (HERE / name).read_bytes(),
                "candidate output differs " + revision)
    return report
