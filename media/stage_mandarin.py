"""Stage the Mandarin edition on the released Before You Say Yes site. No Git writes."""

import argparse
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

if __package__:
    from .stage_before import ENGINE, MANIFEST, MAX_BYTES, PLAYER, canonical, committed_files, digest, git
else:
    from stage_before import ENGINE, MANIFEST, MAX_BYTES, PLAYER, canonical, committed_files, digest, git


PREVIOUS_PAGES = "66a0e6fba6b5d02992fe54c407e8c0e2384c0ddc"
PREVIOUS_MANIFEST = "132b95acfe7074ef019ac9f8db43b90a1a6c740fcf0c91ebd95e518930616bc6"
CAPTIONS = {"cmn.vtt", "cmn.srt"}
MEDIA = CAPTIONS | {f"{aspect}-cmn{suffix}.mp4" for aspect in ("landscape", "portrait")
                    for suffix in ("", "-zh-Hant")}


def receipt(revision):
    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError("Duplicate Mandarin receipt key")
        return dict(pairs)

    expected = json.loads(git("show", revision + ":media/mandarin/dist.json"), object_pairs_hook=unique)
    if (not isinstance(expected, dict) or set(expected) != MEDIA or
            not all(isinstance(h, str) and re.fullmatch("[a-f0-9]{64}", h) for h in expected.values())):
        raise ValueError("Expected a flat SHA-256 receipt for the four Mandarin cuts and two captions")
    return expected


def source_zip(folder, revision):
    # The checked public archive pins the exact original sound, fonts, edits,
    # source citations and rights even if a later commit edits media/before.
    with ZipFile(folder / "source.zip") as original:
        files = {name: original.read(name) for name in original.namelist()}
    if not {"before/sound/music.flac", "before/sound/foley.flac", "before/edit/voice.json"} <= files.keys():
        raise ValueError("Incomplete original film source")
    for name, oid in committed_files(revision, "mandarin"):
        path = Path(name)
        if path.is_absolute() or "\\" in name:
            raise ValueError("Unexpected source path " + name)
        if any(p.startswith(".") or p in {"previews", "posters", "__pycache__"} for p in path.parts):
            continue
        if path.suffix.lower() in {".mp4", ".jpg", ".jpeg", ".png", ".zip", ".wav", ".bin", ".pyc"}:
            continue
        data = git("cat-file", "blob", oid)
        if path.suffix.lower() not in {".flac", ".ttf", ".otf", ".ttc"}:
            data.decode("utf-8")
            if b"\0" in data:
                raise ValueError("Unexpected binary " + name)
        if path.name in CAPTIONS and data != (folder / path.name).read_bytes():
            raise ValueError("Caption differs from committed source " + name)
        files["mandarin/" + name] = data
    if not any(name.startswith("mandarin/") and name.endswith((".py", ".sh")) for name in files):
        raise ValueError("No editable Mandarin build sources")
    target = folder / "mandarin.zip"
    with ZipFile(target, "x") as archive:
        for name, data in sorted(files.items()):
            entry = ZipInfo(name, (2026, 12, 13, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = (0o100755 if name.endswith(".sh") else 0o100644) << 16
            archive.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=6)
    if target.stat().st_size >= MAX_BYTES:
        raise ValueError("Mandarin ZIP exceeds Pages file limit")
    with ZipFile(target) as archive:
        if any(archive.read(name) != data for name, data in files.items()):
            raise ValueError("Mandarin source archive failed round trip")


def stage(old, output, dist, revision):
    if not re.fullmatch("[0-9a-f]{40}", revision) or git("cat-file", "-t", revision) != b"commit\n":
        raise ValueError("Pass the full media commit")
    if output.exists() or output.is_symlink() or any(output.resolve().is_relative_to(p.resolve()) for p in (old, dist)):
        raise ValueError("Use a fresh output directory outside both inputs")
    prior = (old / MANIFEST).read_bytes()
    previous = json.loads(prior)
    if digest(prior) != PREVIOUS_MANIFEST or digest(canonical(previous["files"])) != previous["artifactId"]:
        raise ValueError("Expected the prior Pages artifact at " + PREVIOUS_PAGES)
    expected = receipt(revision)
    player = {name: git("cat-file", "blob", oid) for name, oid in committed_files(revision, "premiere")
              if name in PLAYER}
    if set(player) != PLAYER or f'data-commit="{ENGINE}"'.encode() not in player["index.html"]:
        raise ValueError("Incomplete player or mismatched engine")
    if b"cmn" not in player["player.js"] or b"mandarin.zip" not in player["index.html"] + player["player.js"]:
        raise ValueError("Expected a Mandarin player and editable download")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        site = Path(temp) / "site"
        new = site / "before"
        new.mkdir(parents=True)
        for name, sha in expected.items():
            src = dist / name
            if not src.is_file() or src.is_symlink() or not 0 < src.stat().st_size < MAX_BYTES:
                raise ValueError("Missing, empty or oversized Mandarin export " + name)
            data = src.read_bytes()
            if digest(data) != sha:
                raise ValueError("Export differs from committed receipt " + name)
            (new / name).write_bytes(data)
        for name, sha in previous["files"].items():
            data = (old / name).read_bytes()
            if digest(data) != sha:
                raise ValueError("Changed prior Pages file " + name)
            target = site / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        original = json.loads((new / "release.json").read_bytes())
        for name, data in player.items():
            (new / name).write_bytes(data)
        source_zip(new, revision)
        provenance = dict(sourceCommit=revision, mandarinSourceCommit=revision,
                          engineSourceCommit=ENGINE, productSourceCommit=previous["productSourceCommit"],
                          priorFilmSourceCommit=original["sourceCommit"], priorSourceCommit=previous["sourceCommit"],
                          priorPagesCommit=PREVIOUS_PAGES, priorArtifactId=previous["artifactId"])
        release = dict(provenance, files={p.name: digest(p.read_bytes()) for p in new.iterdir()
                                          if p.name != "release.json"})
        (new / "release.json").write_bytes(canonical(release))
        files = {p.relative_to(site).as_posix(): digest(p.read_bytes()) for p in site.rglob("*") if p.is_file()}
        allowed = {"before/" + name for name in PLAYER | {"release.json"}}
        additions = {"before/" + name for name in MEDIA | {"mandarin.zip"}}
        changed = {name for name, sha in previous["files"].items() if files.get(name) != sha}
        if not changed <= allowed or files.keys() - previous["files"].keys() != additions:
            raise ValueError("Unexpected changes to prior Pages files")
        if any(files["before/" + name] != sha for name, sha in expected.items()):
            raise ValueError("Staged export differs from committed receipt")
        manifest = {**previous, **provenance, "model": "public-site/6",
                    "files": files, "artifactId": digest(canonical(files))}
        (site / MANIFEST).write_bytes(canonical(manifest))
        site.rename(output)
    print("Files", len(files), "artifact", manifest["artifactId"], "Mandarin ZIP", files["before/mandarin.zip"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("previous", type=Path, help=f"Pages directory at {PREVIOUS_PAGES}")
    cli.add_argument("output", type=Path, help="Fresh directory for the entire site")
    cli.add_argument("dist", type=Path, help="Four Mandarin MP4 files and cmn.vtt, cmn.srt")
    cli.add_argument("revision", help="Full commit containing media/mandarin and media/premiere")
    args = cli.parse_args()
    stage(args.previous, args.output, args.dist, args.revision)
