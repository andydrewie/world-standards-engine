"""Rebuild the two responsive README illustrations from the public Scope 1 exercise."""

import argparse
from decimal import Decimal
from pathlib import Path
from xml.sax.saxutils import escape

from apps.scope.example import ANNEX, NAME, example


OUT = Path(__file__).parent
PINE, MINT, INK = "#123f39", "#c8e9b5", "#17302d"
PAPER, LINE, SAND = "#fffefa", "#d0dcd5", "#f8ebdb"
TEAL, RUST, SLATE = "#006658", "#a63e1d", "#435e59"

# Display strings for the exercise, independent of its assessed outcomes.
ACTIONS = (
    ("Add a hypothetical site", "假設增列一處場址"),
    ("Use Annex A only", "改回附錄 A 範圍"),
    ("Simulate withdrawal", "模擬撤回意見書"),
)
OUTCOMES = {
    "mismatch": (("Site mismatch", "場址範圍不符"), RUST, "#fbe5d9", "M-5-5L5 5M5-5L-5 5"),
    "match": (("Technical match", "技術條件吻合"), TEAL, "#d7f1e1", "M-6 0l4 4L6-5"),
    "withdrawn": (("Withdrawn", "已撤回"), SLATE, "#e2ebe7", "M-6 0H6"),
    "unresolved": (("Unresolved", "待釐清"), SLATE, "#e2ebe7", "M-4-3a4 4 0 1 1 6 3L0 2M0 6v.1"),
}
RELIANCE = {
    "unresolved": ("Reliance unresolved", "信賴權限待釐清"),
    "restricted": ("Reliance restricted", "信賴權限受限"),
}


def story():
    """Join the opinion to its actual results by id. Fail on changes to the illustrated scenario."""
    versions = example()["versions"]
    first, corrected, last = versions
    target = corrected["draft"]["target"]
    amount = f'{Decimal(target["amount"]):,}'
    period = target["start"][:4]
    statuses, reliance = [], set()
    for revision in versions:
        draft, result = revision["draft"], revision["result"]
        source, = [s for s in draft["candidates"] if s["fields"]["provider"][0]["value"] == "DNV"
                   and s["fields"]["direct"][0]["value"] == "yes"]
        candidate, = [c for c in result["candidates"] if c["id"] == source["id"]]
        if (draft["target"]["name"] != NAME or draft["target"]["metric"] != "Scope1"
                or draft["target"]["unit"] != "tCO2e" or draft["target"]["amount"] != target["amount"]
                or draft["target"]["start"] != period + "-01-01" or draft["target"]["end"] != period + "-12-31"
                or source["fields"]["population"][0]["mapping"] != ANNEX
                or bool(source["withdrawn"]) != (revision is last) or result["permissionGranted"]):
            raise ValueError("Review the illustrated scope, opinion, withdrawal and authority before publishing")
        if candidate["technical"] == "mismatch" and not any(
            facet["id"] == "boundary" and facet["state"] == "no" for facet in candidate["facets"]
        ):
            raise ValueError("The mismatch label needs a reviewed boundary finding")
        statuses.append(candidate["technical"])
        reliance.add(candidate["reliance"])
    if (first["draft"]["target"]["population"] != ANNEX + " + 1 hypothetical site / 假設增列一處場址"
            or any(v["draft"]["target"]["population"] != ANNEX for v in (corrected, last))):
        raise ValueError("Review population labels against the new scope exercise")
    terms, = reliance
    return period, amount, statuses, terms


def text(x, y, content, size, color=INK, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(content)}</text>')


def paper(x, y, scale=1):
    # A folded opinion with the population line marked, echoing the workspace icon.
    return (f'<g transform="translate({x} {y}) scale({scale})">'
            '<path d="M0 8h54v70H0z" fill="#91c8af" transform="rotate(-10 28 40)"/>'
            '<path d="M13 2H55L71 18V76H13Z" fill="#061e19" opacity=".36"/>'
            '<path d="M16 0H56L72 16V72H16Z" fill="#fffefa"/>'
            '<path d="M56 0V16H72Z" fill="#c0d9ce"/>'
            '<path d="M26 18h20M26 29h36M26 39h28" stroke="#305e54" stroke-width="3"/>'
            '<path d="M25 55h37" stroke="#f3a477" stroke-width="10"/>'
            '<path d="M27 55h31" stroke="#63311f" stroke-width="2"/></g>')


def stage(x, y, number, wide):
    return (f'<circle cx="{x}" cy="{y}" r="{21 if wide else 17}" fill="#e1efe7"/>'
            + text(x, y + (7 if wide else 6), f"{number:02}", 20 if wide else 16, TEAL, 700, "middle"))


def outcome(x, y, status, zh, wide):
    label, ink, bg, glyph = OUTCOMES[status]
    return (f'<g transform="translate({x} {y}) scale({1.25 if wide else 1})">'
            f'<circle r="14" fill="{bg}"/><path d="{glyph}" stroke="{ink}" stroke-width="2.7" '
            'stroke-linecap="round" stroke-linejoin="round" fill="none"/></g>'
            + text(x + (28 if wide else 22), y + (9 if wide else 7), label[zh], 27 if wide else 21, ink, 700))


def render(data, zh, small):
    year, amount, statuses, terms = data
    claim = (f"FY{year}   ·   Scope 1   ·   TSMC", f"{year} 年度   ·   範疇一   ·   台積電")[zh]
    source = ("DNV opinion", "DNV 查證意見書")[zh]
    population = ("Annex A", "附錄 A")[zh]
    next_step = ("Confirm rights before use.", "使用前先確認權限。")[zh]
    w, h, top, foot = (400, 526, 144, 440) if small else (1000, 384, 142, 308)
    rows = list(zip(ACTIONS, statuses, strict=True))
    descriptions = [f"{action[zh]} — {OUTCOMES[status][0][zh]}" for action, status in rows]
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        'font-family="Arial, Helvetica, Liberation Sans, Noto Sans TC, sans-serif">',
        f'<title>{claim} · {amount} tCO₂e · {source} · {population}</title>',
        '<desc>' + escape(" · ".join([*descriptions, RELIANCE[terms][zh], next_step])) + '</desc>',
        f'<rect width="{w}" height="{h}" rx="18" fill="{PAPER}"/>',
        f'<path d="M0 18Q0 0 18 0H{w-18}Q{w} 0 {w} 18V{top}H0Z" fill="{PINE}"/>',
        f'<path d="M0 {foot}H{w}V{h-18}Q{w} {h} {w-18} {h}H18Q0 {h} 0 {h-18}Z" fill="{SAND}"/>',
    ]
    if small:
        out += [
            text(22, 34, claim, 19, MINT, 600),
            text(21, 83, amount, 46, "white", 700),
            text(236, 83, "tCO₂e", 22, "white", 500),
            text(22, 122, source + "  ·  " + population, 22, "white", 600),
            paper(330, 29, .68),
            f'<path d="M34 178V372" stroke="{LINE}" stroke-width="2" fill="none"/>',
        ]
        for i, (action, status) in enumerate(rows):
            y = 178 + 97*i
            out += [stage(34, y, i+1, False), text(67, y+7, action[zh], 22, INK, 600),
                    outcome(81, y+42, status, zh, False)]
        out += [text(22, 474, RELIANCE[terms][zh], 22, "#76401f", 700),
                text(22, 505, next_step, 21)]
    else:
        out += [
            text(36, 47, claim, 24, MINT, 600),
            text(33, 111, amount, 63, "white", 700),
            text(334, 109, "tCO₂e", 34, "white", 500),
            '<path d="M515 28V114" stroke="#568076" stroke-width="2"/>',
            paper(576, 32),
            text(685, 64, source, 31, "white", 600),
            text(685, 104, population, 26, MINT, 600),
            f'<path d="M55 185H710" fill="none" stroke="{LINE}" stroke-width="2"/>',
        ]
        for i, (action, status) in enumerate(rows):
            x = 55 + 328*i
            out += [stage(x, 185, i+1, True), text(x-21, 237, action[zh], 25, INK, 600),
                    outcome(x-3, 275, status, zh, True)]
        out += [text(34, 355, RELIANCE[terms][zh], 27, "#76401f", 700),
                text(966, 355, next_step, 25, INK, 500, "end")]
    out += [f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="none" '
            'stroke="#123f39" stroke-opacity=".15" stroke-width="2"/>', "</svg>", ""]
    return "\n".join(out).encode("utf-8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="Reject missing or stale files")
    args = cli.parse_args()
    data = story()
    for language in ("en", "zh"):
        for narrow in (False, True):
            path = OUT / f"decision-{language}{'-small' if narrow else ''}.svg"
            content = render(data, language == "zh", narrow)
            if args.check:
                if not path.is_file() or path.read_bytes() != content:
                    cli.error(f"Regenerate and review {path.name} for this build")
            else:
                path.write_bytes(content)
