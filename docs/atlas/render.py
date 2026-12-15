"""Draw the local review and the founder's hypothesis from the Mermaid sources.

Run python docs/atlas/render.py with Inkscape 1.4 and Liberation and Noto CJK
fonts. --editable DIR also saves live-type SVGs for editing in a vector editor.
The published SVGs have outlined labels and embedded checksums. --check needs
only Python, and --bounds additionally runs the repository's Chromium checks.
"""

import argparse
from hashlib import sha256
from html import escape
from itertools import product
import os
from pathlib import Path
import re
from shutil import which
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
SVG = "{http://www.w3.org/2000/svg}"
ET.register_namespace("", SVG[1:-1])
PAPER, WHITE, INK, SUB = "#fbf8ef", "#fffefa", "#0c3436", "#335655"
TEAL, MINT, LINE = "#09685d", "#e0f2e8", "#9db7ad"
COPPER, PEACH, GOLD = "#923f1c", "#ffead4", "#ffce8a"
SANS = "Liberation Sans, Noto Sans CJK TC, sans-serif"
SERIF = "Liberation Serif, Noto Serif CJK TC, serif"


def graph(name, zh):
    """The layout fixes the connections. Keep wording in the editable graphs."""
    source = (HERE / f"{name}-{'zh' if zh else 'en'}.mmd").read_text()
    words = {key: value.split("<br/>") for key, value in
             re.findall(r'^ +(?:subgraph )?(\w+)\["(.+)"\]$', source, re.M)}
    edges = [s.strip() for s in source.splitlines() if "-->" in s or ".->" in s]
    if name == "architecture":
        assert list(words) == ["review", "proposal", "engine", "brief", "outside", "human", "action"]
        title = re.search(r"accTitle: (.+)", source)[1]
        desc = re.search(r"accDescr: (.+)", source)[1]
        loop = re.search(r"brief -\. (.+) \.-> proposal", source)[1]
        auth, refer = re.findall(r"-->\|(.+?)\|", source)
        assert edges == ["proposal --> engine", "engine --> brief", f"brief -. {loop} .-> proposal",
                         f"human -->|{auth}| action", f"brief -->|{refer}| human"]
        words.update(loop=loop, auth=auth, refer=refer)
    else:
        if not zh:
            included = (HERE.parent / "JUDGMENT.md").read_text().split("```mermaid\n", 1)[1]
            assert source == included.split("```", 1)[0], "Check the founder's original diagram."
        assert source.startswith("flowchart BT\n") and list(words) == list("ABCD")
        loop = re.search(r"D -->\|(.+)\| A", source)[1]
        assert edges == ["A --> B", "B --> C", "C --> D", f"D -->|{loop}| A"]
        title = "待驗證的研究假設" if zh else "Research hypothesis"
        guide = "從第 1 層往上讀" if zh else "Read up from 1"
        desc = " · ".join([guide, *(" — ".join(node) for node in words.values()), loop])
        words.update(guide=guide, loop=loop)
    return title, desc, words


class Drawing:
    def __init__(self, small, zh, title, desc, height):
        self.small = small
        width = 360 if small else 1120
        self.items = [
            f'<svg xmlns="{SVG[1:-1]}" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" lang="{"zh-Hant" if zh else "en"}" '
            'role="img" aria-labelledby="title" aria-describedby="summary" '
            'stroke-linecap="round" stroke-linejoin="round">',
            f'<title id="title">{escape(title)}</title><desc id="summary">{escape(desc)}</desc>']
        self.rect(1, 1, width-2, height-2, PAPER, "#d5dbcf", 16)

    def rect(self, x, y, w, h, bg, line="none", r=10):
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
                          f'fill="{bg}" stroke="{line}" stroke-width="{1.4 if self.small else 2}"/>')

    def path(self, d, color=TEAL, fill="none", weight=None, dashed=False):
        pattern = ' stroke-dasharray="6 6"' if dashed else ""
        weight = weight or (2.2 if self.small else 3.5)
        self.items.append(f'<path d="{d}" stroke="{color}" stroke-width="{weight}" '
                          f'fill="{fill}"{pattern}/>')

    def tip(self, x, y, angle=0, color=TEAL):
        shape = "M0 0L-9 -5V5Z" if self.small else "M0 0L-14 -8V8Z"
        self.items.append(f'<path transform="translate({x} {y}) rotate({angle})" '
                          f'd="{shape}" fill="{color}"/>')

    def text(self, x, base, label, size, color=INK, bold=False, serif=False, anchor="start"):
        self.items.append(f'<text x="{x}" y="{base}" text-anchor="{anchor}" fill="{color}" '
                          f'font-size="{size}" font-family="{SERIF if serif else SANS}" '
                          f'font-weight="{700 if bold else 400}">{escape(label)}</text>')

    def art(self, key, x, y, scale):
        """Original line drawings on 80-unit squares."""
        self.items.append(f'<g transform="translate({x} {y}) scale({scale})" aria-hidden="true">')

        def draw(d, fill="none", color=INK):
            self.path(d, color, fill, 5.2 if scale < .5 else 3.4)

        if key == "proposal":
            draw("M6 16H53V75H6Z", MINT, TEAL)
            draw("M15 6H48L62 20V66H15Z", WHITE)
            draw("M48 6V20H62", GOLD)
            draw("M25 23H37M25 33H44M25 43H34", color=TEAL)
            draw("M39 49L66 22Q69 19 72 22L77 27Q79 29 76 32L49 59L35 63Z", GOLD)
            draw("M39 49L49 59M61 27L71 37M36 62L40 58")
        elif key == "brief":
            draw("M15 12H68V75H15Z", MINT, TEAL)
            draw("M7 5H60V67H7Z", WHITE)
            draw("M7 5H60V22H7Z", GOLD)
            draw("M17 34H43M17 44H30M17 54H25", color=TEAL)
            draw("M39 37H77V67H39Z", TEAL)
            draw("M51 46L45 52L51 58M65 46L71 52L65 58M60 44L56 60", color=WHITE)
        elif key == "human":
            draw("M15 23A15 15 0 1 0 45 23A15 15 0 1 0 15 23Z", WHITE)
            draw("M4 70V64Q4 45 30 45Q56 45 56 64V70Z", GOLD)
            draw("M29 47V58", color=COPPER)
            draw("M42 44H75V75H42Z", WHITE)
            draw("M49 60L56 66L69 52", color=COPPER)
        elif key == "action":
            draw("M4 9H69V57H4Z", WHITE)
            draw("M4 9H69V23H4Z", GOLD)
            draw("M13 16H15M22 16H24M13 33H42M13 44H32", color=COPPER)
            draw("M32 58V69M18 70H46")
            draw("M40 39L75 53L60 58L55 73Z", GOLD)
        else:
            # The three small marks identify the review inputs.
            if key == "requirements":
                draw("M10 9H67V71H10ZM23 25H54M23 40H54M23 55H42", color=GOLD)
            elif key == "evidence":
                draw("M6 14H73V71H6ZM6 32H73M22 6V22M57 6V22M22 45H34M44 45H56M22 57H34", color=GOLD)
            elif key == "intent":
                draw("M39 8A32 32 0 1 1 7 40A32 32 0 0 1 39 8ZM39 24A16 16 0 1 0 55 40"
                     "A16 16 0 0 0 39 24ZM39 40L71 8M58 8H71V21", color=GOLD)
        self.items.append("</g>")

    def svg(self):
        return "\n".join([*self.items, "</svg>", ""])


def architecture(zh, small):
    title, desc, words = graph("architecture", zh)
    d = Drawing(small, zh, title, desc, 786 if small else 570)
    d.text(21 if small else 31, 35 if small else 44, words["review"][0], 19 if small else 26, TEAL, True)
    d.path("M154 29H263" if small else "M212 36H1005", LINE, weight=1.5)

    def step(key, art_x, art_y, scale, x, y, centered=False):
        outside = key in ("human", "action")
        heading, first, second = words[key]
        anchor = "middle" if centered else "start"
        d.items.append(f'<g id="step-{key}">')
        d.art(key, art_x, art_y, scale)
        d.text(x, y, heading, 24 if small else 39, COPPER if outside else INK, True, True, anchor)
        for i, line in enumerate([first, second]):
            d.text(x, y + (26 + 23*i if small else 38 + 32*i), line, 18 if small else 26, SUB, anchor=anchor)
        d.items.append("</g>")

    d.items.append('<g id="node-engine">')
    if small:
        d.rect(34, 165, 310, 147, INK)
        d.text(189, 198, words["engine"][0], 25, GOLD, True, True, "middle")
        d.path("M59 212H318", "#658f84", weight=1.3)
    else:
        d.rect(370, 65, 380, 241, INK)
        d.text(560, 116, words["engine"][0], 43, GOLD, True, True, "middle")
        d.path("M399 137H721", "#658f84", weight=1.7)
    for i, (key, text) in enumerate(zip(("requirements", "evidence", "intent"), words["engine"][1:], strict=True)):
        if small:
            d.art(key, 91, 222 + 28*i, .28)
            d.text(127, 240 + 28*i, text, 19, WHITE)
        else:
            d.art(key, 412, 156 + 47*i, .41)
            d.text(465, 183 + 47*i, text, 28, WHITE)
    d.items.append("</g>")

    if small:
        step("proposal", 39, 65, .75, 111, 75)
        d.rect(34, 345, 310, 90, MINT, LINE)
        step("brief", 39, 361, .75, 111, 374)
        for y in (136, 316):
            d.path(f"M189 {y}v18")
            d.tip(189, y+25, 90)

        # The work can return for another review or go to an authorized person.
        d.path("M284 436V451Q284 465 270 465H265M62 465H29Q15 465 15 451V107Q15 94 28 94H32", dashed=True)
        d.tip(38, 94)
        loop = words["loop"].replace("，", "，\n") if zh else words["loop"].replace(" or ", "\nor ")
        a, b = loop.splitlines()
        d.text(163, 459, a, 18, TEAL, True, anchor="middle")
        d.text(163, 481, b, 18, TEAL, True, anchor="middle")

        d.path("M2 496H358V769Q358 784 343 784H17Q2 784 2 769Z", "none", PEACH)
        d.path("M2 496H358", "#cf9873", weight=1.3)
        d.text(21, 524, words["outside"][0], 19, COPPER, True)
        d.path("M318 436V524Q318 538 304 538H193Q183 538 183 548V550", COPPER)
        d.tip(183, 558, 90, COPPER)
        d.text(300, 524, words["refer"], 18, COPPER, True, anchor="end")
        step("human", 23, 574, .82, 102, 587)
        d.path("M57 646V671", COPPER)
        d.tip(57, 679, 90, COPPER)
        d.text(102, 665, words["auth"], 18, COPPER, True)
        step("action", 23, 701, .82, 102, 714)
    else:
        step("proposal", 130, 70, 1.2, 176, 214, True)
        step("brief", 895, 70, 1.2, 942, 214, True)
        d.path("M281 143H346M762 143H827")
        d.tip(359, 143)
        d.tip(840, 143)
        gap = 181 if zh else 265
        d.path(f"M873 308V325Q873 345 853 345H{560+gap}M{560-gap} 345H196Q176 345 176 325V316",
               dashed=True)
        d.tip(176, 303, -90)
        d.text(560, 354, words["loop"], 25, TEAL, True, anchor="middle")

        d.path("M2 388H1118V553Q1118 568 1103 568H17Q2 568 2 553Z", "none", PEACH)
        d.path("M2 388H883M1047 388H1118", "#cf9873", weight=1.8)
        d.text(31, 427, words["outside"][0], 26, COPPER, True)
        d.path("M965 308V361M965 409V420", COPPER)
        d.text(965, 396, words["refer"], 25, COPPER, True, anchor="middle")
        d.tip(965, 432, 90, COPPER)
        step("human", 639, 458, 1.06, 747, 476)
        d.path("M620 502H435", COPPER)
        d.tip(422, 502, 180, COPPER)
        d.text(522, 483, words["auth"], 25, COPPER, True, anchor="middle")
        step("action", 29, 458, 1.06, 137, 476)
    return d.svg()


def philosophy(zh, small):
    title, desc, words = graph("philosophy", zh)
    d = Drawing(small, zh, title, desc, (679 if zh else 776) if small else 706)
    if small:
        d.text(22, 34, title, 20, COPPER, True)
        d.text(22, 61, words["guide"], 18, SUB)
        positions = [(80, 115), (227, 115), (374, 115), (521, 100)] if zh else [
            (80, 132), (247, 132), (414, 148), (597, 116)]
        x, width = 14, 302
    else:
        d.text(32, 49, title, 27, COPPER, True)
        d.path("M332 41H638", LINE, weight=1.8)
        d.text(861, 49, words["guide"], 26, SUB, anchor="end")
        positions = [(82 + 157*i, 119) for i in range(4)]
        x, width = 30, 840

    # A is the starting point at the bottom of the page in both layouts.
    for i, (key, (top, height)) in enumerate(zip("DCBA", positions, strict=True)):
        start = key == "A"
        head, body = words[key]
        fg, sub = (GOLD, WHITE) if start else (INK, SUB)
        d.items.append(f'<g id="node-{key}">')
        d.rect(x, top, width, height, INK if start else (MINT if key == "B" else WHITE),
               INK if start else LINE)
        mid = top + height/2
        d.text(36 if small else 83, mid + (9 if small else 18), str(4-i),
               31 if small else 58, GOLD if start else TEAL, True, True, "middle")
        if small:
            heads = [head]
            if zh:
                tail = {"D": "公司治理", "C": "與組織", "B": "與組織"}
                lines = body.replace(tail[key], "\n" + tail[key]).splitlines() if key in tail else [body]
            else:
                if key == "B":
                    heads = head.replace(" Decision", "\nDecision").splitlines()
                breaks = {"D": (" governance", " supply"), "C": (" humans", " and organizations"),
                          "B": (" and institutional",), "A": (" good judgment",)}
                for location in breaks[key]:
                    body = body.replace(location, "\n" + location[1:])
                lines = body.splitlines()
            start_y = mid - (25*(len(heads)-1) + 29 + 23*(len(lines)-1))/2 + 7
            for j, line in enumerate(heads):
                d.text(56, start_y + 25*j, line, 22, fg, True, True)
            for j, line in enumerate(lines):
                d.text(56, start_y + 25*(len(heads)-1) + 29 + 23*j, line, 18, sub)
        else:
            d.path(f"M136 {top+21}v77", "#658f84" if start else LINE, weight=1.6)
            d.text(164, top+50, head, 38, fg, True, True)
            d.text(164, top+89, body, 26, sub)
        d.items.append("</g>")
        if i:
            shaft = 36 if small else 83
            d.path(f"M{shaft} {top-2}v-21")
            d.tip(shaft, top-(31 if small else 36), -90)
    if small:
        bottom = sum(positions[-1])
        last = bottom + 31
        d.path(f"M317 143H328Q342 143 342 157V{last-14}Q342 {last} 328 {last}H294"
               f"M65 {last}H50Q36 {last} 36 {last-14}V{bottom+8}", COPPER)
        d.tip(36, bottom+1, -90, COPPER)
        d.text(180, last+6, words["loop"], 18, COPPER, True, anchor="middle")
    else:
        d.path("M871 142H963Q988 142 988 167V316M988 435V588Q988 613 963 613H885", COPPER)
        d.tip(871, 613, 180, COPPER)
        lines = [words["loop"]] if zh else words["loop"].split()
        for i, line in enumerate(lines):
            d.text(988, 384 + 36*(i-(len(lines)-1)/2), line, 28, COPPER, True, anchor="middle")
    return d.svg()


def layouts():
    for name, zh, small in product(("architecture", "philosophy"), (False, True), (False, True)):
        stem = f"{name}-{'zh' if zh else 'en'}{'-small' if small else ''}"
        yield HERE / f"{stem}.svg", (architecture if name == "architecture" else philosophy)(zh, small)


def check_bounds():
    from playwright.sync_api import sync_playwright
    from docs.media.check_bounds import check
    with sync_playwright() as p:
        fallback = None if Path(p.chromium.executable_path).exists() else which("chromium")
        browser = p.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN") or fallback)
        page = browser.new_page(offline=True, java_script_enabled=False)
        for dest, _ in layouts():
            check(page, dest.read_text())
            # Reserve the top right for the GitHub diagram viewer at either breakpoint.
            size = 78 if "-small" in dest.name else 110
            overlaps = page.evaluate("""size => {
                const root = document.querySelector('svg').getBoundingClientRect();
                return [...document.querySelectorAll('[data-lettering]')].filter(el => {
                    const r = el.getBoundingClientRect();
                    return r.right > root.right - size && r.top < root.top + size;
                }).map(el => el.getAttribute('aria-label'));
            }""", size)
            assert not overlaps, (dest.name, overlaps)
        browser.close()
    print("Checked label clearance, overlaps and the GitHub viewer area in Chromium.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify outlines without rebuilding")
    parser.add_argument("--bounds", action="store_true", help="check lettering in Chromium")
    parser.add_argument("--editable", type=Path, help="also write editable vector sources here")
    args = parser.parse_args()
    if args.editable and args.editable.resolve() == HERE:
        parser.error("Save editable copies separately from the published outlines")
    sys.path.insert(0, str(HERE.parents[1]))
    from docs.media.readme_art import export, verify
    total = 0
    with TemporaryDirectory() as directory:
        folder = args.editable or Path(directory)
        folder.mkdir(parents=True, exist_ok=True)
        for dest, svg in layouts():
            source = folder / dest.name
            source.write_text(svg, encoding="utf-8")
            # Store the checksum on the image itself to keep each pair portable.
            if not args.check:
                outlined = ET.fromstring(export(source))
                outlined.set("data-sha256", sha256(svg.encode() + ET.tostring(outlined)).hexdigest())
                dest.write_bytes(ET.tostring(outlined, encoding="utf-8") + b"\n")
            art = ET.parse(dest).getroot()
            digest = art.attrib.pop("data-sha256")
            if digest != sha256(svg.encode() + ET.tostring(art)).hexdigest():
                raise SystemExit(f"Regenerate {dest.name} with python docs/atlas/render.py")
            total += verify(source, dest)["lines"]
    print(f"Verified four Mermaid graphs and {total} outlined labels across eight diagrams.")
    if args.bounds:
        check_bounds()


if __name__ == "__main__":
    main()
