"""Exercise the bilingual Before You Say Yes player with Playwright and H.264 Chromium.

Run python3 playback.py SITE [--shots DIR] against a site root containing before/.
Use --public instead of SITE to check the deployed edition. WSE_CHROMIUM_BIN
overrides system Chromium. Run the separate media audit to check encoded audio.
"""

import argparse
from contextlib import contextmanager
from functools import partial
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
from runpy import run_path
import shutil
from threading import Thread
from urllib.parse import urljoin

from playwright.sync_api import expect, sync_playwright


HERE = Path(__file__).resolve().parent
PACKAGE = "mandarin"
PUBLIC = "https://andydrewie.github.io/world-standards-engine/before/"
# Keep the original player test runnable against its own release. Its byte-range
# server and source references also ship in the combined production archive.
original = run_path(str(HERE.parent / "before/tests/playback.py"))
SIZES = original["SIZES"]
FILES = original["FILES"] | {"cmn.vtt", "cmn.srt"} | {
    f"{shape}-cmn{suffix}.mp4" for shape in SIZES for suffix in ("", "-zh-Hant")
}
TRANSCRIPTS = {"en": '#transcript .script[lang="en"]',
               "zh-Hant": '#transcript .script[lang="zh-Hant"]',
               "cmn": '#transcript-cmn[lang="zh-Hant"]'}


@contextmanager
def server_url(site):
    if site is None:
        yield PUBLIC
        return
    handler = partial(original["FilmHandler"], directory=str(site.resolve()))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/before/"
        finally:
            server.shutdown()


def compact(text):
    return "".join(text.split())


def scripts():
    mandarin = json.loads((HERE / "cues.json").read_text(encoding="utf-8"))
    return {
        name: [[start, end, compact(row[index])] for start, end, *row in cues]
        for name, cues, index in (("en", original["VOICE"], 0), ("zh-Hant", original["VOICE"], 1),
                                  ("cmn", mandarin, 1))
    }


def clean(shape, audio):
    return shape + ("-cmn" if audio == "cmn" else "") + ".mp4"


def captioned(shape, audio, lang):
    return shape + ("-cmn-zh-Hant" if audio == "cmn" else "-" + lang) + ".mp4"


def check_width(page):
    layout = page.evaluate("[document.documentElement.scrollWidth, innerWidth]")
    assert layout[0] <= layout[1], layout


def check_captions(page, lang, audio, cues):
    zh = "cmn" if audio == "cmn" else "zh-Hant"
    files = page.locator("#film track").evaluate_all(
        "tracks => tracks.map(t => [t.srclang, t.getAttribute('src')]).sort()")
    assert files == [["en", "en.vtt"], ["zh-Hant", zh + ".vtt"]], files
    page.wait_for_function("""lang => {
        const tracks = [...film.textTracks].filter(t => t.mode === 'showing');
        return tracks.length === 1 && tracks[0].language === lang && tracks[0].cues?.length;
    }""", arg=lang)
    rows = page.locator("#film").evaluate("""v => Array.from(
        [...v.textTracks].find(t => t.mode === 'showing').cues,
        c => [c.startTime, c.endTime, c.text])""")
    track = "en" if lang == "en" else zh
    actual = [[a, b, compact(text)] for a, b, text in rows]
    assert actual == cues[track], (track, actual)


def check_edition(page, base, lang, shape, audio, cues, position=None):
    root = page.locator("html")
    expect(root).to_have_attribute("lang", lang)
    expect(root).to_have_attribute("data-aspect", shape)
    expect(root).to_have_attribute("data-audio", audio)
    for button in ("audio-en", "audio-cmn", *SIZES):
        pressed = button in (shape, "audio-" + audio)
        expect(page.locator("#" + button)).to_have_attribute("aria-pressed", str(pressed).lower())
    expect(page.locator("#open-mp4")).to_have_attribute("href", captioned(shape, audio, lang))
    page.wait_for_function("""([src, pos]) => film.currentSrc === src && film.readyState >= 1 &&
        (pos == null || (!film.seeking && film.readyState >= 2 && Math.abs(film.currentTime-pos) < .1))""",
                           arg=[base + clean(shape, audio), position])
    video = page.locator("#film[controls][playsinline]")
    expect(video).to_be_visible()
    info = video.evaluate("""async v => {
        const img = new Image();
        img.src = v.poster;
        await img.decode();
        return [v.videoWidth, v.videoHeight, v.duration, v.paused,
                v.poster, img.naturalWidth, img.naturalHeight];
    }""")
    assert info[:2] == SIZES[shape] and abs(info[2] - 59.4) < .05 and info[3], info
    assert info[4] == base + shape + ".jpg" and abs(info[5] / info[6] - info[0] / info[1]) < .01, info
    check_captions(page, lang, audio, cues)
    expect(page.locator("#fallback")).to_be_hidden()
    expect(page.locator("#caption-warning")).to_be_hidden()
    if position is not None:
        page.wait_for_function("""() => [...film.textTracks].some(
            t => t.mode === 'showing' && t.activeCues?.length === 1)""")
        visible = {"cmn"} if audio == "cmn" else {lang}
        if lang == "en":
            visible.add("en")  # English translation remains beside the Mandarin read.
        for name, selector in TRANSCRIPTS.items():
            expect(page.locator(selector)).to_be_visible(visible=name in visible)
    check_width(page)


def check_downloads(page, base, shape, cues):
    page.locator("a[href='#downloads']").press("Enter")
    links = page.locator("#downloads a[download]")
    expect(links.first).to_be_visible()
    names = links.evaluate_all("links => links.map(a => a.getAttribute('href'))")
    assert sorted(names) == sorted(FILES), names
    expect(page.locator(f"#{PACKAGE}-package[download]")).to_have_attribute("href", f"{PACKAGE}.zip")
    assert page.request.head(base + f"{PACKAGE}.zip").ok
    check_width(page)
    for track, rows in cues.items():
        for fmt in ("vtt", "srt"):
            name = f"{track}.{fmt}"
            with page.expect_download() as event:
                page.locator(f'#downloads a[href="{name}"]').press("Enter")
            download = event.value
            assert download.suggested_filename == name
            data = download.path().read_text(encoding="utf-8-sig")
            parts = re.split(r"\n\s*\n", data.strip())
            if fmt == "vtt":
                assert parts.pop(0) == "WEBVTT"
            assert len(parts) == len(rows), name
            for block, (start, end, text) in zip(parts, rows):
                lines = block.splitlines()
                if lines[0].isdigit():
                    lines.pop(0)
                timing = lines.pop(0).replace(",", ".")
                assert timing == f"00:00:{start:06.3f} --> 00:00:{end:06.3f}", (name, timing)
                assert compact("".join(lines)) == text, (name, lines)

    # Request an actual decoded frame from each sharing cut, not just metadata.
    for suffix in ("-en", "-zh-Hant", "-cmn-zh-Hant"):
        name = shape + suffix + ".mp4"
        url = page.locator(f'#downloads a[href="{name}"]').evaluate("a => a.href")
        info = page.evaluate("""async src => {
            const v = document.createElement('video');
            v.muted = v.playsInline = true;
            v.src = src;
            let timer;
            try {
                const frame = new Promise(resolve => v.requestVideoFrameCallback(resolve));
                const timeout = new Promise((_, reject) => {
                    timer = setTimeout(() => reject(Error('No frame from ' + src)), 30000);
                });
                await Promise.race([Promise.all([v.play(), frame]), timeout]);
                return [v.videoWidth, v.videoHeight, v.duration];
            } finally {
                clearTimeout(timer);
                v.pause();
                v.removeAttribute('src');
                v.load();
            }
        }""", url)
        assert info[:2] == SIZES[shape] and abs(info[2] - 59.4) < .05, (name, info)


def check_failure(page, base, query, lang, shape, audio, shots):
    # Block one audio choice and the captions used by the opposite UI language.
    target = "en" if lang == "zh-Hant" else "zh-Hant"
    failed = "cmn" if audio == "en" else "en"
    page.route(base + clean(shape, failed), lambda route: route.abort())
    page.route(base + failed + ".vtt", lambda route: route.abort())
    page.goto(base + query)
    page.wait_for_function("film.readyState >= 1")
    page.locator("#audio-" + failed).press("Enter")
    expect(page.locator("#fallback")).to_be_visible()
    page.locator("#language").press("Enter")
    expect(page.locator("#caption-warning")).to_be_visible()
    expect(page.locator("#open-mp4")).to_have_attribute("href", captioned(shape, failed, target))
    page.locator("#transcript summary").press("Enter")
    expect(page.locator(TRANSCRIPTS[failed])).to_be_visible()
    if shots:
        page.screenshot(path=shots / f"fallback-{target}.png", full_page=True)
    check_width(page)
    page.locator("#language").press("Enter")
    expect(page.locator("#caption-warning")).to_be_hidden()
    expect(page.locator("#fallback")).to_be_visible()
    page.locator("#audio-" + audio).press("Enter")
    page.wait_for_function("film.readyState >= 1 && !film.error")
    expect(page.locator("#fallback")).to_be_hidden()


def check_page(browser, base, lang, shape, width, height, cues, shots):
    mobile = width < 640
    page = browser.new_page(viewport={"width": width, "height": height}, is_mobile=mobile,
                            has_touch=mobile, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    query = "?lang=zh-Hant" if lang == "zh-Hant" else ""
    audio = "en" if lang == "en" else "cmn"
    page.goto(base + query)
    expect(page.locator("html")).to_have_attribute("data-commit", original["SOURCE"])
    expect(page.locator("#tagline")).to_be_visible()
    for selector, path in (("#home", "../"), ("#decision", "../prepare/"), ("#one-change", "../film/")):
        assert page.locator(selector).evaluate("a => a.href") == urljoin(base, path) + query
    check_edition(page, base, lang, shape, audio, cues)
    video = page.locator("#film")
    box = video.bounding_box()
    assert box["height"] + box["y"] <= height + 2, box
    if shots:
        page.wait_for_timeout(1800)
        page.screenshot(path=shots / f"{lang}-{shape}.png")
    video.press("Space")
    page.wait_for_function("film.currentTime > 0")
    video.press("Space")
    expect(video).to_have_js_property("paused", True)
    video.evaluate("v => v.currentTime = 14")
    page.wait_for_function("!film.seeking && film.currentTime > 13.9")
    if shots:
        page.screenshot(path=shots / f"{lang}-{shape}-14s.png")
    page.locator("a[href='#transcript']").press("Enter")
    for key, selector in TRANSCRIPTS.items():
        text = page.locator(selector).text_content()
        assert compact(text) == "".join(row[2] for row in cues[key]), (key, text)

    # Cross every combination of voice, interface and framing at the same cue.
    other = "portrait" if shape == "landscape" else "landscape"
    alternate = "cmn" if audio == "en" else "en"
    translated = "zh-Hant" if lang == "en" else "en"
    for form, voice in ((shape, audio), (shape, alternate), (other, alternate), (other, audio)):
        if form != page.locator("html").get_attribute("data-aspect"):
            page.locator("#" + form).press("Enter")
        if voice != page.locator("html").get_attribute("data-audio"):
            page.locator("#audio-" + voice).press("Enter")
        check_edition(page, base, lang, form, voice, cues, 14)
        # Ensure all four masters advance, including both choices after a switch.
        video.press("Space")
        page.wait_for_function("film.currentTime > 14.1")
        video.press("Space")
        expect(video).to_have_js_property("paused", True)
        video.evaluate("v => v.currentTime = 14")
        page.locator("#language").press("Enter")
        check_edition(page, base, translated, form, voice, cues, 14)
        page.locator("#language").press("Enter")
    check_downloads(page, base, shape, cues)
    check_failure(page, base, query, lang, shape, audio, shots)
    assert not errors, errors
    page.close()
    print(f"{width}x{height} {lang}/{audio}/{shape} default, both voices and formats, "
          "caption cues, transcripts, switching, downloads and recovery passed.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path, nargs="?")
    cli.add_argument("--public", action="store_true", help=f"Test {PUBLIC}")
    cli.add_argument("--shots", type=Path)
    args = cli.parse_args()
    if bool(args.site) == args.public:
        cli.error("Pass a staged site root or --public")
    if args.site and not (args.site / "before/index.html").is_file():
        cli.error("Pass the site root containing before/index.html")
    if args.shots:
        args.shots.mkdir(parents=True, exist_ok=True)
    cues = scripts()
    with server_url(args.site) as base, sync_playwright() as pw:
        executable = os.getenv("WSE_CHROMIUM_BIN") or shutil.which("chromium")
        browser = pw.chromium.launch(executable_path=executable)
        try:
            check_page(browser, base, "en", "landscape", 1440, 900, cues, args.shots)
            check_page(browser, base, "zh-Hant", "portrait", 390, 844, cues, args.shots)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
