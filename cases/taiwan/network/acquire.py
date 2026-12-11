"""Reacquire one public network source and compare it with its recorded digest."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen


DIRECTORY = Path(__file__).parent
MAX_BYTES = 25_000_000


def registered_sources():
    sources = json.loads((DIRECTORY / "network-v1.json").read_bytes())["sources"]
    sources = {source["id"]: source for source in sources}
    act = json.loads((DIRECTORY / "japan-sources.json").read_bytes())["records"][0]
    sources["network.jp.wpca.prior"] = act["acquisition"]["artifacts"][1]
    return sources


def main():
    sources = registered_sources()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_id", choices=sources)
    parser.add_argument("destination", type=Path, help="Local location for the publisher bytes")
    args = parser.parse_args()
    source = sources[args.source_id]
    request = Request(
        source["url"], headers={
            "User-Agent": "World Standards Engine https://github.com/andydrewie/world-standards-engine",
            "Accept": source.get("requestAccept", "*/*"),
            "Accept-Language": source.get("requestAcceptLanguage", "en"),
        },
    )
    with urlopen(request, timeout=25) as response:
        payload = response.read(MAX_BYTES + 1)
        publisher_url = response.url
        if response.status != 200 or not payload or len(payload) > MAX_BYTES:
            raise ValueError(f"Could not acquire complete public source {args.source_id}")
    args.destination.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest()
    match = digest == source["sha256"]
    print(json.dumps({
        "sourceId": args.source_id,
        "publisherUrl": publisher_url,
        "acquiredSha256": digest,
        "pinnedSha256": source["sha256"],
        "pinnedBytesMatch": match,
        "sizeBytes": len(payload),
        "review": "pinned-byte-match" if match else "changed-publisher-bytes-need-review",
    }, indent=2))
    return 0 if match else 1


if __name__ == "__main__":
    raise SystemExit(main())
