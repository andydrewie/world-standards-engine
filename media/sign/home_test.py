"""Check the film on the public homepage plus the retained decision reader.

python media/sign/home_test.py SITE [--shots DIRECTORY]
The browser uses an ephemeral loopback server. Nothing is sent to Pages.
"""

import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import os
from pathlib import Path
import shutil
import sys
from threading import Thread
from time import monotonic

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from media.before.tests.playback import FilmHandler
from tests.scope import chain_ui, public_brief


PREFIX = "/world-standards-engine/"
SITE = "https://andydrewie.github.io" + PREFIX
PRODUCT = "4bf05a06ff82df5204fcf3781b820f62c4074ca1"


class Mounted(FilmHandler):
    def do_GET(self):
        if not self.path.startswith(PREFIX):
            self.send_error(404)
            return
        path = self.path[len(PREFIX):]
        # Run the original standalone tests against the new public reader too.
        if path.partition("?")[0] == "phone.html":
            path = "index.html" + path[len("phone.html"):]
        self.path = "/" + path
        super().do_GET()


def wait_media(video, predicate):
    # Playwright's string-based wait_for_function triggers unsafe-eval under the reader CSP.
    deadline = monotonic() + 20
    while not video.evaluate(predicate):
        if monotonic() > deadline:
            raise AssertionError("Media timeout " + predicate)
        video.page.wait_for_timeout(100)


def check_media(page, lang, shape):
    video = page.locator("#feature-film")
    clip = shape + ("-cmn" if lang == "zh-Hant" else "")
    expect(video).to_have_attribute("src", "before/" + clip + ".mp4")
    expect(video).to_have_attribute("poster", f"before/{shape}.jpg")
    track = video.locator("track")
    expect(track).to_have_attribute("src", "before/" + ("cmn" if lang == "zh-Hant" else "en") + ".vtt")
    expect(track).to_have_attribute("srclang", lang)
    wait_media(video, """v => {
        return v.readyState >= 2 && !v.seeking && v.textTracks.length === 1 &&
            v.textTracks[0].mode === 'showing' && v.textTracks[0].cues?.length;
    }""")
    info = video.evaluate("""v => [v.videoWidth, v.videoHeight, v.duration, v.controls,
                              v.textTracks[0].cues[4].text]""")
    assert info[:2] == ([1920, 1080] if shape == "landscape" else [1080, 1920]), info
    assert abs(info[2] - 59.4) < .05 and info[3] and "B" in info[4] and "C" in info[4], info
    expect(page.locator("#film-error")).to_be_hidden()


def inline(page, base, lang, shape, shots):
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda req: errors.append(req.url) if not req.url.startswith((base, "data:", "blob:")) else None)
    page.on("response", lambda res: errors.append(res.url) if res.status >= 400 else None)
    page.goto(base + "?lang=" + lang)
    page.evaluate("""() => window.csp = []""")
    page.evaluate("""() => addEventListener('securitypolicyviolation', e => csp.push(e.violatedDirective))""")
    expect(page.locator("#executive")).to_have_attribute("data-answer", "open")
    expect(page.locator("#sign-title")).to_contain_text("換了材料" if lang == "zh-Hant" else "Does approval")
    expect(page.locator("#try-brief")).to_contain_text("查看訂單範例" if lang == "zh-Hant" else "Review the sample order")
    button = page.locator("#start-film")
    video = page.locator("#feature-film")
    expect(button).to_be_visible()
    expect(video).to_have_js_property("paused", True)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.locator(".play-icon").evaluate("e => e.getBoundingClientRect().bottom <= innerHeight")
    assert video.evaluate("""async v => {
        const img = new Image();
        img.src = v.poster;
        await img.decode();
        return Math.abs(img.naturalWidth / img.naturalHeight - v.clientWidth / v.clientHeight) < 0.01;
    }""")
    if shots:
        page.screenshot(path=shots / f"home-{lang}-{shape}.png")
    button.tap() if shape == "portrait" else button.press("Enter")
    wait_media(video, "v => v.currentTime > .05")
    video.evaluate("v => v.pause()")
    check_media(page, lang, shape)
    video.evaluate("v => v.currentTime = 14.65")
    wait_media(video, """v => {
        return !v.seeking && v.textTracks[0].activeCues?.length;
    }""")
    if shots:
        page.screenshot(path=shots / f"playing-{lang}-{shape}.png")
    other = "en" if lang == "zh-Hant" else "zh-Hant"
    for selected in (other, lang):
        page.locator("#lang").press("Enter")
        expect(page.locator("html")).to_have_attribute("lang", selected)
        check_media(page, selected, shape)
        expect(page).to_have_title(("換了材料，原核准還有效嗎？" if selected == "zh-Hant" else "Does approval still apply?") + " · World Standards Engine")
        assert video.evaluate("v => v.paused && Math.abs(v.currentTime - 14.65) < .1")
        suffix = "?lang=zh-Hant" if selected == "zh-Hant" else ""
        expect(page.locator("#watch-before")).to_have_attribute("href", "before/" + suffix)
        expect(page.locator("#watch-film")).to_have_attribute("href", "film/" + suffix)
    page.locator("#try-brief").press("Enter")
    expect(page.locator("#executive")).to_be_focused()
    if shots:
        page.screenshot(path=shots / f"decision-{lang}-{shape}.png")
    page.locator("[data-trial=refused]").press("Enter")
    expect(page.locator("#executive")).to_have_attribute("data-answer", "no")
    assert video.evaluate("v => v.paused && Math.abs(v.currentTime - 14.65) < .1")
    page.locator("[data-trial=written]").press("Enter")
    expect(page.locator("#executive")).to_have_attribute("data-answer", "yes")
    page.locator("[data-trial=tested]").press("Enter")
    expect(page.locator("#executive")).to_have_attribute("data-answer", "open")
    page.emulate_media(media="print")
    expect(page.locator("#opening")).to_be_hidden()
    page.emulate_media(media="screen")
    assert not page.evaluate("window.csp")
    assert not errors, errors
    print(lang, shape, "playback, captions, switching, handoff and print passed", flush=True)


def headline_layout(browser, base):
    """Catch a stranded 嗎？ or a hidden review action at default browser text size."""
    page = browser.new_page()
    try:
        for lang in ("en", "zh-Hant"):
            page.goto(base + "?lang=" + lang)
            expect(page.locator("html")).to_have_attribute("lang", lang)
            for width, height in ((320, 640), (390, 844), (768, 1024), (900, 900),
                                  (1024, 768), (1280, 800), (1440, 960)):
                page.set_viewport_size(dict(width=width, height=height))
                lines = page.locator("#sign-title").evaluate(
                    "e=>Math.round(e.clientHeight/parseFloat(getComputedStyle(e).lineHeight))")
                assert lines == 2, (lang, width, lines)
                expect(page.locator("#try-brief")).to_be_in_viewport(ratio=1)
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    finally:
        page.close()


def recovery(browser, base, site):
    page = browser.new_page()
    page.route(base + "before/landscape.mp4", lambda route: route.abort())
    page.goto(base)
    page.locator("#start-film").press("Enter")
    expect(page.locator("#film-error")).to_be_visible()
    expect(page.locator("#film-still")).to_have_attribute("href", SITE + "before/")
    expect(page.locator("#watch-before")).to_be_visible()
    page.close()
    page = browser.new_page()
    page.route(base + "before/cmn.vtt", lambda route: route.abort())
    page.goto(base + "?lang=zh-Hant")
    page.locator("#start-film").press("Enter")
    expect(page.locator("#film-error")).to_contain_text("字幕")
    expect(page.locator("#watch-before")).to_have_attribute("href", "before/?lang=zh-Hant")
    page.close()
    page = browser.new_page()
    sent = []
    page.on("request", lambda req: sent.append(req.url) if req.url.startswith(("http:", "https:")) else None)
    # Load the exact document without a server. Managed browsers may disallow file URLs.
    page.context.set_offline(True)
    page.set_content((site / "index.html").read_text(encoding="utf8"))
    expect(page.locator("#feature-film")).to_be_hidden()
    expect(page.locator("#film-still")).to_be_visible()
    assert page.locator("#film-still img").evaluate("async img => { await img.decode(); return img.naturalWidth > 0; }")
    page.locator("#lang").press("Enter")
    expect(page.locator("#film-still")).to_have_attribute("href", SITE + "before/?lang=zh-Hant")
    page.locator("[data-trial=written]").press("Enter")
    expect(page.locator("#executive")).to_have_attribute("data-answer", "yes")
    assert not sent, sent
    page.close()
    print("MP4 and VTT failure recovery, disconnected in-memory fallback and prepared decision passed", flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path)
    cli.add_argument("--shots", type=Path)
    args = cli.parse_args()
    site = args.site.resolve()
    if args.shots:
        args.shots.mkdir(parents=True, exist_ok=True)
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(Mounted, directory=str(site))) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_port}" + PREFIX
        browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN") or shutil.which("chromium"))
        try:
            for lang, width, height in (("en", 1440, 960), ("zh-Hant", 390, 844)):
                mobile = width < 640
                options = dict(viewport={"width": width, "height": height},
                               is_mobile=mobile, has_touch=mobile, reduced_motion="reduce")
                page = browser.new_page(**options)
                inline(page, base, lang, "portrait" if mobile else "landscape", args.shots)
                page.close()
                page = browser.new_page(**options)
                public_brief.routes(page, base, lang, PRODUCT)
                chain_ui.exercise(page, base, True, lang, None, archived_home=True)
                page.close()
            headline_layout(browser, base)
            recovery(browser, base, site)
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    main()
