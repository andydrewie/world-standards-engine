"""Rebuild the English + Traditional Chinese A4 executive brief.

Run python3 media/sign/paper/build.py from the repository with Playwright
1.62, Chromium (WSE_CHROMIUM_BIN or chromium on PATH), Liberation fonts and
Noto CJK fonts. Default output is decision.pdf next to this script. Optional
first argument sets another destination. The deadline diagram uses vector lines.
"""
from datetime import date
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import sys

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FILM = "https://andydrewie.github.io/world-standards-engine/before/"
TRUTH = "https://github.com/andydrewie/world-standards-engine/tree/main/media/before/truth"
RESTORE = "https://github.com/andydrewie/world-standards-engine/blob/main/media/sign/restore.json"


def facts():
    original = (HERE.parents[1] / "before/truth/receipt.json").read_bytes()
    receipt = json.loads(original)
    raw = (HERE.parents[2] / "cases/commitment/ramp.json").read_bytes()
    assert sha256(raw).hexdigest() == receipt["rampSha256"]
    case = json.loads(raw)
    plan = next(option for option in case["options"] if option["id"] == "relay")
    assert case["id"] == "LINE-07" and case["jurisdiction"] == "TW" and case["currency"] == "TWD"
    assert receipt["simulated"] and receipt["executionAuthorized"] is False
    rows = receipt["versions"]
    assert [v["version"] for v in rows] == [1, 2, 3, 4]
    assert [v["eligible"] for v in rows] == [[], [], ["relay"], []]
    assert [v["buyer"] for v in rows] == [["wrong-scope", "unresolved"]] * 2 + [["matched", "satisfied"]] * 2
    assert [v["environmentDeadline"] for v in rows] == [["matched", "satisfied"]] * 3 + [["withdrawn", "unresolved"]]
    assert receipt["reopen"] == ["relay/environment.deadline"]
    assert rows[-1]["changes"] == ["relay/environment.deadline/evaluation"]
    assert rows[-1]["unchangedFindings"] == 71
    meeting = receipt["meeting"]
    assert meeting["state"] == "conditional" and meeting["decisionId"] == rows[2]["decisionId"]
    assert meeting["owner"] == "Process lead" and meeting["condition"] == "Confirm the backup test slot."
    assert meeting["receipt"] is None and meeting["option"] == "relay"
    assert "P7 rev C" in plan["grant"]
    restored = json.loads((HERE.parent / "restore.json").read_bytes())
    assert sha256(original).hexdigest() == restored["originalReceiptSha256"]
    assert restored["priorHead"] == receipt["head"]
    assert restored["meeting"] == meeting
    assert restored["extension"] == {k: plan["environment"][k] for k in ("completion", "deadline", "revised")}
    assert restored["replacement"]["key"] == "environment.agency"
    assert restored["replacement"]["recorded"] == "2026-12-21"
    assert restored["executionAuthorized"] is False and restored["needsReview"] is True
    assert restored["budgetApproval"] == "illustrative-human-choice-only"
    assert restored["versions"][:4] == rows and len(restored["versions"]) == 5
    rows = restored["versions"]
    latest = rows[4]
    assert latest["cutoff"] == "2026-12-21" and latest["eligible"] == ["relay"]
    assert latest["buyer"] == latest["environmentDeadline"] == ["matched", "satisfied"]
    assert latest["changes"] == ["relay/environment.deadline/evaluation"]
    assert latest["unchangedFindings"] == rows[3]["unchangedFindings"]
    assert restored["reopen"] == ["relay/environment.deadline"]
    dates = [date.fromisoformat(v["cutoff"]) for v in rows]
    assert all((d.year, d.month) == (2026, 12) for d in dates)
    old, test, extension = (date.fromisoformat(plan["environment"][k]) for k in ("deadline", "completion", "revised"))
    target, backup = map(date.fromisoformat, (case["target"], meeting["due"]))
    assert [d.isoformat() for d in (old, test, extension, target, backup)] == [
        "2027-01-31", "2027-02-04", "2027-02-10", "2027-02-05", "2027-01-10"]
    previous, current = [row["partnerHighTWD"] // 1_000_000 for row in rows[:2]]
    assert [row["partnerHighTWD"] for row in rows] == [760_000_000] + [710_000_000] * 4
    return dates, old, test, extension, target, backup, previous, current, rows[-1]["unchangedFindings"]


STYLE = """
@page {size:A4; margin:0}
* {box-sizing:border-box}
html {font:11.5pt/1.34 "Liberation Sans", "Noto Sans CJK TC", sans-serif;
  -webkit-print-color-adjust:exact; print-color-adjust:exact}
body, h1, h2, p, ol, figure { margin:0; padding:0 }
article {
  --ink:#0b3032; --fade:#405c59; --rust:#b3441d; --sun:#ffd59d;
  --serif:"Liberation Serif","Noto Serif CJK TC",serif;
  background:#fbfaf5; color:var(--ink); width:210mm; height:296.8mm; padding:24pt 36pt 21pt;
  display:flex; flex-direction:column; justify-content:space-between; break-after:page;
}
article:last-of-type { break-after:auto }
header,footer,.bar { display:flex; align-items:center; justify-content:space-between }
header { border-bottom:.75pt solid #8ea7a0; padding-bottom:9pt }
.brand { display:flex; align-items:center; gap:6pt; font:700 14pt var(--serif); letter-spacing:-.35pt }
.mark { display:flex; justify-content:center; align-items:end; gap:1.6pt; background:var(--ink);
  border-radius:3pt; width:18pt;height:18pt;padding:4pt }
i { width:2.4pt;height:6pt;background:#f9f6e8 }
i:nth-child(2){height:10pt;background:var(--sun)}
i:last-child{height:8pt}
.label { font-size:9pt; letter-spacing:.75pt; font-weight:bold; text-transform:uppercase; color:var(--fade) }
h1,h2 { font-family:var(--serif); font-weight:400; letter-spacing:-.7pt; line-height:1.05 }
h1 { font-size:43pt; letter-spacing:-1.55pt; margin:0 0 9pt }
em { color:var(--rust) }
:lang(zh-Hant) em { font-style:normal }
:lang(zh-Hant) h1 { font-size:34pt; letter-spacing:-1pt;line-height:1.35 }
h2 {font-size:22pt}
:lang(zh-Hant) h2 { font-size:18pt;letter-spacing:.1pt;line-height:1.4 }
.decision { font-size:13.6pt; line-height:1.38; text-wrap:pretty }
.decision strong { color:var(--rust) }
:lang(zh-Hant) .decision {font-size:13.2pt;line-height:1.57}
figure { background:var(--ink); color:#fffaf1; padding:13pt 18pt 16pt; position:relative }
figure .label { color:#e6f3ed }
figure .bar strong { font-size:11pt;color:var(--sun) }
.axis { position:relative;height:87pt;margin-top:5pt }
.rail {position:absolute;left:1%;right:1%;top:43pt;border-top:1.3pt dashed #a6bebb}
.rail b { position:absolute;top:-1.9pt;border-top:2.6pt solid var(--sun) }
.stop { text-align:center;top:0;position:absolute;width:37%;transform:translateX(-50%) }
.stop b { display:block; font:400 22pt/35pt var(--serif);height:35pt;letter-spacing:-.4pt }
:lang(zh-Hant) .stop b {font-size:17pt}
.stop span { line-height:1.3; display:block;color:#e9f1eb; font-size:10.6pt }
.stop i { display:block;width:10pt;height:10pt;border:1.6pt solid white;border-radius:50%;margin:3.5pt auto 8pt }
.stop.test b,.stop.test span {color:var(--sun)}
.stop.test i {background:var(--sun);border:0;transform:rotate(45deg);border-radius:0}
.stop.last i { background:#b6ead5;border-color:#b6ead5 }
.stop.last b,.stop.last span { color:#b6ead5 }
.history .bar {margin-bottom:7pt}
ol {list-style:none}
li {border-top:.6pt solid #bbc9c2;display:grid;grid-template-columns:70pt auto;gap:5pt;padding:8pt 0}
li:last-of-type {padding-bottom:0}
li time {font-size:11pt;line-height:1.42;font-weight:bold;color:var(--fade)}
li:nth-last-child(2) time,li:nth-last-child(2) strong {color:var(--rust)}
li:last-of-type time,li:last-of-type strong,.decision b {color:#006452}
li p {text-wrap:pretty}
:lang(zh-Hant) li {padding-top:8pt; padding-bottom:8pt;line-height:1.55}
:lang(zh-Hant) li:last-of-type {padding-bottom:0}
.next {border-top:1.6pt solid var(--ink);padding:10pt 0 0}
.next h2 {margin-bottom:7pt}
.next p {display:grid;grid-template-columns:102pt auto;gap:3pt;line-height:1.34}
:lang(zh-Hant) .next p {grid-template-columns:74pt auto;line-height:1.55}
.next p+p {margin-top:6pt}
footer {padding-top:8pt;border-top:.75pt solid #8ea7a0; font-size:10pt; line-height:1.35}
a {color:#0b625b;text-underline-offset:2pt; font-weight:bold}
a+a {margin-left:15pt}
footer span {color:var(--fade)}
"""


def page(zh, data):
    dates, old, test, extension, target, backup, before, after, kept = data
    t = lambda en, tw: tw if zh else en
    def stamp(d):
        months = {1: "Jan", 2: "Feb", 12: "Dec"}
        return t(f"{d.day} {months[d.month]}", f"{d.month} 月 {d.day} 日").replace(" ", "\u00a0")
    late = (test - old).days
    distance = (extension - old).days
    # Position the three dates on a shared linear day scale.
    left, span = 14, 70
    middle = left + span * late / distance
    anchors = [
        (old, "first", left, t("Original deadline", "原核定期限")),
        (test, "test", middle, t("Planned test", "預定測試日")),
        (extension, "last", left + span, t("Extended deadline<br>Evidence restored", "展延期限<br>佐證已補齊")),
    ]
    stops = "".join(f'<div class="stop {cls}" style="left:{pos}%"><b>{stamp(d)}</b><i></i><span>{desc}</span></div>'
                    for d, cls, pos, desc in anchors)
    steps = [
        t("<strong>Wrong revision.</strong> The buyer approved process revision B. The partner proposed C. No record confirmed consent for C.",
          "<strong>版本不符。</strong>客戶同意的是 B 版製程，協力廠預計採用 C 版。現有紀錄無法確認客戶是否同意 C 版。"),
        t(f"<strong>Lower estimate.</strong> The upper cost estimate fell from NT${before}m to NT${after}m. The NT${before-after}m revision neither established savings nor secured consent.",
          f"<strong>估價下修。</strong>預估成本上限從新臺幣 {before/100:g} 億元降至 {after/100:g} 億元。下修的 {(before-after)*100:,} 萬元不代表實際節省，客戶同意的佐證仍然不足。"),
        t("<strong>Conditional choice.</strong> The buyer accepted C. Only the partner plan qualified. The simulated board chose it subject to a backup test slot.",
          "<strong>附條件選定。</strong>客戶同意 C 版後，只有協力方案符合條件。模擬董事會選定此方案，前提是確認備用測試時段。"),
        t(f"<strong>Budget on hold.</strong> Withdrawal of evidence for the {stamp(extension)} extension left its status unclear. It did not prove revocation. Only the deadline finding reopened. The other {kept}, including buyer consent, stood.",
          f"<strong>暫緩核准預算。</strong>展延至 {stamp(extension)} 的佐證遭撤回，無法據此認定展延已撤銷。僅測試期限需重審，包括客戶同意在內的其餘 {kept} 項判斷均不變。"),
        t(f"<strong>Partner budget approved.</strong> A replacement record confirmed the same {stamp(extension)} deadline. Only that finding changed. The other {kept} stood. Earlier reviews remain on file.",
          f"<strong>核准協力方案預算。</strong>補件確認展延至 {stamp(extension)}，僅期限這一項重新取得佐證。其餘 {kept} 項判斷不變，先前的審查紀錄仍可查閱。"),
    ]
    ledger = "".join(f'<li><time>{stamp(d)}</time><p>{text}</p></li>' for d, text in zip(dates, steps))
    title = t("What are you <em>really</em> signing?", "你簽下的，<em>究竟</em>是什麼？")
    summary = t(
        f"A packaging line in Taiwan has its budget <strong>on hold.</strong> A new record makes the partner line eligible again. The director <b>approves the budget for that line only.</b> The first qualified lot is due {stamp(target)} {target.year}.",
        f"臺灣封裝產線預算<strong>暫緩核准。</strong>一份補件讓協力方案重新符合條件。<br>決策者簽字<b>只核准協力方案的預算。</b>首批合格產品預定於 {target.year} 年 {stamp(target)} 交付。")
    return f"""
<article lang="{t('en','zh-Hant')}">
<header>
  <div class="brand"><div class="mark"><i></i><i></i><i></i></div>World Standards Engine</div>
  <div class="label">LINE-07　 /　 {t("Decision brief", "決策摘要")}　 /　 {stamp(dates[-1]) + " 2026" if not zh else "2026 年 " + stamp(dates[-1])}</div>
</header>
<section><h1>{title}</h1><p class="decision">{summary}</p></section>
<figure>
  <div class="bar"><span class="label">{t("Water recovery test", "水回收測試")}　 /　 2027</span>
    <strong>{t(f"Planned {late} days after the original deadline", f"比原期限晚 {late} 天")}</strong></div>
  <div class="axis"><div class="rail"><b style="left:{(left-1)/98*100}%;width:{(middle-left)/98*100}%"></b></div>{stops}</div>
</figure>
<section class="history">
  <div class="bar"><h2>{t("How the decision changed", "決策如何改變")}</h2>
    <span class="label">{t("December 2026", "2026 年 12 月")}</span></div>
  <ol>{ledger}</ol>
</section>
<section class="next">
  <h2>{t("What the signature leaves open", "簽字之後，還有哪些事要做？")}</h2>
  <p><strong>{t("Process lead", "製程主管")}</strong>
    <span>{t(f"Confirm the backup test slot by {stamp(backup)} {backup.year} and attach the receipt. The original condition still applies.", f"原有條件仍然有效。須於 {backup.year} 年 {stamp(backup)} 前確認備用測試時段，並附上憑據。")}</span></p>
  <p><strong>{t("Project director", "專案主管")}</strong>
    <span>{t("Return the replacement record to the board for review. Obtain separate authorization before releasing funds or starting work.", "將補件送回董事會審查。撥款或開工前，仍須另行取得授權。")}</span></p>
</section>
<footer>
  <span>{t("Fictional case. No authority to act.", "虛構案例，不具執行授權效力。")}</span>
  <div><a href="{FILM + t('', '?lang=zh-Hant')}">{t("Watch the film", "觀看短片")}</a>
    <a href="{TRUTH}">{t("First four reviews", "前四次審查")}</a>
    <a href="{RESTORE}">{t("Fifth review", "第五次審查")}</a></div>
</footer>
</article>"""


def build():
    data = facts()
    body = page(False, data) + page(True, data)
    html = f'<!doctype html><meta charset="utf-8"><title>What are you really signing? | World Standards Engine</title><style>{STYLE}</style>{body}'
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN") or shutil.which("chromium"))
        pdf = browser.new_page()
        pdf.context.set_offline(True)
        pdf.set_content(html)
        pdf.evaluate("document.fonts.ready")
        assert pdf.evaluate("Array.from(document.querySelectorAll('article')).every(el=>el.scrollHeight<=el.clientHeight+1)")
        result = pdf.pdf(prefer_css_page_size=True, print_background=True, tagged=True)
        browser.close()
    # Chromium includes the render time. Keep object offsets and length unchanged.
    result = re.sub(rb"/(CreationDate|ModDate) \(D:\d{14}", rb"/\1 (D:20261213000000", result)
    assert len(result) < 1_200_000 and len(re.findall(rb"/Type /Page\b", result)) == 2
    assert all(link.encode() in result for link in (FILM, TRUTH, RESTORE))
    return result


if __name__ == "__main__":
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "decision.pdf"
    data = build()
    output.write_bytes(data)
    print(output, len(data), sha256(data).hexdigest())
