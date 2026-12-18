"""Reproduce two saved machine tests from local Git objects without touching the checkout."""
from argparse import ArgumentParser
from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
# Exit 1 was the documented first result, retained even when the second run passes.
RUNS = {
    "first": (
        "51db75636967c5fa5c4118144bfc29b61ee40767", 1,
        "d92971338f824d782267dc12dadb7007c4a6cf9f920fe57a806b153f97a8619f",
        "diagnosis.json", "cd594f4474e2977b60fc14c5774dd4ed41ec7e35ea6e5adf722356fa312f1e85"),
    "retest": (
        "af020b95e5afc4c2b620af0eca1dfbb9df1254c6", 0,
        "a0c91e3d1efb652128c7a0e76da2af9a3738c40248e4c149e97924b03e149853",
        "retest-diagnosis.json", "ea914d0cce853794a89ba4ba67d358bdcfb69a96078e3e4f4e23a01402794454"),
}
LOCK = "a452ac5a561506186d0c73d910f010152ac1a64b33fa463b943b79040819295b"
KERNEL = Path(".lake/build/bin/wse-commerce")
INPUTS = (
    "wse/commerce", "lean-toolchain", "engine/CommerceMain.lean", "engine/Wse/Commerce.lean",
    "engine/Wse/CommerceTargets.lean", "research/commerce/record/kernel.sha256",
    "schemas/records-v1.json", "adapters/company_ixbrl/manifest.json",
    "adapters/company_ixbrl/__init__.py", "adapters/xbrl/__init__.py",
    *(f"wse/{module}.py" for module in (
        "__init__", "atlas", "atlas_advance", "atlas_exposure", "board", "board_history", "board_money",
        "board_rules", "evidence", "portfolio", "records", "review", "service", "treasury_capital")),
)


def require(test, problem):
    if not test:
        raise SystemExit(problem)


@contextmanager
def historical(revision):
    """The program and dependencies come from the pinned tree. Kernel binary comes from this checkout."""
    binary = KERNEL.resolve(strict=True)
    files = subprocess.check_output(["git", "archive", "--format=tar", revision, "--", *INPUTS])
    with TemporaryDirectory(prefix="sequence-review-") as name:
        root = Path(name)
        with tarfile.open(fileobj=BytesIO(files)) as archive:
            archive.extractall(root, filter="data")
        (root / KERNEL).parent.mkdir(parents=True)
        (root / KERNEL).symlink_to(binary)
        yield root


def score(folder):
    result = subprocess.run([sys.executable, "-B", str(HERE / "run.py"), "--grade"],
                            cwd=folder, stdout=subprocess.PIPE)
    require(result.returncode in (0, 1) and result.stdout, "No score received")
    return result.returncode, result.stdout


def probes(folder):
    return subprocess.check_output([sys.executable, "-B", str(HERE / "diagnose.py")], cwd=folder)


def replay(name):
    revision, expected_exit, score_hash, detail_path, detail_hash = RUNS[name]
    saved = (HERE / (name + ".json")).read_bytes()
    notes = (HERE / detail_path).read_bytes()
    require(sha256(saved).hexdigest() == score_hash, f"{name} stored score changed")
    require(sha256(notes).hexdigest() == detail_hash, f"{name} stored observations changed")
    with historical(revision) as folder:
        exit_code, raw = score(folder)
        require(exit_code == expected_exit and raw == saved, f"{name} score differs")
        report = json.loads(raw)
        wrong, valid = report["scores"]["candidate"]["wrongReferral"]
        status = "FAILED" if exit_code else "PASSED"
        print(f"{name} {revision} reproduced byte for byte, {valid - wrong}/{valid}. "
              f"Acceptance {status}.", flush=True)
        check = probes(folder)
        require(check == notes, f"{name} supplementary observations differ")
        for case, data in json.loads(check)["timelines"].items():
            require(report["rows"][case]["candidate"]["reportSha256"] == data["fullReportSha256"],
                    f"{name} diagnostic report differs from the saved score")
        print(f"{name} supplementary observations reproduced.", flush=True)
    return report["rows"]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", required=True)
    parser.add_argument("--only", choices=RUNS, help="replay a single historical revision")
    options = parser.parse_args()
    require(sha256((HERE / "lock.json").read_bytes()).hexdigest() == LOCK, "The input lock changed")
    if options.only:
        replay(options.only)
        return
    first, second = replay("first"), replay("retest")
    changed = [case for case in first if first[case]["candidate"]["outcome"] != second[case]["candidate"]["outcome"]]
    print("Changed routes", ", ".join(changed))


if __name__ == "__main__":
    main()
