"""Check the evidence basis of the equipment policy against two NIST OSCAL catalogs.

Only --latest makes requests. Neither command sends local decision data to NIST or GitHub.
A change flags the affected checks for review. It never edits a policy or its saved decisions.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from urllib.request import Request, urlopen

from .decision import POLICY, reopen
from .records import ROOT, canonical, decode_json, digest, index_unique, load

BASE = ROOT / "research/decision"
TAG = "v1.6.0"
API = "https://api.github.com/repos/usnistgov/oscal-content/releases/latest"
ORIGIN = "https://raw.githubusercontent.com/usnistgov/oscal-content/"
MAX_SIZE = 20_000_000
SOURCE = index_unique(load(BASE/"acceptance-sources.json")["currentSources"], "current source")
MAPPING = {
    "nist-53-r5-oscal": {"cm-3.2": ("cm-3.2_smt", "isolate"), "cm-4.1": ("cm-4.1_smt", "isolate")},
    "nist-csf-20-oscal": {"ID.RA-09": ("ID.RA-09_statement", "integrity")},
}


def walk(obj):
    for child in obj.get("groups", []) + obj.get("controls", []):
        yield child
        yield from walk(child)


def extract(name, raw):
    catalog = decode_json(raw)["catalog"]
    entries = index_unique([c for c in walk(catalog) if c["id"] in MAPPING[name]], "OSCAL control")
    controls = {}
    for code, (part, check) in MAPPING[name].items():
        control = entries[code]
        matches = [p for p in control["parts"] if p.get("id") == part and p["name"] == "statement"]
        if len(matches) != 1 or not isinstance(matches[0].get("prose"), str) or not matches[0]["prose"].strip():
            raise ValueError("Statement missing or ambiguous")
        controls[code] = dict(check=check, statement=part, textSha256=digest(matches[0]["prose"].encode()),
                              controlSha256=digest(canonical(control)))
    return dict(fileSha256=digest(raw), version=catalog["metadata"]["version"], controls=controls)


def inspect(name, raw, baseline):
    old = baseline[name]
    if old["fileSha256"] != SOURCE[name]["sha256"]:
        raise ValueError("Invalid reference")
    new = extract(name, raw)
    changes = {}
    for key, current in new["controls"].items():
        prior = old["controls"][key]
        if prior["textSha256"] != current["textSha256"]:
            changes[key] = "statement-changed"
        elif prior["controlSha256"] != current["controlSha256"]:
            changes[key] = "control-context-changed"
        else:
            changes[key] = "same-control"
    return dict(**new, comparison=changes, matchesPinnedFile=new["fileSha256"] == old["fileSha256"])


def fetch(url):
    with urlopen(Request(url, headers={"User-Agent":"WSE-public-catalog-check/1"}), timeout=30) as response:
        if response.geturl() != url:
            raise ValueError("Unexpected publisher redirect")
        data = response.read(MAX_SIZE + 1)
    if len(data) > MAX_SIZE:
        raise ValueError("Oversize catalog")
    return data


def source_url(name, tag):
    url = SOURCE[name]["url"]
    if not url.startswith(ORIGIN+TAG+"/") or not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise ValueError("Unknown release identifier")
    return url.replace(ORIGIN+TAG+"/", ORIGIN+tag+"/", 1)


def analyze(reader, baseline):
    findings = {}
    revisit = set()
    for name, items in MAPPING.items():
        try:
            row = inspect(name, reader(name), baseline)
        except (KeyError, ValueError, TypeError, AttributeError, OSError, RecursionError, IndexError):
            row = dict(matchesPinnedFile=False, error="unavailable-or-invalid")
        findings[name] = row
        if not row["matchesPinnedFile"]:
            revisit.update(check for _,check in items.values())
    return dict(referenceTag=TAG, catalogs=findings, reviewChecks=sorted(revisit),
                status="review-source" if revisit else "matches-reviewed-files",
                scope="Equipment references from 2024-02-26. Recovery is a separate WSE precaution.",
                limit="Byte comparison only. Confirm authority, amendments, adoption and effective dates.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--directory", type=Path, help="Two local files named by source ID with .json suffix")
    mode.add_argument("--latest", action="store_true", help="Fetch the latest published NIST OSCAL release")
    cli.add_argument("--review", type=Path, help="Link affected checks to a saved equipment review")
    args = cli.parse_args()
    baseline = load(BASE/"control-pins.json")
    meta = {}
    if args.latest:
        try:
            release = decode_json(fetch(API))
            tag = release["tag_name"]
            if release["draft"] or release["prerelease"]:
                raise ValueError()
            urls = {k:source_url(k, tag) for k in MAPPING}
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            cli.error("Cannot establish the latest NIST release. Check both references before relying on the policy.")
        meta = dict(tag=tag, published=release.get("published_at"), urls=urls,
                    observed=datetime.now(timezone.utc).isoformat())
        result = analyze(lambda k:fetch(urls[k]), baseline)
    else:
        result = analyze(lambda k:(args.directory/f"{k}.json").read_bytes(), baseline)
    if args.review:
        packet = load(args.review)
        current = reopen(packet)["results"][-1]
        d = packet["history"][-1]["draft"]
        if d["profile"] != "equipment" or current["editionFrom"] != "2024-02-26":
            cli.error("This mapping covers the equipment reference set beginning 2024-02-26 only.")
        meta.update(review=current["digest"], assessedAsOf=d["cutoff"],
                    affected=[c for c in current["checks"] if c["id"] in result["reviewChecks"]])
    print(json.dumps(dict(policy=POLICY["version"], **meta, **result),ensure_ascii=False,indent=2))
    if result["reviewChecks"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
