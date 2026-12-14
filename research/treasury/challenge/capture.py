"""Capture both calls for every locked request before judging either response."""

from copy import deepcopy
from datetime import datetime, timezone
import gzip
from hashlib import sha256
import json
from pathlib import Path
import platform

from .frozen import HERE, ROOT, cases, fingerprint, manifest

LOCK_SHA256 = "736d5fa1c615f03d91e45d5a3b73f451c039daafae14d3c844e8c8a82de907dc"


def locked():
    data = (HERE / "lock.json").read_bytes()
    if sha256(data).hexdigest() != LOCK_SHA256 or manifest() != json.loads(data):
        raise ValueError("Challenge inputs or expectations differ from the freeze.")
    return cases()


def build(target):
    modules = ["atlas", "atlas_exposure", "atlas_advance", "route", "records", "service"]
    binaries = ["wse-evidence", "wse-eval"]
    if target == "treasury":
        modules.extend(["treasury", "treasury_capital", "treasury_party", "treasury_guard"])
        binaries.append("wse-treasury")
    files = [f"wse/{name}.py" for name in modules] + [f".lake/build/bin/{name}" for name in binaries]
    return {name: sha256((ROOT / name).read_bytes()).hexdigest() for name in files}


def run_case(target, data):
    if target == "route":
        from wse.route import evaluate, RouteError as Rejected
    else:
        from wse.treasury import evaluate, TreasuryError as Rejected

    request = deepcopy(data)
    try:
        reply = {"result": evaluate(request)}
    except Rejected as exc:
        reply = {"error": exc.response()}
    except Exception as exc:  # A crash must be counted, never treated as input rejection.
        reply = {"crash": type(exc).__name__}
    reply["inputPreserved"] = fingerprint(request) == fingerprint(data)
    return reply


def capture(target):
    if target not in {"route", "treasury"}:
        raise ValueError(target)
    rows = locked()
    start = build(target)
    when = datetime.now(timezone.utc).isoformat()
    samples = []
    for row in rows:
        request = row["request"]
        if target == "treasury":
            from wse.treasury import with_example_controls
            data = with_example_controls(deepcopy(request))
            if data["request"] != request:
                raise ValueError("The buyer envelope changed a frozen request.")
        else:
            data = request
        replies = [run_case(target, data) for _ in range(2)]
        samples.append(dict(id=row["id"], data=data, calls=replies))
    return dict(target=target, lockSha256=LOCK_SHA256, startedUtc=when,
                completedUtc=datetime.now(timezone.utc).isoformat(),
                python=platform.python_version(), build=start, stableBuild=start == build(target), samples=samples)


def save(raw, path):
    payload = json.dumps(raw, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    with Path(path).open("xb") as stream:
        stream.write(gzip.compress(payload.encode(), compresslevel=9, mtime=0))


def load(path):
    return json.loads(gzip.decompress(Path(path).read_bytes()))
