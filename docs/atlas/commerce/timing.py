"""Two dated NVIDIA records and a separate, fictional document-receipt experiment."""
from .canvas import BLUE, GOLD, INK, LINE, MINT, PAPER, PEACH, RUST, SEA, SLATE, SUB, TEAL, WHITE


def h20(c):
    n, m, t = c.nodes, c.meta, c.text
    c.begin("earlier-analyst-discussion")
    if c.small:
        c.rect(18, 141, 314, 94, BLUE, r=6)
        t(30, 168, n["analyst"][0], 18, SEA, True)
        c.lines(30, 194, n["analyst"][1:], 18, 24, INK)
    else:
        c.rect(40, 145, 980, 54, BLUE, r=6)
        t(58, 180, n["analyst"][0], 21, SEA, True)
        t(287, 180, c.join(n["analyst"][1:]), 21, INK)
    c.finish()
    c.begin("house-request-to-charge", "translate(0 111)" if c.small else "translate(0 76)")
    c.begin("policy-request-and-notice")
    if c.small:
        c.line(37, 163, 37, 717, LINE, 3)
        c.line(37, 163, 37, 404, TEAL, 6)
        for y, key, color in [(163, "prompt", TEAL), (404, "notice", RUST)]:
            c.dot(37, y, 10, WHITE, color, 3.6)
            t(64, y+7, n[key][0], 24, color, True)
            c.lines(64, y+37, n[key][1:], 19, 26, INK)
        t(65, 319, n["window"][0], 76, TEAL, True, serif=True)
        c.lines(184, 269, n["window"][1:], 20, 26, TEAL, True)
        t(64, 363, m["question"][0], 18, SUB)
        c.line(37, 419, 37, 538, RUST, 3)
        c.line(37, 503, 53, 503, RUST, 2)
        t(64, 510, n["lag"][0], 18, RUST, True)
    else:
        # This wide axis has a constant scale. Day zero is the public posting.
        origin, step, y = 57, 8, 282
        end = origin + 118*step
        c.line(origin, y, end, y, LINE, 4)
        c.line(origin, y, origin+69*step, y, TEAL, 8)
        c.line(origin+69*step, y, origin+75*step, y, RUST, 8)
        for day in range(7, 118, 7):
            c.line(origin+day*step, y-4, origin+day*step, y+4, PAPER, 1.5)
        for day, key, color in [(0, "prompt", TEAL), (69, "notice", RUST)]:
            x = origin+day*step
            c.line(x, y, x, 169, color, 2)
            c.dot(x, 169, 5, color)
            c.dot(x, y, 12, WHITE, color, 4)
            t(x+24, 179, n[key][0], 32, color, True)
            c.lines(x+24, 215, n[key][1:], 24, 30, INK)
        c.path("M609 304v9h48v-9", RUST, 2)
        t(633, 341, n["lag"][0], 21, RUST, True, "middle")
        c.path("M57 305v13H578v-13", TEAL, 2)
        t(45, 458, n["window"][0], 130, TEAL, True, serif=True)
        c.lines(244, 384, n["window"][1:], 25, 34, TEAL, True)
        t(47, 514, m["question"][0], 23, SUB)
    c.finish()
    c.begin("estimate-and-charge")
    for i, (key, color) in enumerate([("filing", RUST), ("charge", SEA)]):
        if c.small:
            y = 552 + i*165
            c.dot(37, y, 10, color, color)
            t(64, y+7, n[key][0], 24, color, True)
            c.lines(64, y+40, n[key][1:3], 18, 25, SUB)
            t(64, y+115, n[key][3], 36, color, True, serif=True)
        else:
            x = 657 + i*344
            c.dot(x, 282, 12, color)
            if i:
                c.path(f"M{x} 282V332H848", color, 2)
            anchor = 535 + i*253
            t(anchor, 385, n[key][0], 28, color, True)
            c.lines(anchor, 421, n[key][1:3], 21, 28, SUB)
            t(anchor, 516, n[key][3], 42 if not c.lang else 35, color, True, serif=True)
    c.finish()
    c.finish()


def rack(c, x, y, scale):
    """Cabinet, air vents, server rails and activity lights."""
    c.begin("rack", f"translate({x} {y}) scale({scale})")
    c.path("M8 14L42 0H94L60 14Z", INK, 2.6, BLUE)
    c.path("M60 14L94 0V84L60 98Z", INK, 2.6, TEAL)
    c.path("M8 14H60V98H8Z", INK, 2.6, INK)
    for i in range(4):
        k = i*19+19
        c.rect(12, k, 44, 15, WHITE if i != 2 else GOLD, r=2)
        c.path(f"M17 {k+5}h23m-23 5h23", SLATE, 1.7)
        c.dot(49, k+7, 3, RUST if i == 2 else TEAL)
        c.path(f"M67 {k+6}l20 -8m-20 14l20 -8", MINT, 1.6)
    c.finish()


def lease(c, x, y, scale):
    """Folded agreement, seal and signature."""
    c.begin("contract", f"translate({x} {y}) scale({scale})")
    c.path("M20 15H82V95H20Z", INK, 2.6, MINT)
    c.path("M9 3H57L73 19V84H9Z", INK, 2.6, WHITE)
    c.path("M57 3V19H73", INK, 2.6, GOLD)
    c.path("M20 20H40 M20 32H59 M20 41H59 M20 50H45", SLATE, 2.6)
    c.path("M19 71Q38 40 28 72Q36 62 37 70L46 69", SEA, 2.8)
    c.path("M61 74L55 96L66 91L73 98L79 76", INK, 2, GOLD)
    c.dot(71, 66, 19, GOLD, INK, 2.5)
    c.path("M62 66l6 6 12 -13", INK, 3.5)
    c.finish()


def beneficiary(c, x, y, scale):
    """Two people with a distinct connection to the same project."""
    c.begin("user-and-beneficiary", f"translate({x} {y}) scale({scale})")
    c.path("M25 44V24H74V44M51 24V17", TEAL, 3)
    c.rect(34, 0, 34, 24, BLUE, INK, 4, 2.5)
    c.path("M42 8H60M42 16H53", INK, 2.2)
    for i, color in enumerate((GOLD, MINT)):
        a = 25+i*49
        c.dot(a, 56, 14, color, INK, 2.5)
        c.path(f"M{a-21} 96v-6a21 16 0 0 1 42 0v6Z", INK, 2.5, color)
    c.finish()


def compute(c):
    n, m, t = c.nodes, c.meta, c.text
    c.begin("three-independent-questions")
    for i, (painter, key, color) in enumerate([(rack, "hardware", TEAL),
                                              (lease, "contract", SEA),
                                              (beneficiary, "access", RUST)]):
        if c.small:
            y = 160+i*136
            painter(c, 14, y-8, .69)
            t(99, y+9, n[key][0], 20, color, True)
            t(99, y+41, n[key][2], 18, INK)
            t(99, y+71, n[key][1], 18, SUB)
            c.line(18, y+100, 332, y+100, LINE, 1.5)
        else:
            x = 192 + i*338
            painter(c, x-51, 151, 1.04)
            t(x, 298, n[key][0], 26, color, True, "middle")
            t(x, 337, n[key][2], 22, INK, True, "middle")
            t(x, 371, n[key][1], 21, SUB, False, "middle")
            if i:
                c.line(x-169, 165, x-169, 374, LINE, 1.5)
    c.finish()
    c.begin("fleet-support-matrix")
    families = [n[k][0] for k in ("hopper", "blackwell", "rubin")]
    if c.small:
        t(18, 571, m["listing"][0], 21, INK, True)
        t(18, 602, m["revision"][0], 18, SUB)
        for x, key in [(18, "family"), (173, "service"), (277, "feature")]:
            t(x, 649, m[key][0], 18, INK, True, "start" if key == "family" else "middle")
        c.line(18, 663, 332, 663, SLATE, 1.5)
        for i, family in enumerate(families):
            y = 698+i*50
            t(18, y, family, 18, INK)
            t(173, y, m["listed"][0], 18, TEAL, True, "middle")
            c.rect(228, y-24, 98, 34, MINT if i else PEACH, r=5)
            t(277, y, m["listed" if i else "absent"][0], 18, TEAL if i else RUST, True, "middle")
    else:
        c.line(40, 403, 1020, 403, LINE, 1.5)
        t(40, 448, m["listing"][0], 26, INK, True)
        t(1020, 448, m["revision"][0], 22, SUB, False, "end")
        t(40, 505, m["family"][0], 21, SUB, True)
        c.line(40, 522, 1020, 522, SLATE, 1.5)
        for i, family in enumerate(families):
            x = 394 + i*248
            t(x, 505, family, 23, INK, True, "middle")
            t(x, 565, m["listed"][0], 22, TEAL, True, "middle")
            c.rect(x-99, 591, 198, 46, MINT if i else PEACH, r=4)
            t(x, 622, m["listed" if i else "absent"][0], 22, TEAL if i else RUST, True, "middle")
        t(40, 565, n["service"][0], 22, INK)
        t(40, 622, n["attest"][0], 22, INK)
    c.finish()


def receipt(c):
    """Receiving a document, permission to use it and responding are separate events."""
    n, m, t = c.nodes, c.meta, c.text
    c.begin("arrival-and-use")
    if c.small:
        t(18, 161, m["clash"][0], 21, INK, True)
        c.rect(18, 177, 314, 67, BLUE, r=6)
        t(31, 203, n["arrived"][1], 19, SEA, True)
        t(31, 230, n["arrived"][0], 18, INK)
        t(18, 278, m["label"][0], 18, SUB, True)
        c.line(40, 317, 40, 546, LINE, 3)
        c.line(40, 317, 40, 466, TEAL, 4)
        c.line(40, 468, 40, 546, RUST, 3, "7 6")
        for y, key, color in [(317, "network", TEAL), (392, "shared", TEAL), (546, "local", RUST)]:
            c.dot(40, y, 19, color)
            t(40, y+7, n[key][0], 19, WHITE, True, "middle")
            t(77, y+7, n[key][1], 20, INK, True)
            t(332, y+7, n[key][-2], 19, color, True, "end")
            t(77, y+34, n[key][-1], 18, SUB)
        c.rect(18, 443, 314, 68, PEACH, r=6)
        c.path("M34 472V451H54L47 459L54 466H34", RUST, 2, GOLD)
        t(77, 471, n["deadline"][0], 20, RUST, True)
        t(31, 498, n["deadline"][1], 18, RUST, True)
        c.dot(40, 620, 18, PAPER, SLATE, 2)
        t(40, 627, n["outside"][0], 19, SUB, True, "middle")
        t(77, 622, n["outside"][1], 19, INK, True)
        t(77, 649, n["outside"][2], 18, SUB)
    else:
        t(40, 171, m["clash"][0], 25, INK, True)
        t(1020, 171, m["label"][0], 22, SUB, True, "end")
        x0, step, limit = 325, 125, 825
        c.line(x0, 235, x0+5*step, 235, LINE, 1.5)
        for i in range(6):
            x = x0+i*step
            day = 4+i
            date = {4: n["network"][-2], 7: n["shared"][-2], 8: n["deadline"][0],
                    9: n["local"][-2]}.get(day, f"6 月 {day} 日" if c.lang else f"{day} Jun")
            if i == 4:
                c.rect(x-57, 188, 114, 39, PEACH, r=4)
            t(x, 215, date, 21, RUST if i == 4 else SUB, True, "middle")
            end = 431 if i == 4 else 419
            c.line(x, 235, x, end, RUST if i == 4 else LINE, 2 if i == 4 else 1.5, "5 5")
        for i, (key, day, color) in enumerate([("network", 4, TEAL), ("shared", 7, TEAL), ("local", 9, RUST)]):
            x = x0+(day-4)*step
            y = 270 + i*62
            c.dot(59, y, 18, color)
            t(59, y+8, n[key][0], 21, WHITE, True, "middle")
            t(95, y+8, n[key][1], 23, INK, True)
            c.rect(min(x, limit), y-16, abs(x-limit), 32, MINT if i < 2 else PEACH)
            c.line(x, y, limit, y, color, 4)
            if i == 1:
                # The same record arrives on 4 June, then waits for bilateral permission.
                c.dot(x0, y, 9, BLUE, SEA, 2.7)
                c.line(x0+11, y, x-10, y, SEA, 2, "3 6")
                c.rect(349, y-20, 329, 40, BLUE, r=5)
                t(513, y+7, n["arrived"][1]+" · "+n["arrived"][0], 20, SEA, False, "middle")
            c.dot(x, y, 10, color)
            if i == 0:
                c.rect(476, y-21, 198, 42, MINT, r=6)
                t(575, y+7, n[key][-1], 21, TEAL, True, "middle")
            elif i == 1:
                c.rect(712, y-21, 111, 42, MINT)
                t(767, y+7, n[key][-1], 20, TEAL, True, "middle")
            else:
                c.rect(457, y-21, 202, 42, PAPER)
                t(649, y+7, n[key][-1], 21, color, True, "end")
        c.path("M825 427V440H840", RUST, 2)
        t(1019, 471, n["deadline"][1], 22, RUST, True, "end")
        c.dot(59, 463, 18, PAPER, SLATE)
        t(59, 471, n["outside"][0], 21, SUB, True, "middle")
        t(95, 471, n["outside"][1], 22, INK, True)
        t(325, 471, n["outside"][2], 22, SUB)
    c.finish()

    c.begin("matched-response-times")
    if c.small:
        c.line(18, 668, 332, 668, LINE, 1.5)
        t(18, 699, n["lag"][0], 20, INK, True)
        t(18, 728, c.join(n["lag"][1:]), 18, SUB)
        for i, key in enumerate(("quick", "middle", "slow")):
            y = 765+i*38
            if i == 1:
                c.rect(18, y-24, 314, 34, MINT, r=5)
            color = [SUB, TEAL, RUST][i]
            t(31, y, n[key][0], 18, INK, i == 1)
            t(319, y, n[key][1], 18, color, True, "end")
        c.rect(18, 865, 314, 73, BLUE, r=6)
        t(31, 894, n["tie"][0], 18, SEA, True)
        t(31, 922, n["tie"][1], 18, INK)
    else:
        c.line(40, 499, 1020, 499, LINE, 1.5)
        t(40, 546, n["lag"][0], 23, INK, True)
        t(40, 595, c.join(n["lag"][1:]), 22, SUB)
        for x, key, color in [(453, "quick", SUB), (682, "middle", TEAL), (911, "slow", RUST)]:
            if key == "middle":
                c.rect(x-100, 516, 200, 96, MINT, r=6)
            t(x, 546, n[key][0], 22, INK, True, "middle")
            t(x, 595, n[key][1], 24, color, True, "middle")
        c.rect(40, 645, 980, 58, BLUE, r=6)
        t(60, 682, n["tie"][0], 23, SEA, True)
        t(999, 682, n["tie"][1], 23, INK, False, "end")
    c.finish()
