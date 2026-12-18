"""Capture original canonical cases. Each call receives its own freshly decoded request."""
import json
import lzma
from pathlib import Path
import sys
import subprocess
from tempfile import TemporaryDirectory
from contextlib import contextmanager
from time import perf_counter_ns

from frozen import CAPTURED, HERE, ROOT, assess, capture, canon, digest, hash_bytes, load, require, write_new


@contextmanager
def historical_checkout(scratch):
    """Read committed modules into a fresh directory without touching the user's tree."""
    with TemporaryDirectory(prefix="merchant-cfd293a-", dir=scratch) as temporary:
        base = Path(temporary)
        tracked = subprocess.check_output(
            ["git", "ls-tree", "-r", "--name-only", CAPTURED, "wse"], cwd=ROOT, text=True)
        paths = {s for s in tracked.splitlines() if s.endswith(".py")}
        paths.update({"schemas/records-v1.json", "adapters/company_ixbrl/__init__.py",
                      "adapters/company_ixbrl/manifest.json", "adapters/xbrl/__init__.py",
                      "engine/Wse/Commerce.lean", "engine/Wse/CommerceTargets.lean",
                      "engine/CommerceMain.lean", "lean-toolchain", capture.SOURCES[-1]})
        paths.update("research/commerce/" + tail for tail in (
            "regimes/interpretations.json", "regimes/sources.json", "finance/sources.json",
            "trace/receipts.json", "counterparty/sources.json", "operations/sources.json"))
        for name in sorted(paths):
            require(not Path(name).is_absolute() and ".." not in Path(name).parts, "invalid path")
            target = base / name
            target.parent.mkdir(parents=True, exist_ok=True)
            write_new(target, subprocess.check_output(["git", "show", CAPTURED + ":" + name], cwd=ROOT))
        (base / capture.KERNEL).parent.mkdir(parents=True)
        (base / capture.KERNEL).symlink_to((ROOT / capture.KERNEL).resolve())
        yield base


def stamp(engine, root):
    # Compute all digests independently of the values reported by the loaded module.
    def fingerprint(name):
        return hash_bytes((root / name).read_bytes())
    files = {name: fingerprint(name) for name in engine.IMPLEMENTATION}
    require(files == engine.source_manifest(), "source files changed during capture")
    pins = (root / capture.SOURCES[-1]).read_text().splitlines()
    definitions = {}
    for row in pins:
        pin, name = row.split(maxsplit=1)
        definitions[name] = fingerprint(name)
        require(definitions[name] == pin, f"changed kernel definition {name}")
    return dict(sources=files, implementationSha256=digest(files), definitions=definitions,
                executableSha256=fingerprint(capture.KERNEL), entryPointSha256=fingerprint("wse/commerce/__init__.py"))


def evaluate(rows, *, confirm_git=False, root=ROOT):
    sys.path.insert(0, str(root))
    from wse.commerce import engine, evaluate as candidate
    require(Path(engine.__file__).resolve() == root / "wse/commerce/engine.py", "wrong engine")
    mark = stamp(engine, root)
    if confirm_git:
        assess.verify_revision(mark, ROOT, CAPTURED)
    report = dict(stamp=mark, startedUtc=capture.stamp(), python=sys.version.split()[0], observations=[])
    if confirm_git:
        report["verifiedRevision"] = CAPTURED
    start = perf_counter_ns()
    for section, batch in rows.items():
        for item in batch:
            raw = canon(item["request"])
            require(hash_bytes(raw) == item["inputSha256"], item["id"] + " lost input binding")
            first = capture.record(candidate, json.loads(raw))
            again = capture.record(candidate, json.loads(raw))
            sample = dict(id=item["id"], set=section, inputSha256=item["inputSha256"],
                          first=first, replaySha256=digest(again))
            if canon(first) != canon(again):
                sample["differentReplay"] = again
            report["observations"].append(sample)
    report.update(elapsedNs=perf_counter_ns() - start, finishedUtc=capture.stamp(), sameBuild=stamp(engine, root) == mark)
    require(report["sameBuild"], "implementation changed within run")
    return report


def read(name="observations.json.xz"):
    raw = lzma.decompress((HERE / name).read_bytes())
    data = json.loads(raw)
    require(raw == canon(data), "changed canonical observation archive")
    return data


def save(name, report):
    write_new(HERE / name, lzma.compress(canon(report), preset=3))


if __name__ == "__main__":
    require(len(sys.argv) == 3 and sys.argv[1] == "--capture", "use verify.py --check or --live to audit the retained study")
    with historical_checkout(sys.argv[2]) as tree:
        outcome = evaluate(load(), confirm_git=True, root=tree)
    save("observations.json.xz", outcome)
    print(outcome["stamp"]["implementationSha256"], len(outcome["observations"]), outcome["sameBuild"])
