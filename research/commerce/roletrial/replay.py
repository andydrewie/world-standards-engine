"""Reproduce the historical failures, or compare the current application with the repaired record.

Exit success means reproducibility. Both recorded raw acceptance scores failed.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODULE = "research.commerce.roletrial."
BUILDS = {
    # First tree is the commit adding the trial to the separately locked candidate.
    "first": "e1cb1c57b8af1c855033bac1c783b37311114168",
    "retest": "542bdcdea51e27dd2f85e691d5e636b690fb0bc1",
}
EXPECTED = {
    "first": "7f61beb38e78347c67268d5e7573c2c408fdc269733c4dc4536fa2ac74d435d2",
    "retest": "afa671adc3b498649b193b7627b395425c425d9bab6d76170d579f06aeaf84a3",
    "sensitivity": "0344eec5b0521bd99c990edb0ce452310fdccc960c34fbece02d7023977c5640",
    "lock": "4d441937e2ee39a774367a360b0bf169563d357b674bdd2bad0e5156a8d81c88",
}
EXE = Path(".lake/build/bin/wse-commerce")
INPUTS = (
    "wse/commerce", "lean-toolchain", "engine/CommerceMain.lean", "engine/Wse/Commerce.lean",
    "engine/Wse/CommerceTargets.lean", "research/commerce/record/kernel.sha256",
    "research/commerce/record/party-study.md", "research/commerce/roletrial",
    "schemas/records-v1.json", "adapters/company_ixbrl/manifest.json",
    "adapters/company_ixbrl/__init__.py", "adapters/xbrl/__init__.py",
    *(f"wse/{module}.py" for module in (
        "__init__", "atlas", "atlas_advance", "atlas_exposure", "board", "board_history", "board_money",
        "board_rules", "evidence", "portfolio", "records", "review", "service", "treasury_capital")),
)


def require(test, reason):
    if not test:
        raise SystemExit(reason)


def snapshot(directory, revision):
    with (directory / "sources.tar").open("w+b") as f:
        subprocess.run(["git", "archive", "--format=tar", revision, "--", *INPUTS],
                       cwd=ROOT, stdout=f, check=True)
        f.seek(0)
        with tarfile.open(fileobj=f) as archive:
            archive.extractall(directory, filter="data")
    (directory / EXE).parent.mkdir(parents=True)
    shutil.copy(ROOT / EXE, directory / EXE)
    # The supplementary probe was written after the original trial.
    shutil.copy(HERE / "sensitivity.py", directory / HERE.relative_to(ROOT) / "sensitivity.py")


def run(which, evidence):
    live = which == "live"
    with TemporaryDirectory(prefix="roletrial-") as folder:
        scratch = Path(folder)
        directory = ROOT if live else scratch
        if not live:
            snapshot(directory, BUILDS[which])
        score = subprocess.run([sys.executable, "-B", "-m", MODULE + "trial", "score"],
                               cwd=directory, stdout=subprocess.PIPE)
        require(score.returncode in (0, 1) and score.stdout, "Scoring did not finish")
        result = json.loads(score.stdout)
        target = "retest" if live else which
        recorded = evidence[target]
        require(result["lockSha256"] == EXPECTED["lock"], "Trial has changed")
        if live:
            # Build identity is allowed to change. All individual routing and error records must remain.
            for key in ("rows", "duplicateExcluded", "methods", "matched", "unobservedWorldSameResult", "inputRows"):
                require(result[key] == recorded[key], f"Live results differ from retest in {key}")
        else:
            require(sha256(score.stdout).hexdigest() == EXPECTED[which], "Historical bytes differ")
        require(score.returncode == 1 and not result["methods"]["candidate"]["passes"],
                "Expected to reproduce a failed frozen gate")
        raw = scratch / "scored.json"
        raw.write_bytes(score.stdout)
        other = subprocess.check_output([sys.executable, "-B", "-m", MODULE + "sensitivity", str(raw)],
                                        cwd=directory)
        require(json.loads(other) == evidence["sensitivity"][target], "Supplementary evidence changed")
        metrics = result["methods"]["candidate"]
        print(f"{which} reproduced. Frozen gate FAILED. Wrong slots {metrics['wrongSlot']}. "
              f"Invalid accepted {metrics['invalidAccepted']}. Alternate reading reproduced separately.")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="replay both pinned revisions from local Git history")
    parser.add_argument("--live", action="store_true", help="compare current decisions with the repaired run")
    args = parser.parse_args()
    require(args.check or args.live, "Choose --check or --live")
    require((ROOT / EXE).is_file(), "Build the local binary with lake build wse-commerce")
    print("Local kernel", sha256((ROOT / EXE).read_bytes()).hexdigest(), flush=True)
    evidence = {}
    for key, expected in EXPECTED.items():
        raw = (HERE / (key + ".json")).read_bytes()
        require(sha256(raw).hexdigest() == expected, f"Archived {key} changed")
        evidence[key] = json.loads(raw)
    if args.check:
        for which in BUILDS:
            run(which, evidence)
    if args.live:
        run("live", evidence)


if __name__ == "__main__":
    main()

