"""Check the decision site archive and prepared readers under a project subpath."""

import argparse
from functools import partial
from threading import Thread
from io import BytesIO
import os
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

from apps.scope.server import server
from operations.decision_site import front, verify
from tests.board.check_ui import serve
from tests.commitment.check_public import Mounted, PREFIX
from tests.explorer.check import matches, no_overflow
from wse.records import load


def archive_checks(site, archive):
    manifest = verify(site, archive)
    files = manifest["files"]
    for path in ["index.json", *(item["path"] for item in load(site / "index.json")["items"])]:
        matches(files[path], files["portfolio/" + path], "Prior file URL " + path)
    for name, expected in load(site / "replay/sha256.json").items():
        matches(files["replay/" + name], expected, "Nested replay manifest " + name)
    # Even the generated page is not interchangeable with the pinned standalone source.
    with patch("operations.decision_site.OFFLINE", site / "index.html"):
        try:
            front(manifest["sourceCommit"])
        except ValueError as exc:
            if "prepared supply reader" not in str(exc):
                raise
        else:
            raise AssertionError("A different standalone source passed its pin check")
    # Keep the file names, permissions and valid ZIP checksums. Substitute a different revision.
    invalid = BytesIO()
    with ZipFile(archive) as source, ZipFile(invalid, "w") as dest:
        for entry in source.infolist():
            content = source.read("scope/2.json" if entry.filename == "scope/1.json" else entry.filename)
            dest.writestr(entry, content)
    try:
        verify(site, invalid)
    except ValueError as exc:
        if "archive differs" not in str(exc):
            raise
    else:
        raise AssertionError("Archive with a substituted Scope 1 revision was accepted")
    return manifest


def decision(page, language, commit):
    expect(page.locator("html")).to_have_attribute("lang", language)
    expect(page.locator("html")).to_have_attribute("data-site", "true")
    expect(page.locator("html")).to_have_attribute("data-commit", commit)
    expect(page.locator("html")).to_have_attribute("data-mode", "prepared")
    expect(page.locator("#decision[data-status]")).to_be_attached()
    expect(page.locator('input[type="file"], #new-order, #revise, #evidence')).to_have_count(0)
    start = page.locator("#start-local")
    anchor = "review-your-own-order" if language == "en" else "使用方式"
    expect(start).to_have_attribute("href", "https://github.com/andydrewie/world-standards-engine/blob/"
                                   + commit + "/docs/EXECUTIVE.md#" + anchor)
    expect(start).to_be_visible()
    no_overflow(page, "Order / " + language)


def chooser(page, language, local):
    expect(page.locator("html")).to_have_attribute("lang", language)
    expect(page.locator("html")).to_have_attribute("data-mode", "local" if local else "prepared")
    expect(page.locator("article")).to_have_count(10)
    expect(page.locator("input, form")).to_have_count(0)
    no_overflow(page, "Task chooser / " + language)
    for key in ("buyer", "equipment", "design", "milestone"):
        if local:
            page.locator("#" + key + " a.open").press("Enter")
            expect(page.locator("input[name=profile]:checked")).to_have_value(key)
            expect(page.locator("#example")).to_be_visible()
            expect(page.locator("html")).to_have_attribute("lang", language)
            page.locator("#all-reviews").press("Enter")
            expect(page.locator("html")).to_have_attribute("lang", language)
        else:
            page.locator("#" + key + " summary").press("Enter")
            expect(page.locator("#" + key + " code")).to_contain_text("decision.html?profile=" + key)
            no_overflow(page, "Local launch / " + language)
    if not local:
        expected = {"scope": "../scope/", "board": "../board/", "prepare": "../prepare/",
                    "portfolio": "../portfolio/", "replay": "../replay/"}
        for key, path in expected.items():
            expect(page.locator("#" + key + " a.example")).to_have_attribute(
                "href", path + ("?lang=zh-Hant" if language == "zh-Hant" else ""))
        suffix = "&lang=zh-Hant" if language == "zh-Hant" else ""
        expect(page.locator("#supply a.example")).to_have_attribute(
            "href", "../?example=refused" + suffix + "#executive")
        expect(page.locator("#setup")).to_contain_text("./scripts/review --decision")
        return
    page.locator("#scope .open").press("Enter")
    expect(page.locator("body")).to_have_attribute("data-mode", "local")
    expect(page.locator("html")).to_have_attribute("lang", language)
    page.go_back()
    page.locator("#supply .open").press("Enter")
    expect(page.locator("#executive[data-answer]")).to_be_visible()
    page.locator("#review-index").press("Enter")
    expect(page.locator("html")).to_have_attribute("lang", language)


def local_chooser(browser):
    with server(0, decisions=True) as http:
        worker = Thread(target=http.serve_forever, daemon=True)
        worker.start()
        try:
            for lang, width in [("en", 1440), ("zh-Hant", 390)]:
                page = browser.new_page(viewport={"width": width, "height": 844})
                page.goto(f"http://127.0.0.1:{http.server_port}/?lang=" + lang)
                chooser(page, lang, True)
                page.close()
        finally:
            http.shutdown()
            worker.join()


def routes(page, base, language, commit):
    query = "?lang=" + language
    page.goto(base + query)
    decision(page, language, commit)
    page.locator("#review-index").press("Enter")
    chooser(page, language, False)
    page.locator("#language").press("Enter")
    expect(page.locator("html")).to_have_attribute("lang", "en" if language == "zh-Hant" else "zh-Hant")
    page.goto(base + query)
    decision(page, language, commit)
    scope = base + "scope/"
    links = page.locator("a[href]").evaluate_all("links=>links.map(a=>a.href)")
    target = scope if language == "en" and scope in links else scope + query
    if target not in links:
        raise AssertionError("Missing localized link to " + target)
    page.goto(target)
    expect(page.locator("#work [data-candidate]").first).to_be_visible()
    page.locator("#research summary").press("Enter")
    links = page.locator("#research a").evaluate_all("links=>links.map(a=>a.href)")
    for path, marker in {
        "prepare/": "#room[data-head]", "board/": "#record h1",
        "portfolio/": "#app[data-decision]", "replay/": "#date",
        "replay/#power": "#result", "replay/#dividends": "#list details",
    }.items():
        route, sep, fragment = path.partition("#")
        destination = base + route + (query if language == "zh-Hant" else "") + sep + fragment
        if destination not in links:
            raise AssertionError("Missing example link " + destination)
        page.goto(destination)
        expect(page.locator(marker).first).to_be_visible()
        expect(page.locator("html")).to_have_attribute("lang", language)
        page.locator("#wse-return > a:visible").press("Enter")
        expect(page.locator("#work [data-candidate]").first).to_be_visible()
        expect(page.locator("html")).to_have_attribute("lang", language)
        matches(page.url.split("?")[0], scope, "Return from " + path)
    no_overflow(page, "Scope 1 / " + language)
    page.locator("#wse-return > a:visible").press("Enter")
    decision(page, language, commit)
    page.goto(base + query + "#2330-tool-review", wait_until="commit")
    expect(page.locator("#app")).to_have_attribute("data-package", "2330-tool-review")
    expect(page.locator("html")).to_have_attribute("lang", language)
    matches(page.url, base + "portfolio/" + query + "#2330-tool-review", "Legacy link")


def mixed_versions(page, base, site):
    for folder, name, alert, marker in (
        ("scope/", "review.json", "#notice", "#work [data-candidate]"),
        ("prepare/", "0.json", "#error", "#room[data-head]"),
    ):
        url = base + folder + name
        altered = (site / folder / name).read_bytes() + b" "
        page.route(url, lambda route: route.fulfill(status=200, body=altered), times=1)
        page.goto(base + folder)
        expect(page.locator(alert)).to_contain_text("Reload")
        expect(page.locator(marker)).to_have_count(0)
        page.reload()
        expect(page.locator(marker).first).to_be_visible()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--site", required=True, type=Path)
    cli.add_argument("--zip", required=True, type=Path)
    args = cli.parse_args()
    site = args.site.resolve()
    manifest = archive_checks(site, args.zip)
    with sync_playwright() as pw, serve(partial(Mounted, directory=str(site))) as root:
        base = root.rstrip("/") + PREFIX
        browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
        for language, width in (("en", 1440), ("zh-Hant", 390)):
            page = browser.new_page(viewport={"width": width, "height": 844}, reduced_motion="reduce",
                                    is_mobile=width == 390, has_touch=width == 390)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
            page.on("request", lambda r: errors.append(r.url) if r.method != "GET" or "/api/" in r.url else None)
            routes(page, base, language, manifest["sourceCommit"])
            if language == "en":
                mixed_versions(page, base, site)
            matches(errors, [], "No submissions, API calls, broken requests or uncaught exceptions")
            page.close()
        local_chooser(browser)
        browser.close()
    print("Prepared decision ZIP, localized routes, portfolio aliases and mixed payload rejection passed.")


if __name__ == "__main__":
    main()
