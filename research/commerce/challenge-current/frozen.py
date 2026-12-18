"""Address the original study by immutable content. Never call a live example builder."""
from collections import Counter
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
import json
import lzma
from pathlib import Path, PurePosixPath
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDY = HERE.parent / "challenge"
ORIGIN = "599a2b72ca19f4cbea94b63699cf14c012a43a86"
CAPTURED = "cfd293ad4f594cc351f65ac3bc6d577fbacf0fda"
ORIGINAL_PIN = "387decf78476a956b382bc550567128ce4f5df744c10b586089fa37995bd2222"
NAMES = ("evidence", "funding", "probes", "access")
SIZES = (60, 20, 12, 20)


CORE_FILES = ["frozen.py", "run.py", "score.py", "verify.py", "test_replay.py", "source-lock.json", "catalog.json",
         "requests.jsonl.xz", "observations.json.xz", "score.json", "changes.json", "failures.json"]


def hash_bytes(content):
    return sha256(content).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def checked(path, pin):
    raw = path.read_bytes()
    require(hash_bytes(raw) == pin, f"changed file {path}")
    return raw


def integrity(manifest, names):
    """The caller sets membership. No path comes from an untrusted manifest."""
    actual = "".join(f"{hash_bytes((HERE/name).read_bytes())}  {name}\n" for name in sorted(names))
    require(manifest.read_bytes() == actual.encode(), f"changed study manifest {manifest.name}")


def pretty(obj):
    return (json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode()


# Pin archive bytes, keys, transformations and grading modules before importing the graders.
ORIGINAL = json.loads(checked(HERE / "source-lock.json", ORIGINAL_PIN))
for name, fingerprint in ORIGINAL.items():
    checked(STUDY / name, fingerprint)
sys.path.insert(0, str(STUDY))
import access
import assess
import capture
import cases
import incumbent
import measure
import revision
from grade import canon, digest

require(capture.HERE.resolve() == STUDY, "wrong challenge package")


@cache
def historical():
    def archive(key):
        name = key + ".json.xz"
        return assess.saved(STUDY / name, ORIGINAL[name])
    primary, probes, private = [archive(name) for name in ("second", "probes-second", "access-second")]
    require(primary["checkout"] == ORIGIN and private["checkout"] is None, "wrong historical revision")
    require(primary["stamp"] == private["stamp"] == probes["stamp"], "inconsistent historical build")
    require(primary["lock"] == measure.SECOND_LOCK, "wrong key")
    return primary, probes, private


@dataclass(frozen=True)
class TemplateTree:
    """A read-only historical view for the two original materializers. Git mode only."""
    path: PurePosixPath = PurePosixPath()

    def __truediv__(self, key):
        return TemplateTree(self.path / key)

    def read_bytes(self):
        require(str(self.path) in ("cases/commerce/export.json", "cases/commerce/advance.json"),
                "unexpected access during materialization")
        return subprocess.check_output(["git", "show", f"{ORIGIN}:{self.path}"], cwd=ROOT)


def recover():
    """Recover canonical lines ONLY from the study objects and the 599a2b7 tree."""
    origin = TemplateTree()
    require(revision.revision_mark(origin) == measure.SECOND_LOCK, "historical materialization drift")
    evidence, funds = revision.updated(origin)
    probes = historical()[1]["cases"]
    restricted = access.contrasts(origin)
    sets = [evidence, [dict(id=k, request=v) for k, v in funds.items()], probes, restricted]
    lines, catalog = [], []
    for name, entries in zip(NAMES, sets, strict=True):
        for row in entries:
            raw = canon(row["request"])
            lines.append(raw + b"\n")
            item = dict(set=name, line=len(lines), id=row["id"], bytes=len(raw), inputSha256=hash_bytes(raw))
            if name == "access":
                item.update(link=row["link"], expected=list(row["expected"]))
            catalog.append(item)
    return b"".join(lines), catalog


def from_lines(raw, catalog):
    """Read canonical bytes directly. Consult the original keys, never live fixtures."""
    primary, probes, private = historical()
    lines = raw.splitlines(keepends=True)
    require(len(lines) == len(catalog) == sum(SIZES), "missing or extra request")
    groups = {name: [] for name in NAMES}
    ordered = list(primary["observations"]) + probes["cases"] + private["observations"]
    groupings = [name for name, count in zip(NAMES, SIZES, strict=True) for _ in range(count)]
    for i, (name, line, entry, old) in enumerate(zip(groupings, lines, catalog, ordered, strict=True), 1):
        key = old["id"]
        require((entry["set"], entry["id"], entry["line"]) == (name, key, i), f"membership {key}")
        require(line.endswith(b"\n") and len(line) == entry["bytes"] + 1, f"length {key}")
        payload = line[:-1]
        require(hash_bytes(payload) == entry["inputSha256"] == old["inputSha256"], f"original digest {key}")
        q = json.loads(payload)
        require(canon(q) == payload, f"noncanonical request {key}")
        if name == "probes":
            require(canon(old["request"]) == payload, f"probe bytes {key}")
        groups[name].append(dict(id=key, request=q, inputSha256=entry["inputSha256"]))
    for row, spec in zip(groups["evidence"], cases.specs(), strict=True):
        require(row["id"] == spec["id"], "primary key")
        row["expected"] = cases.adjudication(spec)
    funds = {row["id"]: row["request"] for row in groups["funding"]}
    require(list(funds) == list(incumbent.rows("funding-reference.csv")), "money key")
    actual = digest(dict(original=capture.LOCK, templates=revision.TEMPLATES, reference=digest(groups["evidence"]),
                         funding=digest(funds), variations=ORIGINAL["probes.py"]))
    require(actual == measure.SECOND_LOCK, "revised requests and judgments lock")
    for row, old in zip(groups["probes"], probes["cases"], strict=True):
        row.update(expected=old["expected"], issue=old["issue"])
    for row, entry in zip(groups["access"], catalog[-SIZES[-1]:], strict=True):
        row.update(link=entry["link"], expected=tuple(entry["expected"]))
    require(digest(access_key(groups)) == private["lock"], "access key or requests")
    return groups


def access_key(groups):
    return [{k: v for k, v in r.items() if k != "inputSha256"} for r in groups["access"]]


def load(*, git=False):
    raw = lzma.decompress((HERE / "requests.jsonl.xz").read_bytes())
    entries = json.loads((HERE / "catalog.json").read_bytes())
    if git:
        recovered, original = recover()
        require(raw == recovered and canon(entries) == canon(original), "original Git derivation differs")
    return from_lines(raw, entries)


def write_new(path, raw):
    with path.open("xb") as fp:
        fp.write(raw)


if __name__ == "__main__":
    if sys.argv[1:] == ["--recover"]:
        payload, index = recover()
        from_lines(payload, index)
        write_new(HERE / "requests.jsonl.xz", lzma.compress(payload, preset=3))
        write_new(HERE / "catalog.json", pretty(index))
    else:
        require(sys.argv[1:] in ([], ["--git"]), "use --git for optional historical Git recovery")
    rows = load(git=sys.argv[1:] == ["--git"])
    keys = Counter(r["inputSha256"] for entries in rows.values() for r in entries)
    print(json.dumps(dict(caseCounts={k: len(v) for k, v in rows.items()}, distinctInputs=len(keys))))
