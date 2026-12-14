"""Build the whole published site from one source commit, the previous release and 16 verified exports."""
import argparse
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from stage_before import canonical, committed_files, digest, git, ENGINE, MAX_BYTES
import home
import secondary
import verify


def package(destination, revision):
    # The previous production ZIP contains the actual first cut's scenes,
    # typography, terms and algorithmic effects. Keep both earlier ZIPs intact.
    with ZipFile(destination/'mandarin.zip') as prior:
        archive = {name: prior.read(name) for name in prior.namelist()}
    for name, obj in committed_files(revision, "sign"):
        if name.startswith(("previews/", "paper/")) or name.startswith("home") or name in {"secondary.py", "stage.py"}:
            continue
        if Path(name).suffix not in {".py",".cpp",".hpp",".json",".sh",".srt",".vtt",".flac",".md",".html"}:
            raise ValueError("Unexpected source file " + name)
        archive["sign/"+name] = git("cat-file","blob",obj)
    for path in ("mandarin/playback.py", "premiere/player.js", "premiere/style.css"):
        archive[path] = git("show", revision + ":media/" + path)
    target = destination/'sign.zip'
    with ZipFile(target, 'x') as out:
        for name, content in sorted(archive.items()):
            info = ZipInfo(name, (2026,12,13,0,0,0))
            info.create_system = 3
            info.external_attr = (0o100755 if name.endswith(".sh") else 0o100644) << 16
            out.writestr(info, content, compress_type=ZIP_DEFLATED, compresslevel=6)
    with ZipFile(target) as z:
        if (target.stat().st_size >= MAX_BYTES or set(z.namelist()) != set(archive)
                or any(z.read(k) != b for k,b in archive.items())):
            raise ValueError("Production ZIP failed round trip")


def stage(previous, movies, output, revision, link_exports=False):
    if not re.fullmatch("[a-f0-9]{40}", revision) or git("rev-parse",revision+"^{commit}").decode().strip()!=revision:
        raise ValueError("Pass the full source commit")
    if output.exists() or output.is_symlink() or any(output.resolve().is_relative_to(p.resolve()) for p in (previous,movies)):
        raise ValueError("Use a new output folder separate from both inputs")
    def read(path):
        return git("show",revision+":"+path)
    for name in ["stage.py","home.py","secondary.py","verify.py","check.py","dist.json","decoded.json",
                 "compare.py","full-view.json","selected-b.json","polish.py","deadline.py","timeline.json",
                 "open_rail.py","open-rail.json","with-shutters.json","restore_scene/pinions.hpp","pinions.json","inspect_motion.py","motion.json","sound/stamp.py","sound/foley.flac","sound/effects.py",
                 "sound/tones.json","sound/en.json","sound/cmn.json","amounts.py","film.py","titles.py","pen/seals.py","pen/return.cpp","render.sh",
                 "pen/render.sh","restore_scene/riser.hpp","restore_scene/quote.hpp","restore_scene/signal.hpp","alternate.py","restore_scene/restore.cpp","restore_scene/render.sh"]:
        if read("media/sign/"+name) != (ROOT/name).read_bytes():
            raise ValueError("Run from a clean checkout of the same cut")
    verify.validate()
    hashes=json.loads(read("media/sign/dist.json"))
    if set(hashes) != verify.MOVIES | verify.SUBS.keys():
        raise ValueError("Expected exactly ten movies and six caption files")
    oldbytes=(previous/"site-manifest.json").read_bytes()
    old=json.loads(oldbytes)
    if digest(oldbytes)!=home.MANIFEST or digest(canonical(old["files"]))!=old["artifactId"]:
        raise ValueError("Expected the site at "+home.PAGES)
    output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        site=Path(temp)/"site"
        player=site/"before"
        player.mkdir(parents=True)
        for name, sha in old["files"].items():
            src=previous/name
            if src.is_symlink() or digest(src.read_bytes())!=sha:
                raise ValueError("Prior site mismatch "+name)
            path=site/name
            path.parent.mkdir(parents=True,exist_ok=True)
            if path.parent == player and path.name in hashes:
                movie=movies/path.name
                if movie.is_symlink() or not 0 < movie.stat().st_size < MAX_BYTES or digest(movie.read_bytes())!=hashes[path.name]:
                    raise ValueError("Bad export "+name)
                if link_exports:
                    path.hardlink_to(movie)
                else:
                    path.write_bytes(movie.read_bytes())
            else:
                path.write_bytes(src.read_bytes())
        for name in ("player.js","style.css"):
            if read("media/premiere/"+name)!=(player/name).read_bytes():
                raise ValueError("Unexpected player asset "+name)
        (player/"index.html").write_bytes(read("media/sign/index.html"))
        pdf=read("media/sign/paper/decision.pdf")
        if not pdf.startswith(b"%PDF-"):
            raise ValueError("Missing decision brief")
        (player/"decision.pdf").write_bytes(pdf)
        package(player,revision)
        home.write(previous,site/"index.html",read)
        readers=secondary.refresh(site,read)
        refs=dict(sourceCommit=revision, filmSourceCommit=revision, mandarinSourceCommit=revision,
                  engineSourceCommit=ENGINE, productSourceCommit=old["productSourceCommit"],
                  priorPagesCommit=home.PAGES, priorSourceCommit=old["sourceCommit"],
                  priorArtifactId=old["artifactId"])
        release={**refs,"files":{p.name:digest(p.read_bytes()) for p in player.iterdir() if p.name!="release.json"}}
        (player/"release.json").write_bytes(canonical(release))
        current={p.relative_to(site).as_posix():digest(p.read_bytes()) for p in site.rglob("*") if p.is_file()}
        edits={name for name,h in old["files"].items() if current.get(name)!=h}
        allowed={"index.html","before/index.html","before/release.json",*readers,*("before/"+name for name in hashes)}
        if (edits!=allowed or current.keys()-old["files"].keys()!={"before/sign.zip","before/decision.pdf"} or
                any(current["before/"+name]!=h for name,h in hashes.items())):
            raise ValueError("Unexpected published changes "+str(edits^allowed))
        artifact=digest(canonical(current))
        manifest={**old, **refs,"model":"public-site/7","files":current,"artifactId":artifact,
                  "priorFilmSourceCommit":old["priorFilmSourceCommit"],"priorMandarinSourceCommit":old["mandarinSourceCommit"]}
        (site/"site-manifest.json").write_bytes(canonical(manifest))
        if sum(p.stat().st_size for p in site.rglob("*") if p.is_file())>=1_000_000_000:
            raise ValueError("Site exceeds the chosen publication budget")
        site.rename(output)
        print("Files",len(current),"artifact",artifact,"production ZIP",current["before/sign.zip"])


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("previous","movies","output"):
        parser.add_argument(key,type=Path)
    parser.add_argument("revision")
    parser.add_argument("--link-exports", action="store_true",
                        help="Share the immutable export files on the same filesystem to save space")
    stage(**vars(parser.parse_args()))
