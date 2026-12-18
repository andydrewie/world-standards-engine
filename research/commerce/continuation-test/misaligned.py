"""Follow-up checks only. Do the repaired mismatched views expose hidden rows?"""
from copy import deepcopy
from hashlib import sha256
import json
import lzma
from pathlib import Path
import subprocess
import sys
import tempfile

from score import load, permissions


def variants(base):
    for label, private, future in [("private", True, False), ("future", False, True),
                                   ("both", True, True), ("all-hidden", True, True)]:
        d = deepcopy(base)
        rows = d["observations"]
        seed = dict(rows[0], other="present")
        if label == "all-hidden":
            for r in rows:
                r["access"] = "private"
        if private:
            rows.insert(0, dict(seed, id="canary-hidden", roots=["canary-registry"], access="private"))
        if future:
            rows.append(dict(seed, id="canary-future", issuer="canary-assurance", role="reviewer",
                             known="2026-12-15"))
        yield label, d


def run(repo, replay, archive):
    version, rows, _ = load(replay)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo).decode().strip()
    if version["version"] != head:
        raise SystemExit("Replay and current candidate differ")
    with tempfile.TemporaryDirectory(dir=archive.resolve().parent) as folder, lzma.open(archive, "xt") as output:
        for r in rows:
            if r["kind"] != "decision" or r["expected"]["matched"]:
                continue
            for label, d in variants(json.loads(r["wire"])):
                name = r["name"] + "-" + label
                wire = json.dumps(d, sort_keys=True, separators=(",", ":"))
                path = Path(folder) / (name + ".json")
                path.write_text(wire)
                cmd = [sys.executable, "-B", "-m", "wse.commerce", "continuation-review", str(path)]
                proc = subprocess.run(cmd, cwd=repo, text=True, capture_output=True, timeout=120)
                print(json.dumps(dict(name=name, base=r["name"], label=label, version=head, wire=wire,
                                      sha256=sha256(wire.encode()).hexdigest(), code=proc.returncode,
                                      stdout=proc.stdout, stderr=proc.stderr)), file=output)


def inspect(replay, archive):
    version, rows, controls = load(replay)
    by_name = {r["name"]: r for r in rows}
    wanted = {(r["name"], label) for r in rows if r["kind"] == "decision" and not r["expected"]["matched"]
              for label, _ in variants(json.loads(r["wire"]))}
    counts = {}
    missing = []
    reasons = set()
    with lzma.open(archive, "rt") as f:
        for result in map(json.loads, f):
            label, base = result["label"], result["base"]
            wanted.remove((base, label))
            assert result["version"] == version["version"]
            assert result["sha256"] == sha256(result["wire"].encode()).hexdigest()
            assert json.loads(result["wire"]) == dict(variants(json.loads(by_name[base]["wire"])))[label]
            expect = by_name[base]["expected"]
            visible = expect["observations"] if label != "all-hidden" else {}
            out = json.loads(result["stdout"] or "{}")
            observed = out.get("observations", [])
            def check(what, condition):
                score = counts.setdefault(what, [0, 0])
                score[1] += 1
                if condition:
                    score[0] += 1
                else:
                    missing.append([result["name"], what])
            check("successful", result["code"] == 0)
            check("no_canary", "canary-" not in result["stdout"] + result["stderr"])
            check("retains_scope_refusal", out.get("handoff") == expect["handoff"]
                  and out.get("review", {}).get("aligned") is False)
            topics = out.get("review", {}).get("topics", {})
            check("no_topic_credit", all(topics.get(t, {}).get("state") == "open"
                  and topics[t].get("supportingPairs") == [] and topics[t].get("exceptions") == []
                  for t in ("rights", "service")))
            check("no_new_permission", bool(out.get("permissions"))
                  and all(v is False for m in permissions(out) for v in m.values()))
            check("visible_only", len(observed) == len(visible)
                  and {x["id"]: x["finding"] for x in observed} == visible)
            for item in observed:
                reasons.add(item.get("admission"))
                check("labeled_inadmissible", item.get("admission") not in ("current", "exception", None))
            if label != "all-hidden":
                check("unchanged_bytes", result["stdout"] == controls[base]["stdout"]
                      and result["stderr"] == controls[base]["stderr"])
            else:
                check("fully_withheld", out.get("observations") == [])
    assert not wanted
    print(json.dumps(dict(version=version["version"], counts=counts, failures=missing,
                          admissions=sorted(reasons)), indent=2, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) == 4:
        run(*map(Path, sys.argv[1:]))
    elif len(sys.argv) != 3:
        raise SystemExit("Usage: python -B misaligned.py [CHECKOUT] REPLAY ARCHIVE")
    inspect(*map(Path, sys.argv[-2:]))
