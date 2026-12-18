"""Load local historical source in isolation. No checkout changes or fetch."""
import ast
import hashlib
import os
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

ROOT = Path.cwd().resolve()
HERE = Path(__file__).resolve().parent
ORIGINAL = "993c717a216c93a583f769314bebd241be8a1ce9"
DESIGN = "e1b51832d2b69e171108993bcc8291cac88aaf98"
PROTOCOL = "research/commerce/record/role-reconciliation.md"


def source(revision, name):
    return subprocess.check_output(
        ["git", "show", f"{revision}:{name}"], cwd=ROOT,
        env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0"))


def hash_bytes(data):
    return hashlib.sha256(data).hexdigest()


@contextmanager
def load(revision, extra=()):
    """Use one version of the Python package at a time in this research process."""
    if any(name == "wse" or name.startswith("wse.") for name in sys.modules):
        raise RuntimeError("Run from a fresh process")
    tmp = Path("/dev/shm")
    with tempfile.TemporaryDirectory(dir=tmp if tmp.is_dir() and os.access(tmp, os.W_OK) else None) as td:
        root = Path(td)

        def copy(name):
            dest = root / name
            if dest.exists():
                return
            body = source(revision, name)
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_bytes(body)
            if dest.suffix == ".py":
                for node in ast.walk(ast.parse(body)):
                    if isinstance(node, ast.ImportFrom) and node.level:
                        parent = Path(name).parents[node.level-1]
                        deps = [node.module] if node.module else [item.name for item in node.names]
                        for module in deps:
                            copy(str(parent / (module.replace(".", "/") + ".py")))

        for name in ("wse/__init__.py", "wse/commerce/__init__.py", "wse/commerce/examples.py",
                     "wse/commerce/parties.py", "wse/commerce/principal.py", "schemas/records-v1.json",
                     "adapters/company_ixbrl/__init__.py", "adapters/xbrl/__init__.py",
                     "adapters/company_ixbrl/manifest.json", "research/commerce/record/party-study.md",
                     "research/commerce/record/principal.md", "research/commerce/record/kernel.sha256", *extra):
            copy(name)
        lock = (root / "research/commerce/record/kernel.sha256").read_text()
        for line in lock.splitlines():
            checksum, path = line.split(maxsplit=1)
            copy(path)
            if hash_bytes((root / path).read_bytes()) != checksum:
                raise RuntimeError("Pinned kernel source changed")
        exe = Path(".lake/build/bin/wse-commerce")
        (root / exe).parent.mkdir(exist_ok=True, parents=True)
        (root / exe).symlink_to(ROOT / exe)
        sys.path.insert(0, str(root))
        os.chdir(root)
        try:
            yield root
        finally:
            os.chdir(ROOT)
            sys.path.pop(0)
            for name in list(sys.modules):
                if name == "wse" or name.startswith("wse."):
                    del sys.modules[name]
