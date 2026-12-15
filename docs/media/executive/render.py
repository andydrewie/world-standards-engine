"""Render the buyer's two possible replies to the same tested adhesive change."""
import argparse
from pathlib import Path
from xml.etree import ElementTree

from docs.media.chain.render import (
    COPPER, GOLD, GREEN, ICE, INK, LEMON, MILK, MINT, PAPER, PEACH, RUST, SERIF,
    TEXT, circle, path, text,
)
from research.chain.scenarios import cases
from wse.brief import supply

HERE = Path(__file__).parent
LINE = "#cbd9d0"


def results():
    """Bind the copy and branch geometry to the actual evaluator histories."""
    data = cases()
    rows = {}
    for key, answer, state, fit, supported in (
        ("tested", "open", "unknown", "wrong-scope", 15),
        ("refused", "no", "no", "matched", 15),
        ("written", "yes", "yes", "matched", 16),
    ):
        report = data[key]
        result = report["history"][-1]
        assert report["packet"]["case"]["example"] and not result["executionAuthorized"]
        assert result["changes"] == {"adhesive": {"before": "A1", "proposed": "A2"}}
        if key != "tested":
            assert result["previousDigest"] == data["tested"]["history"][-1]["digest"]
            assert result["delta"]["changedChecks"] == ["consent"]
        brief = supply(report)
        checks = {r["id"]: r for r in brief["evidence"]}
        assert checks["test"]["state"] == "yes"
        assert (checks["consent"]["state"], checks["consent"]["fit"]) == (state, fit)
        assert brief["answer"] == answer and not brief["historicalOnly"]
        counts = brief["support"]
        assert (counts["supported"], counts["total"]) == (supported, 16)
        rows[key] = (brief["answer"], counts["supported"], counts["total"], brief["assessment"])
    return rows


def carton(x, y, scale):
    """Open carton with a bottle of the proposed material."""
    return [
        f'<g transform="translate({x} {y}) scale({scale})" stroke-linejoin="round" stroke-linecap="round">',
        circle(85, 61, 53, "#f5e8c4"),
        path("M8 92 66 71 154 102 99 123 38 112Z", "#dde8dc", "none"),
        # Rear flaps and shadowed interior.
        path("M21 51 65 32 52 16 8 35Z", PEACH),
        path("M65 32 110 51 123 35 78 16Z", LEMON),
        path("M21 51 65 32 110 51 66 72Z", RUST),
        path("M65 32 110 51 65 72Z", COPPER),
        path("M36 58 65 45 94 58 66 72Z", INK),
        # Front faces, label, folded flaps.
        path("M21 51 66 72V116L21 95Z", GOLD),
        path("M66 72 110 51V95L66 116Z", COPPER),
        path("M30 76 52 86V102L30 92Z", MILK),
        path("M35 84l11 5m-11 0 6 3", weight=2),
        path("M21 51 66 72 54 87 9 66Z", LEMON),
        path("M66 72 110 51 122 66 78 87Z", PEACH),
        # Applicator with ridged cap.
        path("M117 36 121 11Q124 8 127 11L131 36Z", COPPER),
        path("M114 42H134Q134 47 141 52Q145 55 145 62V106C145 117 103 117 103 106V62Q103 56 108 52Q114 48 114 42Z", MILK, weight=2),
        path("M114 45H134Q139 45 139 42V34Q139 31 134 31H114Q109 31 109 34V42Q109 45 114 45Z", GREEN),
        path("M115 35v6m6-6v6m6-6v6m6-6v6", stroke=MINT),
        path("M103 63Q124 68 145 63V98Q124 104 103 98Z", ICE),
        text(124, 89, "A2", 21 if scale < 1 else 17, anchor="middle"),
        '</g>',
    ]


def box(x, y, w, h, color):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{color}"/>'


def drawing(rows, zh, small):
    def tr(en, tc):
        return tc if zh else en

    w, h = (360, 538) if small else (960, 448)
    title = tr("Can we switch the adhesive?", "包裝黏著劑可以換嗎？")
    label = tr("FICTIONAL ORDER   /   QUALIFIED PACKAGING", "模擬訂單   /   已獲認可的包裝")
    action = tr("Keep A1. Ask the buyer to approve A2 in writing.", "先沿用 A1，請買方書面同意改用 A2。")
    question = tr("Ready for human review?", "可以送交人工審查嗎？")
    fork = tr("Two possible replies", "買方可能的兩種答覆")
    footer = tr("Each active check counts once. Production approval is separate.",
                "每個適用項目只計一次。投產仍須另行核准。")
    labels = {
        "open": tr("Open", "待確認"),
        "no": tr("No", "否"),
        "yes": tr("Yes", "是"),
    }
    reasons = {
        "tested": [tr("A2 passed testing.", "A2 已通過測試。"), tr("Consent covers A1 only.", "原同意書只涵蓋 A1。")],
        "refused": [tr("The buyer refuses A2.", "買方拒絕改用 A2。")],
        "written": [tr("The buyer approves A2 in writing.", "買方書面同意改用 A2。")],
    }
    description = [action, question]
    for key, (status, n, total, _) in rows.items():
        if key == "refused":
            description.append(fork)
        description.extend([f"{labels[status]} · {n}/{total}", *reasons[key]])
    description.append(footer)
    body = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" lang="{tr("en", "zh-Hant")}" aria-labelledby="title desc">',
        f'<title id="title">{title} · {label}</title><desc id="desc">{" ".join(description)}</desc>',
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="15" fill="{PAPER}" stroke="{LINE}"/>',
    ]

    def node(key, x, y, width, height, bg, fg):
        status, count, total, digest = rows[key]
        base = key == "tested"
        tone = MILK if base else INK
        pad, baseline, gap = (15, 31, 24) if small else (21, 44, 32)
        count_text = tr(f"{count}/{total} checks supported", f"{count}/{total} 項有依據")
        return [
            f'<g id="{key}" data-assessment="{digest}">',
            box(x, y, width, height, bg),
            text(x + pad, y + baseline, labels[status], 24 if small else 33, fg, font=SERIF),
            text(x + width - pad, y + baseline - 2, count_text, 14 if small else 18,
                 ICE if base else fg, anchor="end"),
            *[text(x + pad, y + baseline + gap * (i + 1), line, 16 if small else 22, tone, 400)
              for i, line in enumerate(reasons[key])],
            '</g>',
        ]

    if small:
        body.extend([
            text(17, 26, tr("FICTIONAL PACKAGING ORDER", "模擬訂單   /   已獲認可的包裝"), 15, GREEN),
            text(17, 65, tr("Can we switch", "包裝黏著劑"), 32, font=SERIF),
            text(17, 99, tr("the adhesive?", "可以換嗎？"), 32, font=SERIF),
            *carton(235, 31, .71),
            text(17, 132, tr("Keep A1. Ask the buyer to approve", "先沿用 A1，"), 17),
            text(17, 154, tr("A2 in writing.", "請買方書面同意改用 A2。"), 17),
            path("M17 172H343", stroke=LINE, weight=1),
            text(17, 197, question, 18),
            *node("tested", 17, 208, 326, 94, INK, LEMON),
            path("M29 302V432Q29 443 40 443H45M29 360H45", stroke=GREEN, weight=2),
            path("M39 355l6 5-6 5M39 438l6 5-6 5", stroke=GREEN, weight=2),
            text(52, 322, fork, 14, TEXT),
            *node("refused", 52, 330, 291, 72, "#fae6d7", "#933816"),
            *node("written", 52, 412, 291, 72, "#d9eee5", GREEN),
            text(17, 508, tr("Each active check counts once.", "每個適用項目只計一次。"), 14, TEXT, 400),
            text(17, 526, tr("Production approval is separate.", "投產仍須另行核准。"), 14),
        ])
    else:
        body.extend([
            text(32, 38, label, 16, GREEN),
            text(30, 94, title, 52, font=SERIF),
            text(32, 137, action, 26),
            *carton(744, 10, 1.2),
            path("M32 162H928", stroke=LINE, weight=1.4),
            text(32, 197, question, 23),
            text(467, 197, fork, 21, TEXT),
            *node("tested", 32, 228, 343, 146, INK, LEMON),
            path("M375 301H401Q418 301 418 284V264Q418 250 432 250H456M401 301Q418 301 418 318V340Q418 354 432 354H456",
                 stroke=GREEN, weight=2.5),
            path("M448 243l8 7-8 7M448 347l8 7-8 7", stroke=GREEN, weight=2.5),
            *node("refused", 467, 208, 461, 95, "#fae6d7", "#933816"),
            *node("written", 467, 311, 461, 95, "#d9eee5", GREEN),
            text(32, 433, footer, 19, TEXT, 400),
        ])
    return "\n".join([*body, "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = results()
    for lang in ("en", "zh"):
        for small in (False, True):
            file = HERE / f"summary-{lang}{'-small' if small else ''}.svg"
            svg = drawing(rows, lang == "zh", small)
            ElementTree.fromstring(svg)
            data = svg.encode("utf-8")
            if not args.check:
                file.write_bytes(data)
            elif not file.exists() or file.read_bytes() != data:
                raise SystemExit(f"Stale {file.name}. Run python -m docs.media.executive.render")


if __name__ == "__main__":
    main()
