"""Supplementary chosen-scope probe. Reuse only the frozen synthetic inputs."""
from hashlib import sha256
import json
import lzma
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import execute
from score import decoded, no_grants

# Expected history, first scope and second scope. Both use the same order and dates.
WORLDS = {"no-retained-claim": ("clear", "clear"),
          "corrected": ("clear", "outstanding"),
          "bound-to-future-pool": ("outstanding", "clear"),
          "after-loss": ("outstanding", "outstanding")}
STEPS = (("old", 0), ("repeat", 0), ("other", 1))


def requests():
    inputs = {row["name"]: row for row in execute.challenge("main")}
    currents = [decoded(inputs[k]["packet"])["current"] for k in ("after-loss", "fresh-scope")]
    for access in ("allowed", "denied"):
        for world, key in WORLDS.items():
            original = inputs[world]
            packet = decoded(original["packet"])
            anchor = decoded(original["anchor"])
            anchor["permit"] = access == "allowed"
            for step, scope in STEPS:
                packet["current"] = currents[scope]
                name = f"{access}-{world}-{step}"
                entry = dict(name=name, stdin="none")
                for side, obj in (("packet", packet), ("anchor", anchor)):
                    value = json.dumps(obj, separators=(",", ":"), ensure_ascii=False)
                    entry[side] = value
                    entry[side+"Hash"] = sha256(value.encode()).hexdigest()
                expected = key[scope] if access == "allowed" else "unavailable"
                yield entry, (access, world, step, expected)


def capture(repo, pin, destination):
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo).decode().strip() == pin
    subprocess.run(["git", "diff", "--quiet", pin, "--"], cwd=repo, check=True)
    os.umask(0o077)
    execute.repo = repo
    with TemporaryDirectory(dir=destination.resolve().parent) as scratch:
        execute.folder = Path(scratch)
        with lzma.open(destination, "xt", preset=3) as f:
            execute.save(f, dict(commit=pin, start=execute.now(),
                                 freeze=sha256((execute.HERE / "freeze.sha256").read_bytes()).hexdigest(),
                                 probe=sha256(Path(__file__).read_bytes()).hexdigest()))
            for i, (request, _) in enumerate(requests(), 1):
                execute.save(f, execute.run_one(request))
            subprocess.run(["git", "diff", "--quiet", pin, "--"], cwd=repo, check=True)
            execute.save(f, dict(count=i, end=execute.now()))


def inspect(path):
    with lzma.open(path, "rt") as f:
        meta, *replies, end = map(json.loads, f)
    assert meta["probe"] == sha256(Path(__file__).read_bytes()).hexdigest()
    assert meta["freeze"] == sha256((execute.HERE / "freeze.sha256").read_bytes()).hexdigest()
    assert end["count"] == len(replies) == 24
    transcript, wires, retained, failures = {}, {}, {}, []
    for reply, (req, (access, world, step, expected)) in zip(replies, requests(), strict=True):
        assert all(req[k] == reply[k] for k in ("name", "packetHash", "anchorHash"))
        diagnosis = decoded(reply["stdout"])
        status = diagnosis.get("history", {})
        route = {"clear": "human-review", "outstanding": "hold-proposal",
                 "unavailable": "seek-evidence"}[expected]
        if not (reply["code"] == 0 and reply["stderr"] == "" and diagnosis.get("permissions")
                and no_grants(diagnosis) and diagnosis.get("currentHandoff") == "human-review"
                and status.get("state") == expected and status.get("stop") is (expected == "outstanding")
                and diagnosis.get("handoff") == route):
            failures.append(req["name"])
        transcript.setdefault(access, {}).setdefault(world, []).append(diagnosis.get("handoff"))
        wires.setdefault(access, {}).setdefault(world, []).append(
            (reply["code"], reply["stdout"], reply["stderr"]))
        if step == "old" and access == "allowed":
            journal = decoded(req["packet"])["journal"]
            retained[world] = dict(journal=len(json.dumps(journal, separators=(",", ":")).encode()),
                                    anchor=len(req["anchor"].encode()))
    counts = {}
    for mode, worlds in transcript.items():
        counts[mode] = dict(
            distinct_routes_after_each_query=[len({tuple(seq[:n]) for seq in worlds.values()})
                                               for n in (1, 2, 3)],
            identical_repeats=sum(seq[0] == seq[1] for seq in wires[mode].values()),
            distinct_wire_per_step=[len({seq[i] for seq in wires[mode].values()}) for i in range(3)])
    return dict(meta=meta | end, failures=failures, routes=transcript, counts=counts,
                compact_synthetic_bytes=retained)


if __name__ == "__main__":
    if len(sys.argv) == 4:
        capture(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
    elif len(sys.argv) != 2:
        raise SystemExit("disclosure.py [REPO FULL_COMMIT] CAPTURE.jsonl.xz")
    print(json.dumps(inspect(Path(sys.argv[-1])), indent=2, sort_keys=True))
