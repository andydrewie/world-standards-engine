"""Check the geometry of the outlined README diagrams in Chromium."""

from itertools import combinations, product
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
SERIES = ("decision-io/flow", "decision-path/flow", "chain/route",
          "decision-flow/review", "decision-flow/report")
MARGIN = 0.015


def check(page, svg):
    # Render as SVG, without HTML's font defaults. Bounding client rectangles include
    # all ancestor transforms, including the translated icons in the phone route.
    labels = page.evaluate("""svg => {
        const root = new DOMParser().parseFromString(svg, 'image/svg+xml').documentElement;
        if (root.localName !== 'svg' || root.querySelector('parsererror'))
            throw Error('Invalid SVG document');
        if (root.querySelector('text, tspan, textPath'))
            throw Error('Literal SVG text remains. Outline the lettering first.');
        document.body.replaceChildren(root);
        const frame = root.getBoundingClientRect();
        return [...root.querySelectorAll('[data-lettering="true"]')].map(el => {
            const label = el.getAttribute('aria-label')?.trim();
            if (!label || !['g', 'path'].includes(el.localName))
                throw Error('Expected an outlined path or group with a label');
            const b = el.getBoundingClientRect();
            if (!b.width || !b.height) throw Error('Empty lettering for ' + label);
            const card = el.closest('g[id^="node-"]')?.querySelector(':scope > rect');
            if (card) {
                const r = card.getBoundingClientRect();
                if (Math.min(b.left-r.left, r.right-b.right, b.top-r.top, r.bottom-b.bottom) < 8)
                    throw Error('Lettering too close to edge of ' + card.parentNode.id + ': ' + label);
            }
            return [label, (b.left-frame.left)/frame.width, (b.top-frame.top)/frame.height,
                           (b.right-frame.left)/frame.width, (b.bottom-frame.top)/frame.height];
        });
    }""", svg)
    if not labels:
        raise ValueError("No outlined labels marked with data-lettering=true")
    for label, left, top, right, bottom in labels:
        gap = min(left, top, 1 - right, 1 - bottom)
        if gap < MARGIN:
            raise ValueError(f"{label!r} has {gap:.2%} edge clearance, requires {MARGIN:.1%}")
    for (a, x, y, r, b), (other, x2, y2, r2, b2) in combinations(labels, 2):
        if max(x, x2) < min(r, r2) and max(y, y2) < min(b, b2):
            raise ValueError(f"Overlapping lettering {a!r} and {other!r}")
    return len(labels)


def main():
    total = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
        page = browser.new_page(offline=True, java_script_enabled=False)
        images = [f"{series}-{lang}{size}-print.svg"
                  for series, lang, size in product(SERIES, ("en", "zh"), ("", "-small"))]
        images.append("decision-flow/history-print.svg")
        for name in images:
            try:
                total += check(page, (HERE / name).read_text(encoding="utf-8"))
            except Exception as error:
                raise SystemExit(f"{name} — {error}") from error
        browser.close()
    print(f"Checked {total} outlined labels across {len(images)} diagrams.")


if __name__ == "__main__":
    main()
