"""Exercise the generated bilingual treasury reader in Chromium with only loopback access."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from apps.treasury import public_site

WIDTHS = (320, 390, 768, 1366)
LANGS = ("en", "zh-Hant")
CASES = ("initial", "change", "limit", "cap", "original-amount", "seller", "renewed", "conflict", "withdrawn", "history")
HANDOFF = ("receipt.16", "receipt.17", "limit.request", "limit.result", "register")
TITLES = {
    "hold-proposal": ("Hold the advance", "暫緩預付"),
    "human-review": ("Refer for review", "送交權責人員審查"),
    "seek-evidence": ("Get more evidence", "補齊佐證"),
    "reassess": ("Reassess the file", "重新審查檔案"),
}
STATES = {
    "matched": ("Supported", "有佐證"),
    "supported": ("Supported", "有佐證"),
    "open": ("Open", "待查"),
    "block": ("Hold", "暫緩"),
    "conflict": ("Disputed", "有爭議"),
    "withdrawn": ("Withdrawn", "已撤回"),
    "wrong-scope": ("Different terms", "不適用於本次條件"),
}
TYPES = {".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml"}


def canonical(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def examples():
    names = {f"{key}.{kind}" for key in CASES for kind in ("request", "result")} | set(HANDOFF)
    records = {k: json.loads((public_site.CASES / f"{k}.json").read_bytes()) for k in names}
    for day, route in (("16", "hold-proposal"), ("17", "reassess")):
        comparison = records["receipt." + day]
        assert comparison["reviewedOn"] == "2026-12-" + day and comparison["handoff"] == route
        assert comparison["savedResultSha256"] == records["limit.result"]["digest"]
        assert comparison["statementSha256"] == sha256(canonical(records["register"])).hexdigest()
        assert comparison["savedPayment"]["minimumExcessMinor"] == 1_000_000
    return records


@contextmanager
def server():
    files = {"/treasury/" + name: content for name, content in public_site.assets().items()}

    files["/mark.svg"] = (public_site.WSE / "apps/scope/ui/mark.svg").read_bytes()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path = urlsplit(self.path).path
            if path == "/treasury/":
                path += "index.html"
            if path not in files:
                return self.send_error(404)
            self.send_response(200)
            self.send_header("Content-Type", TYPES[Path(path).suffix] + "; charset=utf-8")
            self.send_header("Content-Length", str(len(files[path])))
            self.end_headers()
            self.wfile.write(files[path])

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as http:
        worker = Thread(target=http.serve_forever, daemon=True)
        worker.start()
        try:
            yield f"http://127.0.0.1:{http.server_port}"
        finally:
            http.shutdown()
            worker.join()


def geometry(page, width):
    result = page.evaluate("""() => {
        const outside = [...document.querySelectorAll('a,select,button,h1,h2,h3,pre,code,details,summary,img,.card,.hero')]
          .filter(e => {const b = e.getBoundingClientRect(); return b.width && (b.left < -1 || b.right > innerWidth + 1)})
          .map(e => [e.tagName, e.className, e.textContent.slice(0, 40)]);
        return [innerWidth, document.documentElement.scrollWidth, outside];
    }""")
    assert result[0] == width and result[1] <= width + 1 and not result[2], (page.url, result)


def selected(page, key, tab):
    expect(page).to_have_url(page.url.split("#")[0] + f"#{key}/{tab}")
    expect(page.locator("select")).to_have_value(key)
    expect(page.locator("[aria-current=page]")).to_have_attribute("data-tab", tab)
    expect(page.locator("[data-content]:visible")).to_have_attribute("data-content", tab)
    for element in ("select", ".hero"):
        expect(page.locator(element)).to_be_visible(visible=tab not in ("desk", "diagram"))


def brief(page, records, key, lang, width):
    result = records[key + ".result"]
    route = result["handoff"]
    hero = page.locator(".hero")
    expect(hero).to_have_attribute("data-route", route)
    expect(hero.locator("h2")).to_have_text(TITLES[route][lang])
    expect(hero.locator(".wording")).to_have_text(result["nextStep"][lang])
    expect(hero.locator(".owner strong")).to_have_text(result["owner"][lang])
    expect(page.locator("[data-instruction]")).to_have_attribute("data-instruction", route)
    # The full history also contains later instructions. Only the dated one belongs in this view.
    advances = records[key + ".request"]["request"]["packet"]["context"]["advances"]
    dated = [a for a in advances if a["recordedOn"] <= result["cutoff"]][-1]
    identity = [dated[k] for k in ("beneficiaryId", "accountToken", "instructionRef")]
    assert hero.locator(".identity b").all_text_contents()[:3] == identity, (key, lang)
    amounts = [f"${result['exposure'][k] // 100:,}"
               for k in ("existingMinor", "advanceMinor", "grossMinor", "limitMinor")]
    assert hero.locator(".equation b").all_text_contents() == amounts, (key, lang)
    supported = sum(f["evaluation"] == "satisfied" for f in result["base"]["native"]["findings"])
    buyer = sum(item["state"] == "supported" for item in result["checks"])
    metrics = [f"{supported} / 12", f"{buyer} / 12", str(len(result["blocking"])), str(len(result["open"]))]
    assert page.locator(".metric strong").all_text_contents() == metrics, (key, lang)
    if key == "history":
        assert route == "reassess" and result["status"] == "human-review" and dated != advances[-1]
        expect(hero.locator(".flag")).to_contain_text(("Saved cutoff", "歷史截止日")[lang])
    geometry(page, width)


def findings(page, result, lang, width):
    panel = page.locator("[data-content=items]")
    panel.locator("details").evaluate_all("rows => rows.forEach(row => row.open = true)")
    rows = panel.locator(".rule").all_text_contents()
    native = sorted(result["base"]["native"]["findings"], key=lambda f: f["locator"])
    states = [f["evidenceReview"]["fit"] for f in native] + [f["state"] for f in result["checks"]]
    assert panel.locator(".rule em").all_text_contents() == [STATES[k][lang] for k in states]
    assert len(rows) == 24
    for row, finding in zip(rows[:12], native, strict=True):
        assert finding["question"][lang] in row
        assert all(item["ref"] in row for item in finding["evidenceReview"]["latest"])
    for row, finding in zip(rows[12:], result["checks"], strict=True):
        assert all(finding[k][lang] in row for k in ("title", "reason", "owner", "nextStep"))
        assert all(ref in row for ref in finding["refs"])
    for text, task in zip(panel.locator(".steps li").all_text_contents(), result["followUp"]["matters"], strict=True):
        assert task["owner"][lang] in text and task["request"][lang] in text
    geometry(page, width)


def download(page, records, name):
    with page.expect_download() as event:
        page.locator(f'[data-download="{name}"]:visible').click()
    saved = event.value
    assert saved.suggested_filename == f"WSE-{name}.json"
    assert canonical(json.loads(saved.path().read_bytes())) == canonical(records[name]), name


def exercise(page, records, width, captures):
    expect(page.locator("html")).to_have_class("ready")
    expect(page.locator(".preview")).to_be_hidden()
    assert page.locator("select option").evaluate_all("opts => opts.map(o => o.value)") == list(CASES)
    downloads = 0

    def switch(key, view):
        page.locator(f"[data-tab={view}]").click()
        selected(page, key, view)

    for lang, code in enumerate(LANGS):
        expect(page.locator("html")).to_have_attribute("lang", code)
        if lang:
            selected(page, "history", "items")
            switch("history", "summary")
        for key in CASES:
            page.locator("select").select_option(key)
            selected(page, key, "summary")
            brief(page, records, key, lang, width)
            if captures and key == "limit" and width in (390, 1366):
                page.evaluate("scrollTo(0, 0)")
                page.screenshot(path=captures / f"limit-{code}-{width}.png")
            if width != 390 and key != "limit":
                continue
            switch(key, "items")
            findings(page, records[key + ".result"], lang, width)
            switch(key, "files")
            for name in (key + ".request", key + ".result"):
                raw = page.locator(f'[data-raw="{name}"]')
                raw.locator("summary").click()
                expect(raw.locator("pre")).not_to_be_empty()
                assert canonical(json.loads(raw.locator("pre").text_content())) == canonical(records[name]), name
                if width == 390:
                    download(page, records, name)
                    downloads += 1
            geometry(page, width)
            switch(key, "summary")

        page.locator("[data-key=initial]").press("Enter")
        selected(page, "initial", "summary")
        switch("initial", "files")
        page.locator("select").select_option("history")
        selected(page, "history", "files")
        assert json.loads(page.locator(".card > pre").inner_text())["historicalOnly"] is True
        # A fixed handoff must still use the increase, even when the history file was selected.
        switch("history", "desk")
        cards = page.locator(".modules .card")
        expect(cards).to_have_count(2)
        expect(page.locator("[data-desk-guide]")).to_contain_text(
            ("matching request, full result and statement", "輸入檔、完整結果及登錄證明")[lang])
        for index, name in enumerate(HANDOFF[:2]):
            receipt = records[name]
            expect(cards.nth(index).locator("h2")).to_have_text(TITLES[receipt["handoff"]][lang])
            expect(cards.nth(index)).to_contain_text(receipt["nextStep"][lang])
        if width == 390:
            for name in HANDOFF:
                download(page, records, name)
                downloads += 1
        geometry(page, width)
        switch("history", "diagram")
        actual = page.locator("img.flow").evaluate("async im => {await im.decode(); return im.naturalWidth}")
        assert actual == (360 if width <= 720 else 1120), (code, width, actual)
        geometry(page, width)
        switch("history", "items")
        page.go_back()
        selected(page, "history", "diagram")
        page.go_forward()
        selected(page, "history", "items")
        page.locator("[data-language]").click()
    selected(page, "history", "items")
    expect(page.locator("html")).to_have_attribute("lang", "en")
    page.goto(page.url.split("#")[0] + "#__proto__/unknown")
    expect(page.locator("[data-content=summary]")).to_be_visible()
    expect(page.locator("select")).to_have_value("limit")
    return downloads


def visit(browser, origin, width, records, scripts, captures):
    context = browser.new_context(viewport={"width": width, "height": 850}, java_script_enabled=scripts,
                                  service_workers="block", reduced_motion="reduce", accept_downloads=True)
    problems = []

    def restrict(route):
        req = route.request
        if req.method == "GET" and req.url.startswith(origin + "/"):
            return route.continue_()
        problems.append((req.method, req.url[:120]))
        route.abort()

    def reject_socket(socket):
        problems.append("Unexpected WebSocket")
        socket.close()

    context.route("**/*", restrict)
    context.route_web_socket("**/*", reject_socket)
    context.add_init_script("addEventListener('securitypolicyviolation', e => console.error(e.violatedDirective))")
    page = context.new_page()
    page.set_default_timeout(6000)
    page.on("pageerror", lambda error: problems.append(str(error)))
    page.on("console", lambda msg: problems.append(msg.text) if msg.type == "error" else None)
    page.on("response", lambda r: problems.append((r.url, r.status)) if r.status >= 400 else None)
    try:
        page.goto(origin + "/treasury/")
        expect(page.locator('link[rel="icon"]')).to_have_attribute("href", "../mark.svg")
        downloads = 0
        if scripts:
            downloads = exercise(page, records, width, captures)
        else:
            for lang, code in enumerate(LANGS):
                expect(page.locator("html")).to_have_attribute("lang", code)
                expect(page.locator(".preview")).to_be_visible()
                expect(page.locator(".js:visible")).to_have_count(0)
                brief(page, records, "limit", lang, width)
                if not lang:
                    page.locator("[data-language]").click()
    finally:
        context.close()
    assert not problems, (width, scripts, problems)
    return downloads


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures", type=Path)
    args = parser.parse_args()
    records = examples()
    with server() as origin, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("WSE_CHROMIUM_BIN") or None)
        try:
            downloads = 0
            for width in WIDTHS:
                downloads += visit(browser, origin, width, records, True, args.captures)
                visit(browser, origin, width, records, False, args.captures)
                print(f"PASS {width}px, English and Traditional Chinese, interactive and static", flush=True)
        finally:
            browser.close()
    assert downloads == 50, downloads
    print(f"PASS {downloads} JSON downloads, matching saved files and receiver comparisons")


if __name__ == "__main__":
    main()
