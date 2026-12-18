"""Run the submitted records exactly as frozen. No edits, automatic upgrades or reissuance."""
from pathlib import Path
from hashlib import sha256
import csv
import json
import lzma
import sys

from worksheet import examine

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEAL = "75fa9236f4610c8fd5fddf0bb6602d3ca45fe2549a69b1636b96fa7467cad80e"
SHEET = "2809ec262933eed58325c3d563331b4674b8f885614daa928bc610b1e9d7d7d3"
sys.path.insert(0, str(ROOT))


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def require(test, message):
    if not test:
        raise ValueError(message)


def read():
    require(digest(HERE / "seal.json") == SEAL, "seal changed")
    seal = json.loads((HERE / "seal.json").read_bytes())
    for name, expected in seal["artifacts"].items():
        require(digest(HERE / name) == expected, "changed " + name)
    require(digest(HERE / "worksheet.py") == SHEET, "worksheet changed")
    proposals = json.loads(lzma.decompress((HERE / "inputs.json.xz").read_bytes()))
    require({k: sha256(canonical(v)).hexdigest() for k, v in proposals.items()} == seal["inputs"],
            "input changed")
    with (HERE / "expected.tsv").open(encoding="utf-8") as f:
        truth = {r["case"]: r for r in csv.DictReader(f, delimiter="\t")}
    require(len(truth) == 26 and truth.keys() == proposals.keys(), "unexpected population")
    return seal, proposals, truth


def source_files(seal):
    return {p: digest(ROOT / p) for p in seal["sources"]}


def collect(first=True):
    seal, proposals, _ = read()
    edition = source_files(seal)
    if first:
        require(edition == seal["sources"], "candidate sources changed, use --current for a new trial")
    from wse.commerce import facility
    observations = {}
    for case, payload in proposals.items():
        try:
            report = facility.review(json.loads(canonical(payload)))
        except Exception as exc:
            report = {"error": type(exc).__name__, "message": str(exc)}
        observations[case] = {"sheet": examine(payload), "review": report}
    require(edition == source_files(seal), "sources changed during replay")
    return {"seal": SEAL, "worksheet": SHEET, "sources": edition, "observations": observations}


if __name__ == "__main__":
    require(sys.argv[1:] in ([], ["--current"]), "use no argument or --current")
    sys.stdout.buffer.write(lzma.compress(canonical(collect(len(sys.argv) == 1))))
