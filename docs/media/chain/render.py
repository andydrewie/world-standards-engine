"""Draw the conceptual phone lifecycle. The arrows do not assert custody of a lot."""

import argparse
from html import escape
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).parent
INK = "#103d36"
TEXT = "#48665e"
PAPER = "#fbfaf5"
MILK = "#fffef6"
GREEN = "#17685b"
TEAL = "#369783"
MINT = "#88ceba"
ICE = "#d1eadf"
SKY = "#acdeda"
GOLD = "#eab849"
LEMON = "#f8da86"
RUST = "#ac4f2a"
COPPER = "#e98952"
PEACH = "#f8bc82"
SANS = "Arial, Noto Sans CJK TC, Microsoft JhengHei, sans-serif"
SERIF = "Georgia, Liberation Serif, Noto Serif CJK TC, serif"


def path(d, color="none", stroke=INK, weight=1.6):
    return f'<path d="{d}" fill="{color}" stroke="{stroke}" stroke-width="{weight}"/>'


def circle(x, y, r, color, stroke="none", weight=1.6):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" stroke="{stroke}" stroke-width="{weight}"/>'


def text(x, y, label, size, color=INK, weight=700, anchor="start", font=SANS):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" '
            f'font-size="{size}" font-weight="{weight}" fill="{color}">{escape(label)}</text>')


def tile(x, y, w, h, depth, colors):
    """Parallelepiped, given its back corner and the lengths of the two roof edges."""
    return "".join([
        path(f"M{x} {y}l{w} {w/2} -{h} {h/2} -{w} -{w/2}Z", colors[0]),
        path(f"M{x-h} {y+h/2}l{w} {w/2}v{depth}l-{w} -{w/2}Z", colors[1]),
        path(f"M{x+w} {y+w/2}l-{h} {h/2}v{depth}l{h} -{h/2}Z", colors[2]),
    ])


def materials():
    return [
        circle(85, 30, 21, LEMON),
        path("M4 77 31 33 43 45 58 18 98 78Z", MINT),
        path("M58 18 49 53 69 78H98Z", GREEN),
        path("M18 55 31 33 43 45 58 18 73 41 58 33 49 45 44 43 39 53 30 45Z", ICE),
        path("M4 77 18 55 30 45 39 53 49 45 66 67 70 80 45 96Z", PEACH),
        path("M4 77 17 58 24 65 37 59 41 69 55 66 62 85 32 92Z", COPPER),
        path("M6 76 22 70 29 74 42 67 52 79 47 95 24 87Z", RUST),
        path("M4 77 27 79 36 74 45 82 78 65 113 79 71 102 32 93Z", LEMON),
        path("M11 85 20 88M39 94 48 96M29 84 32 83M22 63l2 2", stroke=RUST, weight=2),
        # A load of ore and a two-axle haul truck.
        path("M43 59 48 48 54 50 60 43 68 48 77 47 86 57V63Z", COPPER),
        path("M48 48l6 10M60 43l1 8 7-3M77 47l-6 10", stroke=RUST),
        path("M43 67 106 73V84L59 89 44 79Z", GREEN),
        path("M34 54 84 54 86 62 78 76H48Z", GOLD),
        path("M34 54H84L89 50H95L87 59H37Z", LEMON),
        path("M42 60 50 72M51 60 56 72M61 60 63 72M71 60 70 72", stroke=RUST, weight=2.2),
        path("M83 55 98 55 103 68 112 71V86H82Z", GOLD),
        path("M89 58H97L100 67H89Z", SKY),
        path("M105 75h7v6h-7", INK),
        path("M41 79H104M78 77V65", stroke=INK, weight=2.4),
        *[circle(x, 86, r, fill, INK) for x in (55, 91) for r, fill in ((11, INK), (6, PEACH), (2, INK))],
    ]


def refining():
    return [
        path("M10 82 63 59 115 81 63 106Z", ICE, "none"),
        # Two chimneys, a covered furnace, a casting channel and a stack of ingots.
        path("M37 56 40 15H52L55 56Z", PEACH),
        path("M40 19H52M39 29H53M39 39H53", stroke=RUST, weight=4),
        path("M69 46 71 26H81L83 46Z", MINT),
        path("M70 29H82", stroke=GREEN, weight=4),
        path("M19 71V45L39 34V45L59 34V45L79 34V77L52 90Z", TEAL),
        path("M79 34 99 44V80L79 90Z", GREEN),
        path("M25 53H74V62H25Z", MILK),
        path("M37 53V62M49 53V62M61 53V62", stroke=TEAL, weight=3),
        path("M25 77V70H70V81", GREEN),
        path("M87 50V68M93 54V68", stroke=MINT, weight=2.5),
        path("M6 65Q25 55 44 65V82Q25 94 6 82Z", RUST),
        path("M6 65Q23 55 44 65L49 67 39 68Q18 74 6 65Z", GOLD),
        path("M14 64Q25 61 34 64", stroke=MILK, weight=2.7),
        path("M10 76Q24 82 39 77", stroke=PEACH, weight=2.8),
        path("M46 67Q51 69 51 75L60 79", stroke=INK, weight=5.2),
        path("M46 67Q51 69 51 75L60 79", stroke=GOLD, weight=2.6),
        tile(83, 69, 29, 13, 7, (PEACH, COPPER, RUST)),
        tile(67, 77, 29, 13, 7, (PEACH, COPPER, RUST)),
        tile(75, 64, 29, 13, 7, (LEMON, COPPER, RUST)),
    ]


def components():
    # Metal contacts wrap around all four edges of a packaged die.
    pads = []
    for i in range(5):
        n = 4 + 7 * i
        for x, y, dx, dy in [(60+n, 39+n/2, 10, -5), (60-n, 39+n/2, -10, -5),
                             (22+n, 58+n/2, -10, 5), (98-n, 58+n/2, 10, 5)]:
            pads += [path(f"M{x} {y}l{dx} {dy}", stroke=color, weight=w)
                     for color, w in ((INK, 5), (LEMON, 2.5))]
    return [
        tile(60, 38, 54, 54, 8, (TEAL, GREEN, INK)),
        path("M6 65 60 92 114 65", stroke=MINT, weight=2),
        *pads,
        tile(60, 23, 38, 38, 16, (GREEN, INK, GREEN)),
        tile(60, 16, 30, 30, 6, (ICE, MINT, TEAL)),
        path("M60 20 82 31 60 42 38 31Z", TEAL),
        path("M45 27.5 67 38.5M53 23.5 75 34.5M45 34.5 67 23.5M53 38.5 75 27.5",
             stroke=LEMON, weight=1.8),
        circle(32, 44, 2, MILK),
        path("M87 22l9-5M95 28h10M79 16l3-8", stroke=RUST, weight=2),
    ]


def assembly():
    return [
        tile(29, 58, 46, 22, 9, (MINT, GREEN, INK)),
        tile(27, 51, 21, 13, 15, (GOLD, COPPER, RUST)),
        path("M19 55 29 19 49 25 37 62Z", GOLD),
        path("M24 54 33 25 39 26 30 56Z", PEACH, RUST),
        path("M39 13 84 28 79 41 33 31Z", LEMON),
        path("M50 24 72 31", stroke=RUST, weight=3),
        circle(36, 22, 11, GOLD, INK),
        circle(36, 22, 5, GREEN, INK),
        circle(80, 34, 9, GOLD, INK),
        circle(80, 34, 3.5, INK),
        path("M75 42V51H85V42Z", TEAL),
        path("M75 50 69 55V61M85 50 91 55V61", stroke=INK, weight=3),
        path("M52 85V97L59 100V89M96 76V86L102 82V72", GREEN),
        tile(84, 58, 30, 52, 9, (ICE, TEAL, GREEN)),
        *[path(f"M{81-i} {60+i/2}l28 14", stroke=TEAL, weight=1.5) for i in range(0, 50, 7)],
        *[circle(71+i, 93-i/2, 1.8, MINT) for i in range(0, 43, 9)],
        path("M54 77 78 65 93 72 69 85Z", INK),
        path("M60 77 78 68 87 72 69 81Z", SKY, "none"),
    ]


def freight():
    colors = [(PEACH, COPPER), (MINT, TEAL), (LEMON, GOLD)]
    boxes = []
    for x, y, i in [(43, 54, 2), (62, 54, 0), (81, 54, 1), (43, 40, 1), (62, 40, 2)]:
        light, dark = colors[i]
        boxes.extend([path(f"M{x} {y}h19v14h-19Z", light),
                      path(" ".join(f"M{x+j} {y+4}v7" for j in (4,9,14)), stroke=dark, weight=2.3)])
    return [
        circle(92, 29, 15, LEMON),
        path("M46 26q4-4 9 0 4-6 10-3M55 14q4-4 8 0 3-5 7-3", stroke=GREEN, weight=2),
        path("M24 39V20M20 25H28", stroke=INK, weight=2.5),
        path("M16 73V35H38V73Z", MILK),
        path("M12 34H42L38 46H16Z", MINT),
        path("M20 37V43M27 37V43M34 37V43", stroke=GREEN, weight=3),
        path("M21 52H33M21 59H33", stroke=TEAL, weight=2),
        *boxes,
        path("M7 65H87L95 59H115L100 88H22Z", GREEN),
        path("M16 78H105L100 88H22Z", COPPER),
        path("M14 69H84", stroke=MINT, weight=2),
        circle(99, 68, 3, MILK),
        *[path(f"M{x} {y}"+("q6 5 12 0q6-5 12 0"*count), stroke=color, weight=3)
          for x,y,count,color in [(6,88,4,TEAL), (20,96,3,SKY), (47,103,2,TEAL)]],
    ]


def retail():
    return [
        path("M18 86V25H88V93H18Z", MILK),
        path("M88 25 106 34V83L88 94Z", GREEN),
        path("M16 21H88V39H16Z", TEAL),
        path("M88 21V36L108 46V31Z", GREEN),
        path("M23 47H81V86H23Z", SKY),
        path("M58 48V86M41 48V86", stroke=INK, weight=2.5),
        path("M22 52H82V57H22Z", GREEN, "none"),
        path("M28 72 37 63M32 76 36 72M65 74 76 63", stroke=MILK, weight=3),
        path("M16 79H41V86H16ZM59 79H89V86H59Z", MINT),
        path("M13 86H88V93H13Z", GREEN),
        path("M46 66V72", stroke=INK, weight=2),
        *[path(f"M{16+12*i} 36l{-8+3*i} 11v3q7 9 15 0v-3l{5-3*i} -11Z",
               COPPER if i % 2 == 0 else PEACH) for i in range(6)],
        path("M16 36H88", stroke=INK),
        path("M46 26H58M40 32H65", stroke=MILK, weight=2.5),
        path("M91 98V71H111V98Z", GOLD),
        path("M96 76V71a5 7 0 0 1 10 0V76", stroke=INK, weight=2.7),
    ]


def use():
    return [
        circle(60, 59, 41, ICE),
        path("M30 26Q30 18 37 16L71 8Q75 7 81 11L84 92 43 103 34 99Q30 97 30 92Z", TEAL),
        path("M36 30Q36 21 43 19L78 10Q86 8 86 17V85Q86 92 79 94L44 103Q36 105 36 97Z", INK),
        path("M40 31Q40 24 46 23L76 15Q82 13 82 19V85Q82 89 77 90L46 98Q40 100 40 94Z", SKY, "none"),
        path("M40 74 64 44 82 60V85Q82 89 77 90L46 98Q40 100 40 94Z", GREEN, "none"),
        circle(52, 41, 8, LEMON),
        path("M40 69 60 53 82 69V85Q82 89 77 90L46 98Q40 100 40 94Z", MINT, "none"),
        path("M40 79 65 67 82 73V85Q82 89 77 90L46 98Q40 100 40 94Z", TEAL, "none"),
        path("M55 23 66 20", stroke=INK, weight=3.6),
        path("M53 92 68 88", stroke=MILK, weight=2.6),
        path("M31 21 37 24M33 44V57", stroke=INK, weight=2.1),
        path("M94 42q6-6 12 0M91 34q9-9 19 0", stroke=GREEN, weight=3),
        circle(100, 49, 2.5, GREEN),
    ]


def recovery():
    return [
        tile(57, 34, 45, 41, 28, (ICE, TEAL, GREEN)),
        path("M16 54 61 76 102 56 98 51 57 33Z", GREEN),
        path("M17 54 57 34 102 56 61 77Z", INK),
        path("M26 54 34 33 51 44 46 63Z", COPPER),
        path("M37 43 44 48M35 48 42 53", stroke=LEMON, weight=2.5),
        path("M48 63 56 24 78 33 69 66 61 72Z", MINT),
        path("M58 32 72 38 68 52 55 46Z", TEAL),
        circle(59, 55, 2.8, GREEN),
        path("M70 64 80 42 92 48 88 56Z", LEMON),
        path("M82 51 87 53", stroke=RUST, weight=2),
        path("M16 54 61 76 102 56V62L61 82 16 60Z", MINT),
        path("M31 70Q39 68 43 78T38 88L28 83", stroke=MILK, weight=2.4),
        path("M26 77 34 82 27 88Z", MILK, "none"),
        path("M70 82 92 71M70 89 92 78", stroke=MINT, weight=2.5),
        path("M28 25Q49-2 84 17", stroke=GREEN, weight=4),
        path("M82 6 94 22 74 22Z", GREEN, "none"),
    ]


STAGES = (
    ("ore", "Materials", "原料", materials),
    ("refine", "Refining", "精煉", refining),
    ("parts", "Components", "零組件", components),
    ("build", "Assembly", "組裝", assembly),
    ("ship", "Freight", "運輸", freight),
    ("sell", "Retail", "零售", retail),
    ("use", "Use", "使用", use),
    ("recover", "Recovery", "回收", recovery),
)


def stage(i, key, label, icon, mobile):
    if mobile:
        x = (100, 262, 262, 100)[i % 4]
        y = 91 + (i // 2) * 145
        scale, label_y, label_size = .85, 111, 16
        width, height = 130, 130
    else:
        x, y = 96 + 144*i, 94
        scale, label_y, label_size = 1, 139, 19
        width, height = 128, 165
    return [
        f'<g id="stage-{key}" data-stage="{key}" aria-label="{label}" transform="translate({x} {y})">',
        f'<rect class="pad" x="{-width//2}" y="-10" width="{width}" height="{height}" rx="13" fill="none" pointer-events="all"/>',
        text(-width//2+8, 10, f"{i+1:02}", 13 if mobile else 14, TEXT),
        f'<g transform="scale({scale}) translate(-60 0)" stroke-linejoin="round" stroke-linecap="round">',
        '<ellipse cx="60" cy="91" rx="49" ry="11" fill="#113e36" opacity=".09"/>',
        *icon(),
        '</g>',
        text(0, label_y, label, label_size, anchor="middle"),
        '</g>',
    ]


def arrow(x, y, degrees=0, length=13):
    return (f'<path d="M0 0H{length}m-5-5 5 5-5 5" fill="none" stroke="{TEXT}" stroke-width="2.4" '
            f'transform="translate({x} {y}) rotate({degrees})" stroke-linecap="round" stroke-linejoin="round"/>')


def drawing(zh, mobile):
    width, height = (360, 686) if mobile else (1200, 340)
    title = "一支手機的旅程" if zh else "Follow a phone"
    note = "供應鏈示意圖" if zh else "Illustrative supply chain"
    loop = "回收材料可再次成為原料" if zh else "Recovered materials can return"
    names = [s[2 if zh else 1] for s in STAGES]
    description = " → ".join(names) + (f"。{loop}。" if zh else f". {loop}.")
    body = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'role="img" lang="{"zh-Hant" if zh else "en"}">',
        f'<title>{title} · {note}</title><desc>{description}</desc>',
        f'<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="20" fill="{PAPER}" stroke="#cddbd3"/>',
    ]
    for i, (key, _, _, icon) in enumerate(STAGES):
        body.extend(stage(i, key, names[i], icon, mobile))
    # Draw over selection highlights without intercepting a click on a stage.
    body.append('<g pointer-events="none">')
    if mobile:
        body.extend([
            text(21, 37, title, 27, font=SERIF),
            text(22, 60, note, 14, TEXT, 400),
            arrow(171, 141, length=20), arrow(262, 213, 90, 11), arrow(191, 286, 180, 20),
            arrow(100, 358, 90, 11), arrow(171, 431, length=20),
            arrow(262, 503, 90, 11), arrow(191, 576, 180, 20),
            f'<path d="M100 644v2q0 12-12 12H31q-13 0-13-13V151q0-10 10-10h5" '
            f'stroke="{GREEN}" stroke-width="2" fill="none" stroke-dasharray="5 4"/>',
            path("M27 136l6 5-6 5", stroke=GREEN, weight=2.4),
            text(113, 663, loop, 14, GREEN),
        ])
    else:
        body.extend([
            text(36, 52, title, 39, font=SERIF),
            text(1164, 47, note, 21, TEXT, 400, anchor="end"),
            *[arrow(161.5 + i*144, 151) for i in range(7)],
            f'<path d="M1104 261v8q0 22-22 22H118q-22 0-22-22v-8" stroke="{GREEN}" '
            'stroke-width="2.4" fill="none" stroke-dasharray="7 6"/>',
            path("M89 269l7-8 7 8", stroke=GREEN, weight=2.8),
            f'<rect x="413" y="269" width="374" height="44" fill="{PAPER}"/>',
            text(600, 298, loop, 21, GREEN, anchor="middle"),
        ])
    return "\n".join([*body, "</g>", "</svg>", ""])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="Check the committed map files")
    args = cli.parse_args()
    for language in ("en", "zh"):
        for mobile in (False, True):
            file = HERE / f"route-{language}{'-small' if mobile else ''}.svg"
            output = drawing(language == "zh", mobile)
            ElementTree.fromstring(output)
            if args.check:
                if file.read_bytes() != output.encode("utf-8"):
                    raise SystemExit(f"Regenerate {file.name} with {__file__}")
            else:
                file.write_bytes(output.encode("utf-8"))


if __name__ == "__main__":
    main()
