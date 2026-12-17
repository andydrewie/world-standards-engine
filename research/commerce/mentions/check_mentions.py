"""Check dated source lists against the public graph and optional local receipts."""
from argparse import ArgumentParser
from datetime import date
import gzip
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unicodedata

HERE = Path(__file__).resolve().parent
LANES = {"UP": "upstream", "DN": "downstream", "FN": "finance"}
ROLES = {"outlook", "availability", "development", "supplier", "customer-report", "finance", "capability"}


class Reader(HTMLParser):
    """Visible text approximation for these specific UTF-8 HTML receipts."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = []
        self.parts = []

    def handle_starttag(self, name, attrs):
        if name in {"script", "style", "template", "noscript", "ix:header", "ix:hidden"}:
            self.skip.append(name)

    def handle_endtag(self, name):
        if self.skip and self.skip[-1] == name:
            self.skip.pop()

    def handle_data(self, text):
        if not self.skip:
            self.parts.append(text)


def normalized(body):
    view = Reader()
    view.feed(body.decode("utf-8-sig"))
    view.close()
    return " ".join(unicodedata.normalize("NFKC", " ".join(view.parts)).split())


def digest(body):
    return hashlib.sha256(body).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(test, label):
    if not test:
        raise ValueError(label)


def check(research, raw):
    doc = load(HERE / "mentions.json")
    spans = load(HERE / "mention-ranges.json")
    require(doc["format"] == "wse.ecosystem.mentions/1"
            and doc["scope"] == "selected-source-lists-only", "unrecognised document")
    rows = {row["id"]: row for lane in LANES.values() for row in
            load(research / ("nv-" + lane) / "ecosystem.json")}
    patches = load(research / "replay" / "annotations.json")
    names = 0
    hashes = set()
    verified = {}
    seen = set()
    for item in doc["lists"]:
        key = item["id"]
        require(re.fullmatch("M-[0-9]{3}", key) and key not in seen, key)
        seen.add(key)
        member = item["member"]
        row = rows[member] | patches.get(member, {})
        sha = item["sha256"]
        require(row["status"] == "documented" and row["sha256"] == sha, key + " provenance")
        require(date.fromisoformat(row["known"]) <= date.fromisoformat(item["known"]),
                key + " available too early")
        require(item["role"] in ROLES and all(item[k].strip() for k in ("en", "zh", "locator", "period")),
                key + " metadata")
        group = item["names"]
        require(isinstance(group, list) and group and len(set(group)) == len(group)
                and all(isinstance(s, str) and s and s == s.strip() for s in group), key + " names")
        names += len(group)
        hashes.add(sha)
        name, start, end = spans[key]
        require(0 <= start < end and name == Path(name).name and name not in {"", ".", ".."},
                key + " range")
        require(re.fullmatch("[0-9a-f]{64}", item["passageSha256"]), key + " passage digest")
        if raw:
            if sha not in verified:
                p = raw[LANES[member[:2]]] / name
                body = gzip.decompress(p.read_bytes()) if p.suffix == ".gz" else p.read_bytes()
                require(digest(body) == sha, key + " source changed")
                verified[sha] = normalized(body)
            body_text = verified[sha]
            passage = body_text[start:end]
            require(end <= len(body_text) and digest(passage.encode("utf-8")) == item["passageSha256"],
                    key + " passage changed")
            pos = 0
            for token in group:
                offset = passage.find(token, pos)
                require(offset >= 0, key + " absent or out of order " + token)
                pos = offset + len(token)
    require(seen == spans.keys() and seen, "unpaired ranges")
    print(f"{len(seen)} lists, {names} literal mentions, {len(hashes)} source digests.")
    if raw:
        print(f"Verified {len(verified)} source bodies, passage hashes and ordered spellings.")
    else:
        print("Graph and metadata only. Supply all three receipt directories to check text.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--research", type=Path, default=Path("research/commerce"))
    for name in LANES.values():
        parser.add_argument("--" + name, type=Path)
    args = parser.parse_args()
    roots = {k: getattr(args, k) for k in LANES.values() if getattr(args, k)}
    if roots and roots.keys() != set(LANES.values()):
        parser.error("Provide all three lane directories or none")
    check(args.research, roots)
