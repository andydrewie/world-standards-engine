"""One task index, rendered for loopback and Pages. No user data or policy logic."""

from html import escape
from pathlib import Path

BASE = "https://andydrewie.github.io/world-standards-engine/"
REPO = "https://github.com/andydrewie/world-standards-engine"
# Task, public destination if any, local destination if any, question, evidence.
TASKS = [
    ("supply", "", "chain.html",
     ("Can we change a qualified part?", "已認可的零件可以變更嗎？"),
     ("Order terms, site, current and proposed versions, dated tests and consent.",
      "訂單條款、廠區、原版與擬用版本，以及附日期的測試和同意書。")),
    ("buyer", None, "decision.html?profile=buyer",
     ("Can we stand behind an electricity claim?", "用電聲明有充分依據嗎？"),
     ("Buyer terms, production scope, eligible kWh and the bid assumptions.",
      "買方條款、生產範圍、合格用電度數及報價假設。")),
    ("equipment", None, "decision.html?profile=equipment",
     ("Can this equipment join the line?", "設備可以接入產線嗎？"),
     ("Site, exact build, isolation tests, integrity checks and a recovery record.",
      "廠區、確切版本、隔離測試、完整性檢查及復原紀錄。")),
    ("design", None, "decision.html?profile=design",
     ("Can we use this design input?", "可以使用這份設計資料嗎？"),
     ("Draft, recipient, origin and permission for each input, plus independent review.",
      "草稿、接收方、每份資料的來源與授權，以及獨立審查結果。")),
    ("milestone", None, "decision.html?profile=milestone",
     ("Can we rely on a later trial date?", "可以採用新的試運轉日期嗎？"),
     ("Governing terms, original deadline, effective approvals and a feasible schedule.",
      "適用條款、原期限、生效核准文件及可行時程。")),
    ("scope", "scope/", "index.html",
     ("Does the opinion cover our Scope 1 claim?", "查證意見涵蓋範疇一聲明嗎？"),
     ("Entity, period, sites, amount, intended use and the opinion with exact passages.",
      "法人、期間、廠址、數量、用途及查證意見的原文出處。")),
    ("board", "board/", None,
     ("What should the committee resolve?", "委員會應決議什麼？"),
     ("Proposal, alternatives, authority, supporting records and objections.",
      "提案、替代方案、權限、佐證及異議。")),
    ("prepare", "prepare/", None,
     ("Can we commit to production?", "可以承諾投產嗎？"),
     ("Staffing, capacity, financing, customer consent and water availability.",
      "人力、產能、資金、客戶同意及供水情形。")),
    ("portfolio", "portfolio/", None,
     ("Which requirements affect this activity?", "哪些要求會影響這項業務？"),
     ("Explore 40 Taiwan cases by company, activity and evidence date.",
      "依公司、業務及佐證日期探索臺灣的 40 個研究案例。")),
    ("replay", "replay/", None,
     ("What could we have known then?", "當時能掌握哪些資訊？"),
     ("Historical commitments, public information at the cutoff and later outcomes.",
      "過往承諾、截止日已公開的資訊及後續結果。")),
]


def localized(path, zh):
    return path + (("&" if "?" in path else "?") + "lang=zh-Hant" if zh else "")


def page(zh, local, revision):
    def t(en, tw):
        return tw if zh else en

    def row(task):
        key, public, fresh, question, inputs = task
        actions = []
        if public is not None and (not local or not fresh):
            href = localized((BASE if local else "../") + public, zh)
            label = t("Public example ↗", "公開案例 ↗") if local else t("Try example →", "試用案例 →")
            actions.append(f'<a class="example" href="{href}">{label}</a>')
        if fresh:
            path = localized(fresh, zh)
            if local:
                label = t("Open workspace →", "開啟工作區 →")
                actions.append(f'<a class="open" href="../{escape(path)}">{label}</a>')
            else:
                label = t("Use my inputs", "使用自己的資料")
                url = escape("http://127.0.0.1:8765/" + path)
                actions.append(f"""<details><summary>{label}</summary>
                <p>{t("After local setup, open", "完成本機設定後，開啟")}</p>
                <code>{url}</code><a href="#setup">{t("Setup instructions ↓", "設定步驟 ↓")}</a></details>""")
        return f"""<article id="{key}">
          <div><h3>{t(*question)}</h3><p>{t(*inputs)}</p></div>
          <div class="actions">{''.join(actions)}</div></article>"""

    title = t("What are you deciding?", "你想審查哪個決策？")
    lang = t("en", "zh-Hant")
    state = t("Local workspace", "本機工作區") if local else t("Public examples", "公開案例")
    intro = (t("Start with an example or review your own evidence. Save a copy before leaving the workspace.",
               "可先試用範例，或審查自己的佐證。離開工作區前請先儲存副本。") if local else
             t("Explore prepared results here. To evaluate your own records, run WSE on your computer.",
               "在此探索預先計算的結果。要審查自己的資料，請在本機執行 WSE。"))
    setup = "" if local else f"""<section id="setup" tabindex="-1">
       <h2>{t("Review your own records", "審查自己的資料")}</h2>
       <p>{t("With Git, Python 3.12, Bash and Elan installed, run these commands. The first run downloads dependencies.",
             "安裝 Git、Python 3.12、Bash 和 Elan 後執行下列指令。首次使用會下載相依套件。")}</p>
       <pre>git clone {REPO}.git
cd world-standards-engine
./scripts/review --decision</pre>
       <p>{t("Open the local task list and select a workspace.", "開啟本機清單並選擇工作區。")}</p>
       <code>http://127.0.0.1:8765/reviews/{t("", "zh-Hant.html")}</code>
       <p><a href="{REPO}/blob/{revision or 'main'}/docs/EXECUTIVE.md#{t('review-your-own-order','使用方式')}">{t('Detailed setup and agent guide', '詳細設定與代理操作說明')} ↗</a></p></section>"""
    return f"""<!doctype html>
<html lang="{lang}" data-mode="{'local' if local else 'prepared'}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer"><link rel="icon" href="../mark.svg">
<title>{title} · World Standards Engine</title><link rel="stylesheet" href="reviews.css"></head>
<body><header><a href="{localized('../chain.html' if local else '../', zh)}">World Standards Engine</a>
<a id="language" lang="{t('zh-Hant','en')}" href="{t('zh-Hant.html','./')}">{t('繁體中文','English')}</a></header>
<main><div class="hero"><b>{state}</b><h1>{title}</h1><p>{intro}</p>
{'' if local else '<a href="#setup">'+t('Set up locally ↓','本機設定 ↓')+'</a>'}</div>
<section><h2>{t("Review a change or a claim", "審查變更或聲明")}</h2>
<p>{t("Each workspace takes new inputs and includes a worked example.", "各工作區可新增資料，並提供範例。") if local else t("All six reviews accept new inputs locally. The order and Scope 1 examples also run here.", "六項審查都能在本機輸入資料。訂單與範疇一另有線上範例。")}</p>
{''.join(row(task) for task in TASKS if task[2])}</section>
<section><h2>{t("Explore other prepared decisions", "探索其他預先計算的決策")}</h2>
<p>{t("These public readers use existing examples only.", "以下公開頁面僅提供既有案例。")}</p>
{''.join(row(task) for task in TASKS if not task[2])}</section>{setup}
<footer>{t("A supported finding still needs an authorized decision.", "佐證充分，仍須由權責人員決定。")}</footer></main></body></html>""".encode()


def assets(local, revision):
    return {"reviews/index.html": page(False, local, revision),
            "reviews/zh-Hant.html": page(True, local, revision),
            "reviews/reviews.css": Path(__file__).with_name("ui").joinpath("reviews.css").read_bytes()}
