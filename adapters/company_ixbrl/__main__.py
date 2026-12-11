"""Acquire publisher bytes explicitly, validate offline, or replay a public fact extract."""

import argparse
import json
from pathlib import Path
import sys
import tempfile
import time
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from . import (
    ARTIFACTS, COMPANY_ENTRIES, PLUGIN_FILES, artifact_path, cache_directory,
    matches_pin, read_snapshot, validate_report,
)

USER_AGENT = "World Standards Engine reproducible research https://github.com/andydrewie/world-standards-engine"
DOWNLOAD_HOSTS = frozenset(
    urlsplit(record.get("downloadUrl", record["url"])).hostname
    for record in [*ARTIFACTS.values(), *PLUGIN_FILES]
)


def _fetch(record, destination):
    if destination.is_file():
        with destination.open("rb") as handle:
            if matches_pin(handle.read(record["size"] + 1), record):
                return
    url = record.get("downloadUrl", record["url"])
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=35) as response:
        final = urlsplit(response.url)
        if final.scheme != "https" or final.hostname not in DOWNLOAD_HOSTS:
            raise ValueError(f"Unexpected publisher response URL for {url}")
        content = response.read(record["size"] + 1)
    if not matches_pin(content, record):
        raise ValueError(f"Publisher response differs from the pinned document at {url}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=destination.parent, prefix=".issuer-", delete=False) as staged:
        temporary = Path(staged.name)
        try:
            staged.write(content)
            staged.close()
            temporary.replace(destination)
        finally:
            temporary.unlink(missing_ok=True)
    if urlsplit(url).hostname in {"www.sec.gov", "xbrl.sec.gov"}:
        time.sleep(0.12)


def provision(selected_ids, root):
    """Retrieve publisher documents and the transform into a caller-controlled local cache."""
    document_urls = {
        url for company_id in selected_ids for url in COMPANY_ENTRIES[company_id]["taxonomyDocuments"]
    }
    for url in sorted(document_urls):
        record = ARTIFACTS[url]
        if record["acquisition"] != "arelle":
            _fetch(record, artifact_path(root / "documents", url))
    for record in PLUGIN_FILES:
        _fetch(record, root / "sec_transform" / record["filename"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    setup = commands.add_parser("provision", help="Retrieve original documents for local use under their terms")
    setup.add_argument("--company", choices=COMPANY_ENTRIES, action="append")
    validate = commands.add_parser("validate", help="Run the pinned Arelle processor offline")
    validate.add_argument("company", choices=COMPANY_ENTRIES)
    snapshot = commands.add_parser("snapshot", help="Replay a pinned public fact extract")
    snapshot.add_argument("company", choices=COMPANY_ENTRIES)
    for command in (setup, validate):
        command.add_argument("--cache-dir", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "snapshot":
            print(json.dumps(read_snapshot(args.company), indent=2, sort_keys=True))
            return 0
        root = cache_directory(args.cache_dir)
        if args.action == "provision":
            provision(args.company or COMPANY_ENTRIES, root)
            print(f"Provisioned pinned local filing artifacts in {root}")
            return 0
        validation = validate_report(args.company, cache_dir=root)
        print(json.dumps(validation, indent=2, sort_keys=True))
        return 0 if validation["valid"] else 1
    except (OSError, ValueError) as error:
        print(f"Company Inline XBRL profile: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
