"""Verify archives and stored scores offline. Optionally compare a separate replay."""
from hashlib import sha256
import json
import lzma
from pathlib import Path
import sys

from execute import HERE, verify
import disclosure
import score

PIN = "fc8d7cea66f4771d96aa4ee06e9957aea0034cdd"
FREEZE = "a4fc27cb462fc3b50b68550a18bce8d4c583062f18e18bf5f2ba48edb554730e"


def evidence(folder, name):
    archive = folder / f"{name}.jsonl.xz"
    data = disclosure.inspect(archive) if name == "disclosure" else score.inspect(archive)
    assert data["meta"]["commit"] == PIN
    assert data["meta"]["freeze"] == FREEZE
    with lzma.open(archive, "rt") as stream:
        _, *records, _ = map(json.loads, stream)
    return data, records


def main(replay):
    assert sha256((HERE / "freeze.sha256").read_bytes()).hexdigest() == FREEZE
    verify()
    for line in (HERE / "receipts.sha256").read_text().splitlines():
        expected, name = line.split()
        assert sha256((HERE / name).read_bytes()).hexdigest() == expected, name
    for name in ("first", "reserve", "disclosure"):
        data, records = evidence(HERE, name)
        assert data == json.loads((HERE / f"{name}.json").read_text())
        if replay is not None:
            newer, transcript = evidence(replay, name)
            assert records == transcript, name
            assert data | {"meta": newer["meta"]} == newer, name
        print(name, len(records), "responses checked")
    if replay is not None:
        assert json.loads((HERE / "audit.json").read_text()) == json.loads((replay / "audit.json").read_text())
        print("New capture and intake audit match.")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) > 2:
        raise SystemExit("Run python -B verify.py [REPLAY_FOLDER] without optimization.")
    main(Path(sys.argv[1]) if sys.argv[1:] else None)
