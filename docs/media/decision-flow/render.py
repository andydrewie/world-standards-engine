"""Typeset the two Mermaid graphs for GitHub without its floating viewer controls.

The graph files own the words and edges. These fixed layouts deliberately reserve
different space for the return path and three report recipients at phone width.
"""
import argparse
from html import escape
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
INK, PAPER, TEAL, SUB = "#0c3436", "#fbf8ef", "#09685d", "#395d5c"
COPPER, GOLD, LINE = "#923f1c", "#ffce8a", "#9db7ad"
SANS = "Liberation Sans, Noto Sans CJK TC, sans-serif"
SERIF = "Liberation Serif, Noto Serif CJK TC, serif"


def render(graph, small):
    raw = graph.read_text()
    review = graph.stem.startswith("review")
    zh = graph.stem.endswith("zh")
    title = re.search(r"accTitle: (.*)", raw)[1]
    labels = {i: s.split("<br/>") for i, s in re.findall(r'    (\w+)\["(.*?)"\]', raw)}
    links = [line.strip() for line in raw.splitlines() if "-->" in line or "-. " in line]
    width, height = ((612, 912) if small else (1344, 474)) if review else (
        (612, 716) if small else (1344, 408))
    description = " · ".join(t for node in labels.values() for t in node)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title explanation" '
           f'lang="{"zh-Hant" if zh else "en"}" stroke-linejoin="round">',
           f'<title id="title">{escape(title)}</title><desc id="explanation">{escape(description)}</desc>']
    add = svg.append

    def rect(x, y, w, h, fill, stroke, r=13):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')

    def text(x, y, value, size=29, color=INK, bold=False, serif=False):
        add(f'<text x="{x}" y="{y}" text-anchor="middle" font-family="{SERIF if serif else SANS}" '
            f'font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(value)}</text>')

    def path(d, color=TEAL, dash=False):
        style = ' stroke-dasharray="10 8"' if dash else ""
        add(f'<path fill="none" stroke="{color}" stroke-width="4" d="{d}"{style}/>')

    def tip(x, y, angle=0, color=TEAL):
        add(f'<path transform="translate({x} {y}) rotate({angle})" d="M0 0L-16 -9V9Z" fill="{color}"/>')

    def card(key, x, y, w, h, mode="", size=29, subtitle=27, rows=None):
        bg, edge, ink, sub = {
            "": ("#fffef9", LINE, INK, SUB),
            "primary": (INK, INK, "#ffffff", GOLD),
            "person": ("#fbead8", "#c0764d", COPPER, COPPER),
            "brief": ("#e0f2e8", "#76aa98", TEAL, INK),
        }[mode]
        add(f'<g id="node-{key}">')
        rect(x, y, w, h, bg, edge)
        lines = rows or labels[key]
        assert "".join(lines).replace(" ", "") == "".join(labels[key]).replace(" ", "")
        cx = x + w / 2
        for i, line in enumerate(lines):
            lead = i == 0
            cy = y + h / 2 + 10 + (i - (len(lines) - 1) / 2) * 39
            text(cx, cy, line, size if lead else subtitle, ink if lead else sub, lead, mode == "primary" and lead)

        add("</g>")

    rect(1, 1, width - 2, height - 2, PAPER, "#d5dbcf", 20)
    if review:
        auth = "取得授權後" if zh else "If authorized"
        update = "新佐證" if zh else "New facts"
        assert links == ["p --> w", "r --> w", "w --> b --> d", f"d -->|{auth}| x", f"x -. {update} .-> w"]
        if small:
            card("p", 24, 28, 273, 122, size=27)
            card("r", 315, 28, 273, 122, size=27)
            path("M160 151V177H452V151 M306 177V199")
            tip(306, 212, 90)
            card("w", 45, 213, 522, 116, "primary", 37, 29)
            for top in (330, 484):
                path(f"M283 {top}v26")
                tip(283, top + 39, 90)
            card("b", 45, 370, 476, 113, "brief", 32, 28)
            card("d", 45, 524, 476, 113, "person", 32, 28)
            path("M283 638V695", COPPER)
            tip(283, 707, 90, COPPER)
            text(395, 681, auth, 27, COPPER)
            card("x", 45, 708, 476, 111, size=31)
            path("M283 821V866H352 M523 866H558V343", TEAL, True)
            tip(558, 331, -90)
            text(437, 875, update, 27, TEAL, True)
        else:
            card("p", 30, 38, 281, 117, size=28)
            card("r", 30, 191, 281, 117, size=28)
            path("M311 96H342V250H311 M342 173H361")
            tip(374, 173)
            card("w", 375, 92, 332, 162, "primary", 27, 27)
            path("M708 173H746 M1027 173H1064")
            tip(758, 173)
            tip(1076, 173)
            rows = ["決策摘要與 JSON", "哪些有依據？", "還缺什麼？"] if zh else None
            card("b", 759, 92, 267, 162, "brief", 28, 25, rows)
            rows = (["有權決策的人", "核准、退回修改", "或否決"] if zh else
                    ["Decision maker", "Approve, revise", "or decline"])
            card("d", 1077, 92, 237, 162, "person", 26, 25, rows)
            path("M1195 255V328", COPPER)
            tip(1195, 341, 90, COPPER)
            text(1080, 306, auth, 26, COPPER)
            card("x", 973, 342, 341, 105)
            path("M972 394H841 M669 394H541V270", TEAL, True)
            tip(541, 256, -90)
            text(755, 402, update, 28, TEAL, True)
    else:
        assert links == ["s --> lot", "lot --> f", "lot --> b", "lot --> a"]
        if small:
            card("s", 29, 28, 554, 115, size=32)
            path("M306 144V175")
            tip(306, 187, 90)
            card("lot", 29, 188, 554, 91, "primary", 35)
            path("M60 280V624")
            for i, key in enumerate("fba"):
                mid = 360 + i * 132
                path(f"M60 {mid}H92")
                tip(105, mid)
                card(key, 106, mid - 55, 477, 110, "brief", 31, 28)
        else:
            card("s", 31, 132, 343, 144, size=31)
            path("M375 204H434 M841 204H893 M893 78V330")
            tip(447, 204)
            card("lot", 448, 132, 392, 144, "primary", 32)
            for i, key in enumerate("fba"):
                mid = 78 + i * 126
                path(f"M893 {mid}H932")
                tip(944, mid)
                card(key, 945, mid - 52, 368, 104, "brief", 30)
    return "\n".join([*svg, "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for stem in ("review-en", "review-zh", "report-en", "report-zh"):
        for suffix in ("", "-small"):
            result = render(HERE / (stem + ".mmd"), bool(suffix))
            dest = HERE / (stem + suffix + ".svg")
            if args.check:
                if result != dest.read_text():
                    raise SystemExit(f"Regenerate {dest}")
            else:
                dest.write_text(result)
