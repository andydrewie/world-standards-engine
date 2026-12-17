"""Compose the two reading widths. Run with Python 3 and Inkscape 1.4.

The companion Mermaid files preserve the logic independently of page layout.
Use --editable DIR to keep type live or --pdf DIR for individual reading pages.
"""
import argparse
from html import escape
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
PAPER, INK, TEAL = "#fbf8ef", "#103637", "#09645a"
GOLD, RUST, MUTED = "#f2c573", "#91401e", "#405958"
RULE, MINT = "#bdcfc4", "#e2f1e9"


def drawing(zh, phone):
    def l(a, b):
        return b if zh else a

    title = l("Can we pay the affiliate?", "可以改付給關係企業嗎？")
    desc = l(
        "Design proposal. Astra would draft a proposal from a document or recording and a spoken request. "
        "A person checks it against the sources. WSE evaluates the confirmed inputs. "
        "The example meets the buyer’s limit. Treasury and legal evidence remain open. "
        "Revise and check again when facts change. Only an authorized person can approve payment.",
        "構想。Astra 根據文件或螢幕錄影與口述擬稿，經人員核對後，再由 WSE 依規則審查。"
        "本例未超限，收款帳戶及清償效力仍待查證。條件變更須重新確認。付款須由有權人員另行核准。")
    width, height = (360, 764) if phone else (1120, 628)
    items = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
             f'viewBox="0 0 {width} {height}" lang="{l("en","zh-Hant")}" role="img" aria-labelledby="t d">',
             f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>']

    def rect(x, y, w, h, fill, stroke="none", r=10):
        items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
                     f'fill="{fill}" stroke="{stroke}"/>')

    def path(data, c=TEAL, sw=2, fill="none", dash="none"):
        items.append(f'<path d="{data}" fill="{fill}" stroke="{c}" stroke-width="{sw}" '
                     f'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{dash}"/>')

    def arrow(x, y, down=False, c=TEAL):
        path(f"M{x-6} {y-8}l6 8 6 -8" if down else f"M{x-8} {y-6}l8 6 -8 6", c, 2.6)

    def label(x, y, copy, size, c=INK, bold=False, serif=False, anchor="start"):
        family = (l("Liberation Serif", "Noto Serif CJK TC") if serif
                  else l("Liberation Sans", "Noto Sans CJK TC"))
        items.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                     f'font-family="{family}" font-weight="{700 if bold else 400}" '
                     f'fill="{c}">{escape(copy)}</text>')

    def icon(kind, x, y, c):
        items.append(f'<g transform="translate({x} {y})">')
        if kind == 0:
            path("M0 1h13l5 5v17H0zM12 1v6h6M4 11h8M4 16h5M23 10v5M27 6v13M31 2v21M35 8v10M39 10v5", c)
        if kind == 1:
            path("M0 1h18v24H0zM5 7h8M5 12h5M5 17h3M14 15l6 6 13 -15", c)
        if kind == 2:
            path("M0 4h8m5 0h16M0 13h18m5 0h6M0 22h5m5 0h19M8 1h5v6H8zM18 10h5v6h-5zM5 19h5v6H5z", c)
        items.append("</g>")

    steps = [
        (l("Astra drafts a proposal", "Astra 擬出提案"),
         l(("On screen    USD 40,000", "You say    “Pay the affiliate.”"),
           ("畫面金額　40,000 美元", "口述要求　「改付給關係企業。」"))),
        (l("You confirm the details", "你核對並確認內容"),
         l(("Check each field against its source.", "Resolve conflicting details first."),
           ("逐項核對原始文件與口述內容。", "有出入時，先釐清再送審。"))),
        (l("WSE checks the terms", "WSE 依規則審查"),
         l(("Check the cap and the evidence", "for paying the new recipient."),
           ("查核預付款總額是否超限，", "以及新收款人是否有權代收。")))]
    rect(1, 1, width-2, height-2, PAPER, RULE, 13)
    label(18 if phone else 36, 29 if phone else 41,
          l("WSE    /    DESIGN PROPOSAL", "WSE    /    設計構想"), 14 if phone else 18, RUST, True)
    label(17 if phone else 34, 64 if phone else 93, title,
          (25 if zh else 28) if phone else 47, INK, True, True)
    if not phone:
        label(1080, 87, l("Fictional order   /   USD", "模擬訂單   /   美元"), 20, MUTED, anchor="end")

    for i, (name, lines) in enumerate(steps):
        x, y = (17, 87 + i*133) if phone else (34 + i*362, 128)
        w, h = (296, 105) if phone else (328, 183)
        dark = i == 2
        accent = GOLD if dark else TEAL
        rect(x, y, w, h, INK if dark else "#fffefa", "none" if dark else RULE)
        if phone:
            items.append(f'<g transform="translate({x+14} {y+16})scale(.73)">')
            icon(i, 0, 0, accent)
            items.append("</g>")
            label(x+54, y+30, name, 19, "#ffffff" if dark else INK, True)
            for j, line in enumerate(lines):
                label(x+14, y+61+j*24, line, 16, "#ffffff" if dark else INK)
            path(f"M{x+148} {y+h}v24")
            arrow(x+148, y+h+24, True)
        else:
            icon(i, x+20, y+18, accent)
            label(x+307, y+39, f"0{i+1}", 20, accent, True, anchor="end")
            label(x+20, y+84, name, 25, "#ffffff" if dark else INK, True)
            for j, line in enumerate(lines):
                label(x+20, y+120+j*29, line, 19, "#ffffff" if dark else INK)
            if i < 2:
                path(f"M{x+w} {y+91}h29")
                arrow(x+w+29, y+91)
            else:
                path("M922 311v65")
                arrow(922, 376, True)

    if phone:
        # The revision path goes back to the person checking the terms.
        path("M313 531H338V273H318", RUST, 2, dash="5 5")
        path("M324 267l-7 6 7 6", RUST, 2.2)
        rect(17, 486, 296, 178, MINT)
        label(31, 513, l("SAMPLE BRIEF   /   JSON", "審查摘要範例   /   JSON"), 14, TEAL, True)
        label(31, 543, l("At the cap. Seek evidence.", "剛好達到上限，仍須查證"), 20, INK, True)
        label(31, 570, l("$60,000 + $40,000 = $100,000", "6 萬 ＋ 4 萬 ＝ 10 萬美元"), 17)
        label(31, 599, l("Treasury must verify the account.", "財務須獨立核對新的收款帳戶。"), 16)
        label(31, 622, l("Legal must check if paying the", "法務須確認改付給關係企業後，"), 16)
        label(31, 645, l("affiliate would settle the debt.", "是否確實清償貨款。"), 16)
        label(18, 689, l("Terms changed? Check again.", "條件有變？請重新核對。"), 16, RUST, True)
        path("M18 707H342", RULE, 1)
        label(18, 730, l("Payment requires separate", "付款須由獲授權的人員"), 17, INK, True)
        label(18, 751, l("approval by an authorized person.", "在 WSE 之外另行核准。"), 17, INK, True)
    else:
        path("M196 380V346H560V316", RUST, 2, dash="6 5")
        path("M554 324l6 -8 6 8", RUST, 2.5)
        label(244, 337, l("Terms changed? Check again.", "條件有變，回到核對步驟"), 18, RUST, True)
        rect(34, 380, 1052, 155, MINT)
        label(56, 414, l("SAMPLE BRIEF   /   JSON", "審查摘要範例   /   JSON"), 18, TEAL, True)
        label(56, 458, l("At the cap. Seek evidence.", "剛好達到上限，仍須查證"), 30, INK, True)
        label(56, 499, l("$60,000 + $40,000 = $100,000", "6 萬 ＋ 4 萬 ＝ 10 萬美元"), 25)
        path("M510 401V514", "#a3c9ba", 1.5)
        label(540, 430, l("Treasury must verify the account independently.", "財務須透過獨立管道核對新的收款帳戶。"), 22, INK, True)
        label(540, 471, l("Legal must check whether paying the affiliate", "法務須確認改付給關係企業後，"), 22)
        label(540, 500, l("would settle the debt.", "是否確實清償貨款。"), 22)
        label(35, 588, l("Outside WSE", "WSE 以外"), 22, RUST, True)
        label(230, 588, l("Only an authorized person can approve payment.", "付款須由具備權限的人員另行核准。"), 24, INK, True)
    return "\n".join(items + ["</svg>", ""])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--editable", type=Path)
    mode.add_argument("--pdf", type=Path)
    mode.add_argument("--check", action="store_true")
    opt = cli.parse_args()
    dest = opt.editable or opt.pdf or HERE
    if (opt.editable or opt.pdf) and dest.resolve() == HERE:
        cli.error("Choose a separate directory for editable or PDF exports")
    dest.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        for zh in (False, True):
            lang = "zh" if zh else "en"
            if opt.check:
                page = HERE / ("README.zh-Hant.md" if zh else "README.md")
                graph = (HERE / f"{lang}.mmd").read_text(encoding="utf-8")
                if f"```mermaid\n{graph}```" not in page.read_text(encoding="utf-8"):
                    raise ValueError(f"Sync the Mermaid block in {page.name} with {lang}.mmd")
            for phone in (False, True):
                name = lang + ("-phone" if phone else "")
                live = drawing(zh, phone)
                source = Path(tmp)/(name+".svg")
                source.write_text(live, encoding="utf-8")
                if opt.editable:
                    (dest/source.name).write_text(live, encoding="utf-8")
                    continue
                out = Path(tmp)/("art.pdf" if opt.pdf else "art.svg")
                args = ["inkscape", str(source), "--export-filename="+str(out)]
                if not opt.pdf:
                    args += ["--export-plain-svg", "--export-text-to-path"]
                subprocess.run(args, check=True)
                target = dest/(name+out.suffix)
                if opt.check:
                    if target.read_bytes() != out.read_bytes():
                        raise ValueError(f"Rebuild {target.name}")
                else:
                    target.write_bytes(out.read_bytes())


if __name__ == "__main__":
    main()
