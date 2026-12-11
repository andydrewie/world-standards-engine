"""Retrieve optional primary snapshots and fingerprint selected Chinese provisions."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.request import Request, urlopen

from lxml import html


HERE = Path(__file__).resolve().parent
ARTICLE = re.compile(r"^第\s*(\d+(?:-\d+)?)\s*條\s*$", re.MULTILINE)


def digest(raw):
    return sha256(raw).hexdigest()


def normalize(text):
    return re.sub(r"\s+", "", unicodedata.normalize("NFC", text))


def fsc_articles(tree):
    body = tree.xpath('//*[contains(@id,"tdLawContent") or contains(@id,"divLawContent08")]')
    if len(body) != 1:
        raise ValueError("Expected one FSC operative text container")
    content = body[0].text_content()
    hits = list(ARTICLE.finditer(content))
    return {
        match.group(1): content[match.end(): hits[i + 1].start() if i + 1 < len(hits) else len(content)]
        for i, match in enumerate(hits)
    } or {"order": content}


def twse_articles(tree):
    entries = {}
    for row in tree.xpath('//tr[td[2]/pre]'):
        cell = row.xpath('./td')
        match = ARTICLE.fullmatch(cell[0].text_content().strip())
        point = cell[0].text_content().strip()
        if not match and not re.fullmatch(r"\d+", point):
            continue
        entries[match.group(1) if match else point] = cell[1].xpath('./pre')[0].text_content()
    return entries


def moj_article(tree):
    container = tree.xpath('//div[contains(concat(" ", normalize-space(@class), " "), " law-reg-content ")]')
    if len(container) != 1:
        raise ValueError("Expected one MOJ provision container")
    name = container[0].xpath('.//div[contains(concat(" ", normalize-space(@class), " "), " col-no ")]')
    body = container[0].xpath('.//div[contains(concat(" ", normalize-space(@class), " "), " law-article ")]')
    if len(name) != 1 or len(body) != 1:
        raise ValueError("Expected one MOJ article")
    match = ARTICLE.fullmatch(name[0].text_content().strip())
    if not match:
        raise ValueError("Expected MOJ article number")
    return {match.group(1): body[0].text_content()}


PARSERS = {"fsc": fsc_articles, "twse": twse_articles, "moj-article": moj_article}


def inspect(raw, entry):
    observed = {"rawSha256": digest(raw), "bytes": len(raw)}
    if entry.get("parser"):
        parsed = PARSERS[entry["parser"]](html.fromstring(raw.decode("utf-8")))
        observed["provisionSha256"] = {}
        for key in entry["provisions"]:
            if key not in parsed or not normalize(parsed[key]):
                raise ValueError(f"Missing expected provision {key!r} in {entry['file']}")
            observed["provisionSha256"][key] = digest(normalize(parsed[key]).encode("utf-8"))
        for key in entry.get("absentProvisions", []):
            content = normalize(parsed.get(key, ""))
            observed["provisionSha256"][key] = digest(content.encode("utf-8")) if content else None
    return observed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--fetch", action="store_true", help="Download public official URLs to the chosen untracked directory")
    args = parser.parse_args()
    manifest = json.loads((HERE / "acquisition.json").read_text(encoding="utf-8"))
    if args.fetch:
        args.directory.mkdir(parents=True, exist_ok=True)
    result = {}
    sets_changed = False
    for entry in manifest["artifacts"]:
        path = args.directory / entry["file"]
        if args.fetch:
            request = Request(entry["url"], headers={"User-Agent": "World Standards Engine primary source research"})
            with urlopen(request, timeout=30) as response:
                path.write_bytes(response.read())
        current = inspect(path.read_bytes(), entry)
        field = "provisionSha256"
        changed = current.get(field, {}) != entry.get(field, {})
        sets_changed |= changed
        result[entry["file"]] = {
            **current,
            "pageBytesMatch": current["rawSha256"] == entry["rawSha256"],
            "selectedProvisionsMatch": not changed if entry.get("parser") else None,
        }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if sets_changed else 0


if __name__ == "__main__":
    sys.exit(main())
