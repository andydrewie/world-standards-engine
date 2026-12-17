"""Offline file verification. Supplying --originals also checks primary bytes and text ranges."""
from __future__ import annotations

import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from urllib.parse import urlparse


HERE = Path(__file__).resolve().parent
SOURCES = HERE / "sources.json"
PIN = "853fca24e24b8571b34afc50c26d2f11057167d8489856ce7967c0b982de3509"


def require(condition, msg):
    if not condition:
        raise ValueError(msg)


def lines(row, body):
    if row["type"].startswith("application/pdf"):
        text = subprocess.run(["pdftotext", "-layout", "-", "-"], input=body, check=True,
                              capture_output=True).stdout.decode("utf8", "replace")
    elif row["type"].startswith("text/html"):
        from lxml import html
        tree = html.fromstring(body, parser=html.HTMLParser(encoding="UTF-8"))
        for node in tree.xpath("//script|//style|//noscript"):
            node.drop_tree()
        for node in tree.xpath("//p|//div|//br|//tr|//li|//h1|//h2|//h3|//h4|//td|//th"):
            node.tail = (" " if node.tag in ("td", "th") else "\n") + (node.tail or "")
        text = "\n".join(" ".join(line.split()) for line in tree.text_content().splitlines() if line.strip())
    else:
        require(row["type"].startswith("text/plain"), "unsupported original format")
        text = body.decode("utf8", "replace")
    return text.splitlines()


def compare(row, base):
    body = (base / row["filename"]).read_bytes()
    require(len(body) == row["size"] and sha256(body).hexdigest() == row["sha256"], "changed original")
    text = lines(row, body)
    for region in row["passages"]:
        start, end = region["lines"]
        require(0 < start <= end <= len(text), "passage outside source")
        excerpt = " ".join(" ".join(text[start - 1:end]).split())
        require(excerpt and sha256(excerpt.encode()).hexdigest() == region["sha256"], "passage mismatch")


def verify(base=None):
    raw = SOURCES.read_bytes()
    require(sha256(raw).hexdigest() == PIN, "ledger changed")
    book = json.loads(raw)
    rows = book["records"]
    require(len({x["id"] for x in rows}) == len({x["sha256"] for x in rows}) == len(rows), "duplicate")
    failures = []
    for row in rows:
        ident = row["id"]
        require(row["rights"] in book["rights"] and row["issuer"] and row["locator"], ident)
        require(urlparse(row["url"]).scheme == "https" and Path(row["filename"]).name == row["filename"], ident)
        require(row["supports"] and row["limits"] and row["dateBasis"] and row["passages"], ident)
        require(date.fromisoformat(row["knownBy"]) <= date.fromisoformat(row["retrieved"][:10])
                <= date.fromisoformat(book["through"]), ident)
        if base is not None:
            try:
                compare(row, base)
            except (ValueError, OSError, subprocess.SubprocessError) as err:
                failures.append((ident, str(err)))
    require(not failures, failures)
    return dict(sources=len(rows), passages=sum(len(x["passages"]) for x in rows),
                originalsChecked=len(rows) if base is not None else 0,
                availableByJanuary30=[x["id"] for x in rows if x["knownBy"] <= "2025-01-30"],
                addedThroughApril9=[x["id"] for x in rows if "2025-01-30" < x["knownBy"] <= "2025-04-09"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--originals", type=Path, help="directory of lawfully obtained unmodified response bodies")
    print(json.dumps(verify(cli.parse_args().originals), ensure_ascii=False, indent=2))
