"""Build the offline WSE source picker. The CLI alone evaluates reviews."""

import argparse
import json
from pathlib import Path

from .atlas import KINDS, SNAPSHOT, catalog
from .atlas_docs import KINDS as ZH_KINDS, ZH
from .records import ROOT, load


def render_browser():
    """Embed a validated catalog in a portable HTML file without network dependencies."""
    data = {
        "snapshot": SNAPSHOT,
        "sources": list(catalog().values()),
        "domains": {d["id"]: [d["name"], ZH[d["id"]]]
                    for d in load(ROOT / "catalog/domains.json")["domains"]},
        "kinds": {k: [k.title(), ZH_KINDS[k]] for k in KINDS},
    }
    # Never allow publisher text to close the JSON data block, even inside a string.
    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    template = ROOT / "docs/standards/browser/template.html"
    return template.read_text(encoding="utf-8").replace("@@CATALOG@@", encoded)


def write_browser(output):
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    html = render_browser()
    with path.open("x", encoding="utf-8") as stream:
        stream.write(html)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    try:
        print(write_browser(parser.parse_args().output))
    except (ValueError, OSError) as error:
        parser.error(str(error))
