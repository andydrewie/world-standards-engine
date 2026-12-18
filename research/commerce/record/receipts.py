"""Account for all files behind the historical relationship map.

Default mode audits the *index*. --public-files checks local copies independently.
Only supply folders of lawfully held, public publisher files prepared for review.
This command never fetches pages, sends data, modifies a source or fills gaps.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import gzip
from hashlib import file_digest, sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re
import sys
import zlib

LIB = Path(__file__).resolve().parents[1]
BOOK = LIB / "record" / "public-receipts.json"
MAX_BODY = 150_000_000


def require(value, why):
    if not value:
        raise ValueError(why)


def index(folder):
    # Deliberately read the seven underlying files directly. The replay also
    # applies historical annotations. This checks attribution, not those clocks.
    paths = sorted(folder.glob("nv-*/ecosystem.json"))
    require(len(paths) == 7, "unexpected number of source families")
    labels, urls, groups, files, kinds = set(), defaultdict(set), defaultdict(list), {}, Counter()
    for path in paths:
        raw = path.read_bytes()
        files[path.relative_to(folder).as_posix()] = sha256(raw).hexdigest()
        for row in json.loads(raw):
            key, digest, url = row["id"], row["sha256"], row["url"]
            require(key not in labels, "repeated observation ID")
            require(re.fullmatch("[0-9a-f]{64}", digest) and url.startswith("https://"), key)
            labels.add(key)
            kinds[row["status"]] += 1
            urls[url].add(digest)
            groups[digest].append((key, url))
    return dict(observations=len(labels), urls=len(urls), digests=len(groups), inputs=files,
                byOriginalStatus=dict(kinds), receipts=[
                    dict(digest=h, urls=sorted({url for _, url in rows}),
                         observations=sorted(key for key, _ in rows))
                    for h, rows in sorted(groups.items())]), {
                        url: sorted(v) for url, v in urls.items() if len(v) > 1
                    }


def candidates(roots):
    for root in roots:
        require(root.is_dir() and not root.is_symlink(), "expected an ordinary public source directory")
        for base, dirs, names in os.walk(root):
            dirs[:] = sorted(k for k in dirs if not k.startswith("."))
            for name in sorted(names):
                path = Path(base) / name
                if (not name.startswith(".") and not path.is_symlink()
                        and path.is_file() and path.stat().st_size <= MAX_BODY):
                    yield path


def versions(path):
    """Hash raw files. Accept an optional *local* gzip wrapper, with a hard size cap."""
    with path.open("rb") as stream:
        magic = stream.read(2)
        stream.seek(0)
        yield file_digest(stream, "sha256").hexdigest(), False
        if magic != b"\x1f\x8b":
            return
        stream.seek(0)
        try:
            with gzip.GzipFile(fileobj=stream, mode="rb") as source:
                digest, size = sha256(), 0
                while chunk := source.read(1 << 20):
                    size += len(chunk)
                    if size > MAX_BODY:
                        return
                    digest.update(chunk)
                yield digest.hexdigest(), True
        except (OSError, EOFError, zlib.error):
            return


def compare(roots, receipts, pair):
    wanted = {r["digest"]: r for r in receipts}
    twins = {}
    for path in candidates(roots):
        for digest, compressed in versions(path):
            if digest not in wanted:
                continue
            data = path.read_bytes()
            if compressed:
                with gzip.GzipFile(fileobj=BytesIO(data)) as stream:
                    data = stream.read(MAX_BODY + 1)
            require(len(data) == wanted[digest]["bytes"] and sha256(data).hexdigest() == digest,
                    "file changed on reread")
            del wanted[digest]
            if digest in pair["digests"]:
                twins[digest] = article(data)
        if not wanted:
            break
    missing = sorted(k for r in wanted.values() for k in r["observations"])
    print(f"Originals matched {len(receipts)-len(wanted)}/{len(receipts)}. Missing observations {missing}.")
    if wanted:
        return False
    require(len(twins) == 2 and all(version == pair["comparison"] for version in twins.values()),
            "two captures no longer yield the same normalized article text")
    print("The two publisher captures have matching normalized article elements.")
    return True


def article(body):
    from lxml import html  # Only needed when the optional originals are present.
    document = html.fromstring(body)
    for e in document.xpath("//script|//style|//noscript|//svg"):
        e.drop_tree()
    text = [" ".join(e.text_content().split()) for e in document.xpath("//article")]
    require(text and text[0].startswith("NVIDIA to Manufacture American-Made AI Supercomputers"),
            "expected issuer announcement")
    return [dict(characters=len(t), digest=sha256(t.encode("utf-8")).hexdigest()) for t in text]


def check(book):
    expected, repeated = index(LIB)
    require(book["version"] == "public-source-receipts/1", "receipt version")
    captured = book["inventory"]
    stripped = [{k: r[k] for k in ("digest", "urls", "observations")} for r in captured["receipts"]]
    require(dict(captured, receipts=stripped) == expected, "independent source mapping differs")
    require(all(type(r.get("bytes")) is int and 0 < r["bytes"] <= MAX_BODY for r in captured["receipts"]),
            "invalid byte length")
    pair = book["twoCaptures"]
    require(repeated == {pair["url"]: pair["digests"]} and len(pair["digests"]) == 2,
            "multi-version source identities changed")
    require(len(pair["comparison"]) == 9 and pair["comparison"][0]["characters"] == 3663,
            "wrong comparison record")
    require(all(type(row["characters"]) is int and row["characters"] >= 0
                and re.fullmatch("[0-9a-f]{64}", row["digest"]) for row in pair["comparison"]),
            "missing text fingerprint")
    return captured


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--public-files", type=Path, nargs="+", metavar="DIRECTORY",
                    help="verify all the original copies from designated public-only directories")
    opts = ap.parse_args()
    book = json.loads(BOOK.read_bytes())
    record = check(book)
    print(f"Index only · {record['observations']} observations, {record['urls']} URLs, "
          f"{record['digests']} distinct byte fingerprints.")
    if opts.public_files:
        sys.exit(0 if compare(opts.public_files, record["receipts"], book["twoCaptures"]) else 1)
    print("No originals reread. Use --public-files to compare lawful local copies.")
