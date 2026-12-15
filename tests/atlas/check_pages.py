"""Check the release overlay under a project URL, without deploying or playing MP4s.

    python media/sign/stage_playback.py SOURCE OVERLAY --treasury-overlay
    python -m tests.atlas.check_pages SOURCE OVERLAY

SOURCE needs only index.html and site-manifest.json from the pinned Pages tree.
"""

import argparse
import mimetypes
import os
from pathlib import Path
from shutil import which
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from operations.treasury_site import BASE_MANIFEST
from wse.records import ROOT, canonical, digest, load

URL = "https://example.test/world-standards-engine/"


def inventory(source, overlay):
    manifest = "site-manifest.json"
    assert digest((source / manifest).read_bytes()) == BASE_MANIFEST
    before = load(source / manifest)
    after = load(overlay / manifest)
    files = {path.relative_to(overlay).as_posix(): path.read_bytes()
             for path in overlay.rglob("*") if path.is_file() and path != overlay / manifest}
    for name in files:
        assert name in {"index.html", "advance/index.html"} or name.startswith(("reviews/", "treasury/", "atlas/")), name
    hashes = before["files"] | {name: digest(data) for name, data in files.items()}
    assert hashes == after["files"] and digest(canonical(hashes)) == after["artifactId"]
    assert after["routes"] == before["routes"] + ["/treasury/", "/atlas/"]
    for field in ("distributionFiles", "distribution", "mediaCommit", "entry", "orderReader"):
        assert after[field] == before[field], field
    # Serve original poster, subtitle and navigation bytes without the film archive.
    for name, path in {
        "before/landscape.jpg": "media/before/posters/landscape.jpg",
        "before/portrait.jpg": "media/before/posters/portrait.jpg",
        "before/en.vtt": "media/sign/en.vtt",
        "before/cmn.vtt": "media/sign/cmn.vtt",
        "mark.svg": "apps/scope/ui/mark.svg",
        "reviews/questions.js": "apps/scope/ui/questions.js",
    }.items():
        files[name] = (ROOT / path).read_bytes()
        assert digest(files[name]) == hashes[name], name
    return files


def links(page, lang, width):
    zh = lang == "zh-Hant"
    suffix = "zh-Hant.html" if zh else ""
    query = "?lang=" + lang

    def check():
        expect(page.locator("html")).to_have_attribute("lang", lang)
        expect(page.locator("h1").first).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth - innerWidth") <= 1, (width, page.url)

    for path, selector in ((query, "#payee-review"), ("reviews/" + suffix, "#supplier-review a"),
                           ("advance/" + query, "#treasury")):
        page.goto(URL + path)
        check()
        if path == query:
            shape = "portrait" if width <= 560 else "landscape"
            assert page.locator("#feature-film").get_attribute("src").endswith(shape + ("-cmn" if zh else "") + ".mp4")
            expect(page.locator("#try-brief")).to_have_attribute("href", "#executive")
            expect(page.locator("#find-case")).to_have_attribute("href", "reviews/" + suffix)
            page.locator("#lang").press("Enter")
            other = "" if zh else "zh-Hant.html"
            expect(page.locator(selector)).to_have_attribute("href", "treasury/" + other)
            expect(page.locator("#visual-atlas")).to_have_attribute("href", "atlas/" + other)
            page.locator("#lang").press("Enter")
        page.locator(selector).press("Enter")
        check()
        cap = selector == "#treasury"
        assert page.url == URL + "treasury/" + suffix + ("#cap/summary" if cap else "")
        expect(page.locator("select")).to_have_value("cap" if cap else "limit")
        if not cap:
            page.goto(URL + path)
            page.locator("#visual-atlas").press("Enter")
            check()
            assert page.url == URL + "atlas/" + suffix


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("overlay", type=Path)
    args = parser.parse_args()
    files = inventory(args.source, args.overlay)
    errors = []

    def serve(route):
        request = route.request
        path = urlsplit(request.url).path
        key = path.removeprefix(urlsplit(URL).path) + ("index.html" if path.endswith("/") else "")
        if request.method != "GET" or not request.url.startswith(URL) or key not in files:
            errors.append(request.url)
            route.abort()
            return
        route.fulfill(body=files[key], content_type=mimetypes.guess_type(key)[0] or "application/octet-stream")

    with sync_playwright() as pw:
        fallback = None if Path(pw.chromium.executable_path).exists() else which("chromium")
        browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN") or fallback)
        for width in (320, 390, 768, 896, 1024, 1366, 1440):
            page = browser.new_page(viewport={"width": width, "height": 844}, has_touch=width < 500,
                                    is_mobile=width < 500)
            page.route("**/*", serve)
            page.on("pageerror", lambda error: errors.append(str(error)))
            for lang in ("en", "zh-Hant"):
                links(page, lang, width)
                assert not errors, errors
            page.close()
        browser.close()
    print("Overlay inventory, film references and bilingual keyboard navigation passed at seven widths.")


if __name__ == "__main__":
    main()
