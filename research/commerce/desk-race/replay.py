"""Collect a fresh private machine trial into a new file or verify an existing capture."""
import argparse
from contextlib import nullcontext
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import sqlite3
import sys
import tempfile

from pinned import HOME, SPEC, snapshot
from challenge import check

LOCK = "4d74d1d5bb82b23f08dd914f45d3f3320fcd3c905e91d161c81b00a1956ddb59"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_mutually_exclusive_group(required=True)
    modes.add_argument("--revision", help="full local candidate commit")
    modes.add_argument("--live", action="store_true")
    modes.add_argument("--check", type=Path, help="verify saved first results without running candidate")
    cli.add_argument("--save",type=Path,help="new capture, never overwritten")
    cli.add_argument("--sandbox",type=Path)
    cli.add_argument("--root",type=Path,default=Path.cwd())
    args = cli.parse_args()
    repo = args.root.resolve()
    saved = args.save.resolve() if args.save else None
    if args.save and args.check:
        cli.error("--check only reads a capture")
    if args.revision and (len(args.revision)!=40 or set(args.revision)-set("0123456789abcdef")):
        cli.error("expected a full local commit ID")
    lock = (HOME/"lock.json").read_bytes()
    if sha256(lock).hexdigest() != LOCK:
        raise ValueError("Unexpected trial digest")
    with tempfile.TemporaryDirectory(prefix="desk-",dir=args.sandbox) as workspace:
        tmp = Path(workspace).resolve()
        source = nullcontext(repo) if args.live else snapshot(args.revision or SPEC,repo,
                                    "allocations" if args.check else "pending",tmp)
        with source as checkout:
            sys.path.insert(0,str(checkout))
            os.environ["PYTHONPATH"] = str(checkout)
            os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
            os.chdir(checkout)
            check(lock)
            if args.check:
                rows = args.check.resolve() if args.check.is_absolute() else repo / args.check
                raw = [json.loads(line) for line in rows.read_bytes().splitlines()]
            else:
                from collector2 import collect
                from wse.commerce import pending
                impl = {name:sha256((checkout/"wse"/"commerce"/name).read_bytes()).hexdigest()
                        for name in ("pending.py","allocations.py","balance.py","kernel.py")}
                header = dict(lock=LOCK, revision=args.revision or "live", files=impl, python=platform.python_version(),
                              sqlite=sqlite3.sqlite_version, collector=sha256((HOME/"collector2.py").read_bytes()).hexdigest())
                raw = []
                with (saved.open("x",encoding="utf-8") if saved else nullcontext()) as sink:
                    def add(obj):
                        raw.append(obj)
                        if sink:
                            sink.write(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(",",":"))+"\n")
                            sink.flush()
                    add(["meta","header",header])
                    for row in collect(tmp):
                        add(row)
                        if row[0] != "invalid":
                            print(row[1],row[2].get("failure",{}),file=sys.stderr,flush=True)
    if raw[0][2]["lock"] != LOCK:
        raise ValueError("capture references wrong cases")
    from grade import summarize
    print(json.dumps(summarize(raw,json.loads(lock)),indent=2,ensure_ascii=False))


if __name__ == "__main__":
    main()
