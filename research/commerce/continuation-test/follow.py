"""Exploratory variants prompted by disputed blind cases. Never part of blind scoring."""
from copy import deepcopy
from hashlib import sha256
import json
import lzma
from pathlib import Path
import subprocess
import sys
import tempfile

from execute import cases, verify


def variants():
    case = next(x for x in cases() if x["name"] == "self-adverse")
    base = json.loads(case["wire"])
    raw = base["observations"][0]
    raw.update(closing="absent", attachments="present")
    for role in ("reviewer", "operator"):
        d = deepcopy(base)
        d["observations"][0]["role"] = role
        yield "attachment-" + role, d
        a = d["observations"].pop()
        kept = {key: a[key] for key in d["service"]["attestations"][0] if key in a}
        d["service"]["attestations"].append(dict(kept, topic="service", finding="exception"))
        yield "direct-" + role, d
    for name, declaration in (("adverse", "present"), ("favorable", "absent")):
        d = deepcopy(base)
        d["observations"][0].update(issuer="assurance-office", attachments=declaration,
                                    known="2026-12-12", expires="2026-12-11")
        d["service"]["attestations"] = [r for r in d["service"]["attestations"]
                                          if r["id"] != "assurance"]
        yield "preexpired-" + name, d


def run(repo, archive):
    verify()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo).decode().strip()
    with tempfile.TemporaryDirectory(dir=archive.resolve().parent) as folder, lzma.open(archive, "xt") as output:
        for name, d in variants():
            path = Path(folder) / (name + ".json")
            wire = json.dumps(d, sort_keys=True, separators=(",", ":"))
            path.write_text(wire)
            cmd = [sys.executable, "-B", "-m", "wse.commerce", "continuation-review", str(path)]
            proc = subprocess.run(cmd, cwd=repo, capture_output=True, text=True, timeout=120)
            print(json.dumps(dict(name=name, version=head, wire=wire, sha256=sha256(wire.encode()).hexdigest(),
                                  code=proc.returncode, stdout=proc.stdout, stderr=proc.stderr)), file=output)
            report = json.loads(proc.stdout or "{}")
            print(name, proc.returncode, report.get("handoff"), proc.stderr.rstrip())


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
