"""Render both Atlas indexes from the same catalog used for GitHub Pages."""
from html import escape
from pathlib import Path
from posixpath import relpath
from xml.etree import ElementTree
import argparse
import hashlib

from .catalog import PLATES, GROUPS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DOCS = ROOT / "docs/atlas"
PROJECT = "https://github.com/andydrewie/world-standards-engine"
LIVE = "https://andydrewie.github.io/world-standards-engine/atlas/"
GUIDES = ("README.md", "README.zh-Hant.md")
PAGES = ("index.html", "zh-Hant.html")
CODES = ("en", "zh")
TITLES = ("WSE Visual Atlas", "WSE 圖解導覽")


def relative(path):
    return relpath(path, "docs/atlas")


def markdown(lang):
    def t(en, zh):
        return (en, zh)[lang]
    code = CODES[lang]
    lines = [
        "# " + TITLES[lang],
        f"[{t('繁體中文','English')}]({GUIDES[1-lang]}) · "
        f"[{t('Open the interactive Atlas','開啟互動圖解')}]({LIVE}{PAGES[lang]}) · "
        f"[{t('How to edit these diagrams','圖解編輯方式')}](EDITING.md)",
        t("[**Commerce edition**](commerce/README.md) · Trace the parties, financing and evidence behind a semiconductor order.",
          "[**商務研究版**](commerce/README.zh-Hant.md) · 追查半導體訂單中的交易角色、融資與佐證。"),
        t("Start with **who decides**. Follow the cases to see what WSE can check. The final group asks how institutions could learn from decisions over time.",
          "先看**誰來做決定**，再從案例了解 WSE 能查核什麼。最後一組探討機構如何從歷次決策中學習。"),
        t("[Decision architecture](#architecture) · [Two mandates](#mandates) · [Four ambitions](#philosophy) · [Institutional memory](#memory)",
          "[決策架構](#architecture) · [兩套限額](#mandates) · [四個面向](#philosophy) · [組織記憶](#memory)"),
    ]
    for idx, group in enumerate(GROUPS):
        lines.append(f"**{group[lang]}** · " + " · ".join(
            f"[{p.title[lang]}](#{p.key})" for p in PLATES if p.section == idx))
    for i, p in enumerate(PLATES, 1):
        desktop, phone = [relative(p.path(code, small)) for small in (False, True)]
        group = GROUPS[p.section]
        lines.extend([
            f'<a name="{p.key}"></a>\n\n## {i:02} · {p.title[lang]}',
            f"**{group[lang]}** · {p.caption[lang]}",
            f'<picture>\n  <source media="(max-width: 760px)" srcset="{phone}">\n'
            f'  <img width="100%" src="{desktop}" alt="{escape(p.caption[lang])}">\n</picture>',
            f"[{t('View online','線上檢視')}]({LIVE}{PAGES[lang]}#{p.key}) · "
            f"[Mermaid]({relative(p.mermaid(code))}) · "
            f"[{t('Mobile','直式')} SVG]({phone}) · [{t('Wide','橫式')} SVG]({desktop}) · "
            f"[{t('Basis and limits','依據與限制')}]({relative(p.evidence)})",
        ])
    lines.append(t("Earlier study · [The original memory sketch](../media/decision-flow/history.mmd) and [its vector drawing](../media/decision-flow/history-print.svg).",
                   "早期研究 · [原始記憶模型](../media/decision-flow/history.mmd)與[向量圖](../media/decision-flow/history-print.svg)。"))
    return "\n\n".join(lines)+"\n"


def svg_bytes(path, small):
    data = (ROOT/path).read_bytes()
    root = ElementTree.fromstring(data)
    x, y, w, h = map(float, root.attrib["viewBox"].split())
    if not (w > 0 and h > 0 and (w < 900) == small):
        raise ValueError("Check the two layouts for "+path)
    for el in root.iter():
        if el.tag.rsplit("}", 1)[-1] in {"script", "image", "foreignObject"}:
            raise ValueError("Expected only static vector artwork in "+path)
        for name, value in el.attrib.items():
            if name.lower().startswith("on") or (name.endswith("href") and not value.startswith("#")):
                raise ValueError("External resource or event in "+path)
    return data


def page(lang, art, stamp):
    def t(en, zh):
        return (en, zh)[lang]
    language = t("en","zh-Hant")
    other = t("zh-Hant","en")
    code = CODES[lang]
    home = t("../reviews/", "../reviews/zh-Hant.html")
    review = t("../treasury/","../treasury/zh-Hant.html")
    list_items = []
    figures = []
    options = []
    for i, plate in enumerate(PLATES):
        key = plate.key
        title = escape(plate.title[lang])
        caption = escape(plate.caption[lang])
        group = GROUPS[plate.section]
        first = i == 0 or plate.section != PLATES[i-1].section
        if first:
            list_items.append(f'<h2>{group[lang]}</h2>')
            if i:
                options.append('</optgroup>')
            options.append(f'<optgroup label="{group[lang]}">')
        n = f"{i+1:02}"
        list_items.append(f'<a href="#{key}"><span>{n}</span> {title}</a>')
        options.append(f'<option value="{key}">{n}　{title}</option>')
        wide, mobile = art[key]
        source = plate.mermaid(code)
        text = escape((ROOT/source).read_text(encoding="utf-8"))
        next_plate = PLATES[(i+1)%len(PLATES)]
        prev_plate = PLATES[i-1]
        call = ""
        if key in ("treasury","mandates"):
            call = f'<a class="try" href="{review}">{t("Compare payment cases","比較預付款案例")}</a>'
        figures.append(f'''<article id="{key}" data-state="{plate.section}" aria-labelledby="title-{key}">
  <div class="meta"><span class="tag">{group[lang]}</span><span>{n} / {len(PLATES)}</span></div>
  <h2 id="title-{key}" tabindex="-1">{title}</h2>
  <p class="caption">{caption}</p>
  <figure>
    <a class="enlarge" href="{wide}" target="_blank" rel="noopener" aria-label="{t('Enlarge','放大')} · {title}">
      <picture>
        <source media="(max-width: 840px)" srcset="{mobile}">
        <img src="{wide}" alt="{caption}" loading="{'eager' if not i else 'lazy'}">
      </picture>
    </a>
    <figcaption><a class="wide" href="{wide}" target="_blank" rel="noopener">{t('Wide SVG', '橫式 SVG')}</a>
      <a href="{mobile}" target="_blank" rel="noopener">{t('Mobile SVG','直式 SVG')}</a>
      <a href="{PROJECT}/blob/main/{plate.evidence}">{t('Basis and limits','依據與限制')}</a>
      {call}
    </figcaption>
  </figure>
  <details><summary>{t("Edit the model in Mermaid","以 Mermaid 編輯模型")}</summary>
    <p>{t("Copy the diagram below into a Mermaid editor. The vector layouts are separately typeset for each screen size.",
          "複製下方原始碼至 Mermaid 編輯器。向量圖依畫面大小分別排版。")}</p>
    <a href="{PROJECT}/blob/main/{source}">{t("Open source on GitHub","到 GitHub 查看原始碼")}</a>
    <pre tabindex="0"><code>{text}</code></pre>
  </details>
  <div class="turn"><a href="#{prev_plate.key}">← {t('Previous','上一張')}</a>
    <a href="#{next_plate.key}">{escape(next_plate.title[lang])} →</a></div>
</article>''')
    return f'''<!doctype html>
<html lang="{language}"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'">
<title>{TITLES[lang]} · World Standards Engine</title>
<link rel="icon" href="../mark.svg">
<link rel="stylesheet" href="atlas.css?v={stamp}">
<script defer src="atlas.js?v={stamp}"></script>
</head><body>
<header><div class="frame top">
  <a href="{home}" class="brand"><svg aria-hidden="true" width="36" height="30" viewBox="0 0 44 32"><path d="M3 4 13 27 22 14 31 27 41 4" stroke="currentColor" fill="none" stroke-width="5"/><path d="M22 14 31 27 41 4" stroke="#ffca77" fill="none" stroke-width="5"/></svg>
  World Standards Engine</a>
  <a lang="{other}" hreflang="{other}" href="{PAGES[1-lang]}" id="language">{t('繁體中文','English')}</a>
</div></header>
<main class="frame">
  <div class="intro">
    <h1>{TITLES[lang]}</h1>
    <div class="jump">
      <a href="#architecture">{t('Architecture','決策架構')}</a>
      <a href="#mandates">{t('Experiment','限額實驗')}</a>
      <a href="#philosophy">{t('Four ambitions','四個面向')}</a>
    </div>
  </div>
  <div class="spread">
    <nav aria-label="{t('Diagram index','圖解索引')}">{''.join(list_items)}</nav>
    <div class="chooser"><select aria-label="{t('Choose a diagram','選擇圖解')}">{''.join(options)}</optgroup></select></div>
    <div class="plates">{''.join(figures)}</div>
  </div>
</main>
<footer class="frame"><a href="{home}">{t('Review a case','選擇審查案例')}</a><a href="{PROJECT}/blob/main/docs/atlas/{GUIDES[lang]}">GitHub</a></footer>
</body></html>'''.encode()


def assets():
    loop = (ROOT / "docs/JUDGMENT.md").read_text().split("```mermaid\n", 1)[1].split("```", 1)[0]
    if loop != (DOCS / "philosophy-en.mmd").read_text():
        raise ValueError("Keep the founder's four ambitions and the source graph together")
    files = {name:(HERE/name).read_bytes() for name in ("atlas.css", "atlas.js")}
    stamp = hashlib.sha256(b"".join(files.values())).hexdigest()[:12]
    for lang, code in enumerate(CODES):
        art = {}
        for plate in PLATES:
            if plate.key in art or not (ROOT/plate.evidence).is_file():
                raise ValueError(plate.key)
            images = []
            for small in (False, True):
                name = f"figures/{plate.key}-{code}{'-small' if small else ''}.svg"
                data = svg_bytes(plate.path(code, small), small)
                files[name] = data
                images.append(name+"?v="+hashlib.sha256(data).hexdigest()[:12])
            art[plate.key] = images
        files[PAGES[lang]] = page(lang, art, stamp)
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    site = assets()
    for lang, guide in enumerate(GUIDES):
        target = DOCS/guide
        expected = markdown(lang).encode()
        if args.check:
            if target.read_bytes() != expected:
                raise ValueError(f"Regenerate {guide} with python -m apps.atlas.build")
        else:
            target.write_bytes(expected)
    print(f"{len(PLATES)} models · {len(site)-4} vector layouts · two GitHub indexes and two web editions")
