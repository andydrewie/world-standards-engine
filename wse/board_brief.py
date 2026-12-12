"""Plain-text meeting notes from the exact assessed version."""
from .board_rules import FIELDS

WORDS = {
    "ready-within-assessed-scope": ["Ready within assessed scope","評估範圍內可行"],
    "blocked-under-assessed-rules": ["Blocked under assessed rules","依受評規定受阻"],
    "conditional":["Conditional","有條件"], "review-required":["Review required","待審查"],
    "satisfied":["Satisfied","已符合"],"not-applicable":["Outside trigger","未觸發"],
    "unresolved":["Unresolved","待釐清"],"blocked":["Blocked","受阻"],"condition-unmet":["Condition unmet","條件未達"],
    "speed":["Fewest days","天數最少"],"cost":["Lowest upper estimate","估計上限最低"],"open":["Open","未定"],
    "policy-required":["Choose time or cost","請選時間或成本"],"tied":["Break the tie with another objective","同分，請補充目標"],
    "missing-estimate":["Obtain comparable estimates","請補齊可比較的估計"],
    "no-eligible-alternative":["No eligible option","目前無可行方案"],
    "sole-fit":["Only option within filters","唯一符合篩選條件的方案"],"recommended":["Best fit","最符合目標"],
    "budget-unknown":["Need estimates or the matching assets fact","須確認估計或對應資產數據"],
    "outside-budget":["No option fully within limit","無方案完全符合預算上限"],
    "within":["Within limit","額度內"],"over":["Over limit","超額"],"crosses":["Range crosses limit","區間跨越上限"],
    "unused":["No limit","未設上限"],"approved":["Approved in simulation","模擬通過"],
    "declined":["Declined","否決"],"deferred":["Deferred","延後"],"before":["Before commitment","承諾前"],
    "after":["Follow-up","後續追蹤"],"done":["Done","已完成"],"fact":["Fact dispute","事實爭議"],
    "preference":["Preference","偏好"],"interpretation":["Interpretation","解釋"],"dissent":["Dissent","異議"],
    "question":["Question","提問"],"unknown":["Unknown","未知"],"yes":["Yes","是"],"no":["No","否"],
    "matched":["Matched","吻合"],"conflict":["Conflict","衝突"],"withdrawn":["Withdrawn","已撤回"],
    "missing":["Missing","缺件"],"wrong-entity":["Wrong entity","主體不符"],"wrong-site":["Wrong site","場址不符"],
    "wrong-period":["Wrong period","期間不符"],"wrong-scope":["Wrong scope","範圍不符"],
    "consistent":["Consistent totals","總計一致"],"timely":["Timely receipt","及時收件"],
    "entity":["Actor","主體"],"site":["Site","場址"],"date":["Action date","行動日期"],
    "jurisdiction":["Jurisdiction","管轄地"],"agency":["Environmental approval","環評主管機關核准"],
    "industry":["Industry authority approval","目的事業主管機關核准"],
    "noticeClause":["Customer agreement clause","客戶契約條款"],
    "writtenNotice":["Written customer notice","書面通知客戶"],
    "board":["Board assent","董事會同意"],"mandate":["Mandate","授權依據"],
    "delegate":["Delegate assent","受權人同意"]
}


def brief(doc, language="en"):
    i = int(language=="zh-Hant")
    def tr(en, zh):
        return (en, zh)[i]
    def val(x):
        if isinstance(x,list):
            return x[i]
        if x is None:
            return WORDS["unknown"][i]
        if type(x) is bool:
            return WORDS["yes" if x else "no"][i]
        return str(x)
    def word(x):
        return val(WORDS.get(x,x))
    def amt(x):
        return f"{x:,}" if x is not None else val(None)
    v=doc["versions"][-1]
    p,a=v["proposal"],v["assessment"]
    r,f=a["recommendation"],a["finance"]
    out=[tr("WORLD STANDARDS ENGINE   /   Meeting brief","WORLD STANDARDS ENGINE   /   決策摘要"),
         tr("Simulated records · No authorization to execute","模擬紀錄 · 未授權執行"),
         f'{p["id"]} · v{v["version"]} · {doc["head"]}', val(p["action"]),
         f'{val(a["organization"]["name"])} {p["entity"]} · {p["site"]} · {p["jurisdiction"]}',
         f'{tr("Action","行動")} {p["date"]} · {tr("Evidence through","證據截至")} {p["cutoff"]}',
         val(p["owner"])+" · "+val(p["route"]),val(p["objectives"]),val(a["scope"]),
         tr("Assume unchanged law from ","假設其後法規不變，基準日 ")+a["baseline"],
         "",tr("Options · estimated incremental outlay","方案 · 假設增額支出")+" TWD · "+p["priceDate"],
         " / ".join([word(r["preference"]),word(r["status"]),r["alternativeId"] or "—"])]
    if p["capBps"] is not None:
        out.append(f'{p["capBps"]} bp · {tr("FY25 group assets","2025 年合併資產")} · TWD {amt(f["capTWD"])} '+tr("limit","上限"))
        if f["assets"]:
            source=f["assets"]["provenance"]
            out.append(f'{amt(int(f["assets"]["value"]))} TWD · {source["accession"]} #{source["sourceFactId"]}')
    for k,label in zip(("days","low","high"),("Shortest","Lowest floor","Lowest ceiling") if not i else ("最快","最低下限","最低上限")):
        if k in r["sensitivity"]:
            out.append(label+" · "+", ".join(r["sensitivity"][k]))
    for o,row,submitted in zip(a["alternatives"],f["estimates"],p["options"],strict=True):
        out += ["",f'{o["id"]} / {val(o["label"])} · {word(o["status"])}',
                f'{val(row["days"])} {tr("days","天")} · {amt(row["low"])} – {amt(row["high"])} · {word(row["capFit"])}']
        if row.get("inconsistentDays"):
            days, milestone = submitted["days"], submitted["inputs"]["completion"]
            out.append(tr(f"Review the {days}-day estimate. It ends before the {milestone} milestone.",
                          f"請確認原估工期 {days} 天。此工期早於 {milestone} 的里程碑即告結束。"))
        for finding in o["findings"]:
            if finding["evaluation"] in ("not-applicable","satisfied"):
                continue
            data=[]
            for key,x in sorted(finding["observed"].items()):
                field=FIELDS[p["family"]].get(key)
                data.append((field[i+1] if field else word(key))+" "+(word(x) if key in ("consistent","timely") else val(x)))
            for s in finding["support"]:
                label = tr("Evidence","佐證") if s["key"] == finding["ruleId"] else word(s["key"])
                data.append(f'{label} {word(s["state"])} ({word(s["fit"])})')
            out.append(" • "+" · ".join([word(finding["evaluation"]),val(finding["title"]),*data]))
            out.append("   "+val(finding["owner"])+" → "+val(finding["next"])+" ["+", ".join(finding["authority"])+"]")
    out += ["",tr("Deferral remains open. Delay, losses, fines and savings unpriced.",
                  "仍可延後。延遲、損失、罰款及節省皆未估值。")]
    if v["reason"]:
        out += [tr("Revision","修訂")+" · "+v["reason"]]
        for c in v["changes"]:
            out.append(f'{c["option"]}/{c["ruleId"]} · {word(c["before"])} → {word(c["after"])}')
        out.append(str(v["unchangedFindings"])+tr(" findings unchanged"," 項未變"))
    out += ["",tr("Discussion · statements retained","討論 · 保留所有意見")]
    for c in doc["comments"]:
        out.append(f'v{c["version"]} {word(c["kind"])} · {c["target"]} · {c["author"]} — {c["text"]}')
    d=doc["decision"]
    if d:
        out += [f'v{d["version"]} {d["owner"]} · {word(d["state"])} · {d["option"]} — {d["rationale"]}']
        # Keep the human choice alongside the screen from its own version.
        at_vote=doc["versions"][d["version"]-1]["assessment"]
        chosen=next(o for o in at_vote["alternatives"] if o["id"]==d["option"])
        out.append(" · ".join([tr("Decision evidence through","決議時的證據截至"),d["knowledgeDate"],
                              d["option"],word(chosen["status"]),word(d["budgetFit"])]))
        out.append(" · ".join([tr("Model at decision","決議當時的模型建議"),
                              word(at_vote["recommendation"]["preference"]),
                              word(d["recommendationStatus"]),d["recommendedOption"] or "—"]))
    else:
        out.append(tr("No recorded choice","尚未記錄決定"))
    if doc["needsReview"]:
        out.append(tr("Requires a new review before reliance","採用前須重新審查"))
    for t in doc["tasks"]:
        task_state=tr("Open","待辦") if t["state"]=="open" else word(t["state"])
        out.append(f'v{t["version"]} {t["option"]} · {word(t["phase"])} · {t["owner"]} · {t["due"]} · {t["text"]} · {task_state} {t["ref"] or ""}')
    out += ["",tr("Instruments · verify before use","依據 · 使用前請核實")]
    for key,s in sorted(a["sources"].items()):
        out.append(f'[{key}] {s["locator"]} · {s["edition"]} · {s["url"]}')
    out.append(a["decisionId"])
    return "\n".join(line.rstrip() for line in out)+"\n"
