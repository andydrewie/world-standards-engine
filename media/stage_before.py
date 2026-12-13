"""Stage Before You Say Yes over the pinned Pages snapshot. No deployment or Git writes."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
ENGINE = "215845ad3c02b6d6a3ef14c1d5210d9608c983d0"
PREVIOUS_PAGES = "8aba8462e76c8ea4fa1e36453492ffbe2b9c83fd"
PREVIOUS_MANIFEST = "128213c7c795aa441ecadda8b7ce817b9578003a6c4d180be552b9fc98c75914"
MANIFEST = "site-manifest.json"
PLAYER = {"index.html", "player.js", "style.css"}
CAPTIONS = {f"{lang}.{fmt}" for lang in ("en", "zh-Hant") for fmt in ("vtt", "srt")}
MEDIA = CAPTIONS | {aspect + suffix for aspect in ("landscape", "portrait")
                    for suffix in (".jpg", ".mp4", "-en.mp4", "-zh-Hant.mp4")}
MAX_BYTES = 100_000_000
OLD_LINK = '<a id="watch-film" class="button quiet" href="film/'
NEW_LINK = ('<a id="watch-before" class="button quiet" href="before/${t("","?lang=zh-Hant")}">'
            '${t("Watch Before You Say Yes · 1 min","看短片《在你答應之前》· 1 分鐘")}</a>')


def digest(data):
    return sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=ROOT)


def committed_files(revision, folder):
    """Read regular files from one immutable commit, never the working tree."""
    entries = git("ls-tree", "-rz", f"{revision}:media/{folder}").split(b"\0")
    for row in filter(None, entries):
        metadata, name = row.decode().split("\t", 1)
        mode, kind, oid = metadata.split()
        if mode not in ("100644", "100755") or kind != "blob" or ".." in Path(name).parts:
            raise ValueError("Unexpected entry " + name)
        yield name, oid


def source_zip(destination, revision, dist):
    files = {}
    for name, oid in committed_files(revision, "before"):
        path = Path(name)
        if any(part.startswith(".") or part in {"posters", "previews", "__pycache__"}
               for part in path.parts):
            continue
        if path.suffix.lower() in {".bin", ".pyc", ".mp4", ".jpg", ".jpeg", ".png", ".zip", ".wav"}:
            continue
        files[name] = git("cat-file", "blob", oid)
    required = {"render.cpp", "film.hpp", "edit/voice.json", "edit/cut.json", "tests/playback.py", "records/dist.json",
                "sound/music.flac", "sound/foley.flac", "sound/voice.flac", "truth/receipt.json"}
    if not required <= files.keys():
        raise ValueError(f"Missing film sources: {sorted(required - files.keys())}")
    for name in CAPTIONS:
        subtitle = (dist / name).read_bytes()
        matches = [key for key in files if Path(key).name == name]
        if any(files[key] != subtitle for key in matches):
            raise ValueError("Published caption differs from source " + name)
        if not matches:
            files["captions/" + name] = subtitle
    with ZipFile(destination, "x") as archive:
        for name, data in sorted(files.items()):
            entry = ZipInfo("before/" + name, (2026, 12, 13, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = (0o100755 if name.endswith(".sh") else 0o100644) << 16
            archive.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=6)
    with ZipFile(destination) as archive:
        if any(archive.read("before/" + name) != data for name, data in files.items()):
            raise ValueError("Source archive failed round trip")


def stage(old, output, dist, revision):
    if not re.fullmatch("[0-9a-f]{40}", revision) or git("cat-file", "-t", revision) != b"commit\n":
        raise ValueError("Pass the full film source commit")
    prior = (old / MANIFEST).read_bytes()
    previous = json.loads(prior)
    if digest(prior) != PREVIOUS_MANIFEST or digest(canonical(previous["files"])) != previous["artifactId"]:
        raise ValueError("Expected the prior Pages artifact at " + PREVIOUS_PAGES)
    if output.exists() or output.resolve().is_relative_to(old.resolve()):
        raise ValueError("Use a fresh output directory outside the input site")
    expected_media = json.loads(git("show", revision + ":media/before/records/dist.json"))
    if set(expected_media) != MEDIA:
        raise ValueError("Expected the twelve film exports in records/dist.json")
    for name in MEDIA:
        path = dist / name
        if not path.is_file() or not 0 < path.stat().st_size < MAX_BYTES:
            raise ValueError(f"Missing, empty or oversized export: {name}")
        if digest(path.read_bytes()) != expected_media[name]:
            raise ValueError("Export differs from committed receipt " + name)
    output.mkdir(parents=True)
    for name, expected in previous["files"].items():
        data = (old / name).read_bytes()
        if digest(data) != expected:
            raise ValueError("Changed prior Pages file " + name)
        if name == "index.html":
            if data.count(OLD_LINK.encode()) != 1:
                raise ValueError("Expected one link to One Change")
            data = data.replace(OLD_LINK.encode(), (NEW_LINK + "\n      " + OLD_LINK).encode())
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    new = output / "before"
    new.mkdir()
    player = dict(committed_files(revision, "premiere"))
    for name in PLAYER:
        (new / name).write_bytes(git("cat-file", "blob", player[name]))
    if f'data-commit="{ENGINE}"' not in (new / "index.html").read_text(encoding="utf-8"):
        raise ValueError("Mismatched engine source")
    for name in MEDIA:
        shutil.copyfile(dist / name, new / name)
    source_zip(new / "source.zip", revision, new)
    if (new / "source.zip").stat().st_size >= MAX_BYTES:
        raise ValueError("Editable ZIP too large for Pages")

    # The prepared site, prior film and new film each have their own source revision.
    provenance = dict(sourceCommit=revision, engineSourceCommit=ENGINE,
                      productSourceCommit=previous["productSourceCommit"],
                      priorPagesCommit=PREVIOUS_PAGES, priorArtifactId=previous["artifactId"],
                      priorSourceCommit=previous["sourceCommit"])
    release = dict(provenance, files={p.name: digest(p.read_bytes()) for p in new.iterdir()})
    if any(release["files"][name] != expected for name, expected in expected_media.items()):
        raise ValueError("Staged film differs from committed receipt")
    (new / "release.json").write_bytes(canonical(release))
    files = {p.relative_to(output).as_posix(): digest(p.read_bytes())
             for p in output.rglob("*") if p.is_file()}
    if {name for name, h in previous["files"].items() if files.get(name) != h} != {"index.html"}:
        raise ValueError("Unexpected changes to prior Pages files")
    manifest = {**previous, **provenance, "model": "public-site/5", "routes": previous["routes"] + ["/before/"],
                "files": files, "artifactId": digest(canonical(files))}
    (output / MANIFEST).write_bytes(canonical(manifest))
    print("Files", len(files), "artifact", manifest["artifactId"], "editable ZIP", files["before/source.zip"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("previous", type=Path, help=f"Pages directory at {PREVIOUS_PAGES}")
    cli.add_argument("output", type=Path, help="New directory for the full site")
    cli.add_argument("dist", type=Path, help="Six MP4s, two JPGs and four SRT/VTT files")
    cli.add_argument("revision", help="Full commit containing media/before and media/premiere")
    args = cli.parse_args()
    stage(args.previous, args.output, args.dist, args.revision)
