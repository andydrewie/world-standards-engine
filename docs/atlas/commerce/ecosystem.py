"""Dated NVIDIA public examples. Spokes identify roles. The facility is deliberately detached."""
from .canvas import BLUE, GOLD, INK, LINE, MINT, PAPER, RUST, SEA, SLATE, SUB, TEAL, WHITE

SECTORS = (
    ("chip", ("foundry", "memory", "package"), TEAL),
    ("systems", ("rack", "factory", "module"), TEAL),
    ("channel", ("vendor", "award"), SEA),
    ("cloud", ("operator", "service"), SEA),
)


def glyph(c, name, x, y, scale):
    """Four distinct, generic line drawings. No corporate artwork."""
    c.begin(f"symbol-{name}", f"translate({x} {y}) scale({scale})")
    if name == "chip":
        c.dot(0, 0, 22, MINT, INK, 2.5)
        for a, b in ((0, 21), (10, 19), (18, 12)):
            for i in ((a, -a) if a else (0,)):
                c.line(i, -b, i, b, TEAL, 1.6)
                c.line(-b, i, b, i, TEAL, 1.6)
        c.rect(-9, -9, 8, 8, GOLD, INK, 0, 1.5)
        c.path("M-4 22L0 18L4 22", INK, 2.2, PAPER)
    elif name == "systems":
        c.path("M-19 -17L-7 -23H20V15L9 22H-19Z", INK, 2.3, TEAL)
        c.path("M-19 -17H9L20 -23H-7Z", INK, 2, MINT)
        for y0 in (-17, -4, 9):
            c.rect(-19, y0, 28, 13, GOLD if y0 == 9 else WHITE, INK, 1.7, 2)
            c.line(-14, y0+6.5, -4, y0+6.5, TEAL, 2.3)
            c.dot(3, y0+6.5, 1.9, INK)
    elif name == "channel":
        c.path("M-20 -10L0 -21L20 -10V11L0 22L-20 11Z", INK, 2.4, GOLD)
        c.path("M-20 -10L0 0L20 -10L0 -21Z", INK, 2.2, WHITE)
        c.path("M0 0L20 -10V11L0 22Z", INK, 2.2, BLUE)
        c.path("M-12 -15L8 -4V5L13 2V-7L-7 -17Z", INK, 1.9, WHITE)
        c.line(-14, 8, -6, 12, INK, 2)
    elif name == "cloud":
        c.path("M-15 10C-30 10 -29 -10 -15 -10C-10 -26 12 -25 13 -9C29 -10 29 10 15 10Z",
               INK, 2.5, BLUE)
        for x0 in (-14, 0, 14):
            c.path(f"M0 0H{x0}V18", SEA, 2)
            c.dot(x0, 18, 3.5, GOLD, INK, 1.8)
    else:
        raise ValueError(name)
    c.finish()


def radial(c):
    """Category branches have no directional arrowheads or inter-company paths."""
    c.begin("role-key")
    for i, (name, _, color) in enumerate(SECTORS):
        direction, level = (-1 if i < 2 else 1), (-1 if i % 2 == 0 else 1)
        x, y = 530+direction*110, 309+level*110
        c.line(530, 309, x, y, color, 3)
        c.dot(x, y, 33, WHITE, color, 2.3)
        glyph(c, name, x, y, .94)
    c.dot(530, 309, 89, PAPER, SLATE, 2)
    c.dot(530, 309, 80, INK)
    c.text(530, 301, c.nodes["hub"][0], 31, WHITE, True, "middle", serif=True)
    c.line(504, 314, 556, 314, GOLD)
    c.text(530, 344, c.meta["evidence"][0], 20, MINT, False, "middle")
    c.finish()
    for i, (name, members, color) in enumerate(SECTORS):
        c.begin("role-"+name)
        x, y = (40 if i < 2 else 699), (170 if i % 2 == 0 else 360)
        c.text(x, y, c.nodes[name][0], 26, color, True)
        c.text(x+321, y, c.nodes[name][1], 21, RUST, False, "end")
        c.line(x, y+13, x+321, y+13, LINE, 1.6)
        for j, key in enumerate(members):
            actor, role = c.nodes[key]
            baseline = y+49+j*36
            c.text(x, baseline, actor, 22, INK, True)
            c.text(x+321, baseline, role, 21, SUB, False, "end")
        c.finish()


def branches(c):
    c.begin("role-key")
    c.dot(25, 158, 9, GOLD, INK, 2)
    c.text(47, 166, c.nodes["hub"][0], 24, INK, True, serif=True)
    c.text(332, 166, c.meta["evidence"][0], 18, SUB, False, "end")
    c.path("M25 167V540Q25 551 36 551H49", SLATE, 2)
    c.finish()
    for i, (name, members, color) in enumerate(SECTORS):
        c.begin("role-"+name)
        y = [213, 340, 467, 558][i]
        if i != 3:
            c.line(25, y-8, 49, y-8, SLATE, 2)
            c.dot(25, y-8, 3.4, color)
        glyph(c, name, 62, y-7, .61)
        c.text(89, y, c.nodes[name][0], 20, color, True)
        c.text(332, y, c.nodes[name][1], 18, RUST, False, "end")
        for j, key in enumerate(members):
            actor, role = c.nodes[key]
            baseline = y+31+j*27
            c.text(47, baseline, actor, 18, INK, True)
            c.text(332, baseline, role, 18, SUB, False, "end")
        c.finish()


def finance(c):
    """The operator and borrower are separately named. No link implies access to device records."""
    n, m = c.nodes, c.meta
    c.begin("separate-facility")
    parent = m["parent"][0] + " · " + n["parent"][0]
    items = ((m["borrower"][0], n["borrower"]), (parent, n["parent"][1:]), (n["bank"][0], n["bank"][1:]))
    if c.small:
        c.rect(1, 644, 348, c.end-644, BLUE)
        c.text(18, 675, m["scope"][0], 19, SEA, True)
        c.text(332, 675, n["facility"][0], 18, SEA, True, "end")
        c.text(18, 700, n["facility"][1], 18, SUB)
        c.line(18, 714, 332, 714, SLATE, 1.3)
        for i, (title, lines) in enumerate(items):
            y = 743+i*85
            c.dot(25, y-6, 5.2, GOLD, SEA, 1.8)
            c.text(44, y, title, 18, SEA, True)
            c.lines(44, y+25, lines, 18, 23, INK)
    else:
        c.rect(1, 503, 1058, c.end-503, BLUE)
        c.text(40, 542, m["scope"][0] + " · " + n["facility"][0], 25, SEA, True)
        c.text(1020, 542, n["facility"][1], 21, SUB, False, "end")
        c.line(40, 560, 1020, 560, SLATE, 1.3)
        for i, (title, lines) in enumerate(items):
            x = (40, 384, 738)[i]
            if i:
                c.line(x-22, 582, x-22, 666, LINE, 1.7)
            c.text(x, 602, title, 22, SEA, True)
            c.lines(x, 636, lines, 21, 28, INK)
    c.finish()


def ecosystem(c):
    (branches if c.small else radial)(c)
    finance(c)
