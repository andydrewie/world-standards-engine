"""Capture one black-box candidate run. Apart from the named files, no checkout edits."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import json
import lzma
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent


def verify():
    for line in (HERE / "freeze.sha256").read_text().splitlines():
        digest, name = line.split()
        assert sha256((HERE / name).read_bytes()).hexdigest() == digest


def challenge(cohort):
    assert cohort in ("main", "reserve")
    verify()
    with lzma.open(HERE / "panel.jsonl.xz", "rt") as stream:
        for entry in map(json.loads, stream):
            for side in ("packet", "anchor"):
                assert entry[side+"Hash"] == sha256(entry[side].encode()).hexdigest()
            if (cohort == "reserve") == (entry["kind"] == "reserve"):
                yield entry


def now():
    return datetime.now(timezone.utc).isoformat()


def run_one(r):
    args = [sys.executable, "-B", "-m", "wse.commerce", "objection-review"]
    stdin = b""
    for side in ("packet", "anchor"):
        if r["stdin"] in (side, "both"):
            args.append("-")
            if not stdin:
                stdin = r[side].encode()
        else:
            path = folder / (r["name"] + "-" + side + ".json")
            path.write_bytes(r[side].encode())
            args.append(str(path))
    try:
        p = subprocess.run(args, cwd=repo, input=stdin, capture_output=True, timeout=120)
        code, out, err = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as exc:
        code, out, err = "timeout", exc.stdout or b"", exc.stderr or b""
    return dict(name=r["name"], packetHash=r["packetHash"], anchorHash=r["anchorHash"],
                code=code, stdout=out.decode("utf-8", "surrogateescape"),
                stderr=err.decode("utf-8", "surrogateescape"))


def save(stream, value):
    print(json.dumps(value, sort_keys=True, separators=(",", ":")), file=stream)


if __name__ == "__main__":
    os.umask(0o077)
    if len(sys.argv) != 5 or sys.argv[3] not in ("main", "reserve"):
        raise SystemExit("execute.py REPO FULL_COMMIT main|reserve CAPTURE.jsonl.xz")
    repo, expected, cohort, destination = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4])
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo).decode().strip()
    assert head == expected, (head, expected)
    subprocess.run(["git", "diff", "--quiet", expected, "--"], cwd=repo, check=True)
    verify()
    with TemporaryDirectory(dir=destination.resolve().parent) as scratch:
        folder = Path(scratch)
        with lzma.open(destination, "xt", preset=3) as f:
            save(f, dict(commit=head, cohort=cohort, python=sys.version, start=now(),
                         freeze=sha256((HERE / "freeze.sha256").read_bytes()).hexdigest()))
            with ThreadPoolExecutor(max_workers=2) as pool:
                for i, output in enumerate(pool.map(run_one, challenge(cohort)), 1):
                    save(f, output)
            subprocess.run(["git", "diff", "--quiet", expected, "--"], cwd=repo, check=True)
            save(f, dict(count=i, end=now()))
            print(f"{i} captures saved")
