"""Recheck retained public artifacts against the release receipt and the running evaluator."""

import argparse
from base64 import b64decode
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile

from operations.review_site import verify
from wse.records import ROOT, canonical, decode_json, digest, load
from wse.scope import MODEL, POLICY, export, reopen
from wse.scope_source import extract

HERE = Path(__file__).resolve().parent


def check(condition, what):
    if not condition:
        raise ValueError("Scope 1 release mismatch · " + what)


def verify_exports(packet, files):
    reopen(packet)
    for version in packet["versions"]:
        n = version["n"]
        for kind, ext in (("en", "-en.txt"), ("zh-Hant", "-zh-Hant.txt"), ("json", ".json"), ("zip", ".zip")):
            name = str(n) + ext
            check(export(packet, n, kind) == files[name], name)


def main(site=None, retained_only=False):
    manifest = load(HERE / "manifest.json")
    for path, sha in manifest["receipts"].items():
        if not retained_only or path.startswith("runs/scope/"):
            check(digest((ROOT / path).read_bytes()) == sha, path)
    if not retained_only:
        tree = subprocess.check_output(["git", "ls-tree", "-r", "HEAD", "engine/", "tests/benchmark",
                                    "research/benchmark", "cases/investigations/assurance-ethics-tw-evidence-fit/"],
                                   cwd=ROOT)
        check(digest(tree) == manifest["baselineTreeSha256"], "inherited baseline")
    inventory = load(HERE / "site-manifest.json")
    if site:
        check(verify(site) == inventory, "static build")
    check(manifest["artifactId"] == inventory["artifactId"], "site identity")
    check(manifest["policy"] == POLICY and manifest["model"] == MODEL, "versions")
    with ZipFile(HERE / "review.zip") as z:
        check(z.namelist() == ["index.html"], "offline reader")
        html = z.read("index.html")
    payload = re.search(rb'<script id="portable" type="application/json">([^<]+)</script>', html)
    check(payload, "embedded packet")
    files = {k: b64decode(v, validate=True) for k, v in decode_json(payload[1])["files"].items()}
    for name, raw in files.items():
        check(digest(raw) == inventory["files"][name], "prepared " + name)
    public = decode_json(files["review.json"])
    sha = manifest["implementation"]
    check(public["sourceCommit"] == inventory["sourceCommit"] == sha, "source identity")
    check(f'data-build="{sha}"'.encode() in html, "HTML")
    check([v["hash"] for v in public["packet"]["versions"]] == manifest["preparedRevisions"], "revisions")
    verify_exports(public["packet"], files)
    base = HERE / "sample"
    sample = load(base / "training-2.json")
    check([v["hash"] for v in sample["versions"]] == manifest["freshRevisions"], "sample")
    check(extract((base / "training.pdf").read_bytes(), "pdf") ==
          sample["versions"][0]["draft"]["candidates"][0]["extraction"], "original training PDF")
    verify_exports(sample, {x.name.removeprefix("training-"): x.read_bytes() for x in base.glob("training-*")})
    check(digest(canonical(inventory["files"])) == inventory["artifactId"], "file inventory")
    print("Retained review matches public snapshots, native training PDF, briefs, JSON and XBRL.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--site", type=Path, help="Optional exact release site, including build identity")
    cli.add_argument("--retained-only", action="store_true", help="Replay historical artifacts against a newer checkout")
    args = cli.parse_args()
    main(args.site, args.retained_only)
