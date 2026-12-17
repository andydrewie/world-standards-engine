"""Rebuild and recheck only the local, reviewed assurance study. No Lake changes."""
from hashlib import sha256
import argparse
import ast
import json
import os
from pathlib import Path
from shutil import which
from tempfile import TemporaryDirectory
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FOLDER = "research/commerce/assurance/"
LOCK = FOLDER + "frozen.sha256"
MODEL, TARGETS, PROOFS, AUDIT, RUNTIME = (
    FOLDER + "Capital" + name + ".lean" for name in ("Model", "Targets", "Proofs", "Audit", "Runtime"))
TRUSTED = ("lean-toolchain", "research/commerce/record/facility.md",
           "research/commerce/experiments/design.md", MODEL, TARGETS)
FROZEN = "557d24d90e94046bf9d4faf9fb3bd26845320c40661d831e84a1bdf3e03aa07c"
FREEZE_COMMIT = "801aa4b176906522952d887d912da9cf562bf809"
REVIEWED = {
    PROOFS: "f25eabffe4ed6b67b0e7374133045bfbec1d0291845fea187ec82f488ff8637e",
    AUDIT: "692502a0b1df8b434adf76ff720723a5dd18c83bb619bcb3f51e91ce77a67a81",
    RUNTIME: "b492f7f58b82929a71af1d59b2919f2d48dfc51cb1b2760762660b995c50e95a",
    FOLDER + "vectors.py": "61e4155b607b80470b097ed74437716b2b53b9693cc4957a234b32c8fab7db21",
}
LEAN_GIT = "797c613eb9b6d4ec95db23e3e00af9ac6657f24b"
PYTHON_SOURCES = ("wse/commerce/facility.py", "wse/commerce/scenarios.py", "wse/commerce/ledger.py",
                  "wse/commerce/wire.py", "wse/commerce/intervention.py", "cases/commerce/experiments.json")
ARITHMETIC = "c11163a2607650648d3c9fdeaaffa784e65988832660704b1010eec19e4263da"
EXPECTED_GOALS = ("deficitExactly", "infeasibleExactly", "requestExactly", "constructiveMaximum",
                  "sharedRecovery", "residualExactly", "residualAbsent", "residualMaximum",
                  "substitutionBound", "pairedErrors", "triageFloor")


def digest(data):
    return sha256(data).hexdigest()


def require(ok, error):
    if not ok:
        raise ValueError(error)


def read_source(path):
    data = (ROOT / path).read_bytes()
    if path == PYTHON_SOURCES[0]:
        # Scope the receipt to the public arithmetic, omitting all later case handling.
        (end,) = [node.end_lineno for node in ast.parse(data).body
                  if isinstance(node, ast.FunctionDef) and node.name == "_allocate"]
        data = b"".join(data.splitlines(keepends=True)[:end])
        data = data[data.index(b"PAIR = "):]
    return data


def lock(files):
    require(digest(files[LOCK]) == FROZEN, "altered freeze manifest")
    rows = [s.split(maxsplit=1) for s in files[LOCK].decode("ascii").splitlines()]
    require(tuple(p for _, p in rows) == TRUSTED, "altered frozen path list")
    for expected, path in rows:
        require(digest(files[path]) == expected, "altered frozen source " + path)
    for path, expected in REVIEWED.items():
        require(digest(files[path]) == expected, "unreviewed study source " + path)
    require(digest(files[PYTHON_SOURCES[0]]) == ARITHMETIC, "arithmetic implementation changed")


def source_controls(files):
    changed = files[TARGETS] + b"\n"
    relocked = files[LOCK].replace(digest(files[TARGETS]).encode(), digest(changed).encode())
    refused = {}
    for name, patch, reason in (
        ("editedProposition", {TARGETS: changed}, "altered frozen source " + TARGETS),
        ("editedModel", {MODEL: files[MODEL] + b"\n"}, "altered frozen source " + MODEL),
        ("relocked", {TARGETS: changed, LOCK: relocked}, "altered freeze manifest"),
        ("editedProof", {PROOFS: files[PROOFS] + b"\n"}, "unreviewed study source " + PROOFS),
    ):
        try:
            lock(files | patch)
        except ValueError as exc:
            require(str(exc) == reason, f"{name} failed for a different reason")
            refused[name] = reason
        else:
            raise ValueError(f"Accepted {name}")
    return refused


def run(command, area, expected=0, data=b""):
    env = {k: v for k, v in os.environ.items() if not k.startswith("LEAN_")}
    env["LEAN_PATH"] = str(area)
    result = subprocess.run(command, cwd=area, env=env, input=data, capture_output=True, timeout=180)
    require(result.returncode == expected, f"{command} returned {result.returncode}, expected {expected} "
            f"{result.stderr[-1500:]!r} {result.stdout[-1500:]!r}")
    return result


def elaborate(lean, area, source, content, c=False):
    path = Path(source).name
    module = Path(path).stem
    (area / path).write_bytes(content)
    flags = ["-c", module + ".c"] if c else []
    run([*lean, "-o", module + ".olean", *flags, path], area)
    return (area / (module + ".olean")).read_bytes()


def negative_sources(files):
    """All rejection cases are locally authored here. No supplied proof files are accepted."""
    key = "theorem triageFloor : "
    target = "CapitalTargets.triageFloor"
    proofs = files[PROOFS].decode()
    intro, _ = proofs.split(key)
    tail = "\n\nend Wse.CapitalProofs\n"
    for name, text, reason in (
        ("missingTheorem", "", "missing theorem Wse.CapitalProofs.triageFloor"),
        ("differentTarget", key + "True := True.intro", "altered proposition Wse.CapitalProofs.triageFloor"),
        ("assumeResult", key + target + " → " + target + " := fun h => h",
         "altered proposition Wse.CapitalProofs.triageFloor"),
        ("gapInHelper", "private theorem hole : " + target + " := by sorry\n" + key + target + " := hole",
         "transitive axioms at Wse.CapitalProofs.triageFloor: #[sorryAx]"),
        ("introducedAxiom", "private axiom hole : " + target + "\n" + key + target + " := hole",
         "declared axiom"),
    ):
        yield name, {PROOFS: (intro + text + tail).encode()}, reason
    extra = "private theorem unused : True = True := propext Iff.rfl\n"
    yield "unusedExtensionality", {PROOFS: proofs.replace(key, extra + key).encode()}, "unused: #[propext]"
    false_target = files[TARGETS].split(b"def triageFloor")[0] + (
        b"def triageFloor : Prop := True\nend Wse.CapitalTargets\n")
    forged = intro + key + target + " := True.intro" + tail
    yield "falseDefinitionOfTarget", {TARGETS: false_target, PROOFS: forged.encode()}, (
        "kernel replay failed: (kernel) declaration type mismatch, 'Wse.CapitalProofs.triageFloor'")
    # Reversing both binary errors leaves their sum unchanged on opposite labels.
    # A private assertion about one correct prediction exposes the forged definition.
    fake_model = files[MODEL].replace(b"guess = actual then 0 else 1", b"guess = actual then 1 else 0")
    fake_helper = "private theorem forged : wrong false false = 1 := rfl\n"
    yield "falseDefinitionOfError", {
        MODEL: fake_model, PROOFS: proofs.replace(key, fake_helper + key).encode(),
    }, "kernel replay failed: (kernel) declaration type mismatch, '_private.CapitalProofs.0.Wse.CapitalProofs.forged'"


def kernel_checks(lean, area, files):
    modules = {path: elaborate(lean, area, path, files[path], c=(path == MODEL))
               for path in (MODEL, TARGETS, PROOFS)}
    audit = [*lean, "--run", Path(AUDIT).name]
    (area / Path(AUDIT).name).write_bytes(files[AUDIT])
    result = json.loads(run(audit, area).stdout)
    require(tuple(t["name"] for t in result["named"]) ==
            tuple("Wse.CapitalProofs." + n for n in EXPECTED_GOALS), "missing or substituted result")
    require(len(result["named"]) == result["targetDeclarations"] == len(EXPECTED_GOALS), "incomplete replay")
    studied = result["named"] + result["helpers"]
    require(len(studied) == result["proofDeclarations"] and all(t["axioms"] == [] for t in studied),
            "unexpected axiom dependency or declaration")
    rejected = {}
    for name, patch, reason in negative_sources(files):
        with TemporaryDirectory(dir=area) as counterfeit, TemporaryDirectory(dir=area) as fresh:
            other, trusted = Path(counterfeit), Path(fresh)
            for key in (MODEL, TARGETS):
                filename = Path(key).stem + ".olean"
                (trusted / filename).write_bytes(modules[key])
                if key in patch or MODEL in patch:
                    elaborate(lean, other, key, patch.get(key, files[key]))
                else:
                    (other / filename).write_bytes(modules[key])
            candidate = elaborate(lean, other, PROOFS, patch[PROOFS])
            (trusted / "CapitalProofs.olean").write_bytes(candidate)
            (trusted / Path(AUDIT).name).write_bytes(files[AUDIT])
            message = run(audit, trusted, expected=2).stderr.decode().strip()
            require(reason in message, f"{name} rejected for wrong reason: {message}")
            rejected[name] = message
    return result, rejected, {Path(k).stem: digest(v) for k, v in modules.items()}


def runtime(lean, area, files):
    from research.commerce.assurance import vectors

    module = elaborate(lean, area, RUNTIME, files[RUNTIME], c=True)
    leanc = Path(lean[0]).with_name("leanc")
    run([leanc, "-O1", "-o", "capital", "CapitalModel.c", "CapitalRuntime.c"], area)
    rows, expected, stats = vectors.batches()
    compared = {}
    for name, argv in (("interpreted", [*lean, "--run", "CapitalRuntime.lean"]), ("native", ["./capital"])):
        observed = run(argv, area, data=rows).stdout
        if observed != expected:
            for i, (a, b) in enumerate(zip(observed.splitlines(), expected.splitlines()), 1):
                require(a == b, f"{name} row {i} gave {a!r}, expected {b!r}")
            raise ValueError(f"{name} length or line ending mismatch")
        # A deliberately distinguishing observation invalidates equal projections.
        # The same-length rule still errs once. The marker classifier now errs zero times.
        negative = run(argv, area, data=b"H 1,2 1,changed\n").stdout
        require(negative == b"H 1 1 0\n", "distinguishable histories control failed")
        compared[name] = digest(observed)
    return (stats | {"inputsSha256": digest(rows), "expectedSha256": digest(expected),
                     "observedSha256": compared, "distinguishablePairErrors": [1, 0]},
            {"runtimeModule": digest(module), "binary": digest((area/"capital").read_bytes())})


def verify():
    files = {p: read_source(p) for p in (*TRUSTED, LOCK, *REVIEWED, FOLDER+"verify.py", *PYTHON_SOURCES)}
    lock(files)
    rejected = source_controls(files)
    program = which("lean")
    require(program, "Lean 4.24.0 must be on PATH")
    lean = [program, "--trust=0", "--root=.", "-j1"]
    with TemporaryDirectory() as scratch:
        area = Path(scratch)
        commit = run([program, "--githash"], area).stdout.decode().strip()
        require(commit == LEAN_GIT, "different Lean revision")
        audit, refused, modules = kernel_checks(lean, area, files)
        tested, build = runtime(lean, area, files)
    for p, s in files.items():
        require(read_source(p) == s, f"source changed during checks: {p}")
    return {"schema": "commerce-assurance/1", "frozenCommit": FREEZE_COMMIT,
            "leanCommit": commit, "arithmeticSha256": ARITHMETIC, "audit": audit,
            "arithmeticPath": PYTHON_SOURCES[0],
            "arithmeticSelection": "PAIR = through final line of _allocate, including line ending",
            "sources": {p: digest(s) for p, s in files.items() if p != PYTHON_SOURCES[0]},
            "refused": {"source": rejected, "kernel": refused}, "correspondence": tested,
            "hostSpecificSha256": build | {"modules": modules}}


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare with replay.json except host build hashes")
    args = parser.parse_args()
    record = json.dumps(verify(), indent=2, sort_keys=True, ensure_ascii=False)
    if args.check:
        prior = json.loads((HERE/"replay.json").read_bytes())
        fresh = json.loads(record)
        for packet in (prior, fresh):
            packet.pop("hostSpecificSha256")
        require(prior == fresh, "replay changed, compare with the recorded revision")
        print("Verified frozen capital and observation proofs, rejection controls, and finite correspondence")
    else:
        print(record)
