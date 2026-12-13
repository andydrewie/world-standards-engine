"""Browser checks for a staged or live /film/ directory. Only sample playback of each master."""

import argparse
import os
from pathlib import Path
import subprocess
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen

from playwright.sync_api import expect, sync_playwright


PRODUCT = "4bf05a06ff82df5204fcf3781b820f62c4074ca1"
REPO = "https://github.com/andydrewie/world-standards-engine"
FORMATS = {"landscape": [1920, 1080], "portrait": [1080, 1920]}
TRACKS = {"en": "human review", "zh-Hant": "可送人工審查"}
FILES = {aspect + suffix + ".mp4" for aspect in FORMATS for suffix in ("", "-en", "-zh-Hant")}
FILES |= {lang + ext for lang in TRACKS for ext in (".srt", ".vtt")}


def check_files(base):
    # Read only the signature, including on local servers that ignore Range.
    for name in sorted(FILES | {"source.zip"}):
        if not name.endswith((".mp4", ".zip")):
            continue
        with urlopen(Request(base + name, headers={"Range": "bytes=0-31"}), timeout=30) as response:
            header = response.read(32)
            assert response.status in (200, 206)
            if name.endswith(".mp4"):
                assert header[4:8] == b"ftyp", name
            else:
                assert header.startswith(b"PK\x03\x04"), name

    for path, marker in (("docs/EXECUTIVE.md", b"Review your own order"),
                         ("research/chain/scenarios.py", b"example:retailer")):
        if urlsplit(base).hostname in {"localhost", "127.0.0.1", "::1"}:
            data = subprocess.check_output(["git", "show", f"{PRODUCT}:{path}"],
                                           cwd=Path(__file__).resolve().parents[2])
        else:
            with urlopen(f"{REPO}/blob/{PRODUCT}/{path}", timeout=30) as response:
                assert response.status == 200
                data = response.read()
        assert marker in data, path
    print("Both source references, six MP4 signatures and source ZIP signature passed.")


def check_downloads(page, lang):
    page.locator("#downloads summary").press("Enter")
    files = page.locator("#downloads a[download]")
    expect(files.first).to_be_visible()
    assert set(files.evaluate_all("links => links.map(a => a.getAttribute('href'))")) == FILES
    for ext in (".srt", ".vtt"):
        name = lang + ext
        with page.expect_download() as event:
            page.locator(f'#downloads a[href="{name}"]').press("Enter")
        assert event.value.suggested_filename == name
        data = event.value.path().read_text(encoding="utf-8-sig")
        assert "-->" in data and TRACKS[lang] in data, name
    expect(page.locator("#source-package[download]")).to_have_attribute("href", "source.zip")
    expect(page.locator("#source")).to_have_attribute("href", f"{REPO}/blob/{PRODUCT}/docs/EXECUTIVE.md")
    expect(page.locator("#scenario")).to_have_attribute("href", f"{REPO}/blob/{PRODUCT}/research/chain/scenarios.py")


def check_media(page, base, lang, aspect):
    video = page.locator("#film[playsinline][controls]")
    expect(video).to_be_visible()
    expect(page.locator("#" + aspect)).to_have_attribute("aria-pressed", "true")
    expect(page.locator("html")).to_have_attribute("data-aspect", aspect)
    page.wait_for_function("document.querySelector('#film').readyState >= 1")
    info = video.evaluate("""async v => {
        const img = new Image()
        img.src = v.poster
        await img.decode()
        return [v.currentSrc, v.videoWidth, v.videoHeight, v.duration, v.paused,
                v.poster, img.naturalWidth, img.naturalHeight]
    }""")
    assert info[0] == base + aspect + ".mp4" and info[1:3] == FORMATS[aspect], info
    assert abs(info[3] - 60) < 0.05 and info[4], info
    assert info[5] == base + aspect + ".jpg" and abs(info[6] / info[7] - info[1] / info[2]) < 0.01, info
    for code in TRACKS:
        track = video.locator(f'track[kind="captions"][srclang="{code}"]')
        expect(track).to_have_attribute("src", code + ".vtt")
        assert track.get_attribute("label")
    page.wait_for_function("""code => {
        const t = document.querySelector('track[srclang="' + code + '"]')
        return t.readyState === 2 && t.track.mode === 'showing' && t.track.cues.length
    }""", arg=lang)
    cues = video.evaluate("""v => Array.from(v.textTracks).filter(t => t.mode === 'showing')
        .map(t => Array.from(t.cues, c => [c.startTime, c.endTime, c.text]))""")
    assert len(cues) == 1
    rows = cues[0]
    assert all(0 <= start < end <= 60 and text.strip() for start, end, text in rows)
    assert all(a[1] <= b[0] for a, b in zip(rows, rows[1:]))
    assert rows[0][0] < 1 and rows[-1][1] > 59
    transcript = " ".join(text for _, _, text in rows)
    assert all(term in transcript for term in ("A1", "A2", TRACKS[lang])), transcript
    expect(page.locator("#caption-warning")).to_be_hidden()
    expect(page.locator("#fallback")).to_be_hidden()
    return len(rows)


def check_page(browser, base, lang, aspect, width, shots):
    phone = width == 390
    page = browser.new_page(viewport={"width": width, "height": 844 if phone else 960},
                            reduced_motion="reduce", is_mobile=phone, has_touch=phone)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    query = "?lang=zh-Hant" if lang == "zh-Hant" else ""
    response = page.goto(base + query)
    assert response.status == 200
    expect(page.locator("html")).to_have_attribute("lang", lang)
    expect(page.locator("html")).to_have_attribute("data-commit", PRODUCT)
    assert page.locator("#decision").evaluate("a => a.href") == urljoin(base, "../") + query
    count = check_media(page, base, lang, aspect)
    if shots:
        # Let Chromium dismiss its temporary media spinner before the poster capture.
        page.wait_for_timeout(1600)
        page.screenshot(path=shots / f"{lang}-{width}.png")
    video = page.locator("#film")
    video.press("Space")
    page.wait_for_function("document.querySelector('#film').currentTime > 0")
    video.press("Space")
    expect(video).to_have_js_property("paused", True)
    check_downloads(page, lang)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    # Force a real network failure on the keyboard-driven format switch.
    other = "portrait" if aspect == "landscape" else "landscape"
    rejected = []

    def fail(route):
        rejected.append(route.request.url)
        route.abort()

    page.route(base + other + ".mp4", fail)
    page.locator("#" + other).press("Enter")
    expect(page.locator("#fallback")).to_be_visible()
    assert rejected and set(rejected) == {base + other + ".mp4"}
    expect(page.locator("#fallback")).to_contain_text("無法播放" if lang == "zh-Hant" else "Playback failed")
    expect(page.locator("#open-mp4")).to_be_visible()
    expect(page.locator("#open-mp4")).to_have_attribute("href", f"{other}-{lang}.mp4")
    page.locator("#transcript summary").press("Enter")
    text = page.locator(f'#transcript [lang="{lang}"]')
    expect(text).to_be_visible()
    expect(text).to_contain_text(TRACKS[lang])
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    if shots:
        page.screenshot(path=shots / f"fallback-{lang}-{width}.png", full_page=True)

    target = "en" if lang == "zh-Hant" else "zh-Hant"
    page.route(base + target + ".vtt", fail)
    page.locator("#language").press("Enter")
    expect(page.locator("html")).to_have_attribute("lang", target)
    expect(page.locator("html")).to_have_attribute("data-aspect", other)
    expect(page.locator("#open-mp4")).to_have_attribute("href", f"{other}-{target}.mp4")
    expect(page.locator("#caption-warning")).to_be_visible()
    assert base + target + ".vtt" in rejected
    expect(page.locator("#open-mp4")).to_be_visible()
    expect(page.locator(f'#transcript [lang="{target}"]')).to_be_visible()
    page.locator("#language").press("Enter")
    expect(page.locator("html")).to_have_attribute("lang", lang)
    expect(page.locator("#caption-warning")).to_be_hidden()
    expect(page.locator("#fallback")).to_be_visible()
    assert not errors, errors
    page.close()
    print(lang, width, aspect, count, "cues, poster, keyboard playback, downloads and recovery passed.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--base", required=True, help="HTTP(S) URL ending in /film/")
    cli.add_argument("--shots", type=Path)
    args = cli.parse_args()
    if not args.base.endswith("/film/") or urlsplit(args.base).scheme not in {"http", "https"}:
        cli.error("Supply the full staged or published URL ending in /film/.")
    if args.shots:
        args.shots.mkdir(parents=True, exist_ok=True)
    check_files(args.base)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
        check_page(browser, args.base, "en", "landscape", 1440, args.shots)
        check_page(browser, args.base, "zh-Hant", "portrait", 390, args.shots)
        browser.close()


if __name__ == "__main__":
    main()
