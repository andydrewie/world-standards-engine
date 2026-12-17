"""Capture a secondary diagnostic set via the same two command line interfaces."""
from pathlib import Path
import gzip
import json
from tempfile import TemporaryDirectory

from design import canonical, digest
from diagnostics import build
from run import HERE, command, ensure, materialize, seal, sha


def capture(root, record):
    seal()
    specimen = record["base"]["reply"]
    expected = record["calls"]["K01"]["reply"]["reproducibility"]["implementationSha256"]
    jobs = build(materialize(specimen))
    older, calls = {}, {}
    with TemporaryDirectory(dir=HERE) as temp:
        p = Path(temp) / "packet.json"
        for row in jobs:
            d = row["data"]
            key = digest(d["roles"])
            if key not in older:
                p.write_bytes(canonical(d["roles"]))
                older[key] = command(root, "role-review", str(p))
            p.write_bytes(canonical(d))
            result = command(root, "principal-review", str(p))
            k = row["id"]
            calls[k] = dict(roleFile=key, input=digest(d), **result)
    return dict(revision=record["revision"], implementation=expected, calls=calls, legacy=older)


def load(p):
    return json.loads(gzip.decompress(p.read_bytes()))


if __name__ == "__main__":
    import sys
    root = Path(sys.argv[1]).resolve()
    label = sys.argv[2]
    ensure(label in ("first","second","third"), "expected run label")
    target = HERE / ("extra-"+label+".json.gz")
    ensure(not target.exists(), "do not replace first captures")
    saved = capture(root, load(HERE / (label+".json.gz")))
    raw = canonical(saved)
    ensure(b"/workspace/" not in raw and b"/tmp/" not in raw, "local path found")
    with target.open("xb") as f:
        f.write(gzip.compress(raw, compresslevel=9, mtime=0))
    target.chmod(0o600)
    print(sha(raw), target.stat().st_size, sha(target.read_bytes()))
    for k, entry in saved["calls"].items():
        if entry["returncode"] == 0:
            ensure(entry["reply"]["reproducibility"]["implementationSha256"] == saved["implementation"],k)
