"""Offline verification of the downstream study. Run directly with Python 3.12."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date, datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

from anchors import controls, missing_terms
from extract import read
from geography import AREA, compare, extract_columns, require
from revisions import version_day, version_metadata


HERE = Path(__file__).resolve().parent
CUTOFF = "2026-12-17"
FIELDS = set("id known period from to relationship status en zh limit limitZh source issuer url locator sha256 root".split())


def digest(raw):
    return sha256(raw).hexdigest()


def pairs(items):
    record = {}
    for key, value in items:
        require(key not in record, f"duplicate JSON field {key}")
        record[key] = value
    return record


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)


def calendar(s):
    require(type(s) is str and date.fromisoformat(s).isoformat() == s, f"invalid date {s}")
    return s


def stamp(s):
    value = datetime.fromisoformat(s)
    require(value.utcoffset() is not None and value.utcoffset().total_seconds() == 0, "expected UTC")
    return value


def fingerprint(s):
    return isinstance(s, str) and bool(re.fullmatch("[0-9a-f]{64}", s))


def catalog(blob):
    require(blob["cutoff"] == CUTOFF and blob["format"] == "downstream-receipts/1",
            "unsupported receipts")
    require(blob["extraction"] == "extract.py" and
            blob["extractionSha256"] == digest((HERE / "extract.py").read_bytes()),
            "changed HTML extraction")
    records, urls = {}, set()
    for d in blob["sourceRecords"]:
        key = d["id"]
        require(key not in records and re.fullmatch("DN-[A-Z0-9-]+", key)
                and d["file"] == key + ".html", "invalid or duplicate source")
        uri = urlsplit(d["url"])
        require(uri.scheme == "https" and uri.hostname and d["url"] not in urls, key + " URL")
        urls.add(d["url"])
        require(d["title"] and d["issuer"] and re.fullmatch("[A-Z0-9-]+", d["root"]),
                key + " attribution")
        require(fingerprint(d["sha256"]) and fingerprint(d["normalizedSha256"]) and d["bytes"] > 0,
                key + " digest or size")
        retrieved = stamp(d["retrieved"])
        require(calendar(d["known"]) <= retrieved.date().isoformat() <= CUTOFF, key + " dates")
        if "filing" in d:
            f = d["filing"]
            require(uri.hostname == "www.sec.gov" and uri.path.split("/")[-2] ==
                    f["accession"].replace("-", ""), key + " accession")
            require(f["exhibit"] == (f["primary"] != uri.path.split("/")[-1]), key + " document")
            require(f["index"].startswith("https://data.sec.gov/submissions/CIK")
                    and f["indexFile"] == Path(f["index"]).name
                    and re.fullmatch(r"CIK\d{10}(?:-submissions-\d{3})?\.json", f["indexFile"])
                    and fingerprint(f["indexSha256"]), key + " index")
            require(int(f["indexFile"][3:13]) == int(uri.path.split("/")[-3]), key + " issuer CIK")
            accepted = stamp(f["accepted"])
            require(accepted <= stamp(f["indexRetrieved"]) and accepted <= retrieved
                    and d["known"] == max(calendar(f["filed"]), accepted.date().isoformat()),
                    key + " acceptance clock")
        elif d["dateBasis"] == "undated, acquisition only":
            require(d["known"] == retrieved.date().isoformat(), key + " undated page")
        else:
            marker = d["dateBasis"]
            formats = ("%B %d, %Y", "%b %d, %Y", "%Y/%m/%d", "%d %B %Y", "%d %b %Y")
            for fmt in formats:
                try:
                    measured = datetime.strptime(marker, fmt).date().isoformat()
                except ValueError:
                    continue
                require(measured == d["printed"] and d["known"] ==
                        version_day(measured, d["versionMetadata"]), key + " release date")
                break
            else:
                raise ValueError("unrecognized release date format " + marker)
        records[key] = d
    return records


def validate_entries(rows, docs, windows):
    covered, keys = set(), set()
    for r in rows:
        key = r["id"]
        require(key not in keys and re.fullmatch("DN-[0-9]{3}", key), "duplicate observation")
        require(set(r) == FIELDS and all(type(x) is str and x and x.strip() == x for x in r.values()),
                key + " interchange")
        source = docs[r["source"]]
        require(all(r[k] == source[k] for k in ("known", "issuer", "url", "sha256", "root")),
                key + " source binding")
        require(r["status"] == "documented" and
                all(len(r[k]) <= 240 for k in ("en", "zh", "limit", "limitZh")) and
                all(re.search(r"[\u3400-\u9fff]", r[k]) for k in ("zh", "limitZh")), key + " text")
        require(key in windows and windows[key], key + " windows")
        for w in windows[key]:
            require(type(w["start"]) is int and type(w["stop"]) is int
                    and 0 <= w["start"] < w["stop"] and fingerprint(w["sha256"]),
                    key + " invalid window")
        keys.add(key)
        covered.add(source["id"])
    require(covered == set(docs) and keys == windows.keys() == controls().keys(), "incomplete bindings")


def source_text(d, raw):
    key = d["id"]
    require(len(raw) == d["bytes"] and digest(raw) == d["sha256"], key + " source bytes changed")
    text = read(raw)
    require(digest(text.encode()) == d["normalizedSha256"], key + " changed extraction")
    if "filing" not in d and d["dateBasis"] != "undated, acquisition only":
        require(d["dateBasis"] in text, key + " dateline absent")
        require(version_metadata(raw) == d["versionMetadata"], key + " publisher dates changed")
    return text


def verify_index(folder, f, pool):
    name = f["indexFile"]
    if name not in pool:
        raw = (folder / name).read_bytes()
        data = json.loads(raw)
        by_field = data["filings"]["recent"] if "filings" in data else data
        pool[name] = (digest(raw), by_field)
    got, by_field = pool[name]
    require(got == f["indexSha256"], name + " change to filing index")
    i = by_field["accessionNumber"].index(f["accession"])
    for column, field in (("form", "form"), ("filingDate", "filed"), ("reportDate", "periodEndOrEvent"),
                          ("acceptanceDateTime", "accepted"), ("primaryDocument", "primary")):
        require(by_field[column][i] == f[field], f["accession"] + " " + field)
    return by_field


def verify_windows(text, key, spans):
    snippets = []
    for w in spans:
        stop = w["stop"]
        piece = text[w["start"]:stop]
        require(stop <= len(text) and digest(piece.encode()) == w["sha256"],
                key + " passage changed")
        snippets.append(piece)
    missing = missing_terms(key, snippets)
    require(not missing, f"{key} missing terms {missing}")


def original_check(folder, rows, docs, windows, tables, check_indexes):
    pool = {}
    indexed = 0
    for name, source in docs.items():
        text = source_text(source, (folder / source["file"]).read_bytes())
        if check_indexes and "filing" in source:
            series = verify_index(folder, source["filing"], pool)
            indexed += 1
            if name.startswith("DN-NV-"):
                # An amendment in the observed index requires explicit rereading.
                same_period = source["filing"]["periodEndOrEvent"]
                amendments = [a for a, b, c in zip(series["form"], series["reportDate"],
                              series["filingDate"], strict=True) if b == same_period and
                              c <= CUTOFF and a in {"10-Q/A", "10-K/A"}]
                require(not amendments, f"{name} examine amendments before use")
        for r in rows:
            if r["source"] == name:
                verify_windows(text, r["id"], windows[r["id"]])
    require(extract_columns(folder, docs) == tables, "geographic table extraction changed")
    return {"bytes": sum(d["bytes"] for d in docs.values()), "sourceBodies": len(docs),
            "paragraphSpans": sum(len(p) for p in windows.values()),
            "locatorTerms": sum(len(t) for t in controls().values()), "geographicTables": len(tables),
            "indexBodies": len(pool), "filingIndexMatches": indexed}


def cross_check(docs, tables, results):
    """Read only the independently prepared finance and NVIDIA receipts and aggregates."""
    report = {}
    for lane, date_key in (("nv-finance", "known"), ("nvidia", "publicOn")):
        other = load(HERE.parent / lane / "sources.json")
        ref = {r["url"]: r for r in other["sources"]}
        links = {}
        for key, d in docs.items():
            if d["url"] not in ref:
                continue
            ext = ref[d["url"]]
            require(d["known"] == ext[date_key] and d["sha256"] == ext["sha256"]
                    and ext.get("root", d["root"]) == d["root"], lane + " mismatch " + key)
            links[key] = ext["id"]
        require(links, lane + " no overlap")
        report[lane] = links
    statements = {r["source"]: r for r in load(HERE.parent / "nv-finance/statements.json")}
    checks = {}
    for key, tab in tables.items():
        fact = statements[report["nv-finance"][tab["source"]]]
        require(fact["known"] == docs[tab["source"]]["known"] and fact["end"] == tab["ends"][0]
                and fact["USDm"]["revenue"][0] == tab["USDm"]["World"][0],
                key + " mismatch with independently extracted worldwide revenue")
        checks[key] = fact["USDm"]["revenue"][0]
    report["worldwideRevenueCrossCheckUSDm"] = checks
    earlier = load(HERE.parent / "nvidia/checkpoints.json")["calculations"]
    for field, label in (("q1-china-presentation", "26Q1"), ("h1-china-presentation", "26H1")):
        require(earlier[field]["unit"] == "USDm"
                and int(earlier[field]["value"]) == results[label]["changeUSDm"][2], field)
    report["independentChinaChangesUSDm"] = [results[k]["changeUSDm"][2] for k in ("26Q1", "26H1")]
    return report


def timing(rows):
    """Printed agreement or order dates. No assumption about use, awareness or access."""
    days = {
        "DN-068": "2023-02-22", "DN-070": "2023-04-10", "DN-075": "2023-12-10",
        "DN-073": "2025-05-08", "DN-095": "2023-07-30", "DN-098": "2024-05-16",
        "DN-103": "2026-03-30", "DN-104": "2026-08-07", "DN-105": "2026-12-11",
        "DN-069": "2025-09-09", "DN-072": "2025-09-23", "DN-074": "2025-09-25",
    }
    index = {r["id"]: r for r in rows}
    report = {}
    for key, start in days.items():
        r = index[key]
        end = r["known"]
        distance = (date.fromisoformat(end) - date.fromisoformat(start)).days
        require(distance >= 0, key + " publication precedes signature")
        report[key] = {"documentDay": start, "publicCopyDay": end, "elapsedDays": distance}
    return report


def context_check(aux, folder, cross):
    siblings = {}
    if cross:
        siblings = {r["id"]: r for r in load(HERE.parent / "nv-controls/ecosystem.json")}
    records = {}
    for item in aux:
        name = item["observation"]
        require(fingerprint(item["sha256"]) and fingerprint(item["otherSha256"])
                and fingerprint(item["passageSha256"]) and
                Path(item["file"]).name == item["file"], "invalid additional source")
        require(calendar(item["known"]) <= stamp(item["retrieved"]).date().isoformat() <= CUTOFF,
                "additional source dates")
        if folder:
            raw = (folder / item["file"]).read_bytes()
            require(len(raw) == item["bytes"] and digest(raw) == item["sha256"], name + " body")
            text = read(raw)[item["start"]:item["stop"]]
            require(digest(text.encode()) == item["passageSha256"] and
                    all(t in text for t in item["terms"]) and
                    all(t in raw.decode() for t in item["markers"]), name + " context")
        if cross:
            other = siblings[name]
            require(other["url"] == item["url"] and other["sha256"] == item["otherSha256"]
                    and other["known"] == item["known"], name + " sibling receipt changed")
        records[name] = {"sameRecordedBody": item["sha256"] == item["otherSha256"],
                         "primaryTested": bool(folder), "siblingMetadataTested": bool(cross)}
    return records


def manifest(docs, context):
    rows = {r["file"]: (r["sha256"], r["url"]) for r in context}
    for d in docs.values():
        rows[d["file"]] = (d["sha256"], d["url"])
        if "filing" in d:
            f = d["filing"]
            rows[f["indexFile"]] = (f["indexSha256"], f["index"])
    for name, (sha, url) in sorted(rows.items()):
        print(name, sha, url, sep="\t")


def run():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raw", type=Path, help="privately retained unmodified issuer files")
    p.add_argument("--indexes", action="store_true", help="require original dated SEC index bodies as well")
    p.add_argument("--cross", action="store_true", help="also compare with the two sibling studies")
    p.add_argument("--manifest", action="store_true", help="print tab-separated file, SHA-256 and URL")
    p.add_argument("--at", help="restrict the comparative report to known operands at this day")
    args = p.parse_args()
    if args.indexes and not args.raw:
        p.error("--indexes requires --raw")
    if args.at and (args.cross or args.raw or args.manifest):
        p.error("use --at for dated comparisons separately from the full audit")
    blob = load(HERE / "sources.json")
    docs = catalog(blob)
    context = load(HERE / "context.json")["context"]
    if args.manifest:
        manifest(docs, context)
        return
    day = calendar(args.at or CUTOFF)
    require(day <= CUTOFF, "after study cutoff")
    tables = load(HERE / "tables.json")
    results = compare(tables, docs, through=day)
    if args.at:
        print(json.dumps({"asOf": day, "areas": AREA, "comparisons": results}, indent=2))
        return
    rows = load(HERE / "ecosystem.json")
    validate_entries(rows, docs, blob["passages"])
    report = {
        "cutoff": day, "areas": AREA, "observations": len(rows), "sources": len(docs),
        "issuers": len({d["issuer"] for d in docs.values()}),
        "origins": len({d["root"] for d in docs.values()}),
        "versionAfterDateline": {d["id"]: [d["printed"], d["known"]] for d in docs.values()
                                 if d.get("printed", d["known"]) != d["known"]},
        "types": dict(Counter(d["kind"] for d in docs.values())),
        "files": {f: digest((HERE / f).read_bytes()) for f in (
            "ecosystem.json", "sources.json", "tables.json", "context.json", "anchors.py", "extract.py",
            "geography.py", "revisions.py", "checks.py", "verify.py")},
        "raw": original_check(args.raw, rows, docs, blob["passages"], tables, args.indexes)
               if args.raw else None,
        "crossCheck": cross_check(docs, tables, results) if args.cross else None,
        "supplementary": context_check(context, args.raw, args.cross),
        "contractToDisclosure": timing(rows),
        "comparisons": results,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        run()
    except (KeyError, ValueError, OSError) as exc:
        sys.exit(f"Review required: {exc}")
