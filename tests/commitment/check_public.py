"""Check links and stale payload recovery from a project-subpath static deployment."""
import argparse
from functools import partial
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from operations.review_site import verify
from tests.board.check_ui import Reader, serve
from tests.explorer.check import matches, no_overflow
from wse.records import load

PREFIX = "/world-standards-engine/"


class Mounted(Reader):
    def do_GET(self):
        if not self.path.startswith(PREFIX):
            self.send_error(404)
            return
        self.path = "/" + self.path[len(PREFIX):]
        super().do_GET()


def routes(page, url, language):
    query = "?lang=" + language
    page.goto(url + query)
    expect(page.locator("#work [data-candidate]").first).to_be_visible()
    page.locator("#research summary").click()
    links = page.locator("#research a").evaluate_all("links=>links.map(a=>a.href)")
    expected = {
        "prepare/": "#room[data-head]", "board/": "#record h1",
        "portfolio/": "#app[data-decision]", "replay/": "#date",
        "replay/#power": "#result", "replay/#dividends": "#list details",
    }
    for path, selector in expected.items():
        folder, sep, fragment = path.partition("#")
        target = url + folder + (query if language == "zh-Hant" else "") + sep + fragment
        if target not in links:
            raise ValueError("Missing link to " + target)
        page.goto(target)
        expect(page.locator(selector).first).to_be_visible()
        expect(page.locator("html")).to_have_attribute("lang", language)
        expect(page.locator("#wse-return > a:visible")).to_have_count(1)
        if path == "prepare/":
            sha = page.locator("#wse-return").get_attribute("data-revision")
            expect(page.locator(f"a[href$='/{sha}/docs/PREPARE.md']")).to_have_count(2)
        no_overflow(page, path + " / " + language)
        page.locator("#wse-return > a:visible").click()
        expect(page.locator("#work [data-candidate]").first).to_be_visible()
        expect(page.locator("html")).to_have_attribute("lang", language)
    page.goto(url + query + "#2330-tool-review")
    expect(page.locator("#app")).to_have_attribute("data-package", "2330-tool-review")
    expect(page.locator("html")).to_have_attribute("lang", language)
    page.goto(url + "replay/" + query + "#cost")
    expect(page.locator("#net")).to_contain_text("29,802,300")


def mixed_versions(page, url, site):
    address = url + "review.json"
    page.route(address, lambda r: r.fulfill(status=200, body=(site / "review.json").read_bytes() + b" "))
    page.goto(url)
    expect(page.locator("#notice")).to_contain_text("Reload")
    expect(page.locator("#work [data-candidate]")).to_have_count(0)
    page.unroute(address)
    page.locator("#retry").click()
    expect(page.locator("#work [data-candidate]").first).to_be_visible()
    address = url + "1.json"
    downloads = []
    page.on("download", lambda item: downloads.append(item.suggested_filename))
    page.route(address, lambda r: r.fulfill(status=200, body=(site / "2.json").read_bytes()))
    page.locator("#packet").click()
    expect(page.locator("#notice")).to_contain_text("Reload")
    matches(downloads, [], "Rejected mismatched review")
    page.unroute(address)
    with page.expect_download() as saved:
        page.locator("#packet").click()
    matches(saved.value.path().read_bytes(), (site / "1.json").read_bytes(), "Original revision after retry")
    downloads.clear()

    for route, file, warning, marker in [
        ("portfolio", "index.json", "#app", "#app[data-decision]"),
        ("board", "library.json", "#error", "#record h1"),
        ("prepare", "0.json", "#error", "#room[data-head]"),
    ]:
        source = site / route / file
        # Same valid JSON, different bytes. This tests verification before parsing.
        wrong = source.read_bytes() + b" "
        address = url + route + "/" + file
        page.route(address, lambda request: request.fulfill(status=200, body=wrong))
        page.goto(url + route + "/")
        expect(page.locator(warning)).to_contain_text("Reload")
        expect(page.locator(marker)).to_have_count(0)
        page.unroute(address)
        page.reload()
        expect(page.locator(marker)).to_be_visible()

    # The cutoff, ID and prior no-execution marker alone survived this substitution.
    name = "tsmc-recovery-2018-08-06.json"
    corrupt = load(site / "replay" / name)
    commit = next(o for o in corrupt["alternatives"] if o["id"] == "commit")
    matches(commit["status"], "review-required", "Before substitution")
    commit["status"] = "ready-within-assessed-scope"
    address = url + "replay/" + name
    page.route(address, lambda request: request.fulfill(status=200, json=corrupt))
    page.goto(url + "replay/")
    page.locator("#next").click()
    expect(page.locator("#work")).to_contain_text("Reload")
    expect(page.locator("[data-id=commit]")).to_have_count(0)
    page.unroute(address)
    page.reload()
    page.locator("#next").click()
    expect(page.locator("#date")).to_have_value("2018-08-06")
    expect(page.locator("[data-id=commit] .badge")).to_contain_text("Needs review")

    page.goto(url + "replay/#power")
    selector = "a[download][href$='.zip']"
    address = url + "replay/umc-parent-xbrl.zip"
    page.route(address, lambda request: request.fulfill(status=200, body=b"wrong projection"))
    page.locator(selector).click()
    expect(page.locator("#downloadError")).to_be_visible()
    matches(downloads, [], "Rejected mismatched projection")
    page.unroute(address)
    with page.expect_download() as saved:
        page.locator(selector).click()
    matches(saved.value.path().read_bytes(), (site / "replay/umc-parent-xbrl.zip").read_bytes(),
            "Verified projection after retry")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", required=True, type=Path)
    args = parser.parse_args()
    site = args.site.resolve()
    manifest = verify(site)
    for name in ["index.json", *(row["path"] for row in load(site / "index.json")["items"])]:
        matches(manifest["files"][name], manifest["files"]["portfolio/" + name], "Prior file URL " + name)
    with sync_playwright() as pw, serve(partial(Mounted, directory=str(site))) as root:
        browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
        url = root.rstrip("/") + PREFIX
        for lang, width in (("en", 1440), ("zh-Hant", 390)):
            page = browser.new_page(viewport={"width": width, "height": 844},
                                    is_mobile=width == 390, has_touch=width == 390)
            posts = []
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
            page.on("request", lambda r: posts.append(r.url) if r.method != "GET" else None)
            routes(page, url, lang)
            if lang == "en":
                mixed_versions(page, url, site)
            matches(posts, [], "No public submissions")
            matches(errors, [], "No missing assets or uncaught exceptions")
            page.close()
        browser.close()
    print("Nested public routes, both languages, portfolio aliases, stale records and download recovery passed.")


if __name__ == "__main__":
    main()
