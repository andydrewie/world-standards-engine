"""Optional offline comparison against one independently obtained, authorized original."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
import history


def project(body, mode):
    if mode == "json-body":
        return [" ".join(body.decode("utf-8").splitlines())]
    if mode == "pdf-page":
        result = subprocess.run(["pdftotext", "-layout", "-", "-"], input=body,
                                capture_output=True, timeout=30, check=True)
        return [" ".join(page.split()) for page in result.stdout.decode("utf-8").split("\f")
                if page.strip()]
    history.require(mode == "html-block", "unknown projection")
    from lxml import html

    doc = html.fromstring(body, parser=html.HTMLParser(encoding="utf-8"))
    for elem in doc.xpath('//script|//style|//head|//*[local-name()="ix:header"]'):
        elem.drop_tree()
    result = []
    for el in doc.xpath("//div|//tr|//p|//h1|//h2|//h3|//h4|//li|//h5|//title|//section|//body"):
        if el.tag in ("div", "li", "section", "body") and el.xpath(".//div|.//p|.//tr|.//section"):
            continue
        if el.tag != "tr" and el.xpath("ancestor::tr"):
            continue
        text = " ".join(el.text_content().split())
        if text:
            result.append(text)
    return result


def verify(body, source, spec):
    # Reject an unrecognized input before invoking any document processor.
    history.require(len(body) == source["bytes"] and hashlib.sha256(body).hexdigest() == source["sha256"],
                    "body differs from the chosen receipt. Preserve both versions for separate review")
    text = project(body, spec["mode"])
    for start, end, expected in spec["spans"]:
        history.require(1 <= start <= end <= len(text), "text units missing")
        actual = hashlib.sha256("\n".join(text[start - 1:end]).encode("utf-8")).hexdigest()
        history.require(actual == expected, "text projection differs. Check processor and locator")
    return {"source": source["id"], "body": "match", "matchedSpans": len(spec["spans"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="ID from sources.json, for example B25")
    parser.add_argument("path", help="local original body file, or - for standard input")
    args = parser.parse_args()
    try:
        _, sources = history.evidence()
        source = sources[args.source]
        spec = history.load_file("anchors.json")["documents"][args.source]
        if args.path == "-":
            body = sys.stdin.buffer.read(source["bytes"] + 1)
        else:
            with Path(args.path).open("rb") as stream:
                body = stream.read(source["bytes"] + 1)
        print(json.dumps(verify(body, source, spec)))
    except (OSError, KeyError, ValueError, ImportError, subprocess.SubprocessError) as exc:
        parser.error(f"no evidence match ({exc})")


if __name__ == "__main__":
    main()
