"""Replay the diagram's example and inspect both responsive pictures offline."""

import argparse
from base64 import b64encode
import json
import os
from pathlib import Path
import re

from playwright.sync_api import sync_playwright

from apps.treasury import lab
from docs.media import check_bounds, readme_art
from render import HANDOFFS, HERE, LOCK, layouts
from wse.treasury import evaluate
from wse.treasury_examples import example

GUIDE = HERE.parents[1] / "TREASURY-FLOW.md"
WIDTHS = (320, 390, 768, 1366)


def replay():
    """Use actual results. Keep the original twelve separate from additional checks."""
    first, changed = (evaluate(example(name)) for name in ("initial", "change"))
    workspace = lab.request(dict(op="start", example="limit"))
    limit = workspace["result"]
    original = dict(input=workspace["input"], digest=limit["digest"])
    past = lab.request(dict(op="view", fields=first["cutoff"], **original))["result"]
    assert past["status"] == first["status"] == "human-review" and past["historicalOnly"]
    assert past["visibleSha256"] == first["visibleSha256"]
    assert limit["blocking"] == ["gross-limit"]
    assert limit["owner"] == ["Treasury reviewer", "資金調度審查者"]
    assert tuple(r["handoff"] for r in (past, limit, changed, first)) == HANDOFFS
    for i, (result, open_count) in enumerate(((first, 0), (changed, 7), (limit, 9)), 14):
        assert result["cutoff"] == f"2026-12-{i}" and result["actionDate"] == "2026-12-18"
        native = result["base"]["native"]
        assert len(native["findings"]) == 12 and native["counts"]["satisfied"] == 12-open_count
        assert len(native["advanceReview"]["open"]) == open_count
        assert not any(result["permissions"].values())
    values = limit["exposure"]
    assert values["currency"] == "USD" and values["guaranteeCreditedMinor"] == 0
    assert [values[key+"Minor"] for key in ("existing", "advance", "gross", "limit", "minimumExcess")] == [
        6_000_000, 5_000_000, 11_000_000, 10_000_000, 1_000_000]
    # Start each alternative from the same file and append a dated revision in the workspace.
    options = {row["id"]: row["fields"] for row in workspace["alternatives"]}
    for choice, amount, expected in (("cap", 4_000_000, "seek-evidence"),
                                     ("original-amount", 2_500_000, "seek-evidence"),
                                     ("seller", 5_000_000, "hold-proposal")):
        alternative = lab.request(dict(op="terms", fields=options[choice], **original))["result"]
        assert alternative["cutoff"] == "2026-12-17" and alternative["handoff"] == expected
        assert alternative["exposure"]["advanceMinor"] == amount
        if choice == "seller":
            assert "gross-limit" in alternative["blocking"]
        else:
            assert "party-contract" in alternative["open"]
    return limit


def inspect_art(page, result):
    manifest = {}
    total = 0
    for editable, outlined, source in layouts(result):
        assert source == editable.read_text(), f"Regenerate {editable.name}"
        manifest[editable.stem] = readme_art.verify(editable, outlined)
        total += check_bounds.check(page, outlined.read_text())
    assert manifest == json.loads(LOCK.read_bytes()), "Regenerate and inspect the four diagrams"
    return total


def inspect_picture(page, lang, captures):
    """Use the actual picture element and its relative filenames, without a site or network."""
    stem = f"review-{lang}"
    markup, = [p for p in re.findall(r"<picture>.*?</picture>", GUIDE.read_text(), re.S)
               if f"/treasury-flow/{stem}-" in p]
    # Keep the media query intact and inline only the referenced local SVG bytes.
    for mobile, attribute in ((True, "srcset"), (False, "src")):
        target = HERE / (stem + ("-small" if mobile else "") + "-print.svg")
        reference = f'{attribute}="{target.relative_to(GUIDE.parent)}"'
        assert reference in markup, reference
        uri = "data:image/svg+xml;base64," + b64encode(target.read_bytes()).decode("ascii")
        markup = markup.replace(reference, f'{attribute}="{uri}"')
    for width in WIDTHS:
        page.set_viewport_size({"width": width, "height": 900})
        page.set_content('<!doctype html><style>body{width:calc(100% - 32px);max-width:1012px;'
                         'margin:16px auto}img{display:block;max-width:100%}</style>' + markup)
        img = page.locator("img")
        info = img.evaluate("""async img => {
            await img.decode()
            const doc = document.documentElement
            return [img.currentSrc === img.src, img.alt, img.width, doc.scrollWidth - doc.clientWidth]
        }""")
        assert info[0] == (width > 720) and info[1].strip(), (width, info)
        assert info[2] == min(1012, width-32) and info[3] <= 1, (width, info)
        if captures:
            img.screenshot(path=captures / f"{stem}-{width}.png")


def inspect_mermaid(browser, bundle):
    """Optional syntax and topology test with a trusted, already local Mermaid browser build."""
    page = browser.new_page(offline=True)
    page.add_script_tag(path=bundle)
    concept = (GUIDE.parent / "JUDGMENT.md").read_text().split("```mermaid\n", 1)[1].split("```", 1)[0]
    diagrams = [(lang, (HERE / f"review-{lang}.mmd").read_text(), [10, 12]) for lang in ("en", "zh")]
    diagrams.append(("founder", concept, [4, 4]))
    for lang, source, expected in diagrams:
        counts = page.evaluate("""async source => {
            mermaid.initialize({startOnLoad:false, securityLevel:'strict', htmlLabels:false})
            const {svg} = await mermaid.render('sourceDiagram', source)
            const doc = new DOMParser().parseFromString(svg, 'image/svg+xml')
            return ['.node','.flowchart-link'].map(selector => doc.querySelectorAll(selector).length)
        }""", source)
        assert counts == expected, (lang, counts)
    print("Mermaid rendered each workflow with 10 nodes and 12 links, and the founder diagram with four of each.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures", type=Path, help="Save an image at each tested width")
    parser.add_argument("--mermaid", type=Path, help="Parse all three graphs with a local Mermaid JS bundle")
    args = parser.parse_args()
    result = replay()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
        page = browser.new_page(offline=True, java_script_enabled=False)
        count = inspect_art(page, result)
        for lang in ("en", "zh"):
            inspect_picture(page, lang, args.captures)
        if args.mermaid:
            inspect_mermaid(browser, args.mermaid)
        browser.close()
    print(f"Supplier review checked across three alternatives, four handoffs, {count} outlined labels and "
          f"{2*len(WIDTHS)} responsive images.")
