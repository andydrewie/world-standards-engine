"""Stage a static decision reader and the existing public examples. Never deploy.

Start with a verified operations.review_site directory and the reviewed checkout.
runs/chain/build.json pins the standalone phone.html. The candidate preserves the
Scope 1 download URLs and packet hashes, rebases navigation and records both source
revisions in site-manifest.json. artifactId covers the sorted path-to-SHA-256 map.
The ZIP contains those files plus the manifest, with fixed timestamps and modes.
Keep its printed SHA-256 separately to check the exact archive before publication.
Neither an internal manifest nor a digest authenticates a publisher.
"""

import argparse
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo

from apps.scope.build import INPUTS, PUBLIC, revision
from apps.scope.chooser import assets as chooser_assets
from apps.scope.portable import DOWNLOADS, reader
from operations import review_site
from research.chain.publish import LOCK, OFFLINE
from wse.records import ROOT, canonical, decode_json, digest, load

MANIFEST = review_site.MANIFEST
SCOPE = PUBLIC | set(INPUTS) | DOWNLOADS | {"review.json"}
ROUTES = ["/", "/reviews/", "/scope/", *(f"/{name}/" for name in review_site.ROUTES)]
LEGACY = r"""<script>
(() => {
  function redirect() {
    if (/^#(?:\d{4}-[\w-]+|workspace)$/.test(location.hash)) {
      location.replace("./portfolio/" + location.search + location.hash);
    }
  }
  addEventListener("hashchange", redirect);
  redirect();
})();
</script>"""


def replace_once(text, original, replacement):
    if text.count(original) != 1:
        raise ValueError("Unexpected reader template. Check navigation before publishing.")
    return text.replace(original, replacement)


def front(commit):
    raw = OFFLINE.read_bytes()
    if not re.fullmatch("[a-f0-9]{40}", commit) or digest(raw) != load(LOCK)["htmlSha256"]:
        raise ValueError("Check the source revision and prepared supply reader")
    html = replace_once(raw.decode(), 'data-mode="prepared">',
                        f'data-mode="prepared" data-site="true" data-commit="{commit}">')
    return replace_once(html, "</head>", LEGACY + "\n</head>").encode()


def navigation(files):
    """Rebase only browser links. Leave the original downloads and payloads intact."""
    for name in SCOPE:
        files["scope/" + name] = files[name]
    css = (ROOT / "apps/examples.css").read_text(encoding="utf-8")
    back = """<nav id="wse-return">
    <a class="en" href="../">← Review a supply order</a>
    <a class="zh" href="../?lang=zh-Hant">← 審查供應訂單</a>
  </nav>"""
    html = replace_once(files["scope/index.html"].decode(), "</head>", f"<style>{css}</style>\n</head>")
    files["scope/index.html"] = replace_once(html, "<header>", back + "\n  <header>").encode()
    js = replace_once(files["scope/app.js"].decode(), ' : "./";', ' : "../";')
    files["scope/app.js"] = replace_once(js, 'location.replace("./portfolio/', 'location.replace("../portfolio/').encode()

    for route in review_site.ROUTES:
        path = route + "/index.html"
        html = replace_once(files[path].decode(), 'class="en" href="../"', 'class="en" href="../scope/"')
        files[path] = replace_once(html, 'class="zh" href="../?lang=', 'class="zh" href="../scope/?lang=').encode()
    replay = decode_json(files["replay/sha256.json"])
    replay["index.html"] = digest(files["replay/index.html"])
    files["replay/sha256.json"] = canonical(replay)


def layout(paths):
    # Taiwan archives carry a host-dependent digest in their names.
    return sorted(re.sub(r"-[0-9a-f]{16}\.bin$", ".bin", name) for name in paths)


def check_pins(site, files):
    """The earlier readers must still bind their indexes and download bytes."""
    for route in review_site.ROUTES:
        html = (site / route / "index.html").read_text(encoding="utf-8")
        pins = re.findall(r'<script type="application/json" id="wse-packets">([^<]+)</script>', html)
        if len(pins) != 1 or 'data-mode="local"' in html:
            raise ValueError("Expected a pinned public reader")
        for name, expected in decode_json(pins[0]).items():
            if files.get(route + "/" + name) != expected:
                raise ValueError("Mismatched public reader payload " + name)


def verify(site, archive):
    """Check the staged inventory, prepared root and every ZIP member without extraction."""
    manifest = load(site / MANIFEST)
    files = review_site.inventory(site)
    check_pins(site, files)
    if (manifest["model"] != "public-site/3" or manifest["mode"] != "prepared"
            or manifest["routes"] != ROUTES or manifest["files"] != files
            or manifest["artifactId"] != digest(canonical(files))
            or manifest["standaloneSha256"] != load(LOCK)["htmlSha256"]
            or files["index.html"] != digest(front(manifest["sourceCommit"]))
            or any(files.get(name) != digest(data) for name, data in
                   chooser_assets(False, manifest["sourceCommit"]).items())
            or any(files["scope/" + n] != files[n] for n in SCOPE - {"index.html", "app.js"})):
        raise ValueError("Decision site differs from the prepared build")
    paths = {**files, MANIFEST: digest((site / MANIFEST).read_bytes())}
    with ZipFile(archive) as packed:
        if packed.namelist() != sorted(paths) or any(
                entry.external_attr >> 16 != 0o100644 or digest(packed.read(entry)) != paths[entry.filename]
                for entry in packed.infolist()):
            raise ValueError("Decision archive differs from the prepared build")
    return manifest


def build(site, output, archive, commit):
    if (output.resolve().is_relative_to(site.resolve()) or archive.resolve().is_relative_to(site.resolve())
            or archive.resolve().is_relative_to(output.resolve()) or archive.exists()
            or (output.exists() and any(output.iterdir()))):
        raise ValueError("Use a fresh output directory and a separate new archive outside the input site")
    if any(path.is_symlink() for path in site.rglob("*")):
        raise ValueError("Unexpected symlink in prepared site")
    source = review_site.verify(site)
    if layout(source["files"]) != layout(load(ROOT / "runs/scope/site-manifest.json")["files"]):
        raise ValueError("Expected only the public reader files")
    reader(site)  # Check Scope 1 assets and every download against the original bindings.
    files = {name: (site / name).read_bytes() for name in source["files"]}
    if {k: digest(v) for k, v in files.items()} != source["files"]:
        raise ValueError("Prepared examples changed during assembly")
    navigation(files)
    files["index.html"] = front(commit)
    files.update(chooser_assets(False, commit))
    hashes = {k: digest(v) for k, v in files.items()}
    manifest = dict(model="public-site/3", mode="prepared", routes=ROUTES, sourceCommit=commit,
                    priorSourceCommit=source["sourceCommit"], priorArtifactId=source["artifactId"],
                    standaloneSha256=load(LOCK)["htmlSha256"], files=hashes, artifactId=digest(canonical(hashes)))
    files[MANIFEST] = canonical(manifest)
    output.mkdir(exist_ok=True, parents=True)
    with ZipFile(archive, "x") as packed:
        for name, content in sorted(files.items()):
            path = output / name
            path.parent.mkdir(exist_ok=True, parents=True)
            with path.open("xb") as f:
                f.write(content)
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            packed.writestr(entry, content)
    if verify(output, archive) != manifest:
        raise ValueError("Decision manifest mismatch")
    return manifest


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--site", required=True, type=Path, help="Verified operations.review_site build")
    cli.add_argument("--output", required=True, type=Path)
    cli.add_argument("--zip", required=True, type=Path)
    cli.add_argument("--revision", default=revision(), help="Reviewed source SHA, defaults to HEAD")
    args = cli.parse_args()
    result = build(args.site, args.output, args.zip, args.revision)
    print("Prepared site", result["artifactId"], "·", len(result["files"]), "files")
    print(digest(args.zip.read_bytes()), args.zip.name)
