"""Compare exact e-Gov source bytes and selected Act 138 paragraphs independently."""

import argparse
import hashlib
import json
from pathlib import Path
import unicodedata


LAW_ID = "345AC0000000138"
PROVISIONS = {
    "2": ("1", "2", "6"), "5": ("1",), "8": ("1", "2"), "9": ("1", "2"),
    "23": ("1",), "28": ("1",),
}
DEPENDENCIES = {
    "2": ("jp.wpca.art5.new-installation-notice", "jp.wpca.art9.installation-wait"),
    "5": ("jp.wpca.art5.new-installation-notice", "jp.wpca.art9.installation-wait"),
    "8": ("jp.wpca.art9.installation-wait",),
    "9": ("jp.wpca.art9.installation-wait",),
    "23": ("jp.wpca.art5.new-installation-notice", "jp.wpca.art9.installation-wait"),
    "28": ("jp.wpca.art5.new-installation-notice", "jp.wpca.art9.installation-wait"),
}


def _nodes(node, tag):
    if not isinstance(node, dict):
        return
    if node["tag"] == tag:
        yield node
    for child in node.get("children", []):
        yield from _nodes(child, tag)


def _prose(node):
    if isinstance(node, str):
        return node
    if node["tag"] in ("Rt", "ParagraphNum"):
        return ""
    return "".join(map(_prose, node.get("children", [])))


def _hash(value):
    return hashlib.sha256(value).hexdigest()


def snapshot(raw):
    """Read an identified edition and reject missing or duplicate target paragraphs."""
    data = json.loads(raw)
    if data["law_info"]["law_id"] != LAW_ID:
        raise ValueError("Expected e-Gov Water Pollution Control Act 138/1970")
    main, = _nodes(data["law_full_text"], "MainProvision")
    articles = {}
    for article in _nodes(main, "Article"):
        article_number = article["attr"]["Num"]
        if article_number not in PROVISIONS:
            continue
        for paragraph in _nodes(article, "Paragraph"):
            paragraph_number = paragraph["attr"]["Num"]
            if paragraph_number not in PROVISIONS[article_number]:
                continue
            provision = f"{article_number}.{paragraph_number}"
            if provision in articles:
                raise ValueError(f"Duplicate paragraph {provision}")
            normalized = " ".join(unicodedata.normalize("NFC", _prose(paragraph)).split())
            if not normalized:
                raise ValueError(f"Empty paragraph {provision}")
            articles[provision] = _hash(normalized.encode("utf-8"))
    missing = {f"{article}.{paragraph}" for article, rows in PROVISIONS.items() for paragraph in rows} - set(articles)
    if missing:
        raise ValueError(f"Unresolved missing paragraphs: {', '.join(sorted(missing))}")
    revision = data["revision_info"]
    return {
        "rawSha256": _hash(raw),
        "revisionId": revision["law_revision_id"],
        "editionEffectiveFrom": revision["amendment_enforcement_date"],
        "provisionSha256": articles,
    }


def compare(before, after):
    """Do not infer changed modeled requirements from changed page bytes alone."""
    changed = [p for p in before["provisionSha256"] if before["provisionSha256"][p] != after["provisionSha256"][p]]
    raw_changed = before["rawSha256"] != after["rawSha256"]
    potential = sorted({rule for p in changed for rule in DEPENDENCIES[p.split(".")[0]]})
    return {
        "classification": "provision-change" if changed else "page-only-change" if raw_changed else "no-detected-change",
        "rawBytesChanged": raw_changed,
        "changedSelectedProvisions": changed,
        "requiresReassessmentReview": potential,
        "before": before,
        "after": after,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path, nargs="?")
    args = parser.parse_args()
    first = snapshot(args.before.read_bytes())
    result = compare(first, snapshot(args.after.read_bytes())) if args.after else first
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
