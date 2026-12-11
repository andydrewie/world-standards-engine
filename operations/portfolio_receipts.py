"""Verify the retained release against a fresh score and replay on this build."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from operations.portfolio_replay import write_case
from tests.benchmark.portfolio import checked_lock, compare, request
from wse.portfolio import assess
from wse.portfolio_brief import brief
from wse.records import ROOT, canonical, decode_json, digest, load
from wse.service import _lean_path

RELEASE = ROOT / "runs/tw20"
RELEASE_BINARY = "d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e"


def release_view(record, binary):
    # Compilers and host linkers may produce different binaries. Only the
    # measured build identity may differ. Reconstruct the *historical* digest
    # in memory, leaving both original records and their own runs intact.
    compare("actual Lean executable", record["execution"]["binarySha256"], binary)
    return {**record, "execution": {**record["execution"], "binarySha256": RELEASE_BINARY}}


def verify(directory):
    binary = digest(_lean_path().read_bytes())
    lock = checked_lock()
    score = load(directory / "score.json")
    tests = [(p, t) for p in lock["packages"] for t in lock["controls"]]
    for (package, test), row in zip(tests, score["observations"], strict=True):
        compare("test identity", row["id"], package["id"] + "/" + test["id"])
        result = assess(request(package, test))
        compare("fresh score", row["resultSha256"], digest(canonical(result)))
        row["resultSha256"] = digest(canonical(release_view(result, binary)))
    compare("complete first score", score, load(RELEASE / "score.json"))

    replay = directory / "replay"
    matrix = load(replay / "matrix.json")
    compare("index", (replay / "README.md").read_bytes(), (RELEASE / "README.md").read_bytes())
    with TemporaryDirectory() as tmp:
        for row in matrix["matrix"]:
            key = row["package"]
            journal = (replay / key / "history.jsonl").read_bytes().splitlines()
            records = [decode_json(line)["record"] for line in journal]
            compare("three revisions", len(records), 3)
            old = [release_view(r, binary) for r in records]
            write_case(Path(tmp) / key, old, row)
            for name in ("history.jsonl", "README.md"):
                compare(key + " " + name, digest((Path(tmp) / key / name).read_bytes()),
                        digest((RELEASE / key / name).read_bytes()))
            row["bilingualBriefs"] = [digest(brief(r, lang).encode()) for r in old for lang in ("en", "zh-Hant")]
    compare("retained matrix", matrix, load(RELEASE / "matrix.json"))
    print("Verified every scored record, retained journal and brief. Current Lean SHA-256", binary)


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
