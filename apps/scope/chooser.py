"""One task index, rendered for loopback and Pages. No user data or policy logic."""

from html import escape
from pathlib import Path

BASE = "https://andydrewie.github.io/world-standards-engine/"
REPO = "https://github.com/andydrewie/world-standards-engine"
# Task, public destination if any, local destination if any, question, evidence.
TASKS = [
    ("supply", "?example=refused#executive", "chain.html",
     ("Can the factory switch adhesives on this order?", "這張訂單能改用另一款黏著劑嗎？"),
     ("Compare the tested revision with the one the buyer actually approved.",
      "比對測試通過的版本和客戶實際核准的版本。")),
    ("buyer", None, "decision.html?profile=buyer",
     ("Can we defend the clean power claim in our bid?", "投標時提出的潔淨用電聲明有憑據嗎？"),
     ("Compare eligible kWh with the buyer’s terms and the production covered by the bid.",
      "依買方條款與投標涵蓋的生產範圍，核對可計入的用電度數。")),
    ("equipment", None, "decision.html?profile=equipment",
     ("Can this equipment join the line?", "設備可以接入產線嗎？"),
     ("Match the exact build and site to isolation tests, integrity checks and a recovery record.",
      "確認隔離測試、完整性檢查與復原紀錄涵蓋該廠區及確切版本。")),
    ("design", None, "decision.html?profile=design",
     ("Can we use this design input?", "可以使用這份設計資料嗎？"),
     ("Trace each input to its source. Check permissions for the draft and recipient, then look for independent review.",
      "追溯每份資料的來源，確認授權涵蓋草稿與接收方，再查核獨立審查結果。")),
    ("milestone", None, "decision.html?profile=milestone",
     ("Can the trial move past the deadline?", "試運轉能延到原期限之後嗎？"),
     ("Check who approved the extension, when it took effect and whether the schedule fits.",
      "查明誰核准展延、何時生效，以及新時程能否趕上。")),
    ("scope", "scope/", "index.html",
     ("Does the opinion cover our Scope 1 claim?", "查證意見涵蓋範疇一聲明嗎？"),
     ("Check the tonnes, sites, entity and period against the opinion. Review the intended use separately.",
      "依查證意見核對排放量、廠址、法人與期間，再另行審查預定用途。")),
    ("board", "board/", None,
     ("Would the decision stand if evidence were withdrawn?", "佐證撤回後，原決議還成立嗎？"),
     ("Compare plans, inspect the conditions and see why a decision returns for review.",
      "比較方案與附帶條件，追查決議為何需要重新審議。")),
    ("prepare", "prepare/", None,
     ("Can we promise the first delivery date?", "首批交貨日能承諾嗎？"),
     ("Weigh three production schedules against shift limits, buyer consent and a water test.",
      "比較三種投產時程，核對工時限制、客戶同意與回收水測試。")),
    ("portfolio", "portfolio/", None,
     ("What if the evidence covers a different scope or year?", "若佐證的範圍或年度不符，結論會改變嗎？"),
     ("Test a change or withdrawal in 40 simulated decisions across 20 Taiwanese companies.",
      "以臺灣 20 家公司的公開資料模擬 40 項決策，試看佐證變動或撤回的影響。")),
    ("replay", "replay/", None,
     ("What would we have decided then?", "只看當時的資料，我們會怎麼決定？"),
     ("Decide using only the public record at the time. Then see what changed.",
      "依當時已公開的佐證選擇方案，再查看後續紀錄。")),
]


def localized(path, zh):
    base, mark, fragment = path.partition("#")
    if zh:
        base += ("&" if "?" in base else "?") + "lang=zh-Hant"
    return base + mark + fragment


def cases(zh, local, reader):
    """Keep the hosted examples separate from the local private workspaces."""
    base = "../" if reader else BASE
    def t(en, tw):
        return tw if zh else en
    questions = [
        ("advance/", "Payment history", "付款紀錄", "Which checks reopen when the payee changes?", "收款人變更後，哪些項目要重查？"),
        ("match/?case=lot", "Quality", "品質管理", "Does the certificate cover lot L-42, revision C?", "檢驗證明涵蓋 L-42 批次的 C 版零件嗎？"),
        ("match/?case=purpose", "Data use", "資料授權範圍", "May a support vendor reuse data for AI training?", "客服委外的授權包含模型訓練嗎？"),
        ("match/?case=pool", "Liquidity", "資金運用", "Can the subsidiary draw on the group’s cash?", "子公司能動用集團的資金嗎？"),
        ("capacity/", "Capital", "產能投資", "Reserve the line or start with a pilot?", "先訂整條產線，還是先小額試產？"),
        ("diligence/?case=bond", "Credit", "授信", "Can the issuer actually draw the cash?", "發行人能動用這筆額度嗎？"),
        ("diligence/?case=acquisition", "Acquisitions", "併購", "Can a major customer leave after a sale?", "易主後，重要客戶能否解約？"),
        ("?example=refused", "Purchasing", "採購", "RFQ 21 · What if the buyer refuses A2 after it passes testing?", "RFQ 21 的 A2 測試合格，買方卻拒絕換料，怎麼辦？"),
        ("scope/", "Assurance", "查證", "Does the opinion include the new site?", "查證意見涵蓋新廠區嗎？"),
        ("receipt/", "Audit", "稽核", "Did the correction arrive before the meeting?", "開會前收到更正通知了嗎？"),
        ("community/", "Community grants", "社區補助", "Which proposals can the panel review?", "哪些社區提案可以送交評審？"),
        ("trial/", "Operations", "營運", "Would a checklist take less work?", "沿用現有清單會更省工嗎？"),
    ]
    if reader and not local:
        questions.insert(0, ("treasury/", "Supplier advance", "供應商預付款",
                             "The supplier named a new payee. Why is the advance on hold?",
                             "供應商指定了新收款人，為何要暫緩預付？"))
    rows = []
    for path, en, tw, question, translated in questions:
        # The static treasury reader has one document per language. The
        # loopback editor at the same path uses a language query instead.
        url = base + path + t("", "zh-Hant.html") if path == "treasury/" else localized(base + path, zh)
        if path == "?example=refused":
            url += "#executive"
        label = t(en, tw)
        featured = ' id="supplier-review"' if path == "treasury/" else ""
        rows.append(f'<div class="choice"{featured}><a href="{escape(url)}"><small>{label}</small>'
                    f'<span>{t(question, translated)}</span></a></div>')
    title = t("Explore public examples ↗", "查看公開範例 ↗") if local else t("Compare the evidence", "比對佐證")
    caption = t("Try a fictional case without installing software or uploading files.", "以下是模擬案例，無須安裝或上傳檔案。")
    share = "" if local else '<script defer src="questions.js"></script>'
    return f"""<section><h2 id="choose-title">{title}</h2><p>{caption}</p>
      <nav class="cases" aria-labelledby="choose-title">{"".join(rows)}</nav>
      {share}</section>"""


def page(zh, local, revision, *, reader=False):
    def t(en, tw):
        return tw if zh else en

    def row(task):
        key, public, fresh, question, inputs = task
        actions = []
        if public is not None and (not local or not fresh):
            href = localized((BASE if local else "../") + public, zh)
            label = t("Public example ↗", "公開案例 ↗") if local else t("Open example →", "查看案例 →")
            if key == "supply":
                label = t("Compare buyer replies →", "比較買方回覆 →")
            actions.append(f'<a class="example" href="{escape(href)}" aria-label="{t(*question)} · {label}">{label}</a>')
        if fresh:
            path = localized(fresh, zh)
            if local:
                label = t("Open workspace →", "開啟工作區 →")
                actions.append(f'<a class="open" href="../{escape(path)}">{label}</a>')
            else:
                label = t("Use my records", "使用我的資料")
                url = escape("http://127.0.0.1:8765/" + path)
                actions.append(f"""<details><summary>{label}</summary>
                <p>{t("After local setup, open", "完成本機設定後，開啟")}</p>
                <code>{url}</code><a href="#setup">{t("Setup instructions ↓", "設定步驟 ↓")}</a></details>""")
        return f"""<article id="{key}">
          <div><h3>{t(*question)}</h3><p>{t(*inputs)}</p></div>
          <div class="actions">{''.join(actions)}</div></article>"""

    title = t("What do you need to decide?", "你要做哪一項決定？")
    lang = t("en", "zh-Hant")
    state = t("Local workspace", "本機工作區") if local else t("Decision reviews", "決策審查")
    intro = (t("Start with an example or review your own evidence. Save a copy before leaving the workspace.",
               "可先試用範例，或審查自己的佐證。離開工作區前請先儲存副本。") if local else
             t("Change one fact and see which approval still holds. You can try a handoff here or review private records on your own computer.",
               "改變一項事實，看看哪些核准依然有效。可先在此演練交接，再於本機審查自己的資料。"))
    trial = localized(("../" if reader else BASE) + "trial/", zh)
    atlas = (f'<a id="visual-atlas" href="../atlas/{t("", "zh-Hant.html")}">'
             f'{t("Visual Atlas →", "圖解導覽 →")}</a>') if reader else ""
    start = "" if local else f"""<div class="start">
        <a href="{trial}">{t('Try one handoff →', '演練一次交接 →')}</a>
        {atlas}
        <a href="#setup">{t('Set up locally ↓','本機設定 ↓')}</a>
        <a href="{REPO}/blob/main/docs/REPLAY-CONTRACT.md">{t('API retry example →','API 重送範例 →')}</a></div>"""
    if local:
        treasury = localized("../treasury/", zh)
        start = f'<div class="start"><a id="supplier-review" href="{treasury}">{t("Review a changed payee →", "審查收款人變更 →")}</a></div>'
    setup = "" if local else f"""<section id="setup" tabindex="-1">
       <h2>{t("Review your own records", "審查自己的資料")}</h2>
       <p>{t("With Git, Python 3.12, Bash and Elan installed, run these commands. The first run downloads dependencies.",
             "安裝 Git、Python 3.12、Bash 和 Elan 後執行下列指令。首次使用會下載相依套件。")}</p>
       <pre>git clone {REPO}.git
cd world-standards-engine
./scripts/review --decision</pre>
       <p>{t("Open the local task list and select a workspace.", "開啟本機清單並選擇工作區。")}</p>
       <code>http://127.0.0.1:8765/reviews/{t("", "zh-Hant.html")}</code>
       <p><a href="{REPO}/blob/{revision or 'main'}/docs/EXECUTIVE.md#{t('review-your-own-order','使用方式')}">{t('Order setup and agent guide', '訂單設定與代理操作說明')} ↗</a></p>
       <p><a href="{REPO}/blob/main/docs/ROUTE.md">{t("Run the local decision API", "執行本機決策 API")} ↗</a></p></section>"""
    playback = "../" if reader else BASE
    films = "" if local else (
        f'<div class="films"><a href="{localized(playback + "before/twin-pinions.html", zh)}">{t("Before You Say Yes · 59 s", "在你答應之前・59 秒")}</a>'
        f'<a href="{localized(playback + "film/", zh)}">{t("One Change", "一次變更")}</a></div>')
    return f"""<!doctype html>
<html lang="{lang}" data-mode="{'local' if local else 'prepared'}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer"><link rel="icon" href="../mark.svg">
<title>{title} · World Standards Engine</title><link rel="stylesheet" href="reviews.css"></head>
<body><header><a href="{localized('../chain.html' if local else '../', zh)}">World Standards Engine</a>
<a id="language" lang="{t('zh-Hant','en')}" href="{t('zh-Hant.html','./')}">{t('繁體中文','English')}</a></header>
<main><div class="hero"><b>{state}</b><h1>{title}</h1><p>{intro}</p>
{start}</div>
{cases(zh, local, reader)}
<section><h2>{t("Review a change or a claim", "審查變更或聲明")}</h2>
<p>{t("Each workspace takes new inputs and includes a worked example.", "各工作區可新增資料，並提供範例。") if local else t("These reviews accept new inputs locally. The order and Scope 1 examples also run here.", "以下審查可在本機輸入資料。訂單與範疇一另有線上範例。")}</p>
{''.join(row(task) for task in TASKS if task[2])}</section>
<section><h2>{t("Revisit a decision", "回頭檢視決策")}</h2>
<p>{t("Follow the record across dates to see why a decision reopened.", "透過以下預先評估的案例，檢視佐證變動後原決策是否仍然成立。")}</p>
{''.join(row(task) for task in TASKS if not task[2])}</section>{setup}{films}
<footer>{t("The evidence informs the decision. The person with authority makes it.", "佐證是決策依據。最後仍由權責人員決定。")}</footer></main></body></html>""".encode()


def assets(local, revision, *, reader=False):
    ui = Path(__file__).with_name("ui")
    files = {"reviews/index.html": page(False, local, revision, reader=reader),
             "reviews/zh-Hant.html": page(True, local, revision, reader=reader),
             "reviews/reviews.css": (ui / "reviews.css").read_bytes()}
    if not local:
        files["reviews/questions.js"] = (ui / "questions.js").read_bytes()
    return files
