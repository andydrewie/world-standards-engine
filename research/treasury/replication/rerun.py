"""Stage the original machine reviewers' scripts in scratch space for live reproduction."""

import json
import os
from pathlib import Path
from shutil import copyfile
from subprocess import run
import sys
from tempfile import TemporaryDirectory

from .verify import BUYER, METHODS, RECEIVER, RECORDS, checksum, digest, read, require

ROOT = BUYER.parents[2]


def invoke(script, *args):
    # The historical drivers use assertions. Always enable them, even under python -O.
    env = {k: v for k, v in os.environ.items() if k != "PYTHONOPTIMIZE"}
    result = run([sys.executable, "-B", script, *args], cwd=ROOT, stdout=-1, env=env, check=True)
    return result.stdout


def stage_hashes(path, *files):
    path.write_text("".join(f"{checksum(path.parent / key)}  {key}\n" for key in files))


def buyers(path, name):
    path.mkdir()
    copyfile(METHODS / f"prepare_{name}.py", path / "prepare.py")
    copyfile(METHODS / "replay.py", path / "replay.py")
    invoke(path / "prepare.py", ROOT)
    prepared = read(path / "fixed.json")
    frozen = read(BUYER / f"{name}.json")
    prepared["freezeUTC"] = frozen["freezeUTC"]
    require(prepared == frozen, f"{name} inputs or predictions changed")
    copyfile(BUYER / f"{name}.json", path / "fixed.json")
    stage_hashes(path / "fixed.sha256", "fixed.json")
    invoke(path / "replay.py", ROOT, "live")
    rows = read(path / "live/results.json")
    require(not any(row["differences"] for row in rows), [r["id"] for r in rows if r["differences"]])
    require(read(path / "live/scores.json") == read(BUYER / f"{name}-revised.json"), name)
    print("live", name, "predictions and scores reproduced", len(rows))


def transfers(path):
    path.mkdir()
    copyfile(METHODS / "prepare_receiver.py", path / "prepare.py")
    for tool in ("evaluate.py", "identity.py", "rollover.py", "boundaries.py"):
        copyfile(METHODS / tool, path / tool)
    invoke(path / "prepare.py", ROOT)
    prepared = read(path / "expected.json")
    frozen = read(RECEIVER / "expected.json")
    prepared["frozen"] = frozen["frozen"]
    # The transfer freeze preceded the addition of savedPayment to the schema.
    # Check the two versions against their respective run fingerprints.
    runs = read(RECORDS / "receiver.json.xz")
    schema = "docs/treasury-v1.json"
    require(prepared["sourceHashes"][schema] == runs["revised"]["before"]["files"][schema], "Current schema")
    prepared["sourceHashes"][schema] = runs["first"]["before"]["files"][schema]
    require(prepared == frozen, "Transfer predictions changed")
    require(digest(read(path / "requests.json.gz")) == digest(read(RECEIVER / "requests.json.gz")),
            "Receiver inputs changed")
    for name in ("expected.json", "requests.json.gz"):
        copyfile(RECEIVER / name, path / name)
    stage_hashes(path / "freeze.sha256", "prepare.py", "requests.json.gz", "expected.json")
    for name in ("payment-expected", "receipt-expectations"):
        copyfile(RECORDS / f"{name}.json", path / f"{name}.json")
        stage_hashes(path / f"{name}.sha256", f"{name}.json")
    invoke(path / "evaluate.py", ROOT, "live")
    rows = read(path / "live/results.json")
    require(not any(row["differences"] for row in rows), [r["id"] for r in rows if r["differences"]])
    require(read(path / "live/scores.json") == read(RECEIVER / "revised.json"), "Transfer scores")
    print("live receiver predictions and scores reproduced", len(rows))

    fields = json.loads(invoke(path / "identity.py", "live"))
    expected = read(RECORDS / "dated-results.json")
    require(fields["sourceSha256"] == checksum(path / "live/responses.json.gz"), "Live responses")
    require(all(fields[k] == v for k, v in expected.items() if k != "sourceSha256"), "Payment details")
    cases = json.loads(invoke(path / "boundaries.py", ROOT))
    require(cases["exact"] == [3, 3], "Amount probes")
    for case, saved in zip(cases["cases"], read(RECORDS / "boundary-results.json")["cases"], strict=True):
        for field in ("id", "request", "handoff", "savedPayment", "permissions"):
            require(case[field] == saved[field], case["id"])
    (path / "first").mkdir()
    copyfile(RECORDS / "first-saved.json.gz", path / "first/saved.json.gz")
    copyfile(RECORDS / "rollover-expected.json", path / "rollover-expected.json")
    stage_hashes(path / "rollover.sha256", "rollover-expected.json", "first/saved.json.gz",
                 "requests.json.gz", "freeze.sha256")
    invoke(path / "rollover.py", ROOT)
    rollover = read(path / "rollover-results.json")
    require(rollover["cases"] == read(RECORDS / "rollover-results.json")["cases"], "Old receipts")
    print("live payment fields", fields["allNineFields"], "amount probes", cases["exact"],
          "earlier receipts rejected", rollover["exact"])


def rerun():
    with TemporaryDirectory() as directory:
        for name in ("main", "roles"):
            buyers(Path(directory) / name, name)
        transfers(Path(directory) / "receiver")
