"""Local reference integrity and optional comparison with a single official response.

No HTTP client, updates, list downloads or transaction processing. See README.md.
"""

from __future__ import annotations

import argparse
from datetime import date, datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from anchors import fingerprint

ROOT = Path(__file__).resolve().parent
SHA = re.compile("[0-9a-f]{64}")


def require(value, label):
    if not value:
        raise ValueError(label)


def date_field(value):
    require(date.fromisoformat(value).isoformat() == value, "noncanonical date")


def check_register():
    register = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
    catalog = json.loads((ROOT / "interpretations.json").read_text(encoding="utf-8"))
    records = {}
    count = prefixes = pins = 0
    for source in register["sources"]:
        key = source["id"]
        require(key not in records and key, "missing or duplicate source")
        records[key] = source
        for field in ("authority", "version", "title", "kind", "locator", "scope", "editions"):
            require(source[field], key + " missing " + field)
        require(source["original"].startswith("https://"), key + " URL")
        for field in ("publication", "effective"):
            if source[field] is not None:
                date_field(source[field])
        seen = set()
        for entry in source["editions"]:
            edition = entry["asOf"]
            require(edition not in seen, key + " duplicate edition")
            seen.add(edition)
            if edition is not None:
                date_field(edition)
            stamp = datetime.fromisoformat(entry["observed"])
            require(stamp.tzinfo == timezone.utc and stamp.date().isoformat() == register["observedOn"],
                    key + " retrieval date")
            require(entry["url"].startswith("https://") and entry["httpStatus"] == 200, key + " receipt")
            require(0 < entry["bytes"] <= 2_000_000 and SHA.fullmatch(entry["sha256"]), key + " digest")
            require(entry["extent"] in {"response", "prefix"}, key + " digest extent")
            count += 1
            prefixes += entry["extent"] == "prefix"
            if "selection" in entry:
                rows = entry["selection"]
                require(SHA.fullmatch(rows["sha256"]) and rows["rows"] > 0 and edition,
                        key + " XML selection")
                pins += 1
    profiles = catalog["profileCheckpoints"]
    for step in profiles:
        date_field(step)
    require(profiles == sorted(set(profiles)), "profile chronology")
    rules = set()
    for rule in catalog["requirements"]:
        key = rule["id"]
        require(key not in rules and key, "missing or duplicate rule")
        rules.add(key)
        for field in ("applies", "authority", "interpretation", "exceptionsAndLimits", "evidence",
                      "owner", "review", "inputs", "sourceIds"):
            require(rule[field], key + " missing " + field)
        require(set(rule["sourceIds"]) <= records.keys(), key + " dangling source")
    license_check = catalog["commonLicenseTest"]
    require(set(license_check["authority"]) <= records.keys(), "dangling license source")
    require(set(license_check["appliesTo"]) <= rules, "dangling license rule")
    return records, {"sources": len(records), "receipts": count, "prefixes": prefixes,
                     "xmlSelections": pins, "findingTypes": len(rules)}


def compare(key, entry, stream):
    extent = entry["bytes"]
    payload = stream.read(extent + int(entry["extent"] == "response"))
    require(len(payload) == extent, key + " byte count differs")
    require(sha256(payload).hexdigest() == entry["sha256"], key + " response digest differs")
    if "selection" in entry:
        require(fingerprint(key, payload) == entry["selection"], key + " XML selection differs")
    return {"source": key, "asOf": entry["asOf"], "verifiedExtent": entry["extent"],
            "verifiedBytes": len(payload), "xmlSelection": entry.get("selection")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stdin", metavar="ID", help="check publisher bytes, already decompressed")
    parser.add_argument("--edition", metavar="YYYY-MM-DD", help="requested eCFR date")
    args = parser.parse_args()
    try:
        records, result = check_register()
        if args.stdin:
            matches = [e for e in records[args.stdin]["editions"] if e["asOf"] == args.edition]
            require(len(matches) == 1, "supply one recorded edition matching the source")
            result = compare(args.stdin, matches[0], sys.stdin.buffer)
        elif args.edition:
            parser.error("--edition requires --stdin")
    except (KeyError, ValueError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
