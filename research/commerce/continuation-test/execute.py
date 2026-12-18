"""Run one private, nonoverwriting replay. No candidate imports or generated keys."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import json
import lzma
import os
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent


def clock():
    return datetime.now(timezone.utc).isoformat()


def cases():
    with lzma.open(HERE / "blind.jsonl.xz", "rt") as stream:
        for line in stream:
            yield json.loads(line)


def verify():
    for line in (HERE / "freeze.sha256").read_text().splitlines():
        expected, name = line.split()
        if sha256((HERE / name).read_bytes()).hexdigest() != expected:
            raise SystemExit(f"Freeze mismatch for {name}")


def probe(item):
    raw = item["wire"].encode()
    assert sha256(raw).hexdigest() == item["sha256"]
    source = scratch / (item["name"] + ".json")
    source.write_bytes(raw)
    started = clock()
    try:
        cmd = [sys.executable, "-B", "-m", "wse.commerce", "continuation-review", str(source)]
        out = subprocess.run(cmd, cwd=args.repo, capture_output=True, timeout=120, check=False)
        code, stdout, stderr = out.returncode, out.stdout, out.stderr
    except subprocess.TimeoutExpired as exc:
        code, stdout, stderr = "timeout", exc.stdout or b"", exc.stderr or b""
    return dict(name=item["name"], sha256=item["sha256"], started=started, ended=clock(),
                code=code, stdout=stdout.decode("utf-8", "surrogateescape"),
                stderr=stderr.decode("utf-8", "surrogateescape"))


def store(stream, value):
    stream.write(json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("version", help="Expected commit of a clean candidate checkout")
    parser.add_argument("archive", type=Path)
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args()
    verify()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=args.repo).decode().strip()
    if head != args.version:
        raise SystemExit(f"Expected {args.version}. Found {head}.")
    with tempfile.TemporaryDirectory(dir=args.archive.resolve().parent) as folder:
        scratch = Path(folder)
        with lzma.open(args.archive, "xt", preset=4) as stream:
            store(stream, dict(version=head, python=sys.version, jobs=args.jobs, started=clock(),
                               freeze=sha256((HERE / "freeze.sha256").read_bytes()).hexdigest()))
            with ThreadPoolExecutor(max_workers=args.jobs) as pool:
                for i, output in enumerate(pool.map(probe, cases()), 1):
                    store(stream, output)
                    if i % 50 == 0:
                        print(f"{i} captured", flush=True)
            store(stream, dict(count=i, ended=clock()))
    print(f"{i} cases captured at {args.archive}")
