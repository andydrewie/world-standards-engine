"""Exercise both Atlas editions from the actual build without a server.

    python -m tests.atlas.check_visual
    python -m tests.atlas.check_visual --mermaid /path/to/trusted/local/mermaid.min.js
"""

import argparse
from hashlib import sha256
import mimetypes
import os
from pathlib import Path
from shutil import which
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from apps.atlas.build import CODES, PAGES, PROJECT, ROOT, assets
from apps.atlas.catalog import GROUPS, PLATES

URL = "https://checks.test/atlas/"


def check_entry(page, files, lang, index, width):
    plate = PLATES[index]
    code = CODES[lang]
    active = page.locator("article:visible")
    expect(active).to_have_id(plate.key)
    assert page.url == URL + PAGES[lang] + "#" + plate.key
    expect(page.locator("nav a[aria-current=page]")).to_have_attribute("href", "#" + plate.key)
    expect(page.locator("select")).to_have_value(plate.key)
    expect(page.locator("#language")).to_have_attribute("href", PAGES[1-lang] + "#" + plate.key)
    expect(active.locator("h2")).to_have_text(plate.title[lang])
    expect(active.locator(".tag")).to_have_text(GROUPS[plate.section][lang])
    expect(active.locator(".turn a").first).to_have_attribute("href", "#" + PLATES[index-1].key)
    next_key = PLATES[(index+1) % len(PLATES)].key
    expect(active.locator(".turn a").last).to_have_attribute("href", "#" + next_key)

    # Check the decoded resource, including the cache key, against the original drawing.
    links = []
    for small in (False, True):
        path = f"figures/{plate.key}-{code}{'-small' if small else ''}.svg"
        data = (ROOT / plate.path(code, small)).read_bytes()
        assert files[path] == data
        links.append(path + "?v=" + sha256(data).hexdigest()[:12])
    image = active.locator("img")
    expect(page.locator('link[rel="icon"]')).to_have_attribute("href", "../mark.svg")
    expect(image).to_have_attribute("alt", plate.caption[lang])
    src = image.evaluate("async img => { await img.decode(); return img.currentSrc; }")
    assert src == URL + (links[1] if width <= 840 else links[0]), (width, src)
    links.append(f"{PROJECT}/blob/main/{plate.evidence}")
    hrefs = active.locator("figcaption a").evaluate_all("els => els.map(a => a.getAttribute('href'))")
    assert hrefs[:3] == links, (plate.key, hrefs)
    expect(active.locator(".enlarge")).to_have_attribute("href", links[0])

    # Long lines in the source must not push a phone page sideways.
    active.locator("summary").press("Enter")
    expect(active.locator("code")).to_be_visible()
    source = plate.mermaid(code)
    expect(active.locator("details a")).to_have_attribute("href", f"{PROJECT}/blob/main/{source}")
    assert active.locator("code").text_content() == (ROOT / source).read_text(encoding="utf-8")
    overflow = page.evaluate("document.documentElement.scrollWidth - innerWidth")
    assert overflow <= 1, (plate.key, width, overflow)
    active.locator("summary").press("Enter")


def navigate(browser, files, width):
    errors = []

    def serve(route):
        request = route.request
        if request.url == "https://checks.test/mark.svg" and request.method == "GET":
            route.fulfill(path=ROOT / "apps/scope/ui/mark.svg", content_type="image/svg+xml")
            return
        name = urlsplit(request.url).path.removeprefix("/atlas/")
        if request.method != "GET" or not request.url.startswith(URL) or name not in files:
            errors.append(request.url)
            route.abort()
            return
        route.fulfill(body=files[name], content_type=mimetypes.guess_type(name)[0])

    page = browser.new_page(viewport={"width": width, "height": 820}, is_mobile=width < 500,
                            has_touch=width < 500, service_workers="block")
    page.route("**/*", serve)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(URL + PAGES[0] + "#philosophy")
    for lang, locale in enumerate(("en", "zh-Hant")):
        expect(page.locator("html")).to_have_attribute("lang", locale)
        expect(page.locator("article:visible")).to_have_id("philosophy")
        for i, plate in enumerate(PLATES):
            if width < 500:
                page.locator("select").select_option(plate.key)
            else:
                page.locator(f'nav a[href="#{plate.key}"]').press("Enter")
            check_entry(page, files, lang, i, width)
        # Follow the actual next link from the end back to the beginning.
        page.locator("article:visible .turn a").last.press("Enter")
        expect(page.locator("article:visible")).to_have_id(PLATES[0].key)
        page.locator('.jump a[href="#philosophy"]').press("Enter")
        expect(page.locator("article:visible")).to_have_id("philosophy")
        page.locator("#language").press("Enter")
    expect(page.locator("html")).to_have_attribute("lang", "en")
    expect(page.locator("article:visible")).to_have_id("philosophy")
    # A resize should switch the artwork in place without changing the selected model.
    for size in (840, 841) if width > 840 else (841, 840):
        page.set_viewport_size({"width": size, "height": 820})
        page.wait_for_function("""narrow => {
            const image = document.querySelector('#philosophy img');
            return image.naturalWidth && image.complete &&
                new URL(image.currentSrc).pathname.endsWith('-small.svg') === narrow;
        }""", arg=size <= 840, timeout=5000)
        assert page.url == URL + PAGES[0] + "#philosophy"
        assert page.evaluate("document.documentElement.scrollWidth - innerWidth") <= 1
    assert not errors, errors
    page.close()


def check_mermaid(browser, bundle):
    """Render both local sources independently. The site itself never loads Mermaid."""
    page = browser.new_page(offline=True)
    page.add_script_tag(path=bundle)
    page.evaluate("mermaid.initialize({startOnLoad:false,securityLevel:'strict',htmlLabels:false})")
    for plate in PLATES:
        sizes = []
        for code in CODES:
            source = ROOT / plate.mermaid(code)
            counts = page.evaluate("""async graph => {
                const {svg} = await mermaid.render('diagram', graph);
                const doc = new DOMParser().parseFromString(svg, 'image/svg+xml');
                return ['.node','.flowchart-link'].map(s => doc.querySelectorAll(s).length);
            }""", source.read_text(encoding="utf-8"))
            assert all(counts), (source.name, counts)
            sizes.append(counts)
        assert sizes[0] == sizes[1], (plate.key, sizes)
    page.close()
    print(f"Rendered {2 * len(PLATES)} Mermaid graphs with matching node and link counts per pair.")


def phone_type(browser, files):
    """Use the measured content width of GitHub's 390px mobile README."""
    page = browser.new_page(offline=True)
    count = 0
    for name, data in files.items():
        if not name.endswith("-small.svg") or b"<text " not in data:
            continue  # Outlined labels have separate generator and bounds checks.
        page.set_content('<style>svg{width:324px;height:auto}</style>' + data.decode())
        labels = page.evaluate("""() => {
            const root = document.querySelector('svg'), box = root.getBoundingClientRect();
            return [...root.querySelectorAll('text')].map(t => {
                const r = t.getBoundingClientRect();
                const scale = t.getScreenCTM().a;
                return [t.textContent, parseFloat(getComputedStyle(t).fontSize) * scale,
                        r.left - box.left, r.right - box.left, r.top - box.top,
                        r.bottom - box.top, box.height];
            });
        }""")
        for i, (copy, size, left, right, top, bottom, height) in enumerate(labels):
            assert size >= 12.5, (name, copy, size)
            assert left >= 0 and right <= 324 and top >= 0 and bottom <= height, (name, copy)
            for other, _, x, end, y, edge, _ in labels[:i]:
                if min(bottom, edge) - max(top, y) > .6 * min(bottom - top, edge - y):
                    assert right <= x or end <= left, (name, copy, other)
        count += len(labels)
    page.close()
    print(f"Checked {count} mobile SVG text labels at 324px content width.")



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mermaid", type=Path, help="optional trusted local Mermaid JS bundle")
    args = parser.parse_args()
    files = assets()
    with sync_playwright() as pw:
        fallback = None if Path(pw.chromium.executable_path).exists() else which("chromium")
        browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN") or fallback)
        phone_type(browser, files)
        for width in (320, 1366):
            navigate(browser, files, width)
        print(f"Checked {len(PLATES)} diagrams at two widths in both languages, including sources and navigation.")
        if args.mermaid:
            check_mermaid(browser, args.mermaid)
        browser.close()


if __name__ == "__main__":
    main()
