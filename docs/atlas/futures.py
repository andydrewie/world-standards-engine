"""Typeset two research hypotheses from Mermaid for desktop and phone. Standard library only."""
import argparse
from html import escape
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
INK, PAPER, TEAL, SUB = "#0c3436", "#fbf8ef", "#09685d", "#395d5c"
COPPER, GOLD, LINE = "#923f1c", "#ffce8a", "#9db7ad"
WHITE, PEACH, MINT = "#fffefa", "#ffead4", "#e3f3e9"
SANS = "Liberation Sans,Arial,Noto Sans CJK TC,sans-serif"
SERIF = "Liberation Serif,Times New Roman,Noto Serif CJK TC,serif"


class Figure:
    def __init__(self, name, lang, small):
        self.small = small
        self.join = ("" if lang == "zh" else " ").join
        raw = (HERE / f"{name}-{lang}.mmd").read_text(encoding="utf-8")
        self.labels = {k: v.split("<br/>") for k, v in
                       re.findall(r'^ +(?:subgraph )?(\w+)\["(.*?)"\]$', raw, re.M)}
        self.labels.update({k: v.split("<br/>") for k, v in
                            re.findall(r"^ +%% (\w+): (.*)$", raw, re.M)})
        title = re.search(r"accTitle: (.+)", raw)[1]
        desc = re.search(r"accDescr: (.+)", raw)[1]
        self.loop = re.search(r"-\. (.+) \.->", raw)[1]
        links = [s.strip() for s in raw.splitlines() if "-->" in s or ".->" in s]
        if name == "memory":
            expected = ["mandate --> facts --> decision", "decision --> outcome --> review",
                        f"review -. {self.loop} .-> mandate"]
            width, height = (360, 944) if small else (1120, 640)
        else:
            self.approval = re.search(r"person -->\|(.+)\| system", raw)[1]
            expected = ["request --> engine --> response", "actor & org --> request",
                        "response --> person", f"person -->|{self.approval}| system",
                        f"system -. {self.loop} .-> actor"]
            width, height = (360, 1234) if small else (1120, 720)
        if links != expected or self.join(self.labels["heading"]) != title:
            raise ValueError(f"Check the {name}-{lang} layout after changing the graph or title")
        self.svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" lang="{"zh-Hant" if lang == "zh" else "en"}" '
            f'role="img" aria-labelledby="title" aria-describedby="summary" font-family="{SANS}" '
            'stroke-linecap="round" stroke-linejoin="round">',
            f'<title id="title">{escape(title)}</title><desc id="summary">{escape(desc)}</desc>']
        self.rect(1, 1, width-2, height-2, PAPER, "#d5dbcf", 16)
        x = 22 if small else 48
        self.text(x, 36 if small else 48, self.labels["eyebrow"][0],
                  17 if small else 21, COPPER, True)
        heads = self.labels["heading"]
        if small:
            for i, line in enumerate(heads):
                self.text(x, 74 + 34*i, line, 31, INK, True, serif=True)
        else:
            self.text(x, 105, title, 48, INK, True, serif=True)

    def text(self, x, y, value, size, color=INK, bold=False, middle=False, serif=False):
        extra = f' font-family="{SERIF}"' if serif else ""
        if middle:
            extra += ' text-anchor="middle"'
        self.svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                        f'font-weight="{700 if bold else 400}"{extra}>{escape(value)}</text>')

    def rect(self, x, y, w, h, fill, edge="none", radius=12, dash=False):
        extra = ' stroke-dasharray="7 6"' if dash else ""
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
                        f'fill="{fill}" stroke="{edge}" stroke-width="{1.5 if self.small else 2}"{extra}/>')

    def path(self, d, stroke=TEAL, fill="none", dash=False, weight=None):
        extra = ' stroke-dasharray="6 7"' if dash else ""
        sw = weight or (2 if self.small else 3)
        self.svg.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}/>')

    def arrow(self, d, x, y, angle=90, color=TEAL, dash=False):
        self.path(d, color, dash=dash)
        size = 0.76 if self.small else 1
        self.svg.append(f'<path transform="translate({x} {y}) rotate({angle}) scale({size})" '
                        f'd="M0 0L-12 -7V7Z" fill="{color}"/>')

    def number(self, i, x, y, bg=TEAL, fg=WHITE):
        self.svg.append(f'<circle cx="{x}" cy="{y}" r="{15 if self.small else 21}" fill="{bg}"/>')
        self.text(x, y+(6 if self.small else 8), str(i), 18 if self.small else 24, fg, True, True)

    def memory(self):
        small = self.small
        # Keep the three contemporaneous records together on a single folded sheet.
        x, y, w, h, fold = (31, 136, 310, 365, 25) if small else (48, 150, 518, 374, 37)
        self.svg.append('<g id="record">')
        self.rect(x+6, y+7, w, h, MINT, LINE)
        self.path(f"M{x} {y}h{w-fold}l{fold} {fold}v{h-fold}h-{w}Z", LINE, WHITE, weight=2)
        self.path(f"M{x+w-fold} {y}v{fold}h{fold}Z", LINE, MINT, weight=2)
        self.text(x+(16 if small else 28), y+(37 if small else 49), self.labels["record"][0],
                  23 if small else 34, INK, True, serif=True)
        self.path(f"M{x+16} {y+(54 if small else 68)}h{w-32}", LINE, weight=1.3)
        nx, start, step = (60, 224, 99) if small else (98, 266, 98)
        self.path(f"M{nx} {start}v{2*step}", LINE, weight=2)
        for i, key in enumerate(("mandate", "facts", "decision")):
            self.svg.append(f'<g id="{key}">')
            row = start+i*step
            self.number(i+1, nx, row)
            left = nx+(27 if small else 38)
            title, *body = self.labels[key]
            self.text(left, row+(6 if small else 9), title, 20 if small else 27, INK, True)
            for j, line in enumerate(body if small else [self.join(body)]):
                self.text(left, row+(32+23*j if small else 42), line, 18.5 if small else 24, SUB)
            self.svg.append("</g>")
        self.svg.append("</g>")
        if small:
            self.arrow("M186 509V528", 186, 536)
            self.arrow("M186 660V684", 186, 691)
            self.arrow("M186 852V875Q186 884 176 884H23Q13 884 13 874V235Q13 224 24 224H26",
                       31, 224, 0, TEAL, True)
            self.text(186, 918, self.loop, 19, TEAL, True, True)
        else:
            self.arrow("M573 462H598Q613 462 613 447V245Q613 230 628 230H649", 658, 230, 0)
            self.arrow("M865 308V340", 865, 348)
            self.arrow("M865 524V570Q865 587 848 587H720M400 587H326Q309 587 309 570V543",
                       309, 533, -90, TEAL, True)
            self.text(560, 595, self.loop, 25, TEAL, True, True)
        for i, key in enumerate(("outcome", "review")):
            x, w = (31, 310) if small else (659, 413)
            top, h = ([(537, 123), (692, 160)] if small else [(150, 158), (349, 175)])[i]
            self.svg.append(f'<g id="{key}">')
            self.rect(x, top, w, h, INK if i else PEACH, INK if i else "#ce976d")
            cx, cy = x+(29 if small else 44), top+(31 if small else 38)
            self.number(4+i, cx, cy, GOLD if i else COPPER, INK if i else WHITE)
            left = cx+(27 if small else 36)
            title, *body = self.labels[key]
            self.text(left, cy+(7 if small else 10), title, 21 if small else 28, WHITE if i else COPPER, True)
            for j, line in enumerate(body):
                self.text(left, cy+(37+25*j if small else 47+32*j), line, 19 if small else 25,
                          WHITE if i else INK)
            self.svg.append("</g>")

    def stack(self):
        small = self.small
        question = self.labels["question"]
        if small:
            for j, line in enumerate(question):
                self.text(22, 143+23*j, line, 19, SUB)
            self.path("M315 246H325Q333 246 333 254V426Q333 434 325 434H193Q184 434 184 444V449M315 371H333")
            self.arrow("M184 446V451", 184, 457)
            self.arrow("M184 834V853", 184, 860)
            self.arrow("M184 973V982M184 1018V1032", 184, 1040, color=COPPER)
            self.text(184, 1006, self.approval, 19, COPPER, True, True)
            self.arrow("M184 1153V1169Q184 1179 174 1179H24Q14 1179 14 1169V256Q14 246 24 246H36",
                       42, 246, 0, TEAL, True)
            self.text(180, 1211, self.loop, 18, TEAL, True, True)
            x, y, w, h = 30, 458, 310, 376
            boxes = [(43, 190, 272, 112), (43, 315, 272, 112),
                     (43, 861, 282, 112), (43, 1041, 282, 112)]
        else:
            self.text(48, 145, self.join(question), 26, SUB)
            self.path("M330 272H349V519H330")
            self.arrow("M349 272H362", 372, 272, 0)
            self.arrow("M729 533H756Q771 533 771 518V287Q771 272 786 272H799", 808, 272, 0)
            self.arrow("M941 352V384M941 434V454", 941, 463, color=COPPER)
            self.text(941, 417, self.approval, 24, COPPER, True, True)
            self.arrow("M941 613V649Q941 667 923 667H798M322 667H39Q21 667 21 649V290Q21 272 39 272H43",
                       50, 272, 0, TEAL, True)
            self.text(560, 675, self.loop, 25, TEAL, True, True)
            x, y, w, h = 373, 181, 374, 436
            boxes = [(51, 192, 279, 160), (51, 439, 279, 160),
                     (809, 192, 265, 160), (809, 464, 265, 149)]
        self.svg.append('<g id="protocol">')
        self.rect(x, y, w, h, MINT, TEAL, 18, True)
        cx = x+w/2
        self.text(cx, y+(34 if small else 41), self.labels["protocol"][0],
                  22 if small else 29, TEAL, True, True, True)
        self.path(f"M{x+20} {y+(47 if small else 56)}h{w-40}", LINE, weight=1.3)
        for key, offset in (("request", 75 if small else 91), ("engine", 176 if small else 206),
                            ("response", 300 if small else 349)):
            self.svg.append(f'<g id="{key}">')
            engine = key == "engine"
            if engine:
                self.rect(x+12, y+offset-(35 if small else 44), w-24, 106 if small else 129, INK)
                self.arrow(f"M{cx} {y+offset-(63 if small else 77)}v{21 if small else 24}",
                           cx, y+offset-(36 if small else 45))
                self.arrow(f"M{cx} {y+offset+(72 if small else 86)}v{20 if small else 21}",
                           cx, y+offset+(99 if small else 116))
            title, *body = self.labels[key]
            self.text(cx, y+offset, title, (27 if small else 35) if engine else (21 if small else 26),
                      GOLD if engine else INK, True, True, engine)
            for j, line in enumerate(body):
                self.text(cx, y+offset+(26+23*j if small else 32+30*j), line, 19 if small else 24,
                          WHITE if engine else SUB, middle=True)
            self.svg.append("</g>")
        self.svg.append("</g>")
        for key, (x, y, w, h) in zip(("actor", "org", "person", "system"), boxes):
            human = key == "person"
            self.svg.append(f'<g id="{key}">')
            self.rect(x, y, w, h, PEACH if human else WHITE, "#ce976d" if human else LINE)
            title, *body = self.labels[key]
            self.text(x+w/2, y+(31 if small else 46), title, 21 if small else 26,
                      COPPER if human else INK, True, True)
            for j, line in enumerate(body):
                self.text(x+w/2, y+(61+25*j if small else 85+32*j), line,
                          19 if small else 24, SUB, middle=True)
            self.svg.append("</g>")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    for name in ("memory", "stack"):
        for lang in ("en", "zh"):
            for small in (False, True):
                art = Figure(name, lang, small)
                getattr(art, name)()
                data = "\n".join([*art.svg, "</svg>", ""])
                out = HERE / f"{name}-{lang}{'-small' if small else ''}.svg"
                if args.check:
                    if data != out.read_text(encoding="utf-8"):
                        raise SystemExit(f"Regenerate {out.name} with python3 docs/atlas/futures.py")
                else:
                    out.write_text(data, encoding="utf-8")


if __name__ == "__main__":
    main()
