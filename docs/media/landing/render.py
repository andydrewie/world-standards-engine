"""Rebuild the GitHub figures from the same public inputs as the bilingual reader."""

import argparse
from decimal import Decimal
from pathlib import Path
from xml.sax.saxutils import escape

from apps.replay.build import electricity
from wse.retrospective import cases, replay

OUT = Path(__file__).parent
DATES = ("2018-07-19", "2018-08-05", "2018-08-06")
DARK, GREEN, MINT, AMBER = "#0b3436", "#17534f", "#ccf6a5", "#ffca80"
PAPER, MUTED = "#f2f6ee", "#b9d8cf"


def start(w, h, title, bg):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        'font-family="Arial, Helvetica, Noto Sans TC, sans-serif">',
        f"<title>{escape(title)}</title>",
        f'<rect width="{w}" height="{h}" rx="22" fill="{bg}"/>',
    ]


def label(x, y, value, size=24, color="white", weight=400, align="start", style=""):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" '
        f'text-anchor="{align}" {style}>{escape(value)}</text>'
    )


def mark(x, y, supported, scale=1):
    if supported:
        icon = (
            f'<circle r="16" fill="{MINT}"/>'
            f'<path d="M-7 0l5 5L8-6" stroke="{DARK}" stroke-width="3.5" fill="none" '
            'stroke-linecap="round" stroke-linejoin="round"/>'
        )
    else:
        icon = (
            f'<circle r="15" stroke="{AMBER}" fill="{DARK}" stroke-width="2.5"/>'
            f'<path d="M-5-4C-5-11 7-10 5-3C4 0 0-1 0 3" stroke="{AMBER}" '
            f'fill="none" stroke-width="2.8" stroke-linecap="round"/><circle cy="8" r="1.7" fill="{AMBER}"/>'
        )
    return f'<g transform="translate({x} {y}) scale({scale})">{icon}</g>'


def dial(cx, cy, size):
    # Drawn as vector paths so the image has no font icon or remote asset dependency.
    ticks = "".join(
        f'<path d="M0 -96v{15 if i % 5 == 0 else 6}" transform="rotate({6 * i})"/>' for i in range(60)
    )
    return (
        f'<g transform="translate({cx} {cy}) scale({size})" fill="none" stroke="{MUTED}">'
        f'<g stroke-width="1.6" opacity="0.6">{ticks}</g>'
        '<circle r="101" opacity=".4"/><circle r="65" opacity=".5"/>'
        f'<path stroke-width="4" stroke="{MINT}" d="M-39 32L0 0L41 -60M-48 24A55 55 0 1 1 50 22'
        'M-48 4L-48 25L-28 23"/><circle r="5" fill="white"/></g>'
    )


def decision(packets, zh=False, small=False):
    w, h = (660, 534) if small else (1200, 486)
    title = "能向客戶承諾原定交期嗎？" if zh else "Can we promise every delivery date?"
    out = start(w, h, title, DARK)
    out += [
        '<defs><pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">'
        '<circle cx="2" cy="2" r="1.3" fill="#8bc7b5" opacity=".32"/></pattern></defs>',
        f'<rect x="{w - 300}" y="4" width="284" height="140" fill="url(#grid)"/>',
    ]
    pad = 34 if small else 48
    dates = ["7/19", "8/5", "8/6"] if zh else ["19 Jul", "5 Aug", "6 Aug"]
    eyebrow = "台積電   /   2018   /   公開資料回放" if zh else "TSMC    /    2018    /    PUBLIC REPLAY"
    out.append(label(pad, 52, eyebrow, 27 if small else 21, MINT, 700, style='letter-spacing="2"'))
    if small and not zh:
        out += [
            label(pad, 110, "Can we promise every", 47, "white", 600),
            label(pad, 161, "delivery date?", 47, "white", 600),
        ]
    else:
        out.append(label(pad, 130 if small else 117, title, 43 if small else 49, "white", 600))
    if not small:
        out.append(dial(1090, 86, 0.68))
    cols = (333, 452, 571) if small else (570, 736, 902)
    axis = 220 if small else 181
    out.append(label(pad, axis, "擬採行動" if zh else "Proposed action", 27 if small else 24, MUTED, 600))
    for x, date in zip(cols, dates, strict=True):
        out.append(label(x, axis, date, 27 if small else 24, MUTED, 600, "middle"))
    labels = {
        "hold": ("Request a lot review", "要求逐批查核"),
        "update": ("Draft a provisional range", "擬定暫估區間"),
        "commit": ("Reconfirm every order", "逐單承諾交期"),
    }
    for i, (key, names) in enumerate(labels.items()):
        y = axis + 57 + 68 * i
        out.append(f'<path d="M{pad} {y - 35}H{w - pad}" stroke="#32595a" stroke-width="1.6"/>')
        short = ["Lot review", "Draft estimate", "Firm dates"][i]
        out.append(label(pad, y + 9, short if small and not zh else names[zh], 28 if small else 30))
        out.append(f'<path d="M{cols[0]} {y}H{cols[-1]}" stroke="#57847d" stroke-width="2"/>')
        for x, packet in zip(cols, packets, strict=True):
            status = next(o["status"] for o in packet["alternatives"] if o["id"] == key)
            yes = {"ready-within-assessed-scope": True, "review-required": False}[status]
            out.append(mark(x, y, yes, 1.13 if small else 1))
        if not small:
            text = ("有佐證" if yes else "待審查") if zh else ("Supported" if yes else "Review")
            out.append(label(968, y + 8, text, 25, MINT if yes else AMBER, 600))
    out.append(f'<path d="M{pad} {y + 34}H{w - pad}" stroke="#32595a" stroke-width="1.6"/>')
    if small:
        out += [
            mark(53, 490, True),
            label(84, 498, "範圍內有佐證" if zh else "Supported", 27),
            mark(332, 490, False),
            label(363, 498, "待審查" if zh else "Needs review", 27),
        ]
    else:
        out += [
            mark(64, 447, True, 0.86),
            label(92, 455, "範圍內有佐證" if zh else "Supported in scope", 23, MUTED),
            mark(412, 447, False, 0.86),
            label(440, 455, "仍缺佐證，須另審" if zh else "More evidence needed", 23, MUTED),
            label(1152, 455, "模擬行動" if zh else "Hypothetical actions", 22, MUTED, 400, "end"),
        ]
    return out


def change(a, b):
    return (Decimal(b) / Decimal(a) - 1) * 100


def energy(data, zh=False, small=False):
    parent = [data["umc"][key]["parent"] for key in ("fy24", "fy25")]
    market = parent[1]["scope2MarketTonnesCO2e"]
    ts = data["tsmc"]["data"]["years"]
    measures = [
        change(*(v["purchasedExcludingRenewablesMWh"] + v["renewableMWh"] for v in parent)),
        change(market["2024"], market["2025"]),
        change(ts["2024"]["electricityGWh"], ts["2025"]["electricityGWh"]),
        change(ts["2024"]["scope2T"], ts["2025"]["scope2T"]),
    ]
    w, h = (660, 456) if small else (1200, 355)
    out = start(
        w, h, "用電量與市場基準範疇二變化" if zh else "Electricity and market-based Scope 2 changes", PAPER
    )
    pad = 32 if small else 42
    title = "用電量與市場基準範疇二" if zh else "Electricity and market-based Scope 2"
    out.append(label(pad, 53, title, 29 if small else 33, DARK, 700))
    out.append(
        label(
            pad if small else w - pad,
            93 if small else 53,
            "FY2024  →  FY2025",
            27 if small else 24,
            GREEN,
            600,
            "start" if small else "end",
        )
    )
    keys = ("聯電母公司", "台積電") if zh else ("UMC parent", "TSMC")
    units = ("用電量", "範疇二") if zh else ("Electricity", "Scope 2")
    axis, step = (321, 13) if small else (688, 27)
    for i, v in enumerate(measures):
        y = (175 + i * 52 + (54 if i > 1 else 0)) if small else (111 + i * 57 + (20 if i > 1 else 0))
        if i % 2 == 0:
            out.append(label(pad, y - 28 if small else y + 8, keys[i // 2], 27, DARK, 700))
        out.append(label(pad if small else 270, y + 8, units[i % 2], 27 if small else 25, DARK))
        extent = float(v) * step
        col = "#0a7166" if i % 2 == 0 else "#4953a1"
        out.append(
            f'<rect x="{axis + min(0, extent):.2f}" y="{y - 13}" rx="4" width="{abs(extent):.2f}" height="26" fill="{col}"/>'
        )
        text = ("≈" if i == 2 else "") + f"{v:+.2f}%"
        out.append(
            label(
                round(axis + extent) + (11 if v > 0 else -11),
                y + 8,
                text,
                27 if small else 24,
                col,
                700,
                "start" if v > 0 else "end",
            )
        )
    out.append(f'<path d="M{axis} {145 if small else 81}V{h - 25}" stroke="#789794" stroke-width="2"/>')
    return out


def figures():
    case = cases()["tsmc-recovery"]
    packets = [replay(case, d) for d in DATES]
    for lang in ("en", "zh"):
        for name, plot, data in (("decision", decision, packets), ("electricity", energy, electricity())):
            for small in (False, True):
                art = plot(data, lang == "zh", small)
                yield f"{name}-{lang}{'-small' if small else ''}.svg", "\n".join([*art, "</svg>", ""])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    for filename, image in figures():
        path = OUT / filename
        if args.check:
            if path.read_bytes() != image.encode():
                cli.error(f"Stale figure. Review and rebuild {filename}")
        else:
            path.write_text(image, encoding="utf-8")
