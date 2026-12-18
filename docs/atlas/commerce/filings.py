"""Public filing dates, issuer statements and conditional pay goals."""
from .canvas import BLUE, INK, LINE, MINT, PAPER, RUST, SEA, SUB, TEAL, WHITE


def edgar(c):
    """An accounting period and a letter meet on EDGAR months after their dates."""
    n, m, t = c.nodes, c.meta, c.text
    c.begin("staff-question")
    if c.small:
        c.rect(18, 141, 314, 94, BLUE, r=6)
        t(30, 167, n["question"][0], 19, SEA, True)
        c.lines(30, 194, n["question"][1:], 18, 24, INK)
    else:
        c.rect(40, 144, 980, 57, BLUE, r=6)
        t(59, 180, n["question"][0], 22, SEA, True)
        t(316, 180, " ".join(n["question"][1:]), 22)
    c.finish()

    c.begin("quarter-and-response")
    q, r = n["period"], n["reply"]
    if c.small:
        c.line(29, 266, 29, 544, LINE, 2.5, "4 6")
        c.dot(29, 266, 9, TEAL)
        t(52, 273, q[0], 21, TEAL, True)
        t(52, 301, q[1], 18, SUB, True)
        t(52, 345, q[2], 36, TEAL, True, serif=True)
        c.lines(52, 374, q[3:6], 18, 24)
        t(52, 456, q[6], 21, TEAL, True)
        t(52, 480, q[7], 18)
        c.line(29, 510, 44, 510, RUST)
        t(52, 516, n["delay"][0], 18, RUST, True)
        c.dot(29, 544, 9, RUST)
        t(52, 551, r[0], 21, RUST, True)
        t(52, 579, r[1], 18, SUB, True)
        c.lines(52, 612, r[2:4], 19, 26, RUST, True, serif=True)
        c.lines(52, 668, r[4:], 18, 24)
    else:
        # Only the reporting period is dated. No day of sale appears on this axis.
        c.dot(55, 245, 10, TEAL)
        t(78, 255, q[0], 33, TEAL, True)
        t(78, 289, q[1], 22, SUB, True)
        c.arrow(278, 244, 555, 244, SUB, 2)
        c.rect(329, 221, 174, 43, PAPER)
        t(416, 252, n["delay"][0], 21, SUB, True, "middle")
        c.dot(582, 245, 10, RUST)
        t(605, 255, r[0], 33, RUST, True)
        t(605, 289, r[1], 22, SUB, True)
        c.line(55, 259, 55, 516, TEAL, 2, "4 7")
        c.line(582, 259, 582, 516, RUST, 2, "4 7")
        t(78, 350, q[2], 52, TEAL, True, serif=True)
        c.lines(78, 383, [q[3], c.join(q[4:6])], 22, 29)
        t(78, 457, q[6], 24, TEAL, True)
        t(78, 486, q[7], 22)
        c.lines(605, 350, r[2:4], 28, 39, RUST, True, serif=True)
        c.lines(605, 450, r[4:], 22, 33)
    c.finish()

    c.begin("edgar-publication-dates")
    if c.small:
        c.rect(18, 714, 314, 252, BLUE, r=8)
        t(32, 744, m["public"][0], 19, SEA, True)
        c.line(37, 776, 37, 889, SEA, 2.5)
        for y, key, color in [(776, "results", TEAL), (889, "letters", RUST)]:
            c.dot(37, y, 7, color)
            t(55, y+7, n[key][0], 20, color, True)
            t(55, y+32, n[key][1], 18, INK, True)
            t(55, y+56, n[key][2], 18, SUB)
        c.line(37, 857, 47, 857, SEA)
        t(55, 863, n["wait"][0], 18, SEA, True)
    else:
        c.rect(40, 512, 980, 157, BLUE, r=8)
        t(440, 546, m["public"][0], 21, SEA, True, "middle")
        c.line(55, 512, 55, 575, TEAL, 2, "4 7")
        c.line(582, 512, 582, 575, RUST, 2, "4 7")
        for x, key, color in [(55, "results", TEAL), (582, "letters", RUST)]:
            c.dot(x, 575, 10, color)
            t(x+23, 584, n[key][0], 27, color, True)
            t(x+23, 618, n[key][1], 22, INK, True)
            t(x+23, 649, n[key][2], 21, SUB)
        c.arrow(348 if c.lang else 300, 575, 559, 575, SEA, 2.3)
        c.rect(373 if c.lang else 341, 556, 144 if c.lang else 190, 37, BLUE)
        t(445 if c.lang else 436, 582, n["wait"][0], 20, SEA, True, "middle")
    c.finish()


def mark(c, key, x, y, radius):
    if key == "adjusted":
        c.dot(x, y, radius, WHITE, RUST, 3)
    elif key == "original":
        c.line(x, y-radius*1.4, x, y+radius*1.4, INK, 4)
    else:
        c.path(f"M{x} {y-radius}l{radius} {radius}l{-radius} {radius}l{-radius} {-radius}Z",
               TEAL, 2, TEAL)


def proxy(c):
    """Same linear USD scale for both plans. Marks use the source values."""
    n, m, t = c.nodes, c.meta, c.text
    c.begin("conditional-stretch-goals")
    if c.small:
        c.line(28, 157, 28, 347, LINE, 2)
        for i, key in enumerate(("plan", "trigger", "disclosure")):
            y = 157+i*95
            color = (INK, RUST, SEA)[i]
            c.dot(28, y, 8, color)
            t(49, y+7, n[key][0], 20, color, True)
            c.lines(49, y+35, n[key][1:], 18, 24)
    else:
        for i, key in enumerate(("plan", "trigger", "disclosure")):
            x, color = [(40, INK), (380, RUST), (724, SEA)][i]
            t(x, 173, n[key][0], 25, color, True)
            c.lines(x, 207, n[key][1:], 21, 29)
            if i < 2:
                c.arrow(x+(244 if c.lang and i == 1 else 206), 164, x+308, 164, LINE, 2)
    c.finish()
    c.begin("stretch-goal-key")
    c.line(18 if c.small else 40, 430 if c.small else 260, 332 if c.small else 1020,
           430 if c.small else 260, LINE, 1.5)
    t(18 if c.small else 40, 461 if c.small else 300, m["units"][0], 18 if c.small else 23, SUB, True)
    for i, key in enumerate(("adjusted", "original", "actual")):
        x, y = ([(26, 493), (143, 493), (251, 493)] if c.small
                else [(379, 292), (624, 292), (866, 292)])[i]
        mark(c, key, x, y, 7 if c.small else 9)
        t(x+(14 if c.small else 21), y+7, m["legend"][i], 18 if c.small else 22, (RUST, INK, TEAL)[i])
    c.finish()

    for i, key in enumerate(("revenue", "income")):
        c.begin(key+"-goals")
        words = n[key]
        metrics = [v.rsplit(" ", 1)[-1] for v in words[3:]]
        left, width, y = (23, 285, 611+i*176) if c.small else (407, 567, 382+i*115)
        value = [round(left+float(v)*width/220, 2) for v in metrics]
        if c.small:
            t(18, y-77, words[0], 18, INK, True)
            t(18, y-51, words[1], 18, SUB)
        else:
            t(40, y-3, words[0], 21, INK, True)
            t(40, y+27, words[1], 20, SUB)
        c.line(left, y, left+width, y, LINE, 2)
        c.line(left, y, value[2], y, TEAL, 5 if c.small else 7)
        c.line(left, y-8, left, y+8, TEAL, 2)
        t(left, y+(30 if c.small else 35), "0", 18 if c.small else 20, SUB, False, "middle")
        for j, kind in enumerate(("original", "adjusted", "actual")):
            x = value[j]
            mark(c, kind, x, y, 8 if c.small else 10)
            size = (18 if c.small else 21) + (1 if j == 2 else 0)
            t(x, y+(34 if j == 0 else -18), metrics[j], size, (INK, RUST, TEAL)[j], True, "middle")
        c.finish()

    c.begin("maximum-award-rates")
    if c.small:
        c.rect(18, 847, 314, 139, MINT, r=7)
        t(30, 876, n["cash"][0], 18, INK, True)
        t(319, 876, n["cash"][1], 18, TEAL, True, "end")
        c.line(30, 890, 319, 890, LINE, 1.5)
        t(30, 915, n["shares"][0], 18, INK, True)
        c.lines(30, 941, n["shares"][1:], 18, 25, TEAL, True)
    else:
        c.rect(40, 558, 980, 87, MINT, r=8)
        c.line(366, 572, 366, 631, LINE, 1.5)
        for x, key in [(60, "cash"), (395, "shares")]:
            t(x, 592, n[key][0], 22, INK, True)
            t(x, 625, "   ·   ".join(n[key][1:]), 22, TEAL, True)
    c.finish()
