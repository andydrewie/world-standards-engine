"""Check the frozen treasury targets, kernel replay and compiled handoffs."""

from hashlib import file_digest, sha256
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from check_proofs import AUDIT, ROOT, verify_lock

LOCK = ROOT / "research/treasury/guard-targets.sha256"
LOCK_DIGEST = "43dcc1fcf830aa76255297e0d39f408757b8406007e6d75b36caa71bd7cee1b8"
PATHS = ("engine/Wse/Treasury.lean", "engine/Wse/TreasuryTargets.lean",
         "engine/TreasuryMain.lean", "lean-toolchain")


def locked():
    if sha256(LOCK.read_bytes()).hexdigest() != LOCK_DIGEST:
        raise ValueError("The treasury target lock itself changed")
    verify_lock(LOCK, PATHS)


def reject(module, snippet, expected):
    # Only the two repository-authored negative controls below are elaborated.
    with TemporaryDirectory(prefix="wse-treasury-control-") as directory:
        source = Path(directory) / (module + ".lean")
        source.write_text("import Wse.TreasuryTargets\nnamespace Wse.TreasuryProofs\n"
                          + snippet + "\nend Wse.TreasuryProofs\n")
        subprocess.run(["lake", "env", "lean", "--trust=0", f"--root={directory}",
                        "-o", source.with_suffix(".olean"), source], cwd=ROOT,
                       check=True, capture_output=True)
        result = subprocess.run([*AUDIT, "--treasury", module], cwd=ROOT,
                                env=dict(os.environ, LEAN_PATH=directory), capture_output=True, text=True)
        if result.returncode != 2 or expected not in result.stderr:
            raise ValueError(f"Control {module} did not detect {expected}: {result.stderr}")
        print("REJECTED", module, "|", expected)


def main():
    locked()
    subprocess.run(["lake", "build", "Wse.TreasuryProofs", "wse-treasury",
                    "Wse.Targets", "Wse.CapTargets", "Wse.ChangeTargets"], cwd=ROOT, check=True)
    subprocess.run([*AUDIT, "--treasury"], cwd=ROOT, check=True)
    reject("TreasuryWrongTarget", "theorem reassessExactly : True := True.intro",
           "changed theorem target")
    reject("TreasuryUnfinished",
           "private theorem gap : FrozenTreasury.reassessExactly := by sorry\n"
           "theorem reassessExactly : FrozenTreasury.reassessExactly := gap",
           "disallowed transitive axiom dependencies")
    subprocess.run([sys.executable, "-m", "unittest", "tests.atlas.test_treasury_guard", "-v"],
                   cwd=ROOT, check=True)
    locked()
    with (ROOT / ".lake/build/bin/wse-treasury").open("rb") as binary:
        print("Treasury binary SHA-256", file_digest(binary, "sha256").hexdigest())


if __name__ == "__main__":
    main()
