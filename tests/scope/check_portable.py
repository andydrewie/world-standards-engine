"""Exercise the zipped public reader with Chromium offline, using only a file: URL."""

import argparse
from base64 import b64encode
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from playwright.sync_api import Error, expect, sync_playwright

from apps.scope.portable import build
from tests.scope.check_ui import take
from wse.records import load


def open_reader(page, html, query=""):
    try:
        page.goto(html.as_uri() + query)
        return "file:"
    except Error as exc:
        if os.getenv("CI") or "ERR_BLOCKED_BY_ADMINISTRATOR" not in str(exc):
            raise
    # Some managed workstations prohibit file: navigation. Keep the browser
    # offline and fulfill only the top-level request using the extracted bytes.
    print("Managed browser blocked file: navigation. Testing in an isolated origin instead.")
    url = "https://offline.invalid/index.html" + query
    page.route(url, lambda route: route.fulfill(body=html.read_bytes(), content_type="text/html"), times=1)
    page.goto(url)
    return "isolated origin · file: unverified"


def exercise(browser, site, html, lang, width):
    context = browser.new_context(
        offline=True, reduced_motion="reduce",
        viewport={"width": width, "height": 844}, is_mobile=width < 500,
    )
    p = context.new_page()
    errors, remote = [], []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("request", lambda r: remote.append(r.url) if r.url.startswith(("http:", "https:"))
         and not (r.is_navigation_request() and r.url.startswith("https://offline.invalid/")) else None)
    mode = open_reader(p, html, "?lang=" + lang)
    expect(p.locator(".outcome.mismatch")).to_be_visible()
    assert not p.locator("#target,#document").count()
    assert "#2330-tool-review" in p.locator("#research nav a").last.get_attribute("href")
    assert load(site / "review.json")["sourceCommit"] in p.locator("#footer a").get_attribute("href")
    for n, state in enumerate(("mismatch", "match", "withdrawn"), 1):
        p.locator(f'[data-revision="{n}"]').press("Enter")
        expect(p.locator(".outcome." + state)).to_be_visible()
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert take(p, "brief") == (site / f"{n}-{lang}.txt").read_bytes()
        assert take(p, "packet") == (site / f"{n}.json").read_bytes()
        assert take(p, "xbrl") == (site / f"{n}.zip").read_bytes()
    p.locator("#lang").click()
    other = "zh-Hant" if lang == "en" else "en"
    expect(p.locator("html")).to_have_attribute("lang", other)
    expect(p.locator(".outcome.withdrawn")).to_be_visible()
    assert take(p, "brief") == (site / f"3-{other}.txt").read_bytes()
    assert not errors and not remote, (errors, remote)
    print("Offline review passed", lang, width, mode)
    context.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--site", type=Path, required=True)
    site = parser.parse_args().site
    with TemporaryDirectory() as folder, sync_playwright() as pw:
        root = Path(folder)
        archive = root / "review.zip"
        build(site, archive)
        duplicate = root / "repeat.zip"
        build(site, duplicate)
        assert archive.read_bytes() == duplicate.read_bytes()
        with ZipFile(archive) as z:
            assert z.namelist() == ["index.html"]
            html = Path(z.extract("index.html", root))
        browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
        exercise(browser, site, html, "en", 1440)
        exercise(browser, site, html, "zh-Hant", 390)

        # A corrupted embedded download must still fail the reader's digest check.
        payload = b64encode((site / "1-en.txt").read_bytes())
        html.write_bytes(html.read_bytes().replace(payload, b64encode(b"corrupt"), 1))
        p = browser.new_page(offline=True)
        open_reader(p, html)
        p.locator(".launch summary").click()
        for name in ("line4.txt", "example.json"):
            with p.expect_download(timeout=5000) as got:
                p.locator(f'.launch [download="{name}"]').click()
            assert got.value.path().read_bytes() == (site / name).read_bytes()
        p.locator("#brief").click()
        expect(p.locator("#notice")).to_contain_text("do not match")
        browser.close()
    print("Offline Scope 1 reader · repeatable archive, both languages, all revisions and digest rejection")


if __name__ == "__main__":
    main()
