"""Read just the pinned package modules needed by the test under a temporary root."""
import ast
from pathlib import Path
import subprocess
import sys
import tempfile
import os
from contextlib import contextmanager

SPEC = "ea83762034689d388f8fad791b866894dd79a302"
HOME = Path(__file__).resolve().parent


@contextmanager
def snapshot(commit, repo, module="pending", sandbox=None):
    """Use an existing build of the attested Lean source. Never update the checkout."""
    repo = Path(repo).resolve()
    with tempfile.TemporaryDirectory(prefix="journal-", dir=sandbox) as tmp:
        root = Path(tmp)

        def put(name):
            target = root / name
            if target.exists():
                return
            content = subprocess.check_output(
                ["git", "show", commit + ":" + name], cwd=repo,
                env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0"})
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
            if not name.endswith(".py"):
                return
            for node in ast.walk(ast.parse(content)):
                if isinstance(node, ast.ImportFrom) and node.level:
                    parent = Path(name).parents[node.level - 1]
                    deps = [node.module] if node.module else [alias.name for alias in node.names]
                    for dep in deps:
                        put(str(parent / (dep.replace(".", "/") + ".py")))

        put("wse/__init__.py")
        put("schemas/records-v1.json")
        put("adapters/company_ixbrl/__init__.py")
        put("adapters/xbrl/__init__.py")
        put("adapters/company_ixbrl/manifest.json")
        put("wse/commerce/__init__.py")
        for mod in ("allocations", "examples", "library", module):
            put("wse/commerce/" + mod + ".py")
        lock = "research/commerce/record/kernel.sha256"
        put(lock)
        for line in (root / lock).read_text().splitlines():
            path = line.split()[1]
            put(path)
        exe = Path(".lake/build/bin/wse-commerce")
        if not (repo / exe).is_file():
            raise RuntimeError("First run lake build wse-commerce at the repository root.")
        (root / exe).parent.mkdir(parents=True, exist_ok=True)
        (root / exe).symlink_to(repo / exe)
        yield root
