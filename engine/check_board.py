"""Replay the frozen board properties and exercise the actual evidence executable."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from check_proofs import AUDIT, ROOT, verify_lock

LOCK = ROOT / "engine/board-proof-targets.sha256"
LOCK_DIGEST = "3d1f28407265b09cc4cdaf31f1f74604ab2040307c4edfda93101d631da44ad0"
PATHS = (
    "engine/Wse/Semantics.lean", "engine/Wse/Wire.lean", "engine/Wse/StrictJson.lean",
    "engine/Wse/BoardEvidence.lean", "engine/Wse/BoardTargets.lean", "engine/BoardMain.lean",
    "lean-toolchain",
)
BINARY = ROOT / ".lake/build/bin/wse-evidence"


def locked():
    if sha256(LOCK.read_bytes()).hexdigest() != LOCK_DIGEST:
        raise ValueError("The board evidence target lock itself changed")
    verify_lock(LOCK, PATHS)


def reject_proof(module, snippet, expected):
    # These two repository-authored negative inputs are the only alternate
    # submissions elaborated here. Never accept arbitrary Lean code as input.
    with TemporaryDirectory(prefix="wse-board-controls-") as directory:
        source = Path(directory) / (module + ".lean")
        source.write_text("import Wse.BoardTargets\nnamespace Wse.BoardProofs\n"
                          + snippet + "\nend Wse.BoardProofs\n")
        subprocess.run(["lake", "env", "lean", "--trust=0", f"--root={directory}",
                        "-o", source.with_suffix(".olean"), source], cwd=ROOT, check=True,
                       text=True, capture_output=True)
        path = os.pathsep.join(filter(None, [directory, os.getenv("LEAN_PATH")]))
        result = subprocess.run([*AUDIT, "--board", module], cwd=ROOT, env=dict(os.environ, LEAN_PATH=path),
                                capture_output=True, text=True)
        if result.returncode == 0 or expected not in result.stderr:
            raise ValueError(f"Control {module} did not detect {expected}: {result.stderr}")
        print("REJECTED", module, "|", expected)


def invoke(request, expected=None):
    payload = request if isinstance(request, str) else json.dumps(request)
    result = subprocess.run([BINARY], cwd=ROOT, input=payload, capture_output=True, text=True, timeout=10)
    if expected is None:
        if result.returncode != 2 or result.stdout or not result.stderr.startswith("error:"):
            raise ValueError(f"Expected invalid input rejection, received {result!r}")
    elif result.returncode or json.loads(result.stdout) != expected:
        raise ValueError(f"Board evidence mismatch: {result.stdout} {result.stderr} expected {expected}")


def exercise_wire():
    """Closed synthetic observations. No legal status or company finding follows."""
    scope = dict(entity="Test bank", site="機房一", period="2027-02", scope="A / maintenance")
    before = dict(scope, recorded="2026-12-09", state="yes")
    yes = dict(before, recorded="2026-12-12")
    no = dict(yes, state="no")
    withdrawn = dict(yes, state="withdrawn")
    future = dict(no, recorded="2026-12-13")
    groups, expected = [], []

    def case(label, events, answer, fit):
        groups.append(dict(scope, id=label, records=events))
        expected.append(dict(id=label, state=answer, fit=fit))

    case("empty", [], "unknown", "missing")
    case("later only", [future], "unknown", "missing")
    case("at cutoff", [yes], "yes", "matched")
    case("earlier version", [future, yes], "yes", "matched")
    case("negative", [no, before], "no", "matched")
    case("same day", [yes, yes], "yes", "matched")
    case("dispute", [no, yes], "conflict", "conflict")
    case("reversed dispute", [yes, no], "conflict", "conflict")
    case("disagreement", [dict(yes, state="conflict")], "conflict", "conflict")
    case("withdrawal", [withdrawn, before], "unknown", "withdrawn")
    case("co-dated withdrawal", [yes, withdrawn, before], "unknown", "withdrawn")
    case("uncertain", [yes, dict(yes, state="unknown")], "unknown", "unknown")
    for key in scope:
        case(key, [before, dict(yes, **{key: "unrelated"})], "unknown", "wrong-" + key)

    request = dict(groups=groups, cutoff=yes["recorded"], decision="conditional")
    for vote in ("conditional", "approved", "none", "declined", "deferred"):
        invoke(dict(request, decision=vote), dict(groups=expected, executionAuthorized=False))

    for override in (
        dict(decision="cleared"), dict(executionAuthorized=True), dict(cutoff="2026-02-29"),
        dict(groups=groups * 2), dict(groups=[dict(groups[0], entity="")]),
        dict(groups=[dict(groups[0], records=[dict(yes, recorded="2026-13-10")])]),
        dict(groups=[dict(groups[0], records=[dict(yes, state="approved")])]),
        dict(groups=[dict(groups[0], records=[dict(yes, override=True)])]),
        dict(groups=[dict(groups[0], records=[scope])]),
    ):
        invoke(dict(request, **override))
    invoke('{"cutoff":"2026-12-12","groups":[],"decision":"none","decision":"approved"}')
    print("Evidence wire controls passed. Binary SHA-256", sha256(BINARY.read_bytes()).hexdigest())


def main():
    locked()
    subprocess.run(["lake", "build", "Wse.BoardProofs", "wse-evidence",
                    "Wse.Targets", "Wse.CapTargets", "Wse.ChangeTargets"], cwd=ROOT, check=True)
    subprocess.run([*AUDIT, "--board"], cwd=ROOT, check=True)
    reject_proof("BoardWrongTarget", "theorem exactSupport : True := True.intro",
                 "changed theorem target")
    reject_proof("BoardUnfinished",
                 "private theorem hiddenGap : FrozenBoard.exactSupport := by sorry\n"
                 "theorem exactSupport : FrozenBoard.exactSupport := hiddenGap",
                 "disallowed transitive axiom dependencies")
    exercise_wire()
    locked()


if __name__ == "__main__":
    main()
