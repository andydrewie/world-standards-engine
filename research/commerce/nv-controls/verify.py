"""Audit the control timeline and optionally replay authorized originals offline."""
from argparse import ArgumentParser
from datetime import date, datetime, timezone
from hashlib import sha1, sha256
from pathlib import Path
import json
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CUTOFF = date.fromisoformat('2026-12-17')


def require(ok, why):
    if not ok:
        raise ValueError(why)


def digest(raw):
    return sha256(raw).hexdigest()


def project(body, mode):
    if mode == "pdf-physical":
        pages = subprocess.run(
            ["pdftotext", "-layout", "-enc", "UTF-8", "-", "-"], input=body,
            capture_output=True, check=True, timeout=45
        ).stdout.decode("utf-8").split("\f")
        require(pages[-1] == "", "missing final physical page terminator")
        # The empty page slots are part of the locator. Never remove them.
        return [" ".join(page.split()) for page in pages[:-1]]
    if mode == "text-line":
        return body.decode("utf-8").splitlines()
    require(mode == "html-block", "unknown text projection")
    from lxml import html

    doc = html.fromstring(body, parser=html.HTMLParser(encoding="utf-8"))
    for el in doc.xpath('//script|//style|//head|//*[local-name()="ix:header"]'):
        el.drop_tree()
    result = []
    for el in doc.xpath("//div|//tr|//p|//h1|//h2|//h3|//h4|//li|//h5|//title|//section|//body"):
        if el.tag in ("div", "li", "section", "body") and el.xpath(".//div|.//p|.//tr|.//section"):
            continue
        if el.tag != "tr" and el.xpath("ancestor::tr"):
            continue
        block = " ".join(el.text_content().split())
        if block:
            result.append(block)
    return result


def scan_hash(raw, page):
    # Hash the public rendered page, independent of OCR. No attempt to recover redactions.
    pixels = subprocess.run([
        "pdftoppm", "-gray", "-singlefile", "-r", "180",
        "-f", str(page), "-l", str(page), "-"
    ], input=raw, capture_output=True, check=True, timeout=30).stdout
    require(pixels.startswith(b"P5"), "expected binary PGM page")
    return digest(pixels)


def anchor_parts(loc, extent):
    numbers = tuple(map(int, loc.split("-")))
    require(len(numbers) == 2 and 1 <= numbers[0] <= numbers[1] <= extent, "locator outside document")
    return numbers


def fingerprint(doc, raw):
    require(len(raw) == doc["bytes"] and digest(raw) == doc["sha256"],
            f'{doc["id"]}: unrecognized body. Keep new edition separate for manual review')
    mode = doc["projection"]
    if mode == "scan-pgm":
        info = subprocess.run(["pdfinfo", "-"], input=raw, capture_output=True,
                              check=True, timeout=30).stdout.decode("utf-8")
        extent = int(re.search(r"(?m)^Pages:\s+(\d+)", info).group(1))
        units = {}
    else:
        units = project(raw, mode)
        extent = len(units)
    spans = {}
    for loc in doc["anchors"]:
        i, j = anchor_parts(loc, extent)
        if mode == "scan-pgm":
            for page in range(i, j + 1):
                if page not in units:
                    units[page] = scan_hash(raw, page)
            result = [units[page] for page in range(i, j + 1)]
        else:
            result = units[i-1:j]
            require(any(result), "no text at locator, check physical page visually")
        spans[loc] = digest("\n".join(result).encode("utf-8"))
    return extent, spans


def release_receipt(obj, start, end):
    """Pin an API projection. Omit download counters and author profiles."""
    fields = ("id", "url", "html_url", "tag_name", "published_at", "updated_at",
              "draft", "prerelease", "name")
    result = {key: obj[key] for key in fields}
    result['bodySha256'] = digest(obj["body"].encode("utf-8"))
    subset = json.dumps(result, ensure_ascii=False, sort_keys=True,
                        separators=(",", ":")).encode("utf-8")
    result["fieldsSha256"] = digest(subset)
    lines = obj["body"].splitlines()
    require(1 <= start <= end <= len(lines), "release lines missing")
    result["bodySpan"] = [start, end, digest("\n".join(lines[start-1:end]).encode("utf-8"))]
    return result


def product_mentions(units):
    """Count text occurrences in each projected unit. This is a bounded name search."""
    pattern = re.compile(r"(?<!\w)H[ -]?20\b", re.IGNORECASE)
    return [[number, len(matches)] for number, text in enumerate(units, 1)
            if (matches := pattern.findall(text))]


def read(name):
    return json.loads((HERE / (name + ".json")).read_text(encoding="utf-8"))


def stamp(text):
    parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    require(parsed.tzinfo == timezone.utc and parsed.date() <= CUTOFF, "UTC cutoff")
    return parsed


def is_hash(text):
    return isinstance(text, str) and bool(re.fullmatch("[a-f0-9]{64}", text))


def keyed(records):
    result = {}
    for row in records:
        key = row["id"]
        require(key not in result, f"duplicate {key}")
        result[key] = row
    return result


def validated():
    sources = keyed(read("sources"))
    events = keyed(read("timeline"))
    graph = keyed(read("ecosystem"))
    releases = read("releases")
    require(events and graph and sources and releases["records"], "empty input")
    for key, doc in sources.items():
        require(re.fullmatch(r"CT-[A-Za-z0-9]+", key), key)
        require(all(doc[f].startswith("https://") for f in ("url", "resolved")), key)
        require(is_hash(doc["sha256"]) and doc["bytes"] > 0, key)
        known = date.fromisoformat(doc["known"])
        require(known <= stamp(doc["observed"]).date(), "observation before public date")
        for field in ("publishedAt", "modifiedAt"):
            if field in doc:
                require(stamp(doc[field]).date() <= known, "retrojected edition")
        if "release" in doc:
            entry = keyed(releases["records"])[doc["release"]]
            require(doc["publishedAt"] == entry["published_at"] and doc["tag"] == entry["tag_name"],
                    "wrong release association")
            require(stamp(doc["committedAt"]) <= stamp(doc["publishedAt"]), "later commit")
            require(re.fullmatch("[0-9a-f]{40}", doc["commit"]) and doc["commit"] in doc["url"]
                    and doc["commit"] in doc["urlApi"], "unpinned project source")
        if "headerObservationUtc" in doc:
            stamp(doc["headerObservationUtc"])
        meta = doc.get("publisherMetadata", {})
        for field in ("article:modified_time", "updated_at"):
            if field in meta and not doc.get("use", "").startswith("Historical publication event"):
                require(date.fromisoformat(meta[field][:10]) <= known, "check revision date")
        if "publicDateSource" in doc:
            anchor = sources[doc["publicDateSource"]]
            require(anchor["known"] == doc["known"] and key != anchor["id"], "date support")
        require(doc["projection"] in ("pdf-physical", "html-block", "scan-pgm", "text-line"), key)
        require(doc["anchors"] and doc["extent"] > 0, key)
        for loc, match in doc["anchors"].items():
            anchor_parts(loc, doc["extent"])
            require(is_hash(match), key)
        if "scanFor" in doc:
            require(doc["scanFor"] == "H20" and f'1-{doc["extent"]}' in doc["anchors"], key)
            require(all(1 <= i <= doc["extent"] and n > 0 for i, n in doc["productMentions"]), key)

    used = set()
    for rows in (events, graph):
        require(list(rows) == sorted(rows, key=lambda k: (rows[k]["known"], k)), "date ordering")
    for key, ev in events.items():
        require(re.fullmatch(r"CT-X?[0-9]{3}", key), key)
        require(ev["known"] == sources[ev["source"]]["known"] and ev["references"], key)
        for ref in ev["references"]:
            doc = sources[ref["source"]]
            require(ref["locator"] and doc["known"] <= ev["known"], key)
            require(ref["anchors"] and set(ref["anchors"]) <= set(doc["anchors"]), key)
            used.add(doc["id"])
        require(ev["references"][0]["source"] == ev["source"], key)
    require(used | {k for k, d in sources.items() if "scanFor" in d} == set(sources),
            "unused receipt")
    require(set(graph) == {k for k in events if not k.startswith("CT-X")}, "missing graph edge")
    for key, row in graph.items():
        ev = events[key]
        doc = sources[ev["source"]]
        require(all(isinstance(v, str) and v.strip() for v in row.values()), key)
        require(all(row[f] == doc[f] for f in ("url", "sha256", "issuer", "known")), key)
        require(all(row[f] == ev[f] for f in ("source", "period", "status", "limit")), key)
        require(row["en"] == ev["claim"] and row["locator"] == ev["references"][0]["locator"], key)
        require(all(len(row[f]) <= 240 for f in ("en", "zh", "limit", "limitZh")), key)
        require(row["status"] in ("documented", "allegation", "unknown"), key)
    when = stamp(releases["observedByUtc"])
    for idx, rec in keyed(releases["records"]).items():
        require(rec["url"].endswith("/releases/" + str(idx)), "release id")
        require(not rec["draft"] and stamp(rec["published_at"]) <= stamp(rec["updated_at"]) <= when, idx)
        fields = {k:v for k, v in rec.items() if k not in ("bodySpan", "fieldsSha256")}
        compact = json.dumps(fields, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        a, z, body_hash = rec["bodySpan"]
        require(1 <= a <= z and is_hash(body_hash) and is_hash(rec["bodySha256"]), idx)
        require(digest(compact) == rec["fieldsSha256"], "release metadata mismatch")
    return sources, events, graph, releases["records"]


def replay(doc, stream):
    body = stream.read(doc["bytes"] + 1)
    extent, spans = fingerprint(doc, body)
    require((extent, spans) == (doc["extent"], doc["anchors"]), doc["id"] + " projection differs")
    if "gitBlob" in doc:
        # Compare the public Git object identifier in addition to the full SHA-256.
        oid = sha1(f"blob {len(body)}\0".encode() + body, usedforsecurity=False)
        require(oid.hexdigest() == doc["gitBlob"], "different Git object")
    if "publisherMetadata" in doc:
        from lxml import html

        attributes = html.fromstring(body).xpath("//meta[@content]")
        values = {el.get("property", el.get("name")):el.get("content") for el in attributes}
        require(all(values.get(k) == v for k,v in doc["publisherMetadata"].items()), "date tags")
    if "scanFor" in doc:
        observed = product_mentions(project(body, doc["projection"]))
        require(observed == doc["productMentions"], "name scan differs")


def day_metrics(ev):
    # Calendar differences only. No compliance or prediction result.
    public = lambda key: date.fromisoformat(ev[key]["known"])
    def gap(source, key, field):
        return (date.fromisoformat(ev[key][field]) - public(source)).days
    return {
        "publicH20RequestToNotice":gap("CT-037", "CT-009", "issuerNotice"),
        "publicH20RequestToFiling":gap("CT-037", "CT-009", "known"),
        "publicH20RequestToReportDue":gap("CT-037", "CT-038", "reportDue"),
        "announcementToRemoteRule":gap("CT-X040", "CT-019", "effective"),
        "filingDelays":{k:-gap(k, k, "issuerNotice") for k in ("CT-001", "CT-004", "CT-009")},
        "interviewDelays":{k:-gap(k, k, "interview") for k in ("CT-026", "CT-028")}
    }


def audit():
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--file", nargs=2, metavar=("ID", "PATH"),
                      help="one exact source body, use - for stdin")
    mode.add_argument("--directory", type=Path, help="all original bodies as A22.raw, etc.")
    mode.add_argument("--release", nargs=2, metavar=("ID", "PATH"),
                      help="one public release API JSON object, use - for stdin")
    parser.add_argument("--as-of", type=date.fromisoformat,
                        help="only list known timeline IDs through day end")
    args = parser.parse_args()
    docs, rows, edges, releases = validated()
    if args.as_of:
        require(args.as_of <= CUTOFF, "beyond cutoff")
        require(not any((args.file, args.directory, args.release)), "as-of is a separate view")
        return {"through":args.as_of.isoformat(),
                "visible":[k for k, row in rows.items() if date.fromisoformat(row["known"]) <= args.as_of]}
    checked = 0
    gh_checked = 0
    if args.directory:
        for key, doc in docs.items():
            with (args.directory / (key[3:] + ".raw")).open("rb") as stream:
                replay(doc, stream)
                checked += 1
    elif args.file:
        key, path = args.file
        if path == "-":
            replay(docs[key], sys.stdin.buffer)
        else:
            with Path(path).open("rb") as stream:
                replay(docs[key], stream)
        checked = 1
    elif args.release:
        idx, path = args.release
        rec = keyed(releases)[int(idx)]
        if path == "-":
            raw = sys.stdin.buffer.read(4_000_001)
        else:
            with Path(path).open("rb") as stream:
                raw = stream.read(4_000_001)
        require(len(raw) <= 4_000_000, "use one release object")
        require(release_receipt(json.loads(raw), *rec["bodySpan"][:2]) == rec, "release differs")
        gh_checked = 1
    scans = {key:doc["productMentions"] for key, doc in docs.items() if "scanFor" in doc}
    return {"catalog":len(docs), "selectedSpans":sum(len(s["anchors"]) for s in docs.values()),
            "timelineRows":len(rows), "mapRows":len(edges),
            "nameScanDocuments":len(scans), "nameHits":{k:v for k,v in scans.items() if v},
            "releaseRecords":len(releases), "days":day_metrics(rows),
            "originalBodiesReplayedThisRun":checked, "releaseProjectionsReplayedThisRun":gh_checked}


if __name__ == "__main__":
    try:
        print(json.dumps(audit(), ensure_ascii=False, indent=2))
    except (OSError, ImportError, KeyError, TypeError, ValueError, subprocess.SubprocessError) as exc:
        raise SystemExit(f"Check failed. {exc}") from exc
