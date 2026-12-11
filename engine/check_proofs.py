"""Check WSE's trusted proof targets and re-send candidate declarations to the Lean kernel."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "engine/proof-targets.sha256"
TRUSTED = ("engine/Wse/Semantics.lean", "engine/Wse/Targets.lean", "lean-toolchain")
CAP_LOCK = ROOT / "engine/cap-proof-targets.sha256"
CAP_TRUSTED = ("engine/Wse/StatutoryCap.lean", "engine/Wse/CapTargets.lean", "lean-toolchain")
CHANGE_LOCK = ROOT / "engine/change-proof-targets.sha256"
CHANGE_TRUSTED = (
    "engine/Wse/Semantics.lean", "engine/Wse/Wire.lean", "engine/Wse/ChangeTargets.lean", "lean-toolchain",
)
AUDIT = ["lake", "env", "lean", "--trust=0", "--run", "engine/Audit.lean"]
DECLARATION = "positiveRequiresSatisfiedExpression"


def verify_lock(lock: Path, trusted: tuple[str, ...]) -> None:
    entries = [entry.split(maxsplit=1) for entry in lock.read_text().splitlines()]
    if tuple(path for _, path in entries) != trusted:
        raise ValueError("proof target lock entries differ from the trusted path list")
    for expected, path in entries:
        actual = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"proof target lock mismatch for {path}")


def expect_rejected(module: str, proof: str, diagnostic: str) -> None:
    # These closed, repository-authored tests are the only alternate Lean source compiled here.
    # An external submission needs a separately sandboxed elaboration stage.
    with tempfile.TemporaryDirectory(prefix="wse-proof-audit-") as directory:
        source = Path(directory) / f"{module}.lean"
        source.write_text(f"import Wse.Targets\nnamespace Wse.Proofs\n{proof}\nend Wse.Proofs\n")
        subprocess.run(
            ["lake", "env", "lean", "--trust=0", f"--root={directory}",
             "-o", str(source.with_suffix(".olean")), str(source)],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        env = dict(os.environ, LEAN_PATH=os.pathsep.join(
            path for path in (directory, os.environ.get("LEAN_PATH", "")) if path
        ))
        audit = subprocess.run(
            [*AUDIT, module], cwd=ROOT, env=env, capture_output=True, text=True, check=False,
        )
        if audit.returncode == 0 or diagnostic not in audit.stderr:
            raise ValueError(f"{module} was not rejected as intended: {audit.stdout} {audit.stderr}")
        print(f"REJECTED {module} | {diagnostic}")


def main() -> None:
    verify_lock(LOCK, TRUSTED)
    verify_lock(CAP_LOCK, CAP_TRUSTED)
    verify_lock(CHANGE_LOCK, CHANGE_TRUSTED)
    subprocess.run(["lake", "build", "Wse.Proofs", "Wse.CapProofs", "Wse.ChangeProofs"], cwd=ROOT, check=True)
    subprocess.run([*AUDIT, "Wse.Proofs"], cwd=ROOT, check=True)
    subprocess.run([*AUDIT, "--cap"], cwd=ROOT, check=True)
    subprocess.run([*AUDIT, "--change"], cwd=ROOT, check=True)
    expect_rejected(
        "WseNegativeChangedTarget",
        f"theorem {DECLARATION} : True := True.intro",
        "changed theorem target",
    )
    expect_rejected(
        "WseNegativeUnfinishedDependency",
        f"private theorem unfinished : Frozen.{DECLARATION} := by sorry\n"
        f"theorem {DECLARATION} : Frozen.{DECLARATION} := unfinished",
        "disallowed transitive axiom dependencies",
    )
    verify_lock(LOCK, TRUSTED)
    verify_lock(CAP_LOCK, CAP_TRUSTED)
    verify_lock(CHANGE_LOCK, CHANGE_TRUSTED)


if __name__ == "__main__":
    main()
