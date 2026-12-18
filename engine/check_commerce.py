"""Rebuild the trusted commerce declarations, replay proofs and check the actual executable."""

from collections import Counter
from hashlib import file_digest, sha256
from itertools import batched, chain
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
FORMAL = ROOT / "research/commerce/formal"
sys.path.insert(0, str(FORMAL))
import vectors

LOCK = "research/commerce/record/kernel.sha256"
MODEL = "engine/Wse/Commerce.lean"
GOALS = "engine/Wse/CommerceTargets.lean"
MAIN = "engine/CommerceMain.lean"
PROOFS = "engine/Wse/CommerceProofs.lean"
AUDIT = "engine/CommerceAudit.lean"
TRUSTED = (MODEL, GOALS, MAIN, "lean-toolchain")
PIN = "6296082a8e6a5eda04d53057de6316da4d49bccd36b29bc1eddb9dda0849567d"
# This driver elaborates only the reviewed proof and the fixed controls below.
REVIEWED = {
    PROOFS: "8ba1a8a7358daece1bbbdd2db13f9c418b1b77267c8b37e93a22e109b605c3ba",
    AUDIT: "0108a75816432a88a72b00a3f8238bf60a567426ac744b06f061b0a0407f4ce2",
}
VECTORS = "8eddd925e7030974cdcacdd7d31b8084e48e1b90bf498ff1f074533f19806e16"
LEAN_COMMIT = "797c613eb9b6d4ec95db23e3e00af9ac6657f24b"
BINARY = ROOT / ".lake/build/bin/wse-commerce"
ENV = {k: v for k, v in os.environ.items() if k not in {"LEAN_PATH", "LEAN_SRC_PATH"}}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def check_sources(files):
    require(sha256(files[LOCK]).hexdigest() == PIN, "changed manifest")
    rows = [line.split(maxsplit=1) for line in files[LOCK].decode("ascii").splitlines()]
    require(tuple(name for _, name in rows) == TRUSTED, "changed trusted file list")
    for expected, name in rows:
        require(sha256(files[name]).hexdigest() == expected, f"changed frozen source {name}")
    for name, expected in REVIEWED.items():
        require(sha256(files[name]).hexdigest() == expected, f"unreviewed source {name}")


def snapshot():
    files = {name: (ROOT / name).read_bytes() for name in (*TRUSTED, LOCK, *REVIEWED)}
    check_sources(files)
    return files


def check_locks(files):
    # Exercise substitutions in memory. Never write to the checkout.
    changed = files[MODEL] + b"\n"
    relocked = files[LOCK].replace(sha256(files[MODEL]).hexdigest().encode(),
                                   sha256(changed).hexdigest().encode())
    rejected = {}
    for name, patch, reason in (
        ("changedModel", {MODEL: changed}, f"changed frozen source {MODEL}"),
        ("replacedManifest", {MODEL: changed, LOCK: relocked}, "changed manifest"),
        ("unreviewedProof", {PROOFS: files[PROOFS] + b"\n"}, f"unreviewed source {PROOFS}"),
    ):
        try:
            check_sources(files | patch)
        except ValueError as error:
            require(str(error) == reason, f"{name} failed for an unexpected reason: {error}")
            rejected[name] = reason
        else:
            raise ValueError(f"accepted substitution {name}")
    return rejected


def run(command, cwd=ROOT, *, search=None, status=0):
    env = ENV if search is None else ENV | {"LEAN_PATH": str(search)}
    result = subprocess.run(command, cwd=cwd, env=env, timeout=120, capture_output=True)
    if result.returncode != status:
        raise ValueError(f"{command[:5]} exited {result.returncode}, expected {status}\n"
                         f"{result.stdout[-2000:]!r} {result.stderr[-2000:]!r}")
    return result


def compile_module(lean, path, name, source):
    relative = Path(name).relative_to("engine")
    (path / relative).parent.mkdir(exist_ok=True)
    (path / relative).write_bytes(source)
    run([*lean, "--root=.", "-o", relative.with_suffix(".olean"), relative], path, search=path)
    return path / relative.with_suffix(".olean")


def controls(files):
    # These closed synthetic sources are the only alternatives compiled. The
    # independent replay always reads model and targets from the clean directory.
    proof = files[PROOFS].decode()
    head, tail = proof.split("theorem mandatoryDominates :", 1)
    rest = tail[tail.index("private theorem humanFlags"):]
    target = "FrozenCommerce.mandatoryDominates"
    key = "theorem mandatoryDominates : "
    for name, problem, expected in (
        ("alternateGoal", key + "True := True.intro", "changed theorem target"),
        ("assumeConclusion", key + f"{target} → {target} := fun h => h", "changed theorem target"),
        ("missingProof", "", "missing theorem"),
        ("unfinishedHelper", f"private theorem gap : {target} := by sorry\n"
         + key + f"{target} := gap", "transitive axiom at Wse.CommerceProofs.mandatoryDominates: #[sorryAx]"),
        ("newAxiom", f"private axiom gap : {target}\n" + key + f"{target} := gap", "declared axiom"),
    ):
        yield name, {PROOFS: (head + problem + "\n\n" + rest).encode()}, expected
    extra = "private theorem unused : True = True := propext Iff.rfl\n\n"
    yield "unusedAxiomDependency", {
        PROOFS: proof.replace(key, extra + key).encode(),
    }, "unused: #[propext]"
    goals = files[GOALS].decode()
    altered = (goals[:goals.index("def mandatoryDominates")] +
               "def mandatoryDominates : Prop := True\n\n" +
               goals[goals.index("def humanOnlyWhenComplete"):])
    yield "sameNameFalseTarget", {
        GOALS: altered.encode(),
        PROOFS: (head + key + target + " := True.intro\n\n" + rest).encode(),
    }, "kernel replay rejected declarations: (kernel) declaration type mismatch, 'Wse.CommerceProofs.mandatoryDominates'"
    # All fourteen target expressions remain unchanged. This private theorem
    # type-checks only under the counterfeit definition of directives.
    altered = files[MODEL].replace(b"then .conflict else .block)", b"then .conflict else .supported)")
    extra = "private theorem forged : directives false true = .supported := rfl\n\n"
    yield "substitutedDefinition", {
        MODEL: altered,
        PROOFS: proof.replace(key, extra + key).encode(),
    }, "kernel replay rejected declarations: (kernel) declaration type mismatch, '_private.Wse.CommerceProofs.0.Wse.CommerceProofs.forged'"


def proof_checks(lean, path, files):
    modules = {}
    for name in (MODEL, GOALS, PROOFS, MAIN):
        module = compile_module(lean, path, name, files[name])
        cached = ROOT / ".lake/build/lib/lean" / module.relative_to(path)
        require(cached.read_bytes() == module.read_bytes(), f"Lake module differs from clean build: {name}")
        modules[str(module.relative_to(path))] = sha256(module.read_bytes()).hexdigest()
    (path / "CommerceAudit.lean").write_bytes(files[AUDIT])
    audit = [*lean, "--run", "CommerceAudit.lean"]
    report = json.loads(run(audit, path, search=path).stdout)
    require(len(report["theorems"]) == report["targetDeclarations"] == 14
            and all(t["axioms"] == [] for t in report["theorems"]), "incomplete kernel replay")
    rejected = {}
    for name, patch, reason in controls(files):
        with TemporaryDirectory(dir=path) as directory:
            area = Path(directory)
            for source in (MODEL, GOALS, PROOFS):
                module = compile_module(lean, area, source, patch.get(source, files[source]))
            result = run([*audit, module], path, search=path, status=2)
            error = result.stderr.decode()
            require(not result.stdout and reason in error, f"{name} failed for the wrong reason: {error}")
            rejected[name] = reason
    return report, rejected, modules


def corpus():
    groups, bad = vectors.cases(), list(vectors.invalid_batches())
    raw = json.dumps([groups, bad], sort_keys=True, separators=(",", ":")).encode("ascii")
    require(sha256(raw).hexdigest() == VECTORS, "changed acceptance vectors")
    return groups, bad


def wire_checks(lean, path, groups, bad):
    outputs = {}
    for label, command in (("native", [BINARY]), ("interpreted", [*lean, "--run", "CommerceMain.lean"])):
        digest = sha256()
        for batch in batched(chain.from_iterable(groups.values()), 2048):
            inputs, expected = zip(*batch)
            result = run([*command, *inputs], path, search=path)
            actual = result.stdout.decode("ascii").splitlines()
            require(not result.stderr and len(actual) == len(inputs), f"{label} malformed response")
            for request, want, received in zip(inputs, expected, actual, strict=True):
                require(want == received, f"{label} {request!r} expected {want!r}, got {received!r}")
            digest.update(result.stdout)
        outputs[label] = digest.hexdigest()
        for name, commands in bad:
            result = run([*command, *commands], path, search=path, status=2)
            diagnostic = b"unrecognized commerce primitive\n" if 0 < len(commands) <= 2048 else b""
            require(not result.stdout and result.stderr == diagnostic, f"{label} partial batch or wrong error: {name}")
    require(outputs["native"] == outputs["interpreted"], "different wire bytes")
    return {
        "vectorsSha256": VECTORS,
        "validRows": sum(map(len, groups.values())),
        "byGroup": {name: dict(Counter(want for _, want in values)) for name, values in groups.items()},
        "invalidBatchesRejected": [name for name, _ in bad],
        "outputSha256": outputs,
    }


def binary_hash(path=BINARY):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rebuild_binary(lake, files):
    # Compile only the two frozen runtime sources, without using the checkout's
    # build cache, project plugins, candidate proof or verification modules.
    with TemporaryDirectory(prefix="wse-commerce-native-") as directory:
        path = Path(directory)
        (path / "engine/Wse").mkdir(parents=True)
        for name in (MODEL, MAIN, "lean-toolchain"):
            (path / name).write_bytes(files[name])
        (path / "lakefile.toml").write_text('''name = "wse"
version = "1.0.0"
[[lean_lib]]
name = "Wse"
srcDir = "engine"
roots = ["Wse.Commerce"]
[[lean_exe]]
name = "wse-commerce"
srcDir = "engine"
root = "CommerceMain"
''')
        run([lake, "build", "wse-commerce"], path)
        return binary_hash(path / BINARY.relative_to(ROOT))


def main():
    files = snapshot()
    groups, bad = corpus()
    checks = check_locks(files)
    prefix = Path(run(["lean", "--print-prefix"]).stdout.decode().strip())
    compiler = prefix / "bin/lean"
    require(run([compiler, "--githash"]).stdout.decode().strip() == LEAN_COMMIT, "wrong Lean revision")
    require(run([compiler, "--short-version"]).stdout.strip() == b"4.24.0", "wrong Lean version")
    lake = prefix / "bin/lake"
    run([lake, "build", "wse-commerce", "Wse.CommerceProofs"])
    binary = binary_hash()
    rebuilt = rebuild_binary(lake, files)
    require(binary == rebuilt, "executable differs from isolated build")
    with TemporaryDirectory(prefix="wse-commerce-") as directory:
        path = Path(directory)
        lean = [compiler, "--trust=0"]
        replay, rejected, modules = proof_checks(lean, path, files)
        wire = wire_checks(lean, path, groups, bad)
    adapter = json.loads(run([sys.executable, "-IB", FORMAL / "adapter.py"]).stdout)
    require(snapshot() == files and binary_hash() == binary, "sources or executable changed during run")
    print(json.dumps({
        "schema": "commerce-formal/1", "frozenManifestSha256": PIN, "reviewedSha256": REVIEWED,
        "lean": files["lean-toolchain"].decode().strip(), "leanCommit": LEAN_COMMIT,
        "executableSha256": binary, "rebuiltExecutableSha256": rebuilt, "moduleSha256": modules,
        "kernelReplay": replay, "lockControlsRejected": checks, "pythonAdapter": adapter,
        "checkerSha256": {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest()
                          for p in (Path(__file__).resolve(), FORMAL / "vectors.py", FORMAL / "adapter.py")},
        "proofControlsRejected": rejected, "wire": wire,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
