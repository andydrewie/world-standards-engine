"""Generate the GitHub order comparison with the real evaluator. Run from repo root.

PYTHONPATH=. python docs/media/decision-io/render.py [--check]
"""
import argparse
import json
from html import escape
from pathlib import Path
from xml.etree import ElementTree

from research.chain.scenarios import cases

HERE = Path(__file__).resolve().parent
INK, GREEN, SUB = "#0c3436", "#09685d", "#395d5c"
PAPER, MINT, GOLD = "#fbf8ef", "#acdccc", "#ffc266"
SANS = "Arial, Liberation Sans, Noto Sans CJK TC, Microsoft JhengHei, sans-serif"
SERIF = "Georgia, Liberation Serif, Noto Serif CJK TC, Songti TC, serif"
MONO = "Consolas, Liberation Mono, Courier New, monospace"
ROWS = (
    ("tested", "open", "seek-evidence", "A1 approval only", "僅 A1 獲准",
     "Ask for A2 consent.", "索取 A2 書面同意。", "#804b07", "#ffe6ac"),
    ("refused", "no", "hold-proposal", "Buyer declines A2", "買方拒絕 A2",
     "Keep A1 in use.", "暫緩換料，沿用 A1。", "#923f1c", "#ffdbca"),
    ("written", "yes", "human-review", "A2 agreed in writing", "買方書面同意 A2",
     "Send for review only.", "僅可送交人工審查。", GREEN, "#c5e9da"),
)


def results():
    reports = cases()
    rows = []
    for key, answer, handoff, *labels in ROWS:
        report = reports[key]
        b = report["brief"]
        records = {f["id"]: f for f in b["evidence"]}
        assert report["packet"]["case"]["example"]
        assert b["proposalDelta"] == {"adhesive": {"before": "A1", "proposed": "A2"}}
        assert not b["historicalOnly"] and not any(b["permissions"].values())
        assert all(records[k]["state"] == "yes" for k in ("pack", "test", "notice", "formula"))
        assert (b["answer"], b["handoff"]) == (answer, handoff)
        if key == "tested":
            assert records["consent"]["fit"] == "wrong-scope"
        else:
            assert report["packet"]["steps"][:-1] == reports["tested"]["packet"]["steps"]
            assert report["history"][-1]["delta"]["changedChecks"] == ["consent"]
            assert records["consent"]["state"] == answer
        rows.append((b["answer"], b["handoff"], *labels))
    return rows, reports["refused"]["brief"]


def check_example(brief):
    """Keep the small, literal JSON extracts in sync with the agent output."""
    root = HERE.parents[2]
    assert brief == json.loads((root / "runs/chain/brief.json").read_bytes())
    expected = {k: brief[k] for k in ("answer", "handoff", "primary", "owner", "permissions")}
    expected["changes"] = {"revised": brief["changes"]["revised"]}
    for name in ("README.md", "README.zh-Hant.md"):
        page = (root / name).read_text()
        section = page.split("docs/media/decision-io/", 1)[1].split("docs/media/decision-path/", 1)[0]
        shown = json.loads(section.split("~~~json", 1)[1].split("~~~", 1)[0])
        assert shown == expected, f"Review the agent example in {name}"


def render(rows, zh, small):
    def t(a, b):
        return b if zh else a

    w, h = (360, 640) if small else (1100, 537)
    title = t("One order, three buyer replies", "同一張訂單，三種買方答覆")
    note = t("A simulated change to packaging adhesive. Tests passed.",
             "模擬更換包裝黏著劑，測試通過。")
    summary = " ".join(f"{r[2+zh]} → {r[0]} / {r[1]}." for r in rows)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" lang="{t("en","zh-Hant")}" aria-labelledby="title desc">',
        f'<title id="title">{title}</title><desc id="desc">{note} {summary} permissions.execute = false</desc>',
        f'<rect width="{w}" height="{h}" rx="14" fill="{PAPER}"/>',
    ]

    def label(x, y, value, size, color=INK, face=SANS, weight=700, align="start"):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-family="{face}" '
                     f'fill="{color}" font-weight="{weight}" text-anchor="{align}">{escape(value)}</text>')

    def rule(y):
        parts.append(f'<path d="M18 {y}H{w-18}" stroke="#9bb6ac" stroke-width="1.3" '
                     'stroke-dasharray="4 4"/>')

    def key(x, y, answer, size, ink, tint):
        bw = size*3.2
        parts.append(f'<rect x="{x}" y="{y-size*1.1}" width="{bw}" height="{size*1.5}" '
                     f'rx="5" fill="{tint}"/>')
        label(x+bw/2, y, answer, size, ink, MONO, align="middle")

    # A folded receipt tab separates the common input from the three outcomes.
    def receipt(x, y, scale):
        parts.extend([f'<g transform="translate({x} {y}) scale({scale})" stroke="{GREEN}" '
                      'stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round">',
                      '<path d="M0 0H13L20 7V26L15 23L10 26L5 23L0 26Z" fill="#fffdfa"/>',
                      f'<path d="M13 0V7H20" fill="{GOLD}"/>',
                      '<path d="M4 12H16M4 17H12"/></g>'])

    if small:
        label(17, 35, title, 24, face=SERIF)
        label(18, 69, t("INPUT", "輸入"), 16, GREEN)
        label(87, 70, "A1 → A2", 23)
        label(342, 69, t("Simulation", "模擬案例"), 16, SUB, align="end")
        label(18, 96, t("Packaging adhesive · Tests passed", "包裝黏著劑變更 · 測試通過"), 17, SUB, weight=400)
        for i, (answer, handoff, en, tw, action, next_tw, ink, tint) in enumerate(rows):
            y = 115 + 145*i
            rule(y)
            receipt(19, y+11, .88)
            label(49, y+31, t(en, tw), 20)
            label(19, y+61, "answer", 16, SUB, MONO, 400)
            label(121, y+61, "handoff", 16, SUB, MONO, 400)
            key(18, y+91, answer, 19, ink, tint)
            label(121, y+91, handoff, 19, INK, MONO)
            label(19, y+125, t(action, next_tw), 18, SUB)
    else:
        label(31, 58, title, 47, face=SERIF)
        label(33, 107, t("INPUT", "輸入"), 23, GREEN)
        label(155, 107, "A1 → A2", 31)
        label(338, 106, note, 24, SUB, weight=400)
        for x, title_key, face in [(33, t("Buyer record", "買方紀錄"), SANS), (373, "answer", MONO),
                                   (529, "handoff", MONO), (791, t("Next action", "下一步"), SANS)]:
            label(x, 162, title_key, 23, GREEN, face)
        for i, (answer, handoff, en, tw, action, next_tw, ink, tint) in enumerate(rows):
            y = 180 + i*91
            rule(y)
            receipt(35, y+29, 1.15)
            label(77, y+54, t(en, tw), 26)
            key(373, y+54, answer, 26, ink, tint)
            label(529, y+54, handoff, 25, INK, MONO)
            label(791, y+54, t(action, next_tw), 25, SUB, weight=400)

    top = 550 if small else 453
    parts.append(f'<path d="M0 {top}H{w}V{h-14}q0 14 -14 14H14Q0 {h} 0 {h-14}Z" fill="{INK}"/>')
    label(19 if small else 33, top+(34 if small else 52), t("People authorize the change.", "變更仍須由人員核准。"),
          20 if small else 28, PAPER)
    label(19 if small else w-32, top+(66 if small else 52), "permissions.execute = false",
          17 if small else 24, MINT, MONO, 700, "start" if small else "end")
    parts.append("</svg>")
    svg = "\n".join(parts) + "\n"
    ElementTree.fromstring(svg)
    return svg.encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows, refused = results()
    if args.check:
        check_example(refused)
    for lang in ("en", "zh"):
        for small in (True, False):
            path = HERE / f"flow-{lang}{'-small' if small else ''}.svg"
            svg = render(rows, lang == "zh", small)
            if args.check:
                if path.read_bytes() != svg:
                    parser.error(f"Regenerate {path}")
            else:
                path.write_bytes(svg)
