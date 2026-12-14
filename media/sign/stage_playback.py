"""Apply versioned playback to a verified immutable Twin Pinions site snapshot.

Use a separate output folder. The initial distribution remains a public fallback.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
from distribution import ENTRY, EXPORTS, HERE, PIN, PORTRAIT, REV

SITE_ID = "7245bd1ba4df1e41e6a22ade2df8622503b831abcc731fdf770aadad176f29e2"


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def digest(data):
    return sha256(data).hexdigest()


def once(src, old, new):
    if src.count(old) != 1:
        raise ValueError(f"Review the delivery source before replacing {old[:50]}")
    return src.replace(old, new)


def theater():
    template = (HERE / "theater.html").read_text()
    page = template.replace("@@PIN@@", PIN).replace("@@PORTRAIT@@", PORTRAIT)
    return once(page, "@@HASHES@@", canonical(EXPORTS).decode())


def home(html):
    html = once(html, 'media-src \'self\';', f"media-src 'self' {PIN};")
    html = once(html, '(max-width: 640px) and (orientation: portrait)', PORTRAIT)
    html = once(html, 'film.src = "before/" + edition', f'film.src = "{PIN}" + edition')
    return once(html, '<a id="review-index"', '<a id="standards-index" class="quiet button" '
                'href="standards/${t("","?lang=zh-Hant")}">${t("Standards","規範")}</a><a id="review-index"')


def player(js):
    # Preserve explicit overrides. Let the display drive the default only.
    js = once(js, 'const aspect = ["landscape", "portrait"].includes(requested)',
              f'const display = matchMedia("{PORTRAIT}");\n  let manual = ["landscape", "portrait"].includes(requested);\n  const aspect = manual')
    js = once(js, 'matchMedia("(max-width:640px)").matches', 'display.matches')
    js = once(js, "else showCut(button.id, page.dataset.audio);",
              "else { manual = true; showCut(button.id, page.dataset.audio); }")
    js = once(js, 'selectLanguage(chinese);', '''display.addEventListener("change", () => {
    if (!manual) showCut(display.matches ? "portrait" : "landscape", page.dataset.audio);
  });
  selectLanguage(chinese);''')
    js = once(js, 'video.src = shape +', f'video.src = "{PIN}" + shape +')
    return once(js, 'byId("open-mp4").href = page.dataset.aspect',
                f'byId("open-mp4").href = "{PIN}" + page.dataset.aspect')


def film_page(html):
    html = once(html, 'A packaging line could cost up to NT$710 million. The buyer’s approval is on file. Why is the budget on hold? Watch in English or Mandarin.',
                'A buyer approved one revision. The factory plans to build another. Follow the records from a budget hold to a signature.')
    html = once(html, 'NT$710 million at stake. One letter puts the budget on hold. Would you sign?',
                'The buyer approved one revision. The factory plans to build another. Would you sign?')
    html = once(html, '預估最高要花新臺幣 7.1 億元，你會簽嗎？">NT$710 million at stake. Would you sign?',
                '客戶核准的是哪一版？">Which revision did the buyer approve?')
    html = once(html, 'src="player.js"', f'src="player.js?release={REV[:12]}"')
    return re.sub(r'href="([a-zA-Z0-9-]+\.mp4)"', lambda m: f'href="{PIN}{m[1]}"', html)


def build(base, output, link=False, compact=False):
    if output.exists() or output.resolve().is_relative_to(base.resolve()):
        raise ValueError("Choose a new, separate staging folder")
    raw = json.loads((base / "site-manifest.json").read_bytes())
    if digest(canonical(raw["files"])) != SITE_ID or raw["artifactId"] != SITE_ID:
        raise ValueError("Use distribution " + REV)
    output.mkdir(parents=True)
    files = {}
    for name, sha in raw["files"].items():
        src = base / name
        if src.is_symlink() or digest(src.read_bytes()) != sha:
            raise ValueError(f"Snapshot mismatch in {name}")
        if compact and name.startswith("before/") and name.endswith(".mp4"):
            continue
        dest = output / name
        dest.parent.mkdir(exist_ok=True, parents=True)
        if link:
            dest.hardlink_to(src)
        else:
            shutil.copyfile(src, dest)
        files[name] = sha
    for name, sha in EXPORTS.items():
        if raw["files"]["before/" + name] != sha:
            raise ValueError(f"Unapproved export {name}")

    def put(name, content):
        if isinstance(content, str):
            content = content.encode()
        tmp = output / (name + ".new")
        tmp.write_bytes(content)
        tmp.replace(output / name)
        files[name] = digest(content)

    def read(name):
        return (base / name).read_text()

    # Ship the same self-contained source finder as the reviewed GitHub download.
    # Verify regeneration with python -m wse.atlas_docs --check before staging.
    finder = HERE.parents[1] / "docs/standards/WSE.html"
    (output / "standards").mkdir(exist_ok=True)
    put("standards/index.html", finder.read_bytes())
    put("index.html", home(read("index.html")))
    put("before/index.html", film_page(read("before/index.html")))
    put("before/player.js", player(read("before/player.js")))
    put("before/twin-pinions.html", theater())
    refs = {"mediaCommit": REV, "entry": ENTRY, "distribution": PIN, "distributionFiles": EXPORTS}
    release = json.loads(read("before/release.json"))
    player_files = {k[7:]: v for k, v in files.items() if k.startswith("before/") and k != "before/release.json"}
    put("before/release.json", canonical({**release, **refs, "files": player_files}))
    site = {**raw, **refs, "standards": {"source": "docs/standards/WSE.html",
                                       "sha256": files["standards/index.html"]}, "files": files, "artifactId": digest(canonical(files))}
    (output / "site-manifest.json").write_bytes(canonical(site))
    print(site["artifactId"], len(files), "files")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("base", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--link", action="store_true", help="Use hard links to immutable input files")
    ap.add_argument("--compact", action="store_true", help="Serve the movies from the distribution only")
    build(**vars(ap.parse_args()))
