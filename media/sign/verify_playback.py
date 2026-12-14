"""Exercise the actual film from the GitHub link, rotation, languages and explicit overrides."""
import argparse
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from distribution import ENTRY, PIN


def test(browser, url, wide, chinese, shots):
    dims = {"width": 1366 if wide else 390, "height": 850 if wide else 844}
    ctx = browser.new_context(viewport=dims, has_touch=not wide, is_mobile=not wide)
    page = ctx.new_page()
    page.set_default_timeout(90000)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    suffix = "?lang=zh-Hant" if chinese else ""
    result = page.goto(url + suffix, wait_until="domcontentloaded")
    assert result.ok, result.status
    movie = page.locator("#movie")

    def check(shape, voice, expect_position=None):
        name = shape + ("-cmn-zh-Hant" if voice else "-en") + ".mp4"
        assert page.locator("#save").get_attribute("href") == PIN + name
        assert page.locator("#try").get_attribute("href") == "../reviews/" + ("zh-Hant.html" if voice else "")
        assert ("簽名" if voice else "signing") in page.locator("#boundary").inner_text()
        page.wait_for_function("movie.readyState >= 2 && !movie.seeking")
        w, h, length, src, pos = movie.evaluate(
            "v=>[v.videoWidth,v.videoHeight,v.duration,v.currentSrc,v.currentTime]")
        assert (w, h) == ((1080, 1920) if shape == "portrait" else (1920, 1080)), (w,h)
        assert abs(length - 59.4) < .01 and (src == PIN + name or src.startswith("blob:")), src
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        if expect_position is not None:
            assert abs(pos - expect_position) < .16, (pos, expect_position)
        print(dims["width"], name, "ready", pos, flush=True)

    first = "landscape" if wide else "portrait"
    check(first, chinese)
    movie.evaluate("v=>{v.muted=true; return v.play()}")
    page.wait_for_function("movie.currentTime > .22")
    movie.evaluate("v=>v.pause()")
    for sec in [39.9, 53.85]:
        movie.evaluate("(v,t)=>v.currentTime=t", sec)
        page.wait_for_function("t=>movie.readyState>=2 && !movie.seeking && Math.abs(movie.currentTime-t)<.1",arg=sec)
        if shots:
            shots.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=shots/f"{first}-{chinese}-{sec}.jpg", quality=86)
    if not wide:
        page.set_viewport_size({"width":844, "height":390})
        page.wait_for_function("document.documentElement.dataset.shape==='landscape'")
        check("landscape", chinese, 53.85)
        page.locator("#switch").click()
        assert "aspect=portrait" in page.url
        check("portrait", chinese, 53.85)
        page.set_viewport_size(dims)
        check("portrait", chinese, 53.85)
    else:
        page.set_viewport_size({"width": 490, "height": 808})
        check("landscape", chinese, 53.85)
        page.locator("#voice").click()
        check("landscape", not chinese, 53.85)
    movie.evaluate("v=>{v.muted=true; v.currentTime=v.duration-.3; return v.play()}")
    page.wait_for_function("movie.ended")
    final_voice_chinese = not chinese if wide else chinese
    assert ("預算" if final_voice_chinese else "budget") in page.locator("#boundary").inner_text()
    assert not errors, errors
    ctx.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--url", default=ENTRY)
    ap.add_argument("--shots", type=Path)
    args = ap.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
        for desktop, zh in [(False, True), (True, False), (False, False), (True, True)]:
            test(browser, args.url, desktop, zh, args.shots)
        browser.close()
