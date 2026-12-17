"""Small SVG vocabulary for the WSE commerce plates. Keep labels editable."""
from hashlib import sha256
from html import escape
from math import atan2, degrees

from .catalog import Graph, PLATES, TAGS

INK, PAPER, WHITE, SUB = "#0c3436", "#fbf8ef", "#fffefa", "#345757"
TEAL, MINT, LINE = "#09685d", "#dcefe3", "#a4bcb3"
RUST, PEACH, GOLD = "#913d19", "#ffead4", "#ffce8a"
SEA, BLUE, SLATE = "#205477", "#dcebed", "#527670"
SANS = "Liberation Sans,Arial,Noto Sans CJK TC,PingFang TC,Microsoft JhengHei,sans-serif"
SERIF = "Liberation Serif,Times New Roman,Noto Serif CJK TC,Songti TC,serif"


class Canvas(Graph):
    def __init__(self, plate, code, small, body_end):
        super().__init__(plate, code)
        self.small = small
        self.end = body_end
        self.width = w = 350 if small else 1060
        self.height = h = body_end + (59 + len(self.nodes["action"])*25 if small else 108)
        self.xml = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'lang="{"zh-Hant" if self.lang else "en"}" role="img" aria-labelledby="title" '
            f'aria-describedby="description" font-family="{SANS}" '
            'stroke-linecap="round" stroke-linejoin="round">',
            f'<title id="title">{escape(self.title)}</title>',
            f'<desc id="description">{escape(self.summary)}</desc>',
            f'<!-- Mermaid SHA-256 {sha256(self.source.encode()).hexdigest()} -->']
        self.rect(1, 1, w-2, h-2, PAPER, "#d5dbcf", 14, 1.5)
        self.begin("masthead")
        x = 18 if small else 40
        y = 33 if small else 45
        size = 18 if small else 21
        self.text(x, y, f"{PLATES.index(plate)+1:02d}", size, RUST, True)
        self.line(x+size*1.65, y-size*.8, x+size*1.65, y, RUST, 2)
        self.text(x+size*2.3, y, self.meta["topic"][0].upper(), size, RUST, True)
        if small:
            self.lines(x, 72, self.meta["title"], 30, 34, INK, True, serif=True)
        else:
            self.text(x, 101, self.title, 47, INK, True, serif=True)
        self.line(x, 126, w-x, 126, LINE, 1.5)
        self.finish()

    def begin(self, name, transform=""):
        if transform:
            transform = f' transform="{transform}"'
        self.xml.append(f'<g id="{name}"{transform}>')

    def finish(self):
        self.xml.append("</g>")

    def text(self, x, y, value, size=22, color=INK, bold=False, anchor="start", serif=False):
        tag = f' font-family="{SERIF}"' if serif else ""
        self.xml.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                        f'font-weight="{700 if bold else 400}" text-anchor="{anchor}"{tag}>'
                        f'{escape(value)}</text>')

    def lines(self, x, y, values, size, leading, *args, **kw):
        for i, value in enumerate(values):
            self.text(x, y+leading*i, value, size, *args, **kw)

    def rect(self, x, y, w, h, fill, stroke="none", r=0, pen=2):
        self.xml.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" '
                        f'stroke="{stroke}" stroke-width="{pen}"/>')

    def dot(self, x, y, r, fill=TEAL, stroke="none", pen=2):
        self.xml.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" '
                        f'stroke-width="{pen}"/>')

    def path(self, d, stroke=INK, pen=2, fill="none", dash=""):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.xml.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{pen}"{extra}/>')

    def line(self, x1, y1, x2, y2, stroke=TEAL, pen=2, dash=""):
        self.path(f"M{x1} {y1}L{x2} {y2}", stroke, pen, dash=dash)

    def tip(self, x, y, angle, color, length=10):
        self.xml.append(f'<path d="M0 0L-10 -5.5V5.5Z" fill="{color}" '
                        f'transform="translate({x} {y}) rotate({angle}) scale({length/10:g})"/>')

    def arrow(self, x1, y1, x2, y2, color=TEAL, pen=2.5, dash=""):
        self.line(x1, y1, x2, y2, color, pen, dash)
        self.tip(x2, y2, degrees(atan2(y2-y1, x2-x1)), color, 9 if self.small else 13)

    def output(self):
        w, h, y = self.width, self.height, self.end
        self.begin("takeaway")
        self.path(f"M1 {y}H{w-1}V{h-15}Q{w-1} {h-1} {w-15} {h-1}H15Q1 {h-1} 1 {h-15}Z",
                  "none", 0, INK)
        action = self.nodes["action"]
        status = TAGS[self.plate.status][self.lang]
        example = {"historical": ("Public record", "公開紀錄"),
                   "technical": ("Issuer sources", "公司資料")}.get(
                       self.plate.status, ("Fictional case", "模擬案例"))[self.lang]
        if self.small:
            self.text(18, y+32, action[0], 18, GOLD, True)
            self.lines(18, y+57, action[1:], 18, 25, WHITE)
            self.text(18, h-16, f"{status}   /   {example}", 18, MINT)
        else:
            self.arrow(39, y+53, 76, y+53, GOLD, 3.5)
            self.text(100, y+43, action[0], 25, GOLD, True)
            self.text(100, y+77, self.join(action[1:]), 23, WHITE)
            self.text(w-40, y+43, status, 21, MINT, True, "end")
            self.text(w-40, y+75, example, 21, WHITE, False, "end")
        self.finish()
        return "\n".join([*self.xml, "</svg>", ""])


def chip(c, x, y, scale=1):
    """Draw a ceramic package, contacts, substrate and exposed die."""
    c.begin("ac8-package", f"translate({x} {y}) scale({scale})")
    c.path("M0 56L87 10L174 56V78L87 125L0 78Z", INK, 3, INK)
    c.path("M0 55L87 8L174 55L87 102Z", INK, 3, TEAL)
    c.path("M17 55L87 17L157 55L87 93Z", INK, 2, MINT)
    c.path("M87 103V123", SLATE)
    for i in range(8):
        dx, dy = i*10, i*5.4
        c.path(f"M{5+dx} {62+dy}l5 2.7v12l-5 -2.7Z", "none", 0, GOLD)
        c.path(f"M{169-dx} {62+dy}l-5 2.7v12l5 -2.7Z", "none", 0, GOLD)
        c.line(33+dx*.78, 55-dy*.78, 53+dx*.78, 66-dy*.78, TEAL, 1.8)
        c.line(141-dx*.78, 55-dy*.78, 121-dx*.78, 66-dy*.78, TEAL, 1.8)
    c.path("M50 48L87 28L124 48V55L87 75L50 55Z", INK, 2.5, RUST)
    c.path("M50 48L87 28L124 48L87 68Z", INK, 2.5, GOLD)
    c.path("M62 48L87 35L112 48L87 61ZM74 41L99 55M74 55L100 41", RUST, 1.6)
    c.dot(17, 55, 3, GOLD, INK, 1)
    c.finish()


def truck(c, name, x, y, scale=1):
    c.begin(name, f"translate({x} {y}) scale({scale})")
    c.path("M3 7H64V44H3ZM64 19H83L94 32V45H64Z", INK, 2.6, GOLD)
    c.path("M3 7H64V39H3Z", INK, 2.6, WHITE)
    c.path("M70 24H81L88 32H70Z", INK, 2, BLUE)
    for dx in range(11, 60, 8):
        c.line(dx, 14, dx, 32, SLATE, 1.7)
    for dx in (17, 31, 80):
        c.dot(dx, 46, 7, INK)
        c.dot(dx, 46, 3, PAPER)
    c.finish()


def ship(c, x, y, scale=1):
    c.begin("container-ship", f"translate({x} {y}) scale({scale})")
    c.path("M8 32V13H24V32M6 13H26M14 13V4H20V13", INK, 2.5, WHITE)
    for i in range(3):
        for j in range(1 if i == 2 else 2):
            c.rect(29+i*20, 23-j*11, 19, 10, [GOLD, MINT, BLUE][(i+j) % 3], INK, 0, 2)
    c.path("M3 33H67L75 27H98L82 45H12Z", INK, 2.5, TEAL)
    c.path("M3 51q6 4 12 0t12 0t12 0t12 0t12 0t12 0t12 0t12 0", SEA, 2.6)
    c.finish()


def document(c, name, x, y, scale=1, fill=WHITE):
    c.begin(name, f"translate({x} {y}) scale({scale})")
    c.path("M0 0H23L35 12V43H0Z", INK, 2.4, fill)
    c.path("M23 0V12H35", INK, 2, GOLD)
    c.path("M7 12H15M7 20H28M7 27H28M7 34H21", SLATE, 2.3)
    c.finish()


def meter(c, name, x, y, corrected):
    c.begin(name, f"translate({x} {y})")
    c.dot(40, 40, 37, WHITE, INK, 2.5)
    c.path("M14 46A26 26 0 0 1 66 46", SLATE, 3)
    c.path("M20 29l5 4M32 20l2 6M48 20l-2 6M60 29l-5 4", INK, 2)
    c.line(40, 45, 55 if corrected else 25, 30, TEAL if corrected else RUST, 4)
    c.dot(40, 45, 5, INK)
    c.rect(26, 56, 28, 8, MINT, INK, 2, 1.8)
    c.finish()
