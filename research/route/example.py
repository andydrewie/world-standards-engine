"""Generate the public sample from the three approved fictional inputs only."""
import json
from wse import atlas, atlas_advance, route
from wse.records import ROOT, canonical, digest, load

FOLDER = ROOT / "research/atlas"


def sample():
    packet = load(FOLDER / "advance-reviewed.json")
    catalog = atlas.catalog()
    for name in ("advance-affiliate.json", "advance-increase.json"):
        packet = atlas_advance.revise(packet, catalog, load(FOLDER / name))
    return dict(version=route.REQUEST, packet=packet, previous="2026-12-15", cutoff="2026-12-16",
                expectedWorkflow="advance", expectedPacketSha256=digest(canonical(packet)))


if __name__ == "__main__":
    print(json.dumps(sample(), ensure_ascii=False, indent=2, sort_keys=True))
