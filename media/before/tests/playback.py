"""Play and sample the two local Before You Say Yes masters, captions and sharing cuts.

Run with Python 3.12, Playwright and a Chromium build that supports H.264.
Pass the site root containing before/. WSE_CHROMIUM_BIN overrides system Chromium.
"""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import shutil
from threading import Thread
from urllib.parse import urljoin

from playwright.sync_api import expect, sync_playwright


SOURCE = "215845ad3c02b6d6a3ef14c1d5210d9608c983d0"
SIZES = {"landscape": [1920, 1080], "portrait": [1080, 1920]}
VOICE = json.loads((Path(__file__).resolve().parents[1] / "edit/voice.json").read_text(encoding="utf8"))
MOVIES = {f"{shape}{variant}.mp4" for shape in SIZES for variant in ("", "-en", "-zh-Hant")}
FILES = MOVIES | {f"{lang}.{fmt}" for lang in ("en", "zh-Hant") for fmt in ("vtt", "srt")}


class FilmHandler(SimpleHTTPRequestHandler):
    """Serve single byte ranges for video. Chromium needs a seekable local server."""

    def log_message(self, *args):
        pass

    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True  # Browser cancelled a request to switch editions.

    def send_head(self):
        self.remaining = None
        requested = self.headers.get("Range", "")
        match = re.fullmatch(r"bytes=(\d+)-(\d*)", requested)
        path = Path(self.translate_path(self.path))
        if not match or path.suffix != ".mp4" or not path.is_file():
            return super().send_head()
        total = path.stat().st_size
        start = int(match[1])
        end = min(total - 1, int(match[2])) if match[2] else total - 1
        if start > end:
            self.send_error(416)
            return None
        self.remaining = end - start + 1
        self.send_response(206)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes {start}-{end}/{total}")
        self.send_header("Content-Length", str(self.remaining))
        self.end_headers()
        stream = path.open("rb")
        stream.seek(start)
        return stream

    def copyfile(self, source, output):
        if self.remaining is None:
            return super().copyfile(source, output)
        while self.remaining:
            data = source.read(min(self.remaining, 65536))
            if not data:
                break
            output.write(data)
            self.remaining -= len(data)


def compact(text):
    return "".join(text.split())


def check_captions(page, lang):
    page.wait_for_function("""lang => Array.from(film.textTracks).some(t =>
        t.mode === 'showing' && t.language === lang && t.cues?.length)""", arg=lang)
    tracks = page.locator("#film").evaluate("""v => Array.from(v.textTracks)
        .filter(t => t.mode === 'showing')
        .map(t => Array.from(t.cues, c => [c.startTime, c.endTime, c.text]))""")
    assert len(tracks) == 1
    rows = tracks[0]
    assert all(0 <= start < end <= 59.4 and text.strip() for start, end, text in rows), rows
    assert all(a[1] <= b[0] for a, b in zip(rows, rows[1:])), rows
    spoken = compact("".join(row[2 if lang == "en" else 3] for row in VOICE))
    transcript = page.locator(f'#transcript .script[lang="{lang}"]').text_content()
    assert compact(transcript) == spoken, (lang, transcript)
    assert compact("".join(row[2] for row in rows)) == spoken, (lang, rows)
    return spoken


def check_downloads(page, lang, spoken):
    page.locator("a[href='#downloads']").press("Enter")
    links = page.locator("#downloads a[download]")
    expect(links.first).to_be_visible()
    assert set(links.evaluate_all("links => links.map(a => a.getAttribute('href'))")) == FILES
    for ext in ("srt", "vtt"):
        name = f"{lang}.{ext}"
        with page.expect_download() as event:
            page.locator(f'#downloads a[href="{name}"]').press("Enter")
        download = event.value
        assert download.suggested_filename == name
        text = download.path().read_text(encoding="utf-8-sig")
        parts = re.split(r"\n\s*\n", text.strip())
        body = "".join(part.split("-->", 1)[1].split("\n", 1)[1] for part in parts if "-->" in part)
        assert compact(body) == spoken, (name, body)


def check_sharing_files(page, base, shape):
    # These have captions in the picture. Verify that each file actually plays.
    for lang in ("en", "zh-Hant"):
        media = base + f"{shape}-{lang}.mp4"
        info = page.evaluate("""async src => {
            const v = document.createElement('video');
            v.muted = true;
            v.playsInline = true;
            v.src = src;
            await v.play();
            await new Promise(resolve => v.requestVideoFrameCallback(resolve));
            const info = [v.videoWidth, v.videoHeight, v.duration];
            v.pause();
            v.removeAttribute('src');
            v.load();
            return info;
        }""", media)
        assert info[:2] == SIZES[shape] and abs(info[2] - 59.4) < .05, (media, info)


def check_page(browser, base, lang, shape, width, height, shots):
    mobile = width < 640
    page = browser.new_page(viewport={"width": width, "height": height}, is_mobile=mobile,
                            has_touch=mobile, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    query = "?lang=zh-Hant" if lang == "zh-Hant" else ""
    page.goto(base + query)
    expect(page.locator("html")).to_have_attribute("lang", lang)
    expect(page.locator("html")).to_have_attribute("data-commit", SOURCE)
    expect(page.locator("#" + shape)).to_have_attribute("aria-pressed", "true")
    for selector, path in (("#home", "../"), ("#decision", "../prepare/"), ("#one-change", "../film/")):
        assert page.locator(selector).evaluate("a => a.href") == urljoin(base, path) + query
    video = page.locator("#film[controls][playsinline]")
    expect(video).to_be_visible()
    page.wait_for_function("film.readyState >= 1")
    info = video.evaluate("""async v => {
        const img = new Image();
        img.src = v.poster;
        await img.decode();
        return [v.currentSrc, v.videoWidth, v.videoHeight, v.duration, v.paused,
                v.poster, img.naturalWidth, img.naturalHeight];
    }""")
    assert info[0] == base + shape + ".mp4" and info[1:3] == SIZES[shape], info
    assert abs(info[3] - 59.4) < .05 and info[4], info
    assert info[5] == base + shape + ".jpg" and abs(info[6] / info[7] - info[1] / info[2]) < .01, info
    spoken = check_captions(page, lang)
    box = video.bounding_box()
    assert box["height"] + box["y"] <= height + 2, box
    if shots:
        page.wait_for_timeout(1800)  # Let native loading controls fade.
        page.screenshot(path=shots / f"{lang}-{shape}.png")
    video.press("Space")
    page.wait_for_function("film.currentTime > 0")
    video.press("Space")
    expect(video).to_have_js_property("paused", True)
    video.evaluate("v => v.currentTime = 14")
    page.wait_for_function("!film.seeking && film.currentTime > 13.9")
    if shots:
        page.screenshot(path=shots / f"{lang}-{shape}-14s.png")
    other = "portrait" if shape == "landscape" else "landscape"
    page.locator("#" + other).press("Enter")
    page.wait_for_function("""src => film.currentSrc === src && film.readyState >= 2 &&
        !film.seeking && Math.abs(film.currentTime - 14) < 0.1""", arg=base + other + ".mp4")
    target = "zh-Hant" if lang == "en" else "en"
    page.locator("#language").press("Enter")
    check_captions(page, target)
    page.locator("a[href='#transcript']").press("Enter")
    expect(page.locator(f'#transcript .script[lang="{target}"]')).to_be_visible()
    page.locator("#language").press("Enter")
    check_downloads(page, lang, spoken)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    check_sharing_files(page, base, shape)

    # Fresh navigation for failure checks keeps the alternate VTT out of the active track list.
    page.route(base + other + ".mp4", lambda route: route.abort())
    page.route(base + target + ".vtt", lambda route: route.abort())
    page.goto(base + query)
    page.wait_for_function("film.readyState >= 1")
    page.locator("#" + other).press("Enter")
    expect(page.locator("#fallback")).to_be_visible()
    page.locator("#language").press("Enter")
    expect(page.locator("#caption-warning")).to_be_visible()
    expect(page.locator("#open-mp4")).to_have_attribute("href", f"{other}-{target}.mp4")
    page.locator("#transcript summary").press("Enter")
    expect(page.locator(f'#transcript .script[lang="{target}"]')).to_be_visible()
    if shots:
        page.screenshot(path=shots / f"fallback-{target}.png", full_page=True)
    page.locator("#language").press("Enter")
    expect(page.locator("#caption-warning")).to_be_hidden()
    expect(page.locator("#fallback")).to_be_visible()
    assert not errors, errors
    page.close()
    print(lang, shape, info[3], "s, poster, playback, captions, transcript, switching, sharing files and recovery passed.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path)
    cli.add_argument("--shots", type=Path)
    args = cli.parse_args()
    if not (args.site / "before/index.html").is_file():
        cli.error("Pass the public site root containing before/index.html")
    if args.shots:
        args.shots.mkdir(parents=True, exist_ok=True)
    handler = partial(FilmHandler, directory=str(args.site.resolve()))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_port}/before/"
        executable = os.getenv("WSE_CHROMIUM_BIN") or shutil.which("chromium")
        browser = pw.chromium.launch(executable_path=executable)
        try:
            check_page(browser, base, "en", "landscape", 1440, 900, args.shots)
            check_page(browser, base, "zh-Hant", "portrait", 390, 844, args.shots)
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    main()
