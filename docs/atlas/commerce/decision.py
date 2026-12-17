"""Three distinct decisions using the same assumptions as the linked cases."""
from .canvas import BLUE, INK, LINE, MINT, PEACH, RUST, SEA, SUB, TEAL, WHITE, document
from .timing import rack


def postdraw(c):
    n, t = c.nodes, c.text
    c.begin("assumed-draw")
    if c.small:
        c.rect(18, 147, 314, 93, BLUE, r=8)
        t(32, 179, n["loan"][0], 18, SEA, True)
        t(318, 181, n["loan"][1], 25, INK, True, "end", True)
        t(32, 218, n["loan"][2], 19, INK)
        t(18, 278, n["route"][0], 20, SEA, True)
        for key, y in [("accept", 315), ("testing", 383)]:
            document(c, key, 21, y-17, .88)
            c.lines(70, y, n[key], 18, 24)
        c.line(18, 435, 332, 435, LINE, 1.5)
    else:
        c.rect(40, 150, 302, 136, BLUE, r=8)
        t(61, 184, n["loan"][0], 22, SEA, True)
        t(61, 229, n["loan"][1], 42, INK, True, serif=True)
        t(61, 266, n["loan"][2], 21)
        t(374, 183, n["route"][0], 24, SEA, True)
        for key, x in [("accept", 374), ("testing", 724)]:
            document(c, key, x, 209, 1.13)
            c.lines(x+57, 225, n[key], 22, 31)
        c.path("M191 287V312H828V335M191 312V335", SEA, 2.5)
        for x in (191, 828):
            c.dot(x, 335, 5, SEA)
        c.line(636, 353, 636, 624, LINE, 1.5)
    c.finish()

    c.begin("thirty-day-documents")
    if c.small:
        t(18, 471, n["early"][0], 19, SUB, True)
        t(18, 514, n["early"][1], 34, INK, True, serif=True)
        t(18, 544, n["early"][2], 18, SUB)
        c.rect(18, 564, 314, 81, PEACH, r=8)
        flag, tick, x = (44, 605), (44, 705), 72
        t(x, 597, n["report"][0], 21, RUST, True)
        t(x, 624, n["report"][1], 18, RUST)
        if c.lang:
            t(x, 697, c.join(n["completion"][:2]), 19, INK, True)
            t(x, 724, n["completion"][2], 18, TEAL)
        else:
            c.lines(x, 683, n["completion"][:2], 19, 24, INK, True)
            t(x, 734, n["completion"][2], 18, TEAL)
        c.line(18, 759, 332, 759, LINE, 1.5)
    else:
        t(40, 374, n["early"][0], 22, SUB, True)
        t(40, 425, n["early"][1], 41, INK, True, serif=True)
        t(608, 422, n["early"][2], 21, SUB, False, "end")
        c.rect(40, 448, 568, 91, PEACH, r=9)
        flag, tick, x = (79, 494), (79, 601), 117
        t(x, 485, n["report"][0], 27, RUST, True)
        t(x, 518, n["report"][1], 22, RUST)
        t(x, 593, c.join(n["completion"][:2]), 25, INK, True)
        t(x, 628, n["completion"][2], 22, TEAL)
    for (cx, cy), label, color in [(flag, "?", RUST), (tick, "✓", TEAL)]:
        c.dot(cx, cy, 14 if c.small else 20, color)
        if label == "?":
            t(cx, cy+(7 if c.small else 10), label, 20 if c.small else 29, WHITE, True, "middle")
        else:
            r = 7 if c.small else 10
            c.path(f"M{cx-r} {cy}l{r*.7} {r*.7}l{r*1.3} {-r*1.5}", WHITE, 3.2)
    c.finish()

    c.begin("sixty-day-rack-list")
    if c.small:
        t(18, 797, n["later"][0], 19, SUB, True)
        t(18, 842, n["later"][1], 34, INK, True, serif=True)
        rack(c, 12, 863, .72)
        t(95, 892, n["rack"][0], 19, INK, True)
        t(95, 922, n["rack"][1], 18, SEA)
    else:
        t(828, 374, n["later"][0], 22, SUB, True, "middle")
        t(828, 425, n["later"][1], 41, INK, True, "middle", True)
        rack(c, 778, 453, .97)
        t(828, 593, n["rack"][0], 25, INK, True, "middle")
        t(828, 628, n["rack"][1], 22, SEA, False, "middle")
    c.finish()


def overlap(c):
    """Partition the same 400 potential successes twice, including the zero-overlap endpoint."""
    n, t = c.nodes, c.text
    c.begin("same-two-counts")
    if c.small:
        t(18, 163, n["cohort"][1], 19, SUB, True)
        for key, y, color in [("team", 203, SEA), ("second", 279, TEAL)]:
            t(18, y+21, n[key][0], 46, color, True, serif=True)
            c.lines(130, y, n[key][1:], 18, 24)
        c.line(18, 331, 332, 331, LINE, 1.5)
    else:
        t(40, 169, n["cohort"][1], 24, SUB, True)
        for key, x, color in [("team", 40, SEA), ("second", 557, TEAL)]:
            t(x, 259, n[key][0], 72, color, True, serif=True)
            c.lines(x+166, 222, n[key][1:], 24, 33)
        c.line(530, 192, 530, 268, LINE, 1.5)
        c.line(40, 299, 1020, 299, LINE, 1.5)
    c.finish()

    for i, (kind, result, color) in enumerate([("shared", "loss", RUST), ("distinct", "gain", TEAL)]):
        c.begin(kind+"-cases")
        if c.small:
            x, y, w, h = 19, 385+i*159, 312, 48
            t(18, y-18, n[kind][0], 19, INK, True)
            t(18, y+85, n["net"][0], 18, SUB)
            t(332, y+86, n[result][0], 26, color, True, "end")
        else:
            x, y, w, h = 40, 363+i*119, 640, 58
            t(40, y-18, n[kind][0], 23, INK, True)
            if not i:
                t(1020, y-18, n["net"][0], 23, SUB, True, "end")
            t(1020, y+44, n[result][0], 43, color, True, "end")
        shared = w*250//400 if not i else 0
        if shared:
            c.rect(x, y, shared, h, BLUE)
            t(x+shared/2, y+h/2+(6 if c.small else 8), n[kind][1],
              18 if c.small else 23, SEA, True, "middle")
        c.rect(x+shared, y, w-shared, h, TEAL)
        t(x+shared+(w-shared)/2, y+h/2+(6 if c.small else 8), n[kind][-1],
          18 if c.small else 23, WHITE, True, "middle")
        c.finish()

    c.begin("incremental-costs")
    if c.small:
        c.line(18, 660, 332, 660, LINE, 1.5)
        t(18, 697, n["value"][0], 19, SUB, True)
        t(18, 730, n["value"][1], 18)
        t(18, 760, n["value"][2], 20, TEAL, True)
        c.rect(18, 784, 314, 151, MINT, r=8)
        t(33, 815, n["expense"][0], 19, SUB, True)
        c.lines(33, 847, n["expense"][1:3], 18, 24)
        t(33, 911, n["expense"][3], 20, TEAL, True)
    else:
        c.rect(40, 571, 980, 143, MINT, r=8)
        c.line(490, 591, 490, 694, LINE, 1.5)
        for key, x in [("value", 61), ("expense", 517)]:
            t(x, 609, n[key][0], 22, SUB, True)
            t(x, 647, " ".join(n[key][1:-1]), 21)
            t(x, 688, n[key][-1], 25, TEAL, True)
    c.finish()


def minimum(c):
    """Price cap and request floor point outwards. The gap is schematic."""
    n, t = c.nodes, c.text
    c.begin("two-tests")
    if c.small:
        t(18, 164, n["basis"][0], 18, TEAL, True)
        for key, y in [("accepted", 204), ("excluded", 242)]:
            color = INK if key == "accepted" else SUB
            t(18, y, n[key][0], 18, color)
            t(332, y, n[key][1], 20, color, key == "accepted", "end")
        t(18, 282, n["ceiling"][0], 18, SUB)
        c.rect(18, 305, 314, 105, MINT, r=8)
        t(175, 338, n["ceiling"][1], 19, TEAL, True, "middle")
        t(175, 390, n["ceiling"][2], 41, TEAL, True, "middle", True)
        c.line(175, 411, 175, 489, RUST, 2.5, "4 5")
        for y in (411, 489):
            c.line(135, y, 215, y, RUST, 3)
        c.rect(50, 427, 250, 46, PEACH, r=7)
        t(175, 458, n["gap"][0], 22, RUST, True, "middle")
        c.rect(18, 490, 314, 105, BLUE, r=8)
        t(175, 543, n["minimum"][1], 41, SEA, True, "middle", True)
        t(175, 577, n["minimum"][0], 19, SEA, True, "middle")
        t(18, 634, n["floor"][0], 18, SEA, True)
        t(18, 672, n["remaining"][0], 18)
        t(332, 672, n["remaining"][1], 19, INK, True, "end")
        c.lines(18, 707, n["agreement"], 18, 25)
        c.line(18, 760, 332, 760, LINE, 1.5)
    else:
        for x, color, key in [(40, TEAL, "basis"), (571, SEA, "floor")]:
            t(x, 174, n[key][0], 24, color, True)
            c.line(x, 195, x+449, 195, LINE, 1.5)
        for key, y in [("accepted", 232), ("excluded", 271)]:
            color = INK if key == "accepted" else SUB
            t(40, y, n[key][0], 23, color)
            t(489, y, n[key][1], 24, color, key == "accepted", "end")
        t(40, 314, n["ceiling"][0], 22, SUB)
        t(571, 232, n["remaining"][0], 23)
        t(1020, 232, n["remaining"][1], 24, INK, True, "end")
        c.lines(571, 271, n["agreement"], 22, 32)
        c.line(530, 157, 530, 322, LINE, 1.5)
        c.rect(40, 351, 353, 126, MINT, r=8)
        c.rect(667, 351, 353, 126, BLUE, r=8)
        for x, key, color, label, amount in [(216, "ceiling", TEAL, 1, 2), (844, "minimum", SEA, 0, 1)]:
            t(x, 392, n[key][label], 23, color, True, "middle")
            t(x, 451, n[key][amount], 49, color, True, "middle", True)
        c.rect(394, 386, 272, 57, PEACH)
        t(530, 424, n["gap"][0], 26, RUST, True, "middle")
        c.line(393, 480, 393, 527, RUST, 3)
        c.line(667, 480, 667, 527, RUST, 3)
        c.line(393, 504, 667, 504, RUST, 2.5, "5 6")
        c.arrow(393, 504, 46, 504, TEAL, 4)
        c.arrow(667, 504, 1014, 504, SEA, 4)
        c.line(40, 551, 1020, 551, LINE, 1.5)
    c.finish()

    c.begin("minimum-exceptions")
    if c.small:
        t(18, 797, n["exceptions"][0], 20, INK, True)
        for y in (834, 876):
            c.dot(23, y-6, 4, SEA)
        t(39, 834, n["exceptions"][1], 18)
        c.lines(39, 876, n["exceptions"][2:], 18, 25)
    else:
        t(40, 593, n["exceptions"][0], 23, INK, True)
        for x in (47, 534):
            c.dot(x, 625, 5, SEA)
        t(66, 632, n["exceptions"][1], 22)
        c.lines(555, 632, n["exceptions"][2:], 22, 31)
    c.finish()
