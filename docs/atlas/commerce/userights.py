"""One service record, two assessments of rights over the same earlier allocation."""
from .canvas import BLUE, INK, LINE, MINT, PAPER, PEACH, RUST, SEA, SUB, TEAL, WHITE, document


def calendar(c, x, y, exception):
    """Number calendar days. One dashed bracket locates an exception of unknown duration."""
    pitch, radius = (39, 15) if c.small else (51, 20)
    centres = [x + (day-4.5)*pitch for day in range(1, 9)]
    c.begin("exception-window" if exception else "paired-coverage")
    if not exception:
        c.line(centres[0], y, centres[-1], y, MINT, radius)
    for day, cx in enumerate(centres, 1):
        c.dot(cx, y, radius, WHITE if exception else MINT, LINE if exception else TEAL, 1.5)
        c.text(cx, y + (6 if c.small else 8), str(day), 18 if c.small else 23,
               SUB if exception else TEAL, True, "middle")
    a, b = (centres[1], centres[4]) if exception else (centres[0], centres[7])
    base = y + radius + 8
    tip = base + (13 if c.small else 18)
    c.path(f"M{a} {base}V{tip}H{b}V{base}", RUST if exception else TEAL, 2.3,
           dash="4 5" if exception else "")
    if exception:
        c.dot((a+b)/2, tip, 12 if c.small else 15, PAPER)
        c.text((a+b)/2, tip + (7 if c.small else 8), "?", 20 if c.small else 26, RUST, True, "middle")
    c.finish()


def userights(c):
    n, t = c.nodes, c.text
    c.begin("prior-allocation")
    if c.small:
        t(175, 164, n["scope"][0], 20, INK, True, "middle")
        t(175, 193, n["scope"][1], 18, SUB, False, "middle")
        t(175, 221, n["promise"][0], 18, INK, True, "middle")
    else:
        t(40, 171, n["scope"][0], 24, INK, True)
        t(530, 171, n["scope"][1], 23, SUB, False, "middle")
        t(1020, 171, n["promise"][0], 24, INK, True, "end")
    c.finish()
    c.begin("common-service-review")
    if c.small:
        c.rect(18, 243, 314, 83, BLUE, r=8)
        t(175, 276, n["use"][0], 18, SEA, True, "middle")
        t(175, 305, n["use"][1], 18, INK, False, "middle")
    else:
        c.rect(40, 198, 980, 85, BLUE, r=10)
        document(c, "service-file", 73, 218)
        t(135, 249, n["use"][0], 25, SEA, True)
        t(982, 249, n["use"][1], 26, INK, True, "end")
        c.path("M530 283V308M275 335V308H785V335", SEA, 2.5)
        for x in (275, 785):
            c.tip(x, 335, 90, SEA, 11)
    c.finish()
    for i, (key, period, outcome, color, fill) in enumerate([
            ("only", "allDays", "refer", TEAL, MINT), ("extra", "uncertain", "hold", RUST, PEACH)]):
        label = ("，" if c.lang else " · ").join(n[period])
        c.begin("rights-"+key)
        if c.small:
            if i:
                c.line(18, 598, 332, 598, LINE, 1.5)
            head = 366 + i*270
            days = head + (94 if i else 70)
            t(175, head, n[key][0], 18, color, True, "middle")
            c.lines(175, head+29, n[key][1:], 18, 24, INK, True, "middle")
            calendar(c, 175, days, exception=bool(i))
            t(175, days+71, label, 18, color, False, "middle")
            c.rect(18, days+92, 314, 46, fill, r=7)
            t(175, days+122, n[outcome][0], 19, color, True, "middle")
        else:
            x = 275 + i*510
            t(x, 369, n[key][0], 22, color, True, "middle")
            t(x, 409, c.join(n[key][1:]), 24, INK, True, "middle")
            calendar(c, x, 462, exception=bool(i))
            t(x, 555, label, 23, color, False, "middle")
            c.rect(x-214, 587, 428, 63, fill, r=8)
            t(x, 628, n[outcome][0], 25, color, True, "middle")
        c.finish()
