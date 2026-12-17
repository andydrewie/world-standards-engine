"""Black-box capture. No WSE import into the scorer.

Use a trusted private checkout matching --revision with the local binary built.
A temporary file for each CLI request is created only beside this script.
Run python3 -B run.py --root /path/to/checkout --revision REV --save first.json.gz
"""
from argparse import ArgumentParser
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import checklist
from design import design, canonical, digest
from preflight import key

HERE = Path(__file__).resolve().parent
LOCK = "fa126c167370158cb63c9c6bdb26dda784a8b985b4c6be975722a5bbae110b0e"
BIN = ".lake/build/bin/wse-commerce"


def sha(raw):
    return sha256(raw).hexdigest()


def ensure(cond, why):
    if not cond:
        raise ValueError(why)


def seal():
    data = (HERE / "SHA256SUMS").read_bytes()
    ensure(sha(data) == LOCK, "manifest changed")
    for line in data.decode().splitlines():
        h, file = line.split("  ")
        ensure(sha((HERE / file).read_bytes()) == h, "changed " + file)
    rebuilt = subprocess.check_output([sys.executable, "-B", str(HERE / "preflight.py")])
    ensure(rebuilt == (HERE / "key.json").read_bytes(), "design key")


def materialize(base):
    jobs = design(base)
    ensure(canonical(key(jobs)) + b"\n" == (HERE / "key.json").read_bytes(), "frozen transformations")
    return jobs


def command(root, op, value):
    run = subprocess.run([sys.executable, "-B", "-m", "wse.commerce", op, value],
                         cwd=root, capture_output=True, timeout=45)
    def parse(raw):
        if not raw:
            return None
        try:
            return json.loads(raw)
        except (ValueError, UnicodeError):
            return raw.decode(errors="replace").replace(value, "<argument>")[:2500]
    return dict(returncode=run.returncode, stdout=sha(run.stdout), stderr=sha(run.stderr),
                reply=parse(run.stdout), errors=parse(run.stderr))


def dispatch(root, revision):
    seal()
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args]).decode().strip()
    commit = git("rev-parse", revision+"^{commit}")
    tree = git("rev-parse", commit+":wse/commerce")
    ensure(git("rev-parse", "HEAD:wse/commerce") == tree, "use the pinned adapter tree")
    ensure(subprocess.run(["git", "-C", str(root), "diff", "--quiet", commit, "--", "wse/commerce"]).returncode == 0,
           "checkout module edits detected")
    binary = sha((root / BIN).read_bytes())
    fixture = command(root, "principal-example", "cleared")
    ensure(fixture["returncode"] == 0, str(fixture["errors"]))
    b = fixture["reply"]
    ensure(b["roles"]["merchant"]["asOf"] == "2026-12-14" and
           b["roles"]["merchant"]["actionDate"] == "2026-12-15", "unsupported base clock")
    jobs = materialize(b)
    # The comparator and role scope expectation are calculated before new judgments.
    sheet = {x["id"]: checklist.review(x["data"]) for x in jobs["valid"]}
    out = dict(challenge=LOCK, revision=commit, adapterTree=tree, executable=binary, base=fixture,
               calls={}, legacy={}, sheet=sheet)
    count = 0
    with TemporaryDirectory(dir=HERE) as tmp:
        path = Path(tmp)/"packet.json"
        for tag in ("valid", "extensions", "malformed"):
            for exercise in jobs[tag]:
                k, payload = exercise["id"], exercise["data"]
                old = payload["roles"]
                oldkey = digest(old)
                if tag != "malformed" and oldkey not in out["legacy"]:
                    path.write_bytes(canonical(old))
                    out["legacy"][oldkey] = command(root, "role-review", str(path))
                path.write_bytes(canonical(payload))
                out["calls"][k] = dict(input=digest(payload), roleFile=oldkey,
                                       **command(root, "principal-review", str(path)))
                count += 1
                if count % 15 == 0:
                    print(count, "principal calls captured", file=sys.stderr, flush=True)
    out["endAdapterTree"] = git("rev-parse", "HEAD:wse/commerce")
    out["endExecutable"] = sha((root / BIN).read_bytes())
    return out


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path.cwd())
    p.add_argument("--revision", required=True)
    p.add_argument("--save", help="new basename here, ending in .json.gz")
    args = p.parse_args()
    if args.save:
        ensure(args.save == Path(args.save).name and args.save.endswith(".json.gz"), "bad output name")
        output = HERE / args.save
        ensure(not output.exists(), "refusing to replace a prior observation")
    records = dispatch(args.root.resolve(), args.revision)
    raw = canonical(records)
    encoded = gzip.compress(raw, compresslevel=9, mtime=0)
    if args.save:
        with output.open("xb") as f:
            f.write(encoded)
        output.chmod(0o600)
    print("Input lock", records["challenge"])
    print("Version", records["revision"])
    print("CLI calls", len(records["calls"]), "distinct earlier role files", len(records["legacy"]))
    print("Canonical SHA-256", sha(raw), "compressed", len(encoded), sha(encoded))
    ensure(records["adapterTree"] == records["endAdapterTree"] and
           records["executable"] == records["endExecutable"], "runtime changed while capturing")


if __name__ == "__main__":
    main()
