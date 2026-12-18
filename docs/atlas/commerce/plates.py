"""The phone drawings have their own reading order and geometry."""
from .canvas import (BLUE, GOLD, INK, LINE, MINT, PAPER, PEACH, RUST, SEA, SLATE, SUB,
                     TEAL, WHITE, Canvas, chip, document, meter, ship, truck)
from .timing import compute, h20, receipt
from .ecosystem import ecosystem
from .filings import edgar, proxy
from .balance import balance
from .decision import minimum, overlap, postdraw
from .wiretime import wiretime
from .userights import userights


def roles(c):
    n, m, t = c.nodes, c.meta, c.text
    c.begin("roles-on-this-order")
    if c.small:
        chip(c, 17, 145, .59)
        for key, y in [("seller", 168), ("depot", 239)]:
            c.path(f"M114 194H123V{y+1}H137", TEAL, 1.8)
            c.dot(137, y+1, 3.5)
            t(147, y, n[key][0], 18, SUB)
            t(147, y+25, n[key][1], 19, INK, True)
        t(69, 245, n["lot"][0], 18, TEAL, True, "middle")
        t(69, 269, n["lot"][1], 18, SUB, False, "middle")
        c.path("M69 284V302H280V324M69 302H48V324M150 302V324", TEAL, 2)
        for x, key in [(48, "buyer"), (150, "payer"), (280, "consignee")]:
            c.dot(x, 324, 4)
            t(x, 352, n[key][0], 18, INK, True, "middle")
        c.path("M48 366V381H280V366M150 366V381M175 381V394", TEAL)
        c.dot(175, 394, 4)
        t(175, 425, n["east"][0], 23, TEAL, True, "middle")
        t(175, 451, n["east"][1], 18, SUB, False, "middle")
        c.line(18, 478, 332, 478, LINE, 1.5)
        for key, y in [("operator", 514), ("user", 623), ("parent", 732)]:
            if key == "user":
                c.rect(18, y-24, 314, 69, MINT, r=8)
                c.dot(42, y+10, 11, TEAL)
            else:
                c.dot(42, y+10, 8, PAPER, TEAL, 2.5)
            t(68, y, n[key][0], 18, SUB)
            t(68, y+28, n[key][1], 22, INK, True)
        c.arrow(42, 532, 42, 615)
        c.arrow(42, 734, 42, 651)
        t(68, 579, m["access"][0], 18, TEAL, True)
        t(68, 695, m["controls"][0], 18, TEAL, True)
    else:
        c.path("M246 195H277L333 231M246 315H277L347 251", TEAL, 2.5)
        for key, y in [("seller", 195), ("depot", 315)]:
            c.dot(246, y, 5)
            t(40, y-9, n[key][0], 22, SUB)
            t(40, y+26, n[key][1], 24, INK, True)
        chip(c, 301, 158, 1.02)
        t(390, 321, n["lot"][0], 24, TEAL, True, "middle")
        t(390, 351, n["lot"][1], 21, SUB, False, "middle")
        c.path("M476 225H496V185H526M496 225V315H526M496 250H526", TEAL, 2.5)
        c.path("M678 185H710V315H678M678 250H738", TEAL, 2.5)
        for key, y in [("buyer", 185), ("payer", 250), ("consignee", 315)]:
            c.dot(526, y, 5)
            t(544, y+8, n[key][0], 22, INK, True)
        c.dot(738, 250, 5)
        t(757, 244, n["east"][0], 24, INK, True)
        t(757, 278, n["east"][1], 22, SUB)
        c.line(40, 384, 1020, 384, LINE, 1.5)
        c.rect(408, 411, 244, 111, MINT, r=9)
        for x, key in [(40, "operator"), (427, "user"), (812, "parent")]:
            t(x, 452, n[key][0], 21, TEAL if key == "user" else SUB)
            t(x, 490, n[key][1], 24, INK, True)
        c.arrow(252, 478, 392, 478)
        c.arrow(793, 478, 668, 478)
        t(314, 454, m["access"][0], 21, TEAL, True, "middle")
        t(731, 454, m["controls"][0], 21, TEAL, True, "middle")
    c.finish()


def flows(c):
    n, m, t = c.nodes, c.meta, c.text
    t(18 if c.small else 1020, 160 if c.small else 98, m["year"][0],
      18 if c.small else 22, SUB, True, "start" if c.small else "end")
    rows = [("physical", "maker", "depot", TEAL, ""),
            ("financial", "bank", "pledge", RUST, "10 7"),
            ("information", "records", "review", SEA, "2 6")]
    for i, (topic, a, b, color, dash) in enumerate(rows):
        c.begin(topic)
        y = (204+i*203) if c.small else (198+i*138)
        if c.small:
            t(18, y, m[topic][0].upper(), 18, color, True)
            c.line(18, y+15, 332, y+15, LINE, 1.5)
            c.arrow(50, y+50, 50, y+119, color, 3.5, dash)
            c.dot(50, y+43, 7, WHITE, color, 2.5)
            c.dot(50, y+135, 7, color)
            for pos, label in [(y+47, a), (y+131, b)]:
                t(81, pos, n[label][0], 20, INK, True)
                t(81, pos+25, n[label][1], 18, SUB)
        else:
            if i:
                c.line(40, y-69, 1020, y-69, LINE, 1.5)
            t(40, y+8, m[topic][0], 28, color, True, serif=True)
            c.dot(217, y, 7, WHITE, color, 3)
            c.dot(745, y, 7, color)
            c.arrow(502, y, 720, y, color, 4, dash)
            for x, label in [(238, a), (768, b)]:
                t(x, y-5, n[label][0], 24, INK, True)
                t(x, y+31, n[label][1], 22, SUB)
            c.rect(565, y-39, 97, 78, PAPER)
            if i == 0:
                truck(c, "consignment", 574, y-25, .81)
            elif i == 1:
                for dy in (8, -2, -12):
                    c.path(f"M582 {y+dy}l30 -16l30 16l-30 16Z", INK, 2.5, GOLD)
                c.path(f"M600 {y-12}l12 -6l12 6l-12 6Z", RUST, 2, WHITE)
            else:
                document(c, "information-record", 590, y-26, 1.15, BLUE)
        c.finish()


def counterparty(c):
    n, m, t = c.nodes, c.meta, c.text
    c.begin("shared-group")
    if c.small:
        t(18, 162, m["group"][0], 20, INK, True)
        c.path("M33 197H48M33 197V271H48", RUST, 2.5)
        for key, y in [("seller", 198), ("affiliate", 272)]:
            c.dot(48, y, 5, RUST if key == "affiliate" else TEAL)
            t(68, y, n[key][0], 18, SUB)
            t(68, y+28, n[key][1], 22, RUST if key == "affiliate" else INK, True)
        c.rect(18, 329, 314, 52, MINT, r=6)
        document(c, "unchanged-invoice", 32, 338, .76)
        t(71, 362, n["invoice"][0], 19, TEAL, True)
    else:
        t(530, 167, m["group"][0], 22, RUST, True, "middle")
        c.path("M206 224V184H854V224", RUST, 2.5)
        for x, key in [(206, "seller"), (854, "affiliate")]:
            c.dot(x, 224, 6, RUST if key == "affiliate" else TEAL)
            t(x, 260, n[key][0], 22, SUB, False, "middle")
            t(x, 298, n[key][1], 28, RUST if key == "affiliate" else INK, True, "middle")
        document(c, "unchanged-invoice", 506, 210, 1.35, MINT)
        t(530, 298, n["invoice"][0], 21, TEAL, True, "middle")
        c.line(40, 328, 1020, 328, LINE, 1.5)
    c.finish()
    c.begin("recheck")
    checks = [("identity", "compliance"), ("ownership", "compliance"),
              ("screening", "compliance"), ("mandate", "secretary"),
              ("collection", "legal"), ("account", "treasury"), ("exposure", "credit")]
    if c.small:
        t(18, 431, m["reopen"][0], 21, INK, True, serif=True)
        c.line(31, 474, 31, 744, RUST)
        for i, (key, owner) in enumerate(checks):
            y = 474+i*45
            c.dot(31, y, 7, PAPER, RUST, 2.5)
            t(49, y+6, n[key][0], 18, INK, True)
            t(332, y+6, m[owner][0], 18, SUB, False, "end")
    else:
        t(40, 381, m["reopen"][0], 34, INK, True, serif=True)
        c.line(138, 422, 922, 422, RUST, 2.5)
        for i, (key, owner) in enumerate([checks[0], *checks[3:]]):
            x = 138+i*196
            c.dot(x, 422, 10, PAPER, RUST, 3)
            t(x, 466, m[owner][0], 22, INK, True, "middle")
            items = [n[k][0] for k, o in checks if o == owner]
            c.lines(x, 501, items, 21, 32, SUB, False, "middle")
    c.finish()


def regulation(c):
    n, m, t = c.nodes, c.meta, c.text
    c.begin("assumed-scope")
    if c.small:
        t(18, 160, n["calendar"][0], 19, SUB, True)
        c.lines(18, 198, n["route"], 20, 26, INK, True)
        c.lines(18, 286, n["assumptions"], 18, 24, SUB)
        c.line(18, 354, 332, 354, LINE, 1.5)
        t(18, 388, n["calendar"][1], 18, SUB, True)
        t(155, 388, n["calendar"][2], 18, SUB, True)
    else:
        t(969, 45, n["calendar"][0], 21, SUB, True, "end")
        c.rect(40, 148, 980, 94, INK, r=5)
        for x, value in zip([66, 430, 745], n["route"], strict=True):
            t(x, 184, value, 23, WHITE, True)
        t(66, 220, n["assumptions"][0], 21, MINT)
        t(430, 220, c.join(n["assumptions"][1:]), 21, MINT)
        for x, label in [(40, n["calendar"][1]), (237, n["calendar"][2]), (452, m["result"][0])]:
            t(x, 295, label, 22, SUB, True)
    c.finish()
    points = [("earlier", "open"), ("gap", "unknown"), ("later", "stop")]
    for i, (view, result) in enumerate(points):
        c.begin("snapshot-"+view)
        color = RUST if i == 2 else SUB
        if c.small:
            y = 425+i*143
            if i:
                c.line(18, y-31, 332, y-31, LINE, 1.5)
            for x, date in zip((18, 155), n[view]):
                t(x, y, date, 20, INK, True)
            c.dot(313, y-7, 8, color if i == 2 else PAPER, color, 2.5)
            t(18, y+32, n[result][0], 21, color, True)
            if c.join(m[view]) != n[result][1]:
                raise ValueError(f"Reconcile both caption layouts for {view}")
            c.lines(18, y+61, m[view], 18, 24, INK)
        else:
            y = 347+i*98
            if i:
                c.line(40, y-31, 1020, y-31, LINE, 1.5)
            for x, date in zip((40, 237), n[view]):
                t(x, y+23, date, 27, INK, True)
            c.dot(424, y+14, 11, color if i == 2 else PAPER, color, 3.5)
            t(452, y+3, n[result][0], 25, color, True)
            t(452, y+38, n[result][1], 21, INK)
        c.finish()


def evidence(c):
    n, t = c.nodes, c.text
    c.begin("fixed-claim")
    if c.small:
        t(18, 161, n["claim"][0], 18, SUB)
        t(18, 193, n["claim"][1], 22, INK, True)
    else:
        c.rect(40, 148, 980, 66, MINT, r=7)
        t(67, 190, n["claim"][0], 22, SUB)
        t(206, 191, n["claim"][1], 28, INK, True)
    c.finish()
    for i, (kind, result, color) in enumerate([("copy", "gap", SUB), ("verify", "support", TEAL),
                                               ("deny", "conflict", RUST)]):
        c.begin("sources-"+kind)
        if c.small:
            x, y = 69, 246+173*i
            c.line(18, y-29, 332, y-29, LINE, 1.5)
            t(135, y, n[kind][1], 18, SUB)
            t(135, y+26, n[kind][0], 19, INK, True)
            t(135, y+73, n[result][0], 24, color, True)
            t(135, y+101, n[result][1], 18, INK)
        else:
            x, y = 204+326*i, 247
            if i:
                c.line(x-163, 244, x-163, 574, LINE, 1.5)
            t(x, 391, n[kind][1], 23, SUB, False, "middle")
            t(x, 427, n[kind][0], 25, INK, True, "middle")
            c.arrow(x, 449, x, 479, color, 2.5)
            t(x, 532, n[result][0], 37, color, True, "middle", True)
            t(x, 572, n[result][1], 23, INK, False, "middle")
        y += 3
        if kind == "copy":
            c.path(f"M{x} {y}v14h-28v22M{x} {y+14}h28v22", color, 2.5)
            c.dot(x, y, 6, color)
        else:
            for offset in (-28, 28):
                c.line(x+offset, y, x+offset, y+36, color, 2.5)
                c.dot(x+offset, y, 6, color)
        document(c, "claim-"+kind, x-48, y+36, 1.14, WHITE)
        document(c, "check-"+kind, x+8, y+36, 1.14, PEACH if kind == "deny" else MINT)
        c.finish()


def carbon(c):
    n, m, t = c.nodes, c.meta, c.text
    c.begin("assumptions")
    if c.small:
        t(18, 164, n["basis"][0], 22, INK, True)
        t(18, 195, n["factors"][0], 18, SUB)
        t(18, 222, n["rates"][0], 19, TEAL, True)
    else:
        t(40, 174, n["basis"][0], 26, INK, True)
        t(390, 174, n["factors"][0], 22, SUB)
        t(1020, 174, n["rates"][0], 23, TEAL, True, "end")
    c.finish()
    c.begin("road-sea-road")
    for i, key in enumerate(("roadin", "sea", "roadout")):
        if c.small:
            x, y, scale, size = 59+116*i, 257, .68, 18
            if i:
                c.arrow(x-74, y+22, x-42, y+22, SLATE, 2)
        else:
            x, y, scale, size = 114+201*i, 230, 1, 22
            if i:
                c.arrow(x-132, y+30, x-67, y+30, SLATE, 3)
        if key == "sea":
            ship(c, x-50*scale, y, scale)
        else:
            truck(c, key, x-48*scale, y, scale)
        label = y + (68 if c.small else 90)
        t(x, label, n[key][0], size, INK, True, "middle")
        t(x, label+size*1.45, n[key][1], size, SUB, False, "middle")
        t(x, label+size*3.2, n[key][2], size+2, TEAL, True, "middle")
    c.finish()
    c.begin("road-only")
    if c.small:
        c.path("M59 397V410H291V397M175 397V410", TEAL, 2)
        c.path("M291 410H320V596H306", TEAL, 2)
        c.tip(306, 596, 180, TEAL, 9)
        truck(c, "road", 22, 450, .76)
        t(103, 466, n["road"][0], 19, INK, True)
        t(103, 493, n["road"][1], 18, SUB)
        t(307, 481, n["road"][2], 20, TEAL, True, "end")
        c.path("M60 506V596H73", TEAL, 2)
        c.tip(73, 596, 0, TEAL, 9)
    else:
        c.path("M114 410V429H516V410M315 410V429M516 429H613Q650 429 650 392V371Q650 334 687 334H720",
               TEAL, 3)
        c.tip(720, 334, 0, TEAL, 13)
        truck(c, "road", 66, 494)
        t(223, 530, n["road"][0], 24, INK, True)
        t(368, 530, n["road"][1], 22, SUB)
        t(520, 530, n["road"][2], 24, TEAL, True)
        c.path("M634 521H643Q681 521 681 483V476Q681 439 718 439H735", TEAL, 3)
        c.tip(735, 439, 0, TEAL, 13)
    c.finish()
    c.begin("equal-total")
    if c.small:
        c.dot(188, 602, 95, MINT, TEAL, 2.5)
        t(188, 558, m["equal"][0], 18, TEAL, True, "middle")
        t(188, 625, n["total"][0], 69, INK, True, "middle", True)
        t(188, 666, n["total"][1], 23, TEAL, True, "middle")
    else:
        c.dot(877, 382, 138, MINT, TEAL, 3)
        t(877, 302, m["equal"][0], 23, TEAL, True, "middle")
        t(877, 410, n["total"][0], 105, INK, True, "middle", True)
        t(877, 472, n["total"][1], 32, TEAL, True, "middle")
    c.finish()


def disclosure(c):
    n, m, t = c.nodes, c.meta, c.text
    c.begin("possible-quantities")
    if c.small:
        t(18, 155, n["menu"][0], 19, INK, True)
        t(332, 155, n["menu"][1], 18, SUB, False, "end")
        x, y, step, radius, size = 35, 258, 40, 16, 18
    else:
        t(40, 188, n["menu"][0], 24, INK, True)
        t(40, 223, n["menu"][1], 22, SUB)
        x, y, step, radius, size = 369, 291, 86, 26, 23
    sets = [set(map(int, n[item][0].replace("、", ",").split(","))) for item in ("first", "second")]
    shared, = sets[0] & sets[1]
    menu = sorted(sets[0] | sets[1])
    common = x+step*menu.index(shared)
    c.rect(common-radius-3, y-radius-7, radius*2+6, 2*radius+144, PEACH, RUST, 14, 2.5)
    for i, key in enumerate(("buyer", "lender")):
        cy = y+130*i
        if c.small:
            color = SEA if i else TEAL
            t(18, cy-72, n[key][0], 18, SUB)
            t(18, cy-45, n[key][1], 19, color, True)
            t(306, cy-45, n[key][2], 19, color, True, "end")
        else:
            t(40, cy-12, n[key][0], 22, SUB)
            t(40, cy+24, n[key][1], 24, INK, True)
            t(292, cy+24, n[key][2], 24, TEAL if not i else SEA, True, "end")
        left, right = (x+step*menu.index(fn(sets[i])) for fn in (min, max))
        color = TEAL if not i else SEA
        c.line(left, cy, right, cy, color, 5)
        for index, num in enumerate(menu):
            xx = x+step*index
            active = num in sets[i]
            c.dot(xx, cy, radius, color if active else PAPER, color if active else LINE, 1.7)
            t(xx, cy+size*.34, str(num), size, WHITE if active else SUB, active, "middle")
    c.finish()
    c.begin("disclosure")
    if c.small:
        c.arrow(common, 414, common, 448, RUST, 2.5)
        t(175, 482, n["match"][0], 19, SUB, False, "middle")
        t(175, 530, n["match"][1], 36, RUST, True, "middle", True)
    else:
        c.arrow(common, 463, common, 495, RUST, 3.5)
        t(40, 547, n["match"][0], 26, INK, True)
        t(common, 550, n["match"][1], 43, RUST, True, "middle", True)
    c.finish()


def exposure(c):
    n, m, t = c.nodes, c.meta, c.text
    c.begin("gross-and-cash")
    if c.small:
        t(18, 163, n["gross"][0], 19, INK, True)
        t(332, 163, n["gross"][1], 21, INK, True, "end")
        for x, key in [(18, "prior"), (217, "request")]:
            t(x, 203, n[key][0], 18, SUB)
            t(x, 230, n[key][1], 21, TEAL, True)
        c.rect(18, 245, 188, 13, TEAL)
        c.rect(206, 245, 126, 13, SEA)
        c.line(206, 245, 206, 258, PAPER)
        for i, key in enumerate(("cash", "committed", "stress", "reserve", "room")):
            y = 306+i*34
            if i == 4:
                y += 10
                c.line(18, y-25, 332, y-25, LINE, 1.5)
            emphasized = i in (0, 4)
            color = TEAL if i == 4 else INK if i == 0 else SUB
            t(18, y, n[key][0], 20 if emphasized else 18, color, emphasized)
            t(332, y, ("" if emphasized else "− ")+n[key][1], 20, color, emphasized, "end")
        c.rect(18, 478, 314, 48, PEACH, r=5)
        t(32, 510, n["short"][0], 22, RUST, True)
        t(318, 510, n["short"][1], 21, RUST, True, "end")
    else:
        for y, total, rows in [(152, "gross", [("request", 40, SEA), ("prior", 60, BLUE)]),
                               (257, "cash", [("room", 35, TEAL), ("committed", 40, MINT),
                                               ("stress", 45, PEACH), ("reserve", 30, GOLD)])]:
            t(40, y+28, n[total][0], 23, SUB)
            t(40, y+65, n[total][1], 30, INK, True)
            x = 225
            for key, weight, bg in rows:
                width = weight*5.3
                color = WHITE if bg in (TEAL, SEA) else INK
                c.rect(x, y, width, 82, bg, PAPER, 0, 2.5)
                t(x+width/2, y+31, n[key][0], 21, color, False, "middle")
                t(x+width/2, y+64, n[key][1], 26, color, True, "middle")
                x += width
        c.path("M437 234V246H410.5V339", RUST, 2.5, dash="4 4")
        c.path("M410.5 339V356H437V339M424 356V366", RUST, 2.5)
        t(225, 389, n["short"][0], 26, RUST, True)
        t(307, 389, n["short"][1], 26, RUST, True)
    c.finish()
    c.begin("recovery")
    if c.small:
        t(18, 566, c.join(n["cover"]), 18, INK, True)
        for i in range(10):
            c.rect(18+32*i, 583, 26, 14, TEAL if i < 8 else GOLD, r=2)
        t(18, 635, m["amount"][0], 18, SUB, True)
        t(332, 635, m["days"][0], 18, SUB, True, "end")
        for i, key in enumerate(("fit", "cent", "delay")):
            y = 673+i*88
            t(18, y, n[key][0], 21, INK, True)
            t(332, y, n[key][1], 19, SUB, False, "end")
            t(18, y+32, n[key][2], 19, RUST if i else TEAL, True)
            if i < 2:
                c.line(18, y+50, 332, y+50, LINE, 1.5)
    else:
        for i in range(10):
            c.rect(781+i*24, 176, 20, 17, TEAL if i < 8 else GOLD, r=2)
        c.lines(781, 222, n["cover"], 21, 23, SUB, True)
        c.line(40, 421, 1020, 421, LINE, 1.5)
        for x, label in [(40, "amount"), (362, "days"), (641, "decision")]:
            t(x, 462, m[label][0], 21, SUB, True)
        for i, key in enumerate(("fit", "cent", "delay")):
            y = 513+i*48
            t(40, y, n[key][0], 25, INK, True)
            t(362, y, n[key][1], 24, SUB)
            t(641, y, n[key][2], 24, RUST if i else TEAL, True)
    c.finish()


def reconsider(c):
    n, t = c.nodes, c.text
    c.begin("decision-date")
    if c.small:
        c.lines(18, 163, n["question"], 19, 28, INK, True)
        c.lines(18, 230, n["basis"], 18, 24, SUB)
        c.lines(18, 278, n["limit"], 18, 24, SUB)
    else:
        t(40, 169, n["question"][0], 23, INK, True)
        t(1020, 169, n["question"][1], 23, INK, True, "end")
        c.rect(40, 196, 980, 58, MINT, r=4)
        for x, item in [(59, n["basis"][0]), (358, n["basis"][1]), (628, c.join(n["limit"]))]:
            t(x, 232, item, 21, SUB)
    c.finish()
    for i, (key, conclusion, caption, color) in enumerate([("prior", "old", "gap", RUST),
                                                          ("later", "new", "fits", TEAL)]):
        c.begin("reading-"+key)
        if c.small:
            y = 365+i*235
            c.line(18, y-39, 332, y-39, LINE, 1.5)
            meter(c, "meter-"+key, 15, y-23, i)
            t(110, y-6, n[key][0], 23, color, True)
            t(110, y+22, n[key][1], 18, SUB)
            t(110, y+47, n[key][2], 19, INK, True)
            t(18, y+90, n[conclusion][0], 19, INK)
            t(18, y+157, n[conclusion][1], 57, color, True, serif=True)
            t(157, y+128, n[conclusion][2], 18, SUB)
            t(157, y+158, n[caption][0], 21, color, True)
        else:
            x = 40+i*505
            if i:
                c.arrow(461, 324, 519, 324, SLATE, 3)
            meter(c, "meter-"+key, x, 283, i)
            t(x+100, 299, n[key][0], 26, color, True)
            t(x+100, 332, n[key][1], 22, SUB)
            t(x+100, 363, n[key][2], 24, INK, True)
            t(x, 420, n[conclusion][0], 24, SUB)
            t(x, 517, n[conclusion][1], 90, color, True, serif=True)
            t(x+204, 478, n[conclusion][2], 23, INK)
            t(x+204, 516, n[caption][0], 25, color, True)
        c.finish()
    y = 825 if c.small else 589
    c.line(18 if c.small else 40, y-39, 332 if c.small else 1020, y-39, LINE, 1.5)
    t(c.width/2, y, n["unchanged"][0], 18 if c.small else 22, SUB, True, "middle")


def draw(plate, code, small):
    layouts = {
        "roles": (roles, 552, 798),
        "flows": (flows, 550, 800),
        "counterparty": (counterparty, 608, 785),
        "regulation": (regulation, 622, 828),
        "evidence": (evidence, 619, 736),
        "carbon": (carbon, 600, 726),
        "disclosure": (disclosure, 596, 566),
        "exposure": (exposure, 651, 919),
        "reconsider": (reconsider, 625, 857),
        "h20": (h20, 634, 977),
        "compute": (compute, 664, 836),
        "receipt": (receipt, 736, 964),
        "ecosystem": (ecosystem, 696, 988),
        "edgar": (edgar, 696, 985),
        "proxy": (proxy, 674, 1006),
        "balance": (balance, 705, 920),
        "postdraw": (postdraw, 667, 962),
        "overlap": (overlap, 740, 961),
        "minimum": (minimum, 702, 940),
        "wiretime": (wiretime, 612, 819),
        "userights": (userights, 684, 898),
    }
    painter, wide, mobile = layouts[plate.key]
    c = Canvas(plate, code, small, mobile if small else wide)
    painter(c)
    return c.output()
