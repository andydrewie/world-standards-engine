"""Draw the WSE material-change decision path in two independent compositions.

The five stages compress the conceptual route in research/chain/README.md.
See docs/CHAIN.md for the separate roles of qualification, consent and delivery.
The simulated outcome is from runs/chain/brief.json. No actual custody is implied.
Run this file to rebuild the four SVGs, or pass --check to verify them.
"""

import argparse
from html import escape
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
INK = "#0c3436"
GREEN = "#09685d"
SUB = "#395d5c"
IVORY = "#fff8e9"
MINT = "#acdccc"
SEA = "#3b9d8d"
DEEP = "#175952"
WHITE = "#fffdfa"
PAPER = "#fbf8ef"
BRASS = "#ffc266"
ORANGE = "#ec874b"
COPPER = "#a74c20"
DARK = "#923f1c"
AIR = "#e0efe5"
SANS = "Arial, Liberation Sans, Noto Sans CJK TC, Microsoft JhengHei, sans-serif"
SERIF = "Georgia, Liberation Serif, Noto Serif CJK TC, Songti TC, serif"


def path(d, fill="none", stroke=INK, width=2.1):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def circle(x, y, r, fill, stroke="none", width=2):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def oval(x, y, rx, ry, fill, stroke="none", width=2):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{width}"/>')


def box(x, y, w, h, fill, radius=0, stroke=INK, width=2):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')


def text(x, y, value, size, fill=INK, weight=700, anchor="start", font=SANS):
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" '
            f'font-family="{font}" font-weight="{weight}" text-anchor="{anchor}">'
            f'{escape(value)}</text>')


def group(body, transform=""):
    return f'<g transform="{transform}">\n' + "\n".join(body) + "\n</g>"


def mine():
    """Bench walls, ore and a loaded haul truck."""
    scene = [
        circle(130, 46, 32, "#f8d18c"),
        path("M5 101 38 48 52 60 84 17 128 92 148 71 184 112Z", MINT),
        path("M84 17 80 50 98 66 90 76 120 100 129 94Z", SEA),
        path("M38 48 29 74 38 80 20 101H5Z", SEA),
        path("M28 78 57 76 69 64 83 67 93 55 101 57", "none", IVORY, 3),
        path("M79 49 64 61 54 82M64 61 63 47", "none", GREEN, 2),
        path("M9 92 34 82 78 80 99 91 135 87 164 94 185 113 156 125 67 131 6 116Z", BRASS),
        path("M6 108 51 118 128 112 180 108 185 113 156 125 67 131 6 116Z", ORANGE),
        path("M18 92 44 99 82 97M19 103 60 109 97 106", "none", DARK, 2),
        path("M60 83 77 68 85 72 95 60 112 64 122 76 136 78 124 90Z", ORANGE),
        path("M74 75 88 81 99 69 112 73 115 84", "none", COPPER, 2),
        path("M58 79 138 79 143 88 127 106 80 106Z", BRASS, INK, 2.8),
        path("M65 84 134 84 124 99 80 99Z", ORANGE, INK, 1.6),
        path("M81 85 87 98M95 85 99 98M108 85 110 98M121 85 120 98", "none", COPPER, 2),
        path("M129 102 140 77H158L169 98 179 101V114H127Z", BRASS, INK, 2.7),
        path("M141 83H155L161 96H137Z", DEEP),
        box(74, 104, 101, 12, INK, 2),
        box(167, 106, 13, 7, IVORY, 1),
    ]
    for x in (91, 119, 156):
        scene.extend([circle(x, 116, 13, INK), circle(x, 116, 8, IVORY), circle(x, 116, 4, SEA)])
    scene.append(path("M15 113 25 98 39 104 45 97 63 116 30 118Z", ORANGE))
    scene.append(path("M26 98 31 112 39 104M45 97 46 110 58 116", "none", COPPER, 1.8))
    return scene


def refinery():
    """Copper processing works and a stack of ingots."""
    scene = [circle(91, 77, 60, AIR)]
    for x, y in [(49, 17), (78, 29)]:
        scene.append(path(f"M{x} {y}h13l4 73h-21Z", IVORY))
        scene.extend([box(x-1, y+9, 15, 10, ORANGE), box(x-2, y-1, 17, 6, DEEP)])
    scene.extend([
        path("M31 69 68 49V66L103 48V65L138 47 158 57V115H31Z", MINT, INK, 2.7),
        path("M138 47 158 57V115H138Z", DEEP),
        path("M29 68 68 48V65L103 47V64L138 46 160 57", "none", INK, 4),
        box(33, 82, 105, 33, SEA, 0),
        box(55, 91, 27, 24, DEEP),
        path("M59 97H78M59 103H78M59 109H78", "none", MINT, 1.6),
    ])
    for x in (43, 59, 75, 91, 107, 123):
        scene.append(box(x, 69, 8, 8, IVORY))
    for x, y in ((39, 86), (52, 93)):
        d = f"M{x+30} 94V{y}Q{x+30} {y-4} {x+26} {y-4}H{x}Q{x-6} {y-4} {x-6} {y+3}V112"
        scene.extend([path(d, "none", INK, 7), path(d, "none", BRASS, 3.3)])
    scene.extend([
        path("M11 90V112A22 9 0 0 0 55 112V90Z", DEEP),
        oval(33, 90, 22, 9, IVORY, INK),
        oval(33, 90, 17, 5, ORANGE, INK),
        path("M17 100V110M24 103V114", "none", MINT, 2),
    ])
    for x, y in ((84, 112), (119, 110), (101, 126), (101, 106)):
        scene.extend([
            path(f"M{x} {y}l4 -10 41 -17 15 6 3 8 -45 19Z", ORANGE),
            path(f"M{x+4} {y-10}l41 -17 15 6 -43 18Z", BRASS),
            path(f"M{x+17} {y-3}l43 -18 3 8 -45 19Z", COPPER),
        ])
    return scene


def factory():
    """A placement arm above the circuit board on a roller conveyor."""
    scene = [
        circle(98, 73, 66, "#fae5bc"),
        path("M8 104 104 75 182 91 182 112 86 138 8 120Z", DEEP),
        path("M8 104 103 74 182 91 86 120Z", MINT),
        path("M86 120 182 91V112L86 138Z", INK),
        path("M12 108 80 122", "none", SEA, 3),
    ]
    for i in range(8):
        x, y = 17+12*i, 102-3.5*i
        scene.append(path(f"M{x} {y}l66 15", "none", GREEN, 2))
        scene.append(circle(94+12*i, 126-3.5*i, 3.7, BRASS))
    scene.extend([
        path("M63 103 119 85 166 95 111 113Z", GREEN),
        path("M79 102 95 97 108 100 126 94 137 96 145 94M111 108 121 104 139 105", "none", BRASS, 1.9),
        path("M28 98 33 71H60L71 104 42 109Z", DEEP),
        path("M33 93H57L62 100 44 104 32 101Z", SEA),
        path("M33 75 53 21 77 29 59 83Z", ORANGE, INK, 3),
        path("M37 75 57 27 67 29 50 77Z", BRASS, INK, 1.8),
        path("M61 35 114 61 125 42 72 13Z", BRASS, INK, 3),
        path("M75 23 114 45 111 50 72 31Z", ORANGE, INK, 1.8),
        path("M105 50 107 71 128 71 126 47Z", SEA),
        box(109, 68, 17, 8, IVORY, 1),
        path("M111 76V84H115M124 76V84H121", "none", INK, 3),
        path("M44 67Q39 49 46 23Q53 1 71 9Q101 17 120 34", "none", INK, 3),
        path("M110 87H125V95H110Z", INK),
        path("M110 89H125M100 81 104 85M134 82 131 85", "none", ORANGE, 2.5),
    ])
    for x,y,r in ((66,24,14),(45,78,15),(117,49,12)):
        scene.extend([circle(x,y,r,IVORY,INK,3),circle(x,y,r*.61,DEEP),circle(x,y,3,BRASS)])
    return scene


def freight():
    """A container carrier, seen from the quay."""
    scene = [
        circle(120, 69, 51, "#f8d18c"),
        path("M7 103H183L168 122H25Z", MINT,"none"),
        path("M22 73V48H15V34H55V49H49V76Z", IVORY, INK, 2.4),
        path("M33 33V16H52V24H34M22 42H48M24 56H41M26 62H41", "none", INK, 3),
        box(34, 15, 21, 9, ORANGE),
    ]
    for j, row in enumerate(((SEA, BRASS, MINT, ORANGE),(ORANGE, MINT, DEEP),(BRASS, DEEP))):
        for i,col in enumerate(row):
            x,y = 55+i*28, 68-18*j
            scene.append(box(x,y,27,17,col,1))
            for n in (6,12,18,23):
                scene.append(path(f"M{x+n} {y+4}v9", "none", IVORY if col==DEEP else INK, 1.25))
    scene.extend([
        path("M10 76H61L66 82H143L149 71H183L165 113H34Z", DEEP, INK, 2.8),
        path("M25 99H168L163 113H34Z", ORANGE, INK, 2.2),
        path("M26 85H46M62 91H138", "none", IVORY, 3.4),
        circle(163,84,4,IVORY),
    ])
    for x,y,col in ((6,112,INK),(28,123,SEA)):
        scene.append(path(f"M{x} {y}"+("q10 -8 20 0t20 0"*4), "none", col, 3.5))
    return scene


def buyer():
    """An open carton, phone and the buyer's receiving record."""
    return [
        circle(99,73,62,AIR),
        path("M7 71 46 54 103 63 112 110 63 129 15 111Z", ORANGE),
        path("M13 76 62 61 108 75 64 94Z", COPPER),
        path("M60 94 13 76V111L60 130Z", BRASS),
        path("M60 94 108 75V111L60 130Z", ORANGE),
        path("M15 76 3 60 47 45 63 61Z", BRASS),
        path("M107 74 118 59 76 46 62 61Z", ORANGE),
        path("M22 101 35 106M22 107 41 113", "none", DARK, 2),
        group([box(31,24,53,92,INK,8),box(35,26,50,89,SEA,8),box(39,30,42,81,MINT,6),
               path("M40 74 80 38V65L40 104Z", IVORY,"none"),box(51,31,17,3,INK,2)],'rotate(-12 57 69)'),
        path("M13 76 60 94 60 128 15 111Z",BRASS),
        path("M13 76 60 94 48 107 4 89Z",IVORY),
        path("M60 94 108 75 119 90 72 109Z",BRASS),
        group([box(103,21,63,99,DEEP,6),box(108,27,53,87,WHITE,1),
               box(120,17,29,15,BRASS,3),path("M117 50H150M117 60H151M117 70H138","none",INK,3),
               path("M155 100 175 115","none",INK,9),circle(144,90,19,MINT,INK,4),path("M134 87H153M134 95H145","none",INK,3)],'rotate(8 136 70)'),
    ]


STATIONS = [
    (mine, ("Mine", "礦場"), ("Origin record", "原料產地紀錄")),
    (refinery, ("Refiner", "精煉廠"), ("Batch record", "批次紀錄")),
    (factory, ("Factory", "工廠"), ("A2 passes tests", "A2 通過測試")),
    (freight, ("Carrier", "承運商"), ("Route confirmed", "運輸路線已確認")),
    (buyer, ("Buyer", "買方"), ("Rejects A2", "拒絕採用 A2")),
]
TITLE = ("Can we switch to A2?", "能換用 A2 嗎？")
ROLE = ("A1 is the approved adhesive.", "目前核准的黏著劑是 A1。")
DECISION = ("Keep A1. Hold the switch.", "沿用 A1，暫緩換料。")
DESC = ("The factory’s tests support adhesive A2. The buyer refuses A2, so the factory keeps A1. "
        "The origin, batch and transport records still hold.",
        "工廠的測試支持 A2，但買方拒絕換料。工廠繼續使用 A1。產地、批次與運輸紀錄仍有效。")


def illustration(draw, x, y, scale):
    body = [oval(93, 125, 79, 9, "#e5e3d6"), *draw()]
    return group(body, f"translate({x} {y}) scale({scale}) translate(-95 -70)")


def mark(x, y, accepted, radius=19):
    stroke = "M-8 0 -2 6 9 -6" if accepted else "M-6 -6 6 6M-6 6 6 -6"
    return group([circle(0, 0, 19, GREEN if accepted else DARK),
                  path(stroke, "none", WHITE, 4.6)],
                 f"translate({x} {y}) scale({radius / 19})")


def wide(zh):
    # The return arrow concerns just two parties. The five illustrations give
    # the order of the physical handoffs, without implying the shipment left.
    cols = [136, 404, 672, 940, 1208]
    body = [
        text(44, 66 if zh else 73, ("Can the factory switch adhesives?", "工廠可以更換黏著劑嗎？")[zh],
             56, font=SERIF),
        text(46, 133 if zh else 124, ("The factory wants to replace A1 with A2.", "工廠想以 A2 取代已核准的 A1。")[zh],
             34, SUB, 400),
        box(548, 217, 248, 275, AIR, 20, "none"),
        box(1084, 217, 248, 275, "#fbe5d3", 20, "none"),
        path("M1208 217V177H672V210", "none", COPPER, 4),
        path("M661 199 672 214 683 199Z", COPPER, COPPER),
        box(726, 151, 428, 50, PAPER, 0, "none"),
        text(940, 187, ("Buyer consent required", "更換須經買方同意")[zh], 32, DARK, 700, "middle"),
    ]
    for x, (draw, stage, record) in zip(cols, STATIONS):
        key = draw in (factory, buyer)
        color = GREEN if draw == factory else DARK
        body.extend([
            illustration(draw, x, 309, 1.04 if key else .96),
            text(x, 414, stage[zh], 36, anchor="middle"),
            text(x, 463, record[zh], 29 if not zh else 28,
                 color if key else SUB, 700 if key else 400, "middle"),
        ])
        if key:
            body.append(mark(x + 95, 242, draw == factory))
    for x in (270, 526, 818, 1062):
        body.append(path(f"M{x-15} 312h30m-10 -10 10 10 -10 10", "none", GREEN, 4))
    return body


def narrow(zh):
    # At a 324px GitHub column the complete question and answer occupy 321px.
    # Compare the two decision records directly, then group unaffected records.
    body = [
        text(35, 66 if zh else 73, TITLE[zh], 54, font=SERIF),
        text(36, 129 if zh else 122, ROLE[zh], 33, SUB, 400),
        path("M34 151H578", "none", "#cddbd3", 2),
    ]
    for i, y in ((2, 241), (4, 411)):
        draw, stage, record = STATIONS[i]
        accepted = draw == factory
        body.extend([
            illustration(draw, 122, y, .96),
            text(239, y - 14, stage[zh], 39),
            mark(258, y + 33, accepted, 18),
            text(290, y + 44, record[zh], 34, GREEN if accepted else DARK),
        ])
    body.extend([
        path("M34 326H578", "none", "#dedcd0", 2),
        box(0, 502, 612, 104, INK, 0, "none"),
        text(306, 568, DECISION[zh], 39, IVORY, 700, "middle"),
        text(306, 673, ("These records still hold", "以下紀錄仍有效")[zh], 33, SUB, 700, "middle"),
    ])
    for x, i, label in ((110, 0, ("Origin", "產地")), (306, 1, ("Batch", "批次")),
                        (502, 3, ("Route", "運輸路線"))):
        body.extend([illustration(STATIONS[i][0], x, 760, .81),
                     text(x, 858, label[zh], 32, anchor="middle")])
    return body


def render(lang, phone):
    zh = int(lang == "zh-Hant")
    w, h = (612, 900) if phone else (1344, 620)
    body = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"'
        f' role="img" aria-labelledby="title explanation" lang="{lang}" stroke-linejoin="round" stroke-linecap="round">',
        f'<title id="title">{escape(TITLE[zh])}</title>',
        f'<desc id="explanation">{escape(DESC[zh])}</desc>',
        box(1, 1, w-2, h-2, PAPER, 20, "#d5dbcf"),
        *(narrow(zh) if phone else wide(zh)),
    ]
    if not phone:
        body.extend([
            path("M0 520H1344V600q0 20 -20 20H20Q0 620 0 600Z", INK, "none"),
            text(672, 585, DECISION[zh], 44, IVORY, 700, "middle"),
        ])
    body.append("</svg>")
    data = "\n".join(body) + "\n"
    ElementTree.fromstring(data)
    return data


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    for lang,code in [("en","en"),("zh-Hant","zh")]:
        for phone in (False, True):
            name = f"flow-{code}{'-small' if phone else ''}.svg"
            file = HERE/name
            data = render(lang,phone).encode("utf-8")
            if args.check:
                if not file.exists() or file.read_bytes()!=data:
                    parser.error(f"Regenerate {name} with {__file__}")
            else:
                file.write_bytes(data)


if __name__=="__main__":
    main()
