"""Draw one fixed mandate pair and the two findings across all six pairs.

Run python -m docs.atlas.mandates with Inkscape 1.4, Liberation and Noto CJK.
Use --check for an offline standard-library comparison with the reviewed art.
"""

import argparse
from html import escape
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from docs.media import readme_art
from research.treasury.mandates.verify import exhibit, require, scenarios, verified_rows


HERE = Path(__file__).resolve().parent
LOCK = HERE / "mandates-outlines.json"
PAPER, WHITE, INK, SUB = "#fbf8ef", "#fffefa", "#0c3436", "#395d5c"
TEAL, MINT, LINE = "#09685d", "#e3f3e9", "#adc5b9"
COPPER, PEACH, GOLD = "#8c3816", "#ffead4", "#ffce8a"


def study():
    rows = verified_rows()
    summary = exhibit(rows)
    cases = summary["paired"]
    pair = next(p for p in cases if p["id"] == "initial")
    label, data = next(scenarios())
    require(label[:3] == ["initial", "balanced", "existing"], "first trial changed")
    advance = data["request"]["packet"]["context"]["advances"][-1]["exposure"]
    c = data["dossiers"][-1]["capital"]
    cash = (c["cash"]["availableMinor"] - advance["advanceMinor"]
            - c["operating"]["committedMinor"] - c["operating"]["stressMinor"])
    gap = max(0, c["recovery"]["restoreDays"] - c["supply"]["stockDays"])
    facts = (cash, c["supply"]["shareBps"], gap)
    thresholds = summary["limits"]
    require(advance["currency"] == "USD" and advance["advanceMinor"] % 100 == 0, "advance units")
    require(pair["balanced"] == "human-review" and not pair["original"], "first referral changed")
    require(pair["guarded"] == "hold-proposal" and pair["additional"] == [
        "capital-concentration", "capital-recovery"], "first hold changed")
    changed = sum(p["balanced"] != p["guarded"] for p in cases)
    added = sum(bool(p["additional"]) for p in cases)
    states = {r["label"][1]: r["capital"] for r in rows
              if r["label"][0] == "initial" and r["label"][2] == "existing"}
    passes = [[states[p]["capital-" + check] == "supported" for check in ("stress", "concentration", "recovery")]
              for p in ("balanced", "guarded")]
    return (advance["advanceMinor"] // 100, facts, thresholds["balanced"], thresholds["guarded"],
            passes, f"{changed}/{len(cases)}", f"{added}/{len(cases)}")


def words(lang, data):
    amount, facts, balanced, guarded, passes, changed, added = data
    zh = lang == "zh"

    def tr(en, traditional):
        return traditional if zh else en

    def values(row, limits=False):
        money, share, days = row
        require(money % 100 == share % 100 == 0, "diagram requires exact whole USD and percentages")
        unit = tr("day" if days == 1 else "days", "天")
        minimum, maximum = ("≥ ", "≤ ") if limits else ("", "")
        return [f"{minimum}${money // 100:,}", f"{maximum}{share // 100}%", f"{maximum}{days} {unit}"]

    return dict(
        title=tr(f"USD {amount:,} advance", f"預付 {amount:,} 美元"),
        subtitle=tr("One fictional buyer, two board mandates", "同一名虛構買方，兩套董事會授權條件"),
        columns=tr(["Facts", "Balanced", "Guarded"], ["事實", "均衡", "審慎"]),
        metrics=tr(["Cash after 30 days of stress", "Supplier share", "Supply gap in the drill"],
                   ["壓力情境下 30 天後的現金", "供貨占比", "演練中的供貨缺口"]),
        values=[values(facts), values(balanced, True), values(guarded, True)],
        passes=passes,
        outcome=tr(["Next step", "Human review", "Hold"], ["下一步", "送交審查", "暫緩"]),
        overall=tr("Across all six matched files", "比對全部六個情境"),
        counts=[changed, added],
        findings=tr(["Next step changed", "New reasons to hold"], ["下一步改變", "增加暫緩理由"]),
        authority=tr("Neither outcome authorizes payment.", "兩種處置均未授權付款。"))


def mermaid(w):
    lines = ["flowchart TB", f"    accTitle: {w['title']}", f"    accDescr: {description(w)}"]
    for i, name in enumerate(("facts", "balanced", "guarded")):
        head = w["title"] + "<br/>" + w["subtitle"] if i == 0 else w["columns"][i]
        rows = [f"{key} {value}" for key, value in zip(w["metrics"], w["values"][i], strict=True)]
        lines.append(f'    {name}["{"<br/>".join([head, *rows])}"]')
    findings = [f"{n} {t}" for n, t in zip(w["counts"], w["findings"], strict=True)]
    footer = "<br/>".join([w["authority"], w["overall"], *findings])
    lines.extend([f'    refer["{w["outcome"][1]}"]', f'    hold["{w["outcome"][2]}"]',
                  f'    authority["{footer}"]',
                  "    facts --> balanced --> refer --> authority",
                  "    facts --> guarded --> hold --> authority",
                  f"    style facts fill:{INK},stroke:{TEAL},color:{WHITE}",
                  f"    style refer fill:{MINT},stroke:{TEAL},color:{INK}",
                  f"    style hold fill:{PEACH},stroke:{COPPER},color:{COPPER}"])
    return "\n".join(lines) + "\n"


def description(w):
    rows = [w["subtitle"]]
    for i, col in enumerate(w["columns"]):
        rows.append(col)
        rows.extend(f"{k} {v}" for k, v in zip(w["metrics"], w["values"][i], strict=True))
        if i:
            rows.append(w["outcome"][i])
    rows.append(w["overall"])
    rows.extend(f"{n} {t}" for n, t in zip(w["counts"], w["findings"], strict=True))
    return " · ".join([*rows, w["authority"]])


def render(w, lang, phone):
    width, height = (360, 614) if phone else (1040, 570)
    mid = width // 2
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" lang="{"zh-Hant" if lang == "zh" else "en"}" '
           'role="img" aria-labelledby="title" aria-describedby="summary" stroke-linecap="round">',
           f'<title id="title">{escape(w["title"])}</title><desc id="summary">{escape(description(w))}</desc>']

    def label(x, y, text, size, color=INK, bold=False, anchor="middle", serif=False):
        family = "Liberation Serif, Noto Serif CJK TC" if serif else "Liberation Sans, Noto Sans CJK TC"
        out.append(f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" font-family="{family}" '
                   f'font-size="{size}" font-weight="{700 if bold else 400}">{escape(text)}</text>')

    def rect(x, y, width, height, fill, radius=0):
        out.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" fill="{fill}"/>')

    def mark(x, y, ok):
        shape = "M-6 0 l4 4 8 -9" if ok else "M-4 -4 l8 8 M4 -4 l-8 8"
        out.append(f'<g transform="translate({x} {y}) scale({.76 if phone else 1.1})" aria-hidden="true">'
                   f'<circle r="12" fill="{TEAL if ok else COPPER}"/>'
                   f'<path d="{shape}" fill="none" stroke="{WHITE}" stroke-width="2.8"/></g>')

    rect(0, 0, width, height, PAPER, 16)
    rect(0, 0, width, 95 if phone else 105, INK, 16)
    rect(0, 70, width, 25 if phone else 35, INK)
    label(mid, 40 if phone else 47, w["title"], 29 if phone else 40, WHITE, True, serif=True)
    label(mid, 73 if phone else 82, w["subtitle"], 17 if phone else 23, GOLD)

    columns = (59, 180, 299) if phone else (410, 655, 905)
    for x, text in zip(columns, w["columns"], strict=True):
        label(x, 126 if phone else 145, text, 19 if phone else 27, TEAL, True)
    for i, metric in enumerate(w["metrics"]):
        top = 140 + i * 79 if phone else 161 + i * 61
        y = top + (60 if phone else 40)
        rect(14 if phone else 27, top, width - (28 if phone else 54), 1.3, LINE)
        label(mid if phone else 32, top + 24 if phone else y, metric,
              17 if phone else 22, SUB, anchor="middle" if phone else "start")
        for j, x in enumerate(columns):
            ok = j == 0 or w["passes"][j - 1][i]
            if j:
                mark(x - (48 if phone else 82), y - (6 if phone else 9), ok)
            label(x + ((10 if phone else 15) if j else 0), y, w["values"][j][i],
                  17 if phone else 25, INK if ok else COPPER, True)

    y = 378 if phone else 350
    for j, text in enumerate(w["outcome"]):
        x = columns[j]
        if j:
            size = 115 if phone else 232
            rect(x - size / 2, y, size, 48 if phone else 57, MINT if j == 1 else PEACH, 8)
        label(x, y + (30 if phone else 37), text, 16 if phone else 25, (SUB, TEAL, COPPER)[j], True)
    label(mid, 465 if phone else 447, w["overall"], 21 if phone else 26, INK, True, serif=True)
    rect(mid, 481 if phone else 462, 1.2, 64 if phone else 40, LINE)
    for i, finding in enumerate(w["findings"]):
        x = 91 + 178 * i if phone else 130 + 480 * i
        label(x, 509 if phone else 496, w["counts"][i], 32 if phone else 43, TEAL, True, serif=True)
        label(x if phone else x + 55, 538 if phone else 491, finding, 16 if phone else 25,
              INK, anchor="middle" if phone else "start")
    rect(14 if phone else 27, 563 if phone else 519, width - (28 if phone else 54), 1.3, LINE)
    label(mid, 595 if phone else 551, w["authority"], 17 if phone else 22, SUB)
    return "\n".join([*out, "</svg>", ""])


def build(check):
    data = study()
    manifest = {}
    with TemporaryDirectory() as folder:
        for lang in ("en", "zh"):
            w = words(lang, data)
            graph = HERE / f"mandates-{lang}.mmd"
            if not check:
                graph.write_text(mermaid(w), encoding="utf-8")
            require(graph.read_text(encoding="utf-8") == mermaid(w), f"regenerate {graph.name}")
            for phone in (False, True):
                name = f'mandates-{lang}{"-small" if phone else ""}.svg'
                source, art = Path(folder) / name, HERE / name
                source.write_text(render(w, lang, phone), encoding="utf-8")
                if not check:
                    art.write_bytes(readme_art.export(source))
                manifest[name] = readme_art.verify(source, art)
    if not check:
        LOCK.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    require(manifest == json.loads(LOCK.read_bytes()), "regenerate and inspect the mandate diagrams")
    print("PASS six pairs, two Mermaid sources and four outlined mandate diagrams")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    build(parser.parse_args().check)
