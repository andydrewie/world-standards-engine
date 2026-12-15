"""Typeset the editable Mermaid flow for two reading widths. Run from the project root with PYTHONPATH=."""

from datetime import date
from html import escape
import json
from pathlib import Path
import re

from docs.media.readme_art import export, verify
from wse.treasury import evaluate
from wse.treasury_examples import example

HERE = Path(__file__).resolve().parent
LOCK = HERE / "outlines.json"
PAPER, WHITE, INK, SUB = "#fbf8ef", "#fffefa", "#0c3436", "#395d5c"
TEAL, MINT, LINE = "#09685d", "#e3f3e9", "#97b6aa"
COPPER, PEACH, GOLD = "#8c3816", "#ffead4", "#ffce8a"
SANS = "Liberation Sans, Noto Sans CJK TC, sans-serif"
SERIF = "Liberation Serif, Noto Serif CJK TC, serif"
INPUTS = ("terms", "mandate", "evidence")
HANDOFFS = ("reassess", "hold-proposal", "seek-evidence", "human-review")


def graph(lang):
    """The artwork has fixed connections. Reject edits that would change the topology."""
    raw = (HERE / f"review-{lang}.mmd").read_text(encoding="utf-8")
    title = re.search(r"accTitle: (.+)", raw)[1]
    desc = re.search(r"accDescr: (.+)", raw)[1]
    words = {key: s.split("<br/>") for key, s in re.findall(r'^    (\w+)\["(.+)"\]$', raw, re.M)}
    assert tuple(words) == ("proposal", "workflow", *INPUTS, "review", "findings", "handoff",
                            "history", "authority")
    via = re.search(r"handoff -->\|(.+)\| authority", raw)[1]
    assert [s.strip() for s in raw.splitlines() if "-->" in s or ".->" in s] == [
        "proposal --> workflow", "workflow --> terms & mandate & evidence",
        "terms & mandate & evidence --> review", "review --> findings", "findings --> handoff",
        "findings --> history", f"handoff -->|{via}| authority", "history -.-> proposal"]
    return title, desc, words, via


def check_labels(words, zh, result):
    """Mermaid stays readable on its own. Bind all displayed figures to the evaluated example."""
    review = date.fromisoformat(result["cutoff"])
    action = date.fromisoformat(result["actionDate"])
    values = result["exposure"]
    assert action.month == review.month == 12 and action.year == review.year
    assert values["currency"] == "USD"

    def money(key):
        value, rest = divmod(values[key], 1_000_000 if zh else 100)
        assert rest == 0, "Change the diagram's unit before rounding a result"
        return f"{value} 萬美元" if zh else f"USD {value:,}"

    stamp = f"{review.year} 年 12 月 {review.day} 日" if zh else f"{review.day} Dec {review.year}"
    payment = f"12 月 {action.day} 日" if zh else f"{action.day} Dec"
    figures = (payment, money("limitMinor"), stamp, money("grossMinor"), money("minimumExcessMinor"))
    lines = (words["proposal"][1], words["mandate"][2], *words["findings"][1:])
    for figure, line in zip(figures, lines, strict=True):
        assert re.search(r"(?<!\d)" + re.escape(figure), line), f"Expected {figure} in {line}"
    actions = (["重新審查", "暫緩提案", "補查佐證", "送交人工審查"] if zh else
               ["Reassess", "Hold", "Seek evidence", "Refer for review"])
    assert [row.split(" → ")[1] for row in words["handoff"][2:]] == actions


def render(lang, phone, result):
    title, desc, words, via = graph(lang)
    zh = lang == "zh"
    check_labels(words, zh, result)
    width, height = (360, 1068) if phone else (1120, 814)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" lang="{"zh-Hant" if zh else "en"}" role="img" '
        'aria-labelledby="title" aria-describedby="summary" stroke-linejoin="round" stroke-linecap="round">',
        f'<title id="title">{escape(title)}</title><desc id="summary">{escape(desc)}</desc>']
    add = svg.append

    def rect(x, y, w, h, color, border="none", r=12):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}" '
            f'stroke="{border}" stroke-width="{1.4 if phone else 2}"/>')

    def label(x, y, text, size, color=INK, bold=False, align="start", serif=False):
        add(f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{align}" '
            f'font-family="{SERIF if serif else SANS}" font-weight="{700 if bold else 400}" '
            f'font-size="{size}">{escape(text)}</text>')

    def path(d, color=TEAL, fill="none", weight=None, dash=False):
        extra = ' stroke-dasharray="6 6"' if dash else ""
        sw = weight or (2 if phone else 3.2)
        add(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{sw}"{extra}/>')

    def arrow(d, x, y, down=True, color=TEAL, dash=False):
        path(d, color, dash=dash)
        shape = "M0 0L-8 -4.5V4.5Z" if phone else "M0 0L-13 -7V7Z"
        add(f'<path transform="translate({x} {y}) rotate({90 if down else 0})" '
            f'd="{shape}" fill="{color}"/>')

    def icon(key, x, y, scale):
        add(f'<g transform="translate({x} {y}) scale({scale})" aria-hidden="true">')
        if key == "proposal":
            path("M6 6H31L41 16V46H6Z", INK, MINT)
            path("M31 6V16H41M14 19H24M14 27H29M14 35H21", INK)
            path("M25 36L44 17L50 23L31 42L23 44Z", INK, GOLD)
            path("M26 36L31 41M40 21L46 27", COPPER)
        elif key == "workflow":
            path("M11 25H24V10H36M24 25V40H36", TEAL)
            rect(2, 18, 14, 14, GOLD, INK, 4)
            rect(34, 3, 14, 14, MINT, INK, 4)
            rect(34, 33, 14, 14, WHITE, INK, 4)
        else:
            path("M5 4H31L42 15V46L36 42L30 46L24 42L18 46L12 42L5 46Z", TEAL, WHITE)
            path("M31 4V15H42", TEAL, GOLD)
            path("M13 15H23M13 24H33M13 32H27", TEAL)
        add("</g>")

    rect(1, 1, width-2, height-2, PAPER, "#d5dbcf", 16)
    for i, key in enumerate(("proposal", "workflow")):
        head, sub = words[key]
        add(f'<g id="node-{key}">')
        if phone:
            top = 17 + i*90
            rect(29, top, 318, 66, WHITE, LINE)
            icon(key, 39, top+14, .74)
            label(87, top+27, head, 20, INK, True)
            label(87, top+50, sub, 17.5, SUB)
        else:
            left = 50 + i*542
            rect(left, 23, 504, 90, WHITE, LINE)
            icon(key, left+24, 41, 1.05)
            label(left+99, 61, head, 28, INK, True)
            label(left+99, 92, sub, 24, SUB)
        add("</g>")

    # The three reviewer inputs are parallel. On a phone they share a single panel.
    if phone:
        arrow("M188 84V102", 188, 106)
        arrow("M188 174V192", 188, 196)
        add('<g id="node-inputs">')
        rect(29, 197, 318, 204, WHITE, LINE)
        for i, key in enumerate(INPUTS):
            head, a, b = words[key]
            top = 197 + i*68
            if i:
                path(f"M44 {top}H332", LINE, weight=1)
            sep = " · " if key == "mandate" else ("" if zh else " ")
            label(188, top+28, head, 19, INK, True, "middle")
            label(188, top+51, a+sep+b, 17, SUB, align="middle")
        add("</g>")
        arrow("M188 402V420", 188, 424)
    else:
        arrow("M555 68H580", 590, 68, False)
        path("M844 114V132M216 132H930M216 285H930")
        for i, key in enumerate(INPUTS):
            x = 216 + 357*i
            arrow(f"M{x} 132V144", x, 153)
            add(f'<g id="node-{key}">')
            rect(x-166, 154, 332, 113, WHITE, LINE)
            head, a, b = words[key]
            label(x, 189, head, 26, INK, True, "middle")
            label(x, 221, a, 23, SUB, align="middle")
            label(x, 249, b, 23, SUB, align="middle")
            add("</g>")
            path(f"M{x} 268V285")
        arrow("M573 285V297", 573, 307)

    add('<g id="node-review">')
    head, *checks = words["review"]
    if phone:
        rect(29, 425, 318, 118, INK)
        label(188, 457, head, 24, GOLD, True, "middle", True)
        for i, line in enumerate(checks):
            label(188, 480+i*23, line, 18, WHITE, align="middle")
        arrow("M188 544V562", 188, 566)
    else:
        rect(50, 308, 1046, 92, INK)
        label(174, 365, head, 35, GOLD, True, "middle", True)
        path("M299 327V381", "#80b6a5", weight=2)
        for i, line in enumerate(checks):
            x = 425 + 265*i
            split = 4 if zh else len(" ".join(line.split()[:(2, 3, 1)[i]]))
            label(x, 347, line[:split].strip(), 24, WHITE, True, "middle")
            label(x, 376, line[split:].strip(), 24, WHITE, True, "middle")
            if i < 2:
                path(f"M{x+126} 345l9 9 -9 9", GOLD)
        arrow("M271 401V424", 271, 434)
    add("</g>")

    # Both panels come from the same record. Mark the matching row of this example.
    add('<g id="node-findings">')
    head, day, amount, excess = words["findings"]
    if phone:
        rect(29, 567, 318, 205, MINT, "#7caf9b")
        icon("brief", 77, 578, .55)
        label(113, 599, head, 20, TEAL, True)
        label(188, 626, day, 17, SUB, align="middle")
        label(188, 660, amount, 26, INK, True, "middle")
        label(188, 686, excess, 19, COPPER, True, "middle")
        path("M45 701H331", "#9bbfae", weight=1)
        keep, change = words["history"]
        label(188, 728, keep, 18, TEAL, True, "middle")
        label(188, 752, change, 17, SUB, align="middle")
        arrow("M28 735H19Q12 735 12 728V57Q12 50 19 50H24", 28, 50, False, dash=True)
        arrow("M188 773V791", 188, 795)
    else:
        rect(50, 435, 442, 223, MINT, "#7caf9b")
        icon("brief", 79, 453, .8)
        label(134, 482, head, 28, TEAL, True)
        path("M82 506H460", "#9bbfae", weight=1.5)
        label(82, 544, day, 24, SUB)
        label(82, 592, amount, 37, INK, True)
        label(82, 630, excess, 27, COPPER, True)
        arrow("M493 547H507", 518, 547, False)

    add("</g>")
    head, priority, *routes = words["handoff"]
    add('<g id="node-handoff">')
    if phone:
        rect(29, 796, 318, 176, WHITE, LINE)
        label(43, 822, head, 19, INK, True)
        label(333, 821, priority, 15, SUB, align="end")
    else:
        rect(520, 435, 576, 223, WHITE, LINE)
        label(550, 480, head, 27, INK, True)
        label(1066, 479, priority, 22, SUB, align="end")
        path("M551 499H1065", LINE, weight=1.5)
    for i, row in enumerate(routes):
        reason, action = row.split(" → ")
        active = HANDOFFS[i] == result["handoff"]
        color = COPPER if active else TEAL
        if phone:
            y = 855 + i*33
            if active:
                rect(36, y-22, 304, 30, PEACH, r=5)
                rect(35, y-22, 4, 30, COPPER, r=2)
            label(44, y, reason, 17, COPPER if active else INK, active)
            arrow(f"M178 {y-6}h12", 195, y-6, False, color)
            label(205, y, action, 17, color, True)
        else:
            y = 532 + i*36
            if active:
                rect(538, y-26, 540, 34, PEACH, r=6)
                rect(537, y-26, 6, 34, COPPER, r=3)
            label(552, y, reason, 23, COPPER if active else INK, active)
            arrow(f"M771 {y-8}h20", 799, y-8, False, color)
            label(822, y, action, 23, color, True)
    add("</g>")

    if not phone:
        add('<g id="node-history">')
        head, sub = words["history"]
        arrow("M271 659V697", 271, 707)
        rect(50, 708, 442, 85, WHITE, LINE)
        label(271, 742, head, 25, TEAL, True, "middle")
        label(271, 774, sub, 23, SUB, align="middle")
        arrow("M49 750H34Q20 750 20 736V82Q20 68 34 68H39", 49, 68, False, dash=True)
        add("</g>")

    head, sub = words["authority"]
    if phone:
        arrow("M188 973V991", 188, 995, color=COPPER)
        label(206, 989, via, 16, COPPER)
        add('<g id="node-authority">')
        rect(29, 996, 318, 55, PEACH, "#c27e52")
        label(188, 1021, head, 19, COPPER, True, "middle")
        label(188, 1041, sub, 17, COPPER, align="middle")
    else:
        arrow("M879 659V697", 879, 707, color=COPPER)
        label(908, 691, via, 22, COPPER)
        add('<g id="node-authority">')
        rect(520, 708, 576, 85, PEACH, "#c27e52")
        label(808, 742, head, 26, COPPER, True, "middle")
        label(808, 774, sub, 23, COPPER, align="middle")
    add("</g>")
    return "\n".join([*svg, "</svg>", ""])


def layouts(result):
    for lang in ("en", "zh"):
        for phone in (False, True):
            stem = f'review-{lang}{"-small" if phone else ""}'
            yield HERE / (stem + ".svg"), HERE / (stem + "-print.svg"), render(lang, phone, result)


if __name__ == "__main__":
    manifest = {}
    for editable, outlined, source in layouts(evaluate(example("limit"))):
        editable.write_text(source, encoding="utf-8")
        outlined.write_bytes(export(editable))
        manifest[editable.stem] = verify(editable, outlined)
    LOCK.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
