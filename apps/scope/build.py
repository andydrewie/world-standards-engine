"""The public reader can switch reviewed snapshots. Never compile a user-supplied packet."""

import argparse
from pathlib import Path
import re
import subprocess

from wse.records import ROOT, canonical, digest
from wse.scope import export
from .example import example

UI = Path(__file__).parent / "ui"
PUBLIC = {"index.html", "style.css", "mark.svg", "app.js"}
INPUTS = {
    "example.json": ROOT / "adapters/scope_xbrl/example.json",
    "line4.txt": ROOT / "cases/scope/line4.txt",
}


def revision():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, stderr=subprocess.DEVNULL, text=True
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def asset(name, sha, manifest=""):
    if name in INPUTS:
        return INPUTS[name].read_bytes()
    if name not in PUBLIC and not (name == "editor.js" and not manifest):
        raise FileNotFoundError()
    if name != "index.html":
        return (UI / name).read_bytes()
    html = (UI / name).read_text()
    if manifest:
        html = html.replace('data-mode="local"', 'data-mode="reader"').replace(
            'data-digest=""', f'data-digest="{manifest}"'
        )
    return html.replace('data-build=""', f'data-build="{sha}"').encode()


def build(output, revision):
    if not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("Supply a source revision")
    output.mkdir(exist_ok=True, parents=True)
    if any(output.iterdir()):
        raise ValueError("Build into a fresh directory.")
    doc = example()
    hashes = {}
    for n in range(1, len(doc["versions"]) + 1):
        for fmt, suffix in (
            ("en", "-en.txt"),
            ("zh-Hant", "-zh-Hant.txt"),
            ("zip", ".zip"),
            ("json", ".json"),
        ):
            name = str(n) + suffix
            data = export(doc, n, fmt)
            (output / name).write_bytes(data)
            hashes[name] = digest(data)
    manifest = canonical(dict(packet=doc, files=hashes, sourceCommit=revision))
    (output / "review.json").write_bytes(manifest)
    for name in PUBLIC | set(INPUTS):
        (output / name).write_bytes(asset(name, revision, digest(manifest)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--output", required=True, type=Path)
    build(cli.parse_args().output, revision())
