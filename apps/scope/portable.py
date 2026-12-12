"""Bundle the three published Scope 1 revisions for use without a web server.

The prepared site is the publishing trust root. Only the explicit public files below
are read. Never collect a directory tree or accept an editor packet as input.
"""

import argparse
from base64 import b64encode
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from wse.records import canonical, decode_json, digest
from .build import INPUTS, PUBLIC, asset

DOWNLOADS = {f"{n}{suffix}" for n in (1, 2, 3) for suffix in (".json", ".zip", "-en.txt", "-zh-Hant.txt")}


def encode(data):
    return b64encode(data).decode("ascii")


def integrity(data):
    return "sha256-" + encode(bytes.fromhex(digest(data)))


def reader(site):
    def read(name):
        path = site / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing public file or unexpected symlink: {name}")
        return path.read_bytes()

    data = {"review.json": read("review.json")}
    manifest = decode_json(data["review.json"])
    commit = manifest["sourceCommit"]
    if (
        not re.fullmatch("[0-9a-f]{40}", commit)
        or set(manifest) != {"sourceCommit", "files", "packet"}
        or set(manifest["files"]) != DOWNLOADS
    ):
        raise ValueError("Expected the public three-revision Scope 1 manifest")
    for name in DOWNLOADS:
        data[name] = read(name)
        if digest(data[name]) != manifest["files"][name]:
            raise ValueError(f"Release digest mismatch: {name}")
    if data["3.json"] != canonical(manifest["packet"]):
        raise ValueError("The exported packet and prepared review differ")

    # Require the HTML binding to match this exact manifest, and assets to match
    # this checkout. Additional files in combined releases are never inlined.
    for name in PUBLIC | set(INPUTS):
        data[name] = read(name)
        if data[name] != asset(name, commit, digest(data["review.json"])):
            raise ValueError(f"Rebuild from a matching checkout: {name}")

    html = data.pop("index.html").decode()
    logo = "data:image/svg+xml;base64," + encode(data.pop("mark.svg"))
    script, style = data.pop("app.js"), data.pop("style.css")
    if b"</script" in script.lower() or b"</style" in style.lower():
        raise ValueError("Inline assets cannot contain HTML closing tags")
    csp = (
        f"default-src 'none'; img-src data:; script-src '{integrity(script)}'; "
        f"style-src '{integrity(style)}'; base-uri 'none'; form-action 'none'"
    )
    payload = canonical({
        "files": {name: encode(value) for name, value in data.items()},
        "samples": {name: digest(data[name]) for name in INPUTS},
    }).decode()
    html = html.replace('="mark.svg"', f'="{logo}"')
    html = html.replace(
        '<link rel="stylesheet" href="style.css">',
        f'<meta http-equiv="Content-Security-Policy" content="{csp}">\n  <style>{style.decode()}</style>',
    )
    html = html.replace(
        '<script type="module" src="app.js"></script>',
        f'<script id="portable" type="application/json">{payload}</script>\n'
        f'  <script type="module">{script.decode()}</script>',
    )
    return html.encode()


def build(site, output):
    page = reader(site)
    with ZipFile(output, "w") as archive:
        # ZipInfo's fixed timestamp and explicit permissions make repeats comparable.
        info = ZipInfo("index.html")
        info.create_system = 3
        info.external_attr = 0o100644 << 16
        archive.writestr(info, page, compress_type=ZIP_DEFLATED, compresslevel=9)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--site", type=Path, required=True)
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    build(args.site, args.output)
