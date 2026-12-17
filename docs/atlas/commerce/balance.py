"""One shared balance. Scale only the opening split, never a one-unit request."""
from .canvas import INK, LINE, MINT, PAPER, PEACH, RUST, SEA, SUB, TEAL, WHITE


def pair(node, index=1):
    return "  ·  ".join(node[index:index+2])


def balance(c):
    n, m, t = c.nodes, c.meta, c.text
    # Both dimensions have the same split in this example. claims.py replays them.
    used = int(n["shipped"][1].split()[0].replace(",", ""))
    limit = int(n["limit"][2].split()[0].replace(",", ""))
    c.begin("one-shared-line")
    if c.small:
        t(18, 161, n["limit"][0], 21, INK, True)
        t(18, 188, n["limit"][1], 18, RUST, True)
        t(18, 226, n["limit"][2], 20, INK, True)
        t(332, 226, n["limit"][3], 20, INK, True, "end")
        # The phone rotates the bar and keeps both values beside each portion.
        first = 180*used/limit
        c.rect(18, 247, 14, first, INK)
        c.rect(18, 247+first, 14, 180-first, MINT, TEAL, pen=1.5)
        for key, y, color in [("shipped", 267, SUB), ("balance", 350, TEAL)]:
            t(48, y, n[key][0], 18, color, True)
            t(48, y+29, n[key][1], 19, color, key == "balance")
            t(332, y+29, n[key][2], 19, color, key == "balance", "end")
        c.path("M25 427V443H41", TEAL)
        t(48, 450, m["parallel"][0], 19, INK, True)
    else:
        t(40, 171, "  ·  ".join(n["limit"][:2]), 21, SUB, True)
        t(1020, 171, pair(n["limit"], 2), 26, INK, True, "end")
        first = 980*used/limit
        c.rect(40, 195, first, 104, INK)
        c.rect(40+first, 195, 980-first, 104, MINT)
        t(40+first/2, 232, n["shipped"][0], 21, WHITE, False, "middle")
        t(40+first/2, 271, pair(n["shipped"]), 20, WHITE, True, "middle")
        t(40+(980+first)/2, 232, n["balance"][0], 22, TEAL, False, "middle")
        t(40+(980+first)/2, 274, pair(n["balance"]), 29, TEAL, True, "middle")
        c.path("M724 299V342H817V371M724 342H243V371", TEAL, 2.5)
        c.rect(370, 318, 320, 46, PAPER)
        t(530, 350, m["parallel"][0], 21, INK, True, "middle")
    c.finish()

    c.begin("separate-proposals")
    if c.small:
        c.line(38, 499, 38, 657, LINE, 2.5)
        for y, key in [(499, "a"), (586, "b")]:
            c.dot(38, y, 19, SEA)
            t(38, y+7, n[key][0], 19, WHITE, True, "middle")
            t(70, y+7, n[key][1], 18, INK, True)
            t(332, y+7, n[key][2], 18, INK, True, "end")
            t(70, y+35, n[key][3], 18, TEAL, True)
        c.line(38, 657, 38, 698, RUST, 2.5)
        center, y = 38, 657
    else:
        for x, key in [(243, "a"), (817, "b")]:
            c.dot(x, 391, 20, SEA)
            t(x, 399, n[key][0], 21, WHITE, True, "middle")
            t(x, 452, pair(n[key]), 24, INK, True, "middle")
            t(x, 486, n[key][3], 22, TEAL, True, "middle")
        c.path("M243 504V530H817V504M530 530V570", RUST, 2.5)
        center, y = 530, 530
    c.dot(center, y, 18, RUST)
    c.line(center-8, y, center+8, y, WHITE, 3)
    c.line(center, y-8, center, y+8, WHITE, 3)
    c.finish()

    c.begin("combined-use")
    if c.small:
        c.rect(18, 695, 314, 201, PEACH, r=8)
        t(35, 729, n["total"][0], 19, INK, True)
        for i in range(2):
            t(35, 772+i*76, n["total"][i+1], 31, RUST, True, serif=True)
            t(35, 799+i*76, n["excess"][i], 18, RUST, True)
    else:
        c.rect(40, 566, 980, 112, PEACH, r=8)
        t(61, 630, n["total"][0], 24, INK, True)
        c.line(325, 586, 325, 658, RUST, 1.5)
        for i, x in enumerate((505, 839)):
            t(x, 618, n["total"][i+1], 37, RUST, True, "middle", serif=True)
            t(x, 653, n["excess"][i], 21, RUST, True, "middle")
    c.finish()
