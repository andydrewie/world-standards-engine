"""Render the private commerce plates with the Python standard library."""
import argparse
from html import escape
import re

from .catalog import CODES, Graph, HERE, PLATES, TAGS, catalog
from .plates import draw
from .relationships import crosswalk
from . import sec

INDEX = ("README.md", "README.zh-Hant.md")
INTRO = (
    """# WSE Visual Atlas · Reviewing a semiconductor transaction

[繁體中文](README.zh-Hant.md) · [Private project](../../../README.md) · [Edit and verify the drawings](EDITING.md)

**What would make you pause?** Start with the people named on the order. Follow the goods, the financial claims and the evidence separately. Then change one fact and see which conclusion needs another look.

The transaction cases are fictional. Some reuse a lot or invoice to compare separate proposals. The dates in the export example refer to specific editions of real U.S. rules. No drawing grants permission to ship, pay or share data.

* **Implemented** means a local check runs on specified inputs. An authorized person still decides. [Decision architecture](../README.md#architecture)
* **Experimental** means a constructed test probes what can be inferred under explicit assumptions. Its usefulness in practice remains unmeasured.
* **Historical** and **Technical** drawings cite public records and identify questions those records leave open.
* **Research hypotheses** include learning across [four dimensions](../README.md#philosophy) and preserving [institutional memory](../README.md#memory). These earlier drawings explain the aims.

## Choose a decision""",
    """# WSE 圖解導覽 · 審查半導體交易

[English](README.md) · [私有專案](../../../README.zh-Hant.md) · [編輯與驗證圖解](EDITING.md)

**什麼情況下該暫緩？** 先認清訂單上的各方，再分開追查貨物、債權與佐證。試著改變一項條件，看看哪些判定需要重審。

交易案例均屬虛構。有些提案沿用同一批號或發票，方便比較不同情境。出口範例引用特定日期的美國法規版本。圖解不授予出貨、付款或揭露資料的權限。

* **已實作** 表示可在本機根據指定輸入執行檢查，仍須由權責人員決定。[決策架構](../README.zh-Hant.md#architecture)
* **實驗模型** 透過假設案例，檢驗在特定前提下能推論到什麼程度。實務成效仍待評估。
* **歷史紀錄** 與 **技術資料** 引用公開來源，並說明哪些問題仍待釐清。
* **研究假設** 包含從[四個面向](../README.zh-Hant.md#philosophy)持續學習，以及保留[機構記憶](../README.zh-Hant.md#memory)。原有圖解說明了這些目標。

## 選擇要審查的問題""")
GROUPS = (("Parties and rights", "當事人與權利"),
          ("Rules and evidence", "規則與佐證"),
          ("Disclosure, capital and corrections", "揭露、資金與更正"),
          ("NVIDIA and a separate timing test", "NVIDIA 與獨立的時序實驗"),
          ("Named roles and filing dates", "公司角色與申報日期"),
          ("Limits, loan records and value", "額度、貸款文件與效益"),
          ("Funding and service rights", "撥款與服務使用權"))
READABLE_BASIS = {
    "record/service.md": ("Review conditions", "覆核條件"),
    "wse/commerce/service.py": ("Service and rights checks", "服務與權利查核"),
    "wse/commerce/service_examples.py": ("Fictional cases", "模擬案例"),
    "device-bounds/README.md": ("Limits of device evidence", "裝置佐證的限制"),
    "wire-test/README.md": ("Minute-by-minute study", "逐分鐘檢驗"),
    "wire-test/notice.md": ("Notice and authority", "通知與權限"),
    "wire-test/passages.json": ("Clause references", "條文位置"),
    "wire-test/lag.json": ("Delay test", "延遲測試"),
    "wse/commerce/lender.py": ("Lender review", "貸款人覆核"),
    "wse/commerce/lender_examples.py": ("Timing examples", "時序案例"),
    "record/minimum.md": ("Request minimum", "申請下限"),
    "wse/commerce/borrowing.py": ("Combined check", "合併查核"),
    "wse/commerce/borrowing_examples.py": ("Commitment examples", "承諾額案例"),
    "record/borrowing.md": ("Loan exercise", "貸款實驗設計"),
    "nv-downstream/sources.json": ("Filed source ledger", "申報來源紀錄"),
    "wse/commerce/draw.py": ("Document check", "文件查核"),
    "wse/commerce/draw_examples.py": ("Fictional loans", "虛構貸款"),
    "net-benefit/README.md": ("Cost study", "成本研究"),
    "net-benefit/results.json": ("Exact outcomes", "精確計算結果"),
    "net-benefit/study.py": ("Reproduce the bounds", "重現上下界"),
    "record/balance.md": ("Test design", "測試設計"),
    "wse/commerce/allocations.py": ("Shared example", "共用額度案例"),
    "wse/commerce/balance.py": ("Balance calculation", "餘額計算"),
    "edgar-clock/clock.json": ("Event and publication dates", "事件與公開日期"),
    "edgar-clock/sources.json": ("Filing records", "申報紀錄"),
    "edgar-clock/README.md": ("Reconstruct the dates", "重建時序"),
    "option-falsification/README.md": ("Test the alternatives", "檢驗其他解釋"),
    "option-falsification/index.json": ("Formula and source records", "公式及原始紀錄"),
    "precursor/README.md": ("Earlier discussion", "更早的討論"),
    "nv-findings/ecosystem.json": ("Analyst record", "分析師紀錄"),
    "nv-controls/ecosystem.json": ("Dated controls evidence", "管制證據時序"),
    "nvidia/timeline.json": ("Amounts and dates", "金額與日期"),
    "nvidia/README.md": ("Financial chronology", "財務紀錄"),
    "nv-environment/SOURCES.md": ("Technical sources", "技術來源"),
    "experiments/README.md": ("Experiment", "實驗設計與結果"),
    "experiments/observations.json": ("Daily decisions", "逐日判定"),
    "option/README.md": ("Response times", "回應時間"),
    "nv-upstream/ecosystem.json": ("Supplier records", "上游紀錄"),
    "nv-downstream/ecosystem.json": ("Systems, distribution and cloud", "系統、經銷與雲端"),
    "nv-finance/ecosystem.json": ("Financing records", "融資紀錄"),
    "wse/commerce/ecosystem.py": ("Dated index", "時序索引"),
}


def basis_link(path, lang):
    key = path.removeprefix("research/commerce/")
    label = READABLE_BASIS[key][lang] if key in READABLE_BASIS else path.rsplit("/", 1)[-1]
    if lang and key in ("nvidia/README.md", "experiments/README.md", "option/README.md", "net-benefit/README.md",
                         "wire-test/README.md", "device-bounds/README.md"):
        path = path.replace("README.md", "zh-Hant.md")
    return f"[{label}](../../../{path})"


def index(code):
    lang = CODES.index(code)
    graphs = [Graph(p, code) for p in PLATES]
    output = [INTRO[lang]]
    for j, label in enumerate(GROUPS):
        section = graphs[3*j:] if j == len(GROUPS)-1 else graphs[3*j:3*j+3]
        links = [f"[{g.title}](#{g.plate.key})" for g in section]
        output.append(" · ".join([f"**{label[lang]}**", *links]))
    for number, g in enumerate(graphs, 1):
        p, slug = g.plate, g.slug
        output.extend([
            f'<a name="{p.key}"></a>',
            f"## {number:02} · {g.title}",
            f"**{TAGS[p.status][lang]}** · {g.summary}",
            f'<picture>\n  <source media="(max-width: 760px)" srcset="{slug}-small.svg">\n'
            f'  <img width="100%" src="{slug}.svg" alt="{escape(g.summary)}">\n</picture>',
            p.note[lang],
            " · ".join([f"[Mermaid]({slug}.mmd)",
                        f"[{('Mobile SVG', '手機版 SVG')[lang]}]({slug}-small.svg)",
                        f"[{('Wide SVG', '寬版 SVG')[lang]}]({slug}.svg)"]),
            ("**Basis**" if not lang else "**依據**") + " · " +
            " · ".join(basis_link(path, lang) for path in p.basis),
        ])
        if p.key == "ecosystem":
            output.append(crosswalk(lang))
        if p.key in sec.RECORDS:
            output.append(sec.links(p.key, lang))
    return "\n\n".join(output) + "\n"


def outputs():
    files = {"catalog.json": catalog()}
    for code, name in zip(CODES, INDEX, strict=True):
        files[name] = index(code)
        for p in PLATES:
            for small in (False, True):
                suffix = "-small" if small else ""
                files[f"{p.key}-{code}{suffix}.svg"] = draw(p, code, small)
    return files


def check_links():
    count = 0
    for doc in (*INDEX, "EDITING.md"):
        official = set()
        text = (HERE / doc).read_text("utf-8")
        for link in re.findall(r'\]\(([^)]+)\)|(?:src|srcset)="([^"]+)"', text):
            url = link[0] or link[1]
            if url in sec.URLS:
                official.add(url)
                continue
            path, _, fragment = url.partition("#")
            target = HERE / (path or doc)
            if not target.is_file():
                raise ValueError(f"Missing local target in {doc}: {url}")
            if fragment and f'<a name="{fragment}"></a>' not in target.read_text("utf-8"):
                raise ValueError(f"Missing anchor in {doc}: {url}")
            count += 1
        if doc in INDEX and official != sec.URLS:
            raise ValueError(f"Check SEC citations in {doc}")
    print(f"Verified {count} local links and picture paths")
    print(f"Matched {len(sec.URLS)} SEC URLs in each index offline")


def build(check):
    files = outputs()
    for name, text in files.items():
        path = HERE / name
        data = text.encode("utf-8")
        if check:
            if not path.is_file() or path.read_bytes() != data:
                raise ValueError(f"Regenerate {name} with python -m docs.atlas.commerce.build")
        else:
            path.write_bytes(data)
    expected = set(files) | {f"{p.key}-{code}.mmd" for p in PLATES for code in CODES}
    extra = {p.name for p in HERE.iterdir() if p.suffix in {".svg", ".mmd"}} - expected
    if extra:
        raise ValueError(f"Unlisted drawings or sources: {sorted(extra)}")
    if check:
        check_links()
    print(f"{'Verified' if check else 'Rendered'} {len(PLATES)} decisions, {len(CODES)} languages, "
          f"{2*len(PLATES)*len(CODES)} SVGs, {len(INDEX)} indexes and catalog.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare the generated bytes without writing files.")
    build(parser.parse_args().check)
