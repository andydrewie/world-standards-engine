"""Produce a single bilingual homepage from the published Mandarin Pages snapshot."""

import argparse
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
from tempfile import NamedTemporaryFile


ROOT = Path(__file__).resolve().parent
PAGES = "4905f3f871513f091c53ccf5a96badf6bf586e03"
MANIFEST = "150ea41f2937d03e2245b7e313fedbcc5957d63e49c4d657e6bad3538ab41db1"
SITE = "https://andydrewie.github.io/world-standards-engine/"


def once(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("Unexpected public reader layout at " + old[:80])
    return raw.replace(old, new, 1)


def build(previous, read_source=None):
    """Reuse the exact archived decision payload, calculations, navigation and event handlers."""
    previous = Path(previous)
    manifest = (previous / "site-manifest.json").read_bytes()
    if sha256(manifest).hexdigest() != MANIFEST:
        raise ValueError("Use the Pages snapshot at " + PAGES)
    hashes = json.loads(manifest)["files"]

    def verified(path):
        data = (previous / path).read_bytes()
        if sha256(data).hexdigest() != hashes[path]:
            raise ValueError("Prior Pages file differs from manifest " + path)
        return data

    def asset(name):
        value = read_source("media/sign/" + name) if read_source else (ROOT / name).read_bytes()
        return value.decode("utf8")

    raw = verified("index.html").decode()
    poster = b64encode(verified("before/landscape.jpg")).decode("ascii")
    cover = once(asset("home.html"), "__FALLBACK_JPEG__", poster)
    css, js = asset("home.css"), asset("home.js")

    # Allow only same-origin playback and posters. No new script, API or form permissions.
    html = once(raw, "img-src data:;", "img-src data: 'self'; media-src 'self';")
    html = once(html, "<title>Decision brief · World Standards Engine</title>", f"""
<title>What are you really signing? · World Standards Engine</title>
<meta name="description" content="A packaging line could cost up to NT$710 million. See how World Standards Engine checks for compliance gaps and keeps an audit trail.">
<meta property="og:title" content="What are you really signing? · World Standards Engine">
<meta property="og:image" content="{SITE}before/landscape.jpg">""".strip())
    html = once(html, "</style>", css + "\n</style>")
    html = once(html, '<main class="frame">', '<main class="frame">\n' + cover)
    html = once(html, "function shell() {", js + "\nfunction shell() {\n  landing();")
    html = once(html, 'document.title=t("Decision brief","決策摘要")',
                'document.title=t("What are you really signing?","你簽下的，究竟是什麼？")')
    html = once(html, 't("All reviews","所有審查")', 't("Reviews","審查")')
    # Keep the original DOM ids and order controls. Move the film link next to its player.
    details = '${btn("work-toggle",t("Order details","訂單細節"),"primary")}'
    html = once(html, details, "")
    movie = next(line for line in raw.splitlines() if '<a id="watch-before"' in line)
    html = once(html, movie, "      " + details)
    html = once(html, '<h1 id="question">${pair(b.question)}</h1>',
                '<h2 id="question">${pair(b.question)}</h2>')
    html = html.replace("#executive h1", "#executive #question")
    html = once(html, 't("Same proposal. Change the evidence.","相同提案，切換佐證。")',
                't("Change the reply. Watch the next action.","切換回覆，看看下一步有何不同。")')
    html = once(html, 't("Test another change","比較其他變更")',
                't("What if the supplier changes the order?","如果供應商更改訂單呢？")')
    html = once(html, 't("What changes when a supplier changes?","供應商一變，哪些承諾受影響？")',
                't("Follow the requirements upstream","沿著供應鏈追溯要求")')
    html = once(html, "Choose a stage to see who buys what, where the evidence ends and what to ask for next.",
                "Follow a phone from raw materials to retail. Choose a stage to see what the buyer expects, what the records show and what to ask for next.")
    html = once(html, "選取階段，查看誰向誰採購、佐證到哪裡為止，以及下一步該查什麼。",
                "從原料到零售，逐段追蹤手機供應鏈。選一個階段，查看買方要求、現有佐證與下一步該問的問題。")
    payload = next(line for line in raw.splitlines() if line.startswith('<script type="application/json" id="data">'))
    if html.count(payload) != 1:
        raise ValueError("The prepared decision payload changed")
    return html.encode()


def write(previous, output, read_source=None):
    """Replace only the staged root HTML, including when staging shares prior hard links."""
    output = Path(output)
    if output.resolve().is_relative_to(Path(previous).resolve()):
        raise ValueError("Use a separate staging path")
    contents = build(previous, read_source)
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=output.parent, delete=False) as temp:
        temp.write(contents)
    Path(temp.name).chmod(0o644)
    Path(temp.name).replace(output)
    print("Homepage", output, "bytes", len(contents), "sha256", sha256(contents).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path, help="Prior Pages directory at " + PAGES)
    parser.add_argument("output", type=Path, help="Destination index.html outside the prior snapshot")
    args = parser.parse_args()
    write(args.previous, args.output)
