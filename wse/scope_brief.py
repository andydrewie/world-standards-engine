"""Bilingual, portable plain text. Native passages and reviewer wording remain verbatim."""

from .scope import LABELS, passage

STATES = {
    "match": ("Technical fit", "技術範圍吻合"),
    "mismatch": ("Mismatch", "不符"),
    "unknown": ("Unresolved", "待釐清"),
    "yes": ("Matches", "吻合"),
    "no": ("Mismatch", "不符"),
    "conflict": ("Conflicting readings", "解讀衝突"),
    "withdrawn": ("Withdrawn", "已撤回"),
    "unresolved": ("Reliance unresolved", "信賴權限未定"),
    "restricted": ("Use restricted", "使用受限"),
    "accepted": ("Accepted", "採用"),
    "corrected": ("Corrected", "已更正"),
    "rejected": ("Rejected", "不採用"),
}
FIELDS = {
    "issued": "出具日",
    "provider": "查證機構",
    "entity": "法人",
    "population": "母體",
    "metric": "指標",
    "amount": "數值",
    "unit": "單位",
    "period": "期間",
    "direct": "直接查證",
    "procedure": "查證程序",
    "criteria": "盤查準則",
    "level": "程度",
    "terms": "使用限制",
}


def write(version, lang):
    zh = lang == "zh-Hant"

    def tr(a, b):
        return b if zh else a

    def status(s):
        return STATES.get(s, (s, s))[zh]

    d, r = version["draft"], version["result"]
    t = d["target"]
    lines = [
        tr("Scope 1 evidence review", "範疇一證據審閱") + "  /  WSE  ·  " + str(version["n"]),
        tr("Declared label · registered key", "自填名稱與登記識別碼")
        + "  "
        + t["name"]
        + "  ·  "
        + t["scheme"]
        + "#"
        + t["identifier"],
        f"{t['metric']}  {t['amount']} {t['unit']}  ·  {t['start']} — {t['end']}",
        t["population"],
        tr("Requested level", "要求程度") + "  " + t["level"],
        tr("Reliance request", "擬信賴對象與用途") + "  " + t["party"] + "  ·  " + t["purpose"],
        tr("Prepared by", "編製者")
        + "  "
        + t["preparer"]
        + "  ·  "
        + tr("Evidence cutoff", "證據截止日")
        + "  "
        + t["cutoff"],
        d["reason"],
        "",
        tr("Findings by document", "各文件審閱結果"),
    ]
    for row, c in zip(r["candidates"], d["candidates"], strict=True):
        lines.append("  ·  ".join([row["id"], c["title"], status(row["technical"]), status(row["reliance"])]))
    lines.extend(
        [
            "",
            tr(
                "A technical match grants no permission to publish or rely. Obtain engagement terms, authorization and professional review. Authenticity, emissions accuracy, full ISO conformity and legal eligibility are outside scope.",
                "技術吻合不授予發布或信賴權限。請取得委任條款、授權與專業審查。文件真偽、排放量正確性、完整 ISO 符合性及法律資格不在此範圍。",
            ),
        ]
    )
    if r["changes"]:
        lines.extend(["", tr("Changes from previous revision", "相較前版的變化")])
        for ch in r["changes"]:
            f = ch["facet"]
            label = LABELS.get(f, ("New document", "新增文件") if f == "candidate" else ("Reliance", "信賴"))[
                zh
            ]
            lines.append(
                f"{ch['id']} · {label} · {status(ch['before'])} → {status(ch['after'])} · {ch['why'][zh]}"
            )
    for row, c in zip(r["candidates"], d["candidates"], strict=True):
        x = c["extraction"]
        lines.extend(
            [
                "",
                f"{c['id']}  {c['title']}  ·  {c['version']}",
                c["reference"],
                tr("Acquired / known by / withdrawn", "取得日 / 可知日 / 撤回日")
                + "  "
                + " / ".join(c[k] or "—" for k in ["acquired", "known", "withdrawn"]),
                f"{x['method']} · SHA-256 {x['sha256']}",
                tr("Text digest", "文字雜湊") + " " + x["textSha256"],
                tr(
                    "Retained text. Check the permitted original separately.",
                    "此處保留文字，原件須另行取得並核對。",
                ),
            ]
        )
        for f in row["facets"]:
            lines.append(
                f"{LABELS[f['id']][zh]} · {status(f['state'])}   {tr('requested', '要求')} {f['expected']}  /  {tr('observed', '觀察')} {f['observed'] or '—'}"
            )
            if f["state"] != "yes":
                lines.append("  " + f["why"][zh] + " " + f["next"][zh])
        lines.append(tr("Reviewed passages", "審閱段落"))
        for key in FIELDS:
            for q in c["fields"].get(key, []):
                lines.append(
                    f"  {FIELDS[key] if zh else key} · {status(q['status'])} · {q['value']}  {q['note']}"
                )
                if q["status"] in ("accepted", "corrected"):
                    lines.append(f"  p.{q['page']} L{q['line']}–{q['end']}  " + passage(x, q))
    lines.extend(
        [
            "",
            r["policy"] + " · ISO 14064-1:2018 / ISO 14064-3:2019",
            r["interpretation"],
            tr("Lean rule input", "Lean 規則輸入") + "  " + r["build"]["inputSha256"],
            tr("Lean binary", "Lean 執行檔") + "  " + r["build"]["binarySha256"],
            tr("Revision", "版本") + "  " + version["hash"],
        ]
    )
    return "\n".join(lines) + "\n"
