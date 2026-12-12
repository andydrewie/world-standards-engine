"""Director pre-read from a verified proposal history. Preserve meeting text verbatim."""
from .board_brief import WORDS
from .records import index_unique

LABELS = {
    **WORDS,
    "outside": ["Outside current capability", "超出評估能力"],
    "missing": ["Missing evidence", "缺少佐證"],
    "conflict": ["Conflicting evidence", "佐證衝突"],
}


def brief(doc, language="en"):
    if language not in ("en", "zh-Hant"):
        raise ValueError("Use en or zh-Hant")
    i = int(language == "zh-Hant")

    def tr(en, zh):
        return (en, zh)[i]

    def value(x):
        if x is None:
            return LABELS["unknown"][i]
        return x[i] if isinstance(x, list) else str(x)

    def label(key):
        return value(LABELS.get(key, key))

    def money(amount):
        return value(None) if amount is None else f"{amount:,}"

    def margin(days):
        if days is None:
            return value(None)
        if days == 0:
            return tr("On deadline", "當天交付")
        unit = tr("day" if abs(days) == 1 else "days", "天")
        direction = tr("to spare", "緩衝") if days > 0 else tr("late", "延遲")
        return tr(f"{abs(days)} {unit} {direction}", f"{direction} {abs(days)} {unit}")

    def position(f):
        return label(f["coverage"] if f["evaluation"] == "unresolved" else f["evaluation"])

    def issue_title(f):
        obs, key = f["observed"], f["ruleId"]
        if key in ("labor.day", "labor.month"):
            minutes = obs[key.split(".")[1]]
            if minutes is not None:
                if key == "labor.month":
                    return tr(f"Monthly overtime · {minutes:,} min in the ordinary regime",
                              f"一般制度下當月加班 {minutes:,} 分鐘")
                return tr(f"Peak day · {minutes:,} min", f"單日最長工時 {minutes:,} 分鐘")
        if key == "environment.deadline":
            return tr("Environmental milestone", "環評承諾期限")
        return value(f["title"])

    def objection(c):
        return f'v{c["version"]} · {c["author"]} · {label(c["kind"])} · {c["target"]} — {c["text"]}'

    v = doc["versions"][-1]
    p, a = v["proposal"], v["assessment"]
    r, finance = a["recommendation"], a["finance"]
    alts = a["alternatives"]
    prices = index_unique(finance["estimates"], "estimate")
    plans = index_unique(alts, "plan")
    issues = [(o, f) for o in alts for f in o["findings"]
              if f["evaluation"] not in ("satisfied", "not-applicable")]
    choice = doc["decision"]
    out = [
        tr("DIRECTOR BRIEF", "董事會前摘要") + f'   /   {p["id"]} · v{v["version"]} · {doc["asOf"]}',
        tr("Simulation only. No company participation or authority to act.",
           "僅供模擬。無企業參與，未授權執行。"),
        f'{value(a["organization"]["name"])} · {p["entity"]} · {p["site"]} · {p["jurisdiction"]}',
        "",
        tr("1   What commitment is requested?", "1   要決定哪項承諾？"),
        value(p["action"]), value(p["objectives"]),
        f'{value(p["owner"])} · {tr("Start", "開始")} {p["date"]} · {tr("Delivery due", "交期")} {p["target"]}',
        tr("Proposed route", "擬議核決路徑") + " · " + value(a["route"]["label"]),
        "",
        tr("2   Which plans qualify?", "2   哪些方案符合本次評估條件？") + tr("  Evidence through ", "  佐證截至 ") + p["cutoff"],
    ]
    for o in alts:
        out.append(f'  {value(o["label"])} [{o["id"]}] · {label(o["status"])}')
    preferred = r["alternativeId"]
    out.append(" · ".join([tr("Model preference", "模型建議"), label(r["preference"]), label(r["status"])]
                          + ([value(plans[preferred]["label"])] if preferred else [])))
    out += ["", tr("3   What changes in cost and timing?", "3   成本與時程有何差異？"),
            tr("One-time estimates in TWD", "新臺幣一次性支出估計") + " · " + finance["asOf"]]
    for o in alts:
        row = prices[o["id"]]
        amount = value(None) if row["low"] is None else f'{money(row["low"])}–{money(row["high"])}'
        timing = margin(o["slack"]) if o["finish"] else tr("Delivery date unknown", "交貨日未知")
        finish = f'{o["finish"]} · ' if o["finish"] else ""
        out.append(f'  {o["id"]} · {amount} · {finish}{timing}')
    out.append(tr("Delivery waits for both line readiness and water testing.",
                  "產線就緒且回收水系統完成測試後方能交貨。"))
    for unresolved, title in [
        (False, tr("4   What fails or still needs action?", "4   哪些條件未達或受阻？")),
        (True, tr("5   What remains uncertain or unassessed?", "5   哪些事項仍不確定或未評估？")),
    ]:
        lines = [f'  {o["id"]} · {position(f)} · {issue_title(f)}'
                 for o, f in issues if (f["evaluation"] == "unresolved") == unresolved]
        out += ["", title, *(lines or [tr("None in these checks.", "本次查核未發現。")])]
    out.append(tr("Verify the actual mandate, permits and customer terms independently.",
                  "實際授權、許可與客戶條款均須分別核實。"))
    out += ["", tr("6   What objections were raised?", "6   有哪些不同意見？")]
    challenges = doc["challenges"]
    if not challenges:
        out.append(tr("No challenge recorded.", "尚無質疑紀錄。"))
    else:
        first = next((c for c in challenges if c["kind"] == "dissent"), challenges[0])
        out.append(objection(first))
        if len(challenges) > 1:
            out.append(tr("See all comments in the record below.", "完整意見見後附紀錄。"))
    out += ["", tr("7   When should we reconsider?", "7   何時應重新審議？"),
            tr("Recheck changed terms, withdrawn support, a slipped delivery or spending above the high estimate.",
               "條款變動、佐證撤回、交貨延遲或支出超過估計上限時，應重新查核。")]
    if choice:
        out.append(tr("Conditional choice", "附條件決定") + f' · v{choice["version"]} · {choice["option"]}')
        out.append(f'{choice["owner"]} · {choice["due"]} · {choice["condition"]}')
    else:
        out.append(tr("No decision recorded.", "尚未記錄決定。"))
    if doc["needsReview"]:
        out.append(tr("Review required", "須重新審議") + "".join(" · " + k for k in doc["reopen"]))
    for obs in doc["observations"]:
        out.append(tr("Simulated delivery", "模擬交付") + f' · {obs["delivered"]} · {margin(-obs["vsTarget"])}')
        out.append(f'TWD {money(obs["spent"])} · {tr("vs high estimate", "與估計上限差額")} {obs["aboveHigh"]:+,}')
    out += ["", "━" * 36, tr("Supporting record", "佐證紀錄"),
            tr("Proposed route basis", "擬議路徑依據") + " · " + value(a["route"]["basis"])]
    out.append(value(a["route"]["prompt"]))
    if len(challenges) > 1:
        out.extend(objection(c) for c in challenges)
    for d in doc["resolutions"]:
        then = doc["versions"][d["version"]-1]["assessment"]
        out += ["", f'v{d["version"]} · {d["asOf"]} · {value(then["route"]["label"])}',
                value(then["route"]["basis"]),
                f'{label(d["state"])} · {d["option"]} — {d["text"]}',
                f'{d["owner"]} · {d["due"]} · {d["condition"]}']
        if d["openAtMeeting"]:
            out.append(tr("Open at meeting", "決議時尚未解決") + " · " + ", ".join(d["openAtMeeting"]))
        receipt = d["receipt"]
        if receipt:
            state = tr("Late receipt", "逾期收件") if receipt["late"] else tr("Receipt", "收件")
            out.append(f'{state} · {receipt["recorded"]} · {receipt["ref"]}')
        else:
            out.append(tr("Awaiting condition receipt.", "待取得條件履行紀錄。"))
        out += [d["decisionId"], tr("Record considered", "審議紀錄") + " · " + d["consideredHead"]]
    for obs in doc["observations"]:
        out.append(tr("Verify dates of process use and buyer acceptance. Delay alone does not establish misuse.",
                      "核對製程使用日期與客戶驗收。延遲本身無法證明違規使用。"))
        out.append(f'v{obs["version"]} · {obs["option"]} · {obs["recorded"]} · {obs["ref"]} · '
                   + tr("days vs plan", "與計畫日差") + f' {obs["vsPlan"]:+}')
    for version in doc["versions"][1:]:
        out.append(f'v{version["version"]} · {version["proposal"]["cutoff"]} · {version["reason"]}')
        old_count = len(doc["versions"][version["version"]-2]["proposal"]["records"])
        for record in version["proposal"]["records"][old_count:]:
            out.append(f'  {record["option"]}/{record["key"]} · {record["recorded"]} · '
                       f'{label(record["state"])} · {record["ref"]}')
        for change in version["changes"]:
            out.append(f'  {change["option"]}/{change["ruleId"]} · '
                       f'{label(change["before"])} → {label(change["after"])}')
        out.append(str(version["unchangedFindings"]) + tr(" findings unchanged", " 項判定未變"))

    out += ["", tr("Open issues and next actions", "未決事項與後續行動")]
    if not issues:
        out.append(tr("No open findings in this assessment.", "本次評估無未決判定。"))
    citations = set()
    for o, f in issues:
        sources = f["authority"]
        citations.update(sources)
        basis = ", ".join(sources) or tr("Exercise assumption", "演練假設")
        out += [f'{o["id"]}/{f["ruleId"]} · {position(f)} · {value(f["title"])} [{basis}]',
                f'  {value(f["owner"])} → {value(f["next"])}']
        for support in f["support"]:
            refs = [r["ref"] for r in support["records"]]
            states = dict.fromkeys([support["state"], support["fit"]])
            out.append("  " + " · ".join([support["key"], *map(label, states), *refs]))
    out += ["", tr("Scope and sources", "範圍與來源"),
            tr("Group assets cannot establish available funds. Verify entity funding separately.",
               "集團資產無法證明可用資金。法人資金須另行確認。")]
    if finance["capBps"] is not None:
        out.append(tr("Spending preference", "支出偏好") + f' · {finance["capBps"]} bp · TWD {money(finance["capTWD"])}')
        if finance["assets"]:
            src = finance["assets"]["provenance"]
            out.append(f'FY2025 · {src["accession"]} #{src["sourceFactId"]}')
    out.extend(value(a["scope"][family]).removeprefix("¹ ") for family in sorted(a["scope"]))
    for key in sorted(citations):
        source = a["sources"][key]
        out.append(f'[{key}] {source["locator"]} · {source["url"]}')
    out += [tr("Check the rules in force and the original records before reliance. Practitioner review pending.",
               "採用前請核對生效規定與原始紀錄。尚待專業人員審查。"),
            a["model"] + " · " + a["decisionId"], tr("History", "歷程") + " · " + doc["head"]]
    return "\n".join(out) + "\n"
