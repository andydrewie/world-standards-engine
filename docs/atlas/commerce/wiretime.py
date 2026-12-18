"""Draw two intervals on the same sixty-minute scale. Both begin or end at the alert."""
from math import cos, radians, sin

from .canvas import BLUE, INK, LINE, PEACH, RUST, SEA, WHITE


def position(x, y, radius, minutes):
    angle = radians(minutes*6)
    return f"{x+radius*sin(angle):.3f} {y-radius*cos(angle):.3f}"


def dial(c, key, x, y, color):
    """The objection comes at minute 1. Shade either 00–01 or 01–60, to scale."""
    start, stop = (1, 60) if key == "left" else (0, 1)
    radius = 55 if c.small else 84
    band = 5 if c.small else 8
    c.begin(key+"-interval")
    c.dot(x, y, radius, WHITE, LINE, band)
    outer, inner = radius+band/2, radius-band/2
    large = int(stop-start > 30)
    c.path(f"M{position(x, y, outer, start)}A{outer} {outer} 0 {large} 1 "
           f"{position(x, y, outer, stop)}L{position(x, y, inner, stop)}"
           f"A{inner} {inner} 0 {large} 0 {position(x, y, inner, start)}Z", "none", 0, color)
    marks = radius+band/2+4
    for major in (True, False):
        ticks = []
        for i in range(60):
            if (i % 5 == 0) != major:
                continue
            length = (8 if i % 15 == 0 else 5) if major else 2
            ticks.append(f"M{position(x, y, marks, i)}L{position(x, y, marks+length, i)}")
        c.path("".join(ticks), INK if major else LINE, 2 if major else 1.1)
    number, units = c.nodes[key][-2:]
    if c.lang:
        c.text(x, y-(24 if c.small else 38), c.nodes[key][0], 18 if c.small else 22, color, True, "middle")
    c.text(x, y+(11 if c.small else 20) if c.lang else y-(3 if c.small else 0),
           number, (35 if c.small else 57) if c.lang else (47 if c.small else 74),
           color, True, "middle", True)
    c.text(x, y+((39 if c.small else 53) if c.lang else (28 if c.small else 39)), units,
           18 if c.small else 23, color, True, "middle")
    c.finish()


def wiretime(c):
    n, t = c.nodes, c.text
    panels = [("desk", "unknown", "left", "due", BLUE, SEA),
              ("report", "sent", "late", "finality", PEACH, RUST)]
    for i, (event, status, unit, detail, fill, color) in enumerate(panels):
        c.begin("review-"+event)
        if c.small:
            y = 341*i
            if i:
                c.line(18, y+129, 332, y+129, LINE, 1.5)
            t(18, y+196, n[event][0], 32, color, True, serif=True)
            c.lines(133, y+176, n[event][1:], 18, 26, INK, True)
            c.rect(18, y+227, 314, 56, fill, r=7)
            t(175, y+262, n[status][0], 18, color, True, "middle")
            dial(c, unit, 79, y+376, color)
            t(158, y+342, n[detail][0], 19, color, True)
            c.lines(158, y+371, n[detail][1:], 18, 26)
        else:
            x = 40+518*i
            if i:
                c.line(530, 161, 530, 571, LINE, 1.5)
            t(x, 223, n[event][0], 53, color, True, serif=True)
            c.lines(x+189, 192, n[event][1:], 23, 34, INK, True)
            c.rect(x, 258, 462, 70, fill, r=8)
            t(x+231, 302, n[status][0], 25, color, True, "middle")
            dial(c, unit, x+100, 467, color)
            t(x+222, 420, n[detail][0], 25, color, True)
            c.lines(x+222, 460, n[detail][1:], 22, 33)
        c.finish()
