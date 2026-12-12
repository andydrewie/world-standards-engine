"""Assemble the public evidence review and verified examples. No local service."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess

from apps.board.server import compile_reader
from apps.commitment.server import build as prepare
from apps.replay.build import build as replay
from operations.portfolio_site import BASE, CHALLENGES, DATES, copy_assets
from wse.records import ROOT, canonical, decode_json, digest, load

PREDECESSOR = "240cd51b70cf3981affcafab408d5216684d5550"
PUBLISHED_INDEX = "117660afdfa93464563d57ff44b65c5d840e8295615a8505c8bb366ca1bb0833"
PAGES = "65d1ba505aab447223157bf7621be2f8b6b67aa0"
MANIFEST = "site-manifest.json"
ROUTES = ("portfolio", "board", "prepare", "replay")


def portfolio(source, out):
    """Only import the supported, indexed public payloads. Never copy a checkout."""
    raw = (source / "index.json").read_bytes()
    index = decode_json(raw)
    ids = [p["id"] for code in load(BASE / "pins.json")["records"]
           for p in load(BASE / "issuers" / f"{code}.json")["packages"]]
    if (len(ids) != 40 or index["version"] != "1.1" or [row["id"] for row in index["items"]] != ids
            or index["dates"] != list(DATES) or index["challenges"] != list(CHALLENGES)
            or index["reviewNotes"] != load(BASE / "review-notes.json")):
        raise ValueError("Supply the verified Taiwan 20 public build")
    (out / "data").mkdir(parents=True)
    (out / "index.json").write_bytes(raw)
    for row in index["items"]:
        sha = row["sha256"]
        path = f"data/{row['id']}-{sha[:16]}.bin"
        if row["path"] != path or not re.fullmatch("[a-f0-9]{64}", sha):
            raise ValueError("Unexpected portfolio archive name")
        archive = source / path
        if archive.is_symlink() or not archive.resolve().is_relative_to(source.resolve()):
            raise ValueError("An archive must be a file in the public portfolio")
        data = archive.read_bytes()
        if digest(data) != sha:
            raise ValueError(f"Portfolio digest mismatch for {path}")
        (out / path).write_bytes(data)
    copy_assets(out)
    return digest(raw)


def link_to_review(folder, revision):
    """Return to the review in the language currently selected by the example."""
    index = folder / "index.html"
    html = index.read_text(encoding="utf-8")
    if '<header>' not in html or 'data-mode="local"' in html:
        raise ValueError("Expected a prepared example")
    back = f"""<div id="wse-return" data-revision="{revision}">
      <a class="en" href="../">← Scope 1 evidence review</a>
      <a class="zh" href="../?lang=zh-Hant">← 範疇一排放佐證審查</a>
      <span><span class="en">Prepared example</span><span class="zh">預先評估範例</span> ·
      <a href="https://github.com/andydrewie/world-standards-engine/tree/{revision}">{revision[:8]}</a></span>
    </div>"""
    html = html.replace("<header>", back + "\n<header>", 1)
    # Each example can still be served as a stand-alone directory for regression tests.
    css = (ROOT / "apps/examples.css").read_text(encoding="utf-8")
    html = html.replace("</head>", f"<style>{css}</style>\n</head>", 1)
    index.write_text(html, encoding="utf-8")
    # Preserve the original route manifest in its own historical revision.
    if folder.name == "replay":
        path = folder / "sha256.json"
        pins = load(path)
        pins[index.name] = digest(index.read_bytes())
        path.write_bytes(canonical(pins))


def inventory(directory):
    return {path.relative_to(directory).as_posix(): digest(path.read_bytes())
            for path in sorted(directory.rglob("*")) if path.is_file() and path != directory / MANIFEST}


def verify(directory):
    manifest = load(directory / MANIFEST)
    files = inventory(directory)
    sha = manifest["sourceCommit"]
    html = (directory / "index.html").read_text(encoding="utf-8")
    review = load(directory / "review.json")
    if (not re.fullmatch("[0-9a-f]{40}", sha) or f'data-build="{sha}"' not in html
            or 'data-mode="reader"' not in html or f'data-digest="{files["review.json"]}"' not in html
            or review["sourceCommit"] != sha or any(files.get(k) != v for k, v in review["files"].items())
            or files["portfolio/index.json"] != files["index.json"]
            or manifest != describe(files, sha)):
        raise ValueError("Compiled site differs from manifest. Rebuild into an empty directory.")
    return manifest


def describe(files, revision):
    index = files["portfolio/index.json"]
    return {
        "model": "public-site/1", "sourceCommit": revision, "priorInterpretations": PREDECESSOR,
        "mode": "prepared", "routes": ["/", *(f"/{route}/" for route in ROUTES)],
        "portfolioIndexSha256": index, "priorPagesData": PAGES if index == PUBLISHED_INDEX else None,
        "files": files, "artifactId": digest(canonical(files)),
    }


def build(output, source, revision):
    from apps.scope.build import build as review

    if not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("Use the full revision of the reviewed source")
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError("Supply a new, empty public output directory")
    review(output, revision)
    (output / ".nojekyll").touch()
    archive = output / "portfolio"
    portfolio(source, archive)
    # Preserve the direct file URLs from the preceding root, as well as #case routing.
    if (output / "index.json").exists():
        raise ValueError("The legacy Taiwan 20 index path is reserved")
    shutil.copyfile(archive / "index.json", output / "index.json")
    for name in ("social.png", "taiwan.svg"):
        if not (output / name).exists():
            shutil.copyfile(archive / name, output / name)
    shutil.copytree(archive / "data", output / "data")
    compile_reader(output / "board")
    prepare(output / "prepare")
    replay(output / "replay")
    for name in ROUTES:
        link_to_review(output / name, revision)
    manifest = describe(inventory(output), revision)
    (output / MANIFEST).write_bytes(canonical(manifest))
    return verify(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--portfolio", required=True, type=Path,
                        help="Verified public portfolio directory containing index.json and data/")
    parser.add_argument("--revision", help="Full source SHA, defaults to this checkout's HEAD")
    args = parser.parse_args()
    revision = args.revision or subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    result = build(args.output, args.portfolio, revision)
    print("Prepared site", result["artifactId"], "·", len(result["files"]), "files")
