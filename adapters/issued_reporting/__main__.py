"""Explicit network provisioning and offline report validation."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import tempfile
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from . import ARTIFACTS, artifact_path, cache_directory, matches_pin, validate_report


ISSUER_HOSTS = {"xbrl.sec.gov", "xbrl.fasb.org"}
USER_AGENT = "World Standards Engine https://github.com/andydrewie/world-standards-engine"


def provision(cache_dir: Path) -> None:
    for artifact in ARTIFACTS:
        if artifact["acquisition"] != "issuer":
            continue
        url = artifact["url"]
        path = artifact_path(cache_dir, url)
        if path.is_file():
            with path.open("rb") as cached:
                if matches_pin(cached.read(artifact["size"] + 1), artifact):
                    continue
        with urlopen(Request(url, headers={"User-Agent": USER_AGENT}), timeout=25) as reply:
            target = urlsplit(reply.url)
            if target.scheme != "https" or target.hostname not in ISSUER_HOSTS:
                raise ValueError(f"Unexpected publisher response URL for {url}")
            snapshot = reply.read(artifact["size"] + 1)
        if not matches_pin(snapshot, artifact):
            raise ValueError(f"Publisher response differs from the pinned edition at {url}")
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(prefix=".taxonomy-", dir=path.parent, delete=False) as staged:
            pending = Path(staged.name)
            try:
                staged.write(snapshot)
                staged.close()
                pending.replace(path)
            finally:
                pending.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    configure = actions.add_parser("provision", help="Fetch the pinned issuer schemas from SEC and FASB")
    check = actions.add_parser("validate", help="Validate an issued-profile report offline")
    for action in (configure, check):
        action.add_argument("--cache-dir", type=Path, default=None)
    check.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        cache = cache_directory(args.cache_dir)
        if args.action == "provision":
            provision(cache)
            print(f"Provisioned pinned issued taxonomy documents in {cache}")
            return 0
        validation = validate_report(args.report, cache_dir=cache)
        print(json.dumps(validation, indent=2, sort_keys=True))
        return 0 if validation["valid"] else 1
    except (OSError, ValueError) as error:
        print(f"Issued reporting profile: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
