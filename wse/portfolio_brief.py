"""Reader-facing views of a decision record. Neither translation nor export evaluates policy."""
from .change_export import LABELS

TERMS = {**LABELS, "yes": ("Supported", "支持"), "no": ("Adverse", "不支持"),
         "conflict": ("Conflicting", "矛盾"), "unknown": ("Unknown", "未知")}
SIGNS = {"lt": "<", "le": "≤", "gt": ">", "ge": "≥", "eq": "="}


def brief(result, language):
    i = ("en", "zh-Hant").index(language)
    def t(en, zh):
        return (en, zh)[i]
    def label(code):
        return TERMS[code][i]
    case = result["case"]
    d, org = case["decision"], case["organization"]
    def term(key):
        return d[key][i]
    options = {a["id"]: a for a in result["alternatives"]}
    findings = {f["ruleId"]: f for f in options["proposal"]["findings"]}
    control = result["control"]
    ruling = findings["control"]
    lines = [
        "# " + term("title"), "",
        f'**{label(result["status"])}** · {org["nameZh"] if i else org["name"]} · TWSE {org["code"]} · {org["businessId"]}',
        "", t("Planned action", "行動日") + " " + result["actionDate"] + " · " +
        t("Evidence through", "資料截止") + " " + result["knowledgeDate"], "",
        t("Research simulation. No private approval or permission to act is established.",
          "研究模擬。未證實任何非公開核准或營運許可。"), "",
        "## " + t("Choices", "方案"), "",
        *[f'- **{label(options[key]["status"])}** · {term(key)}' for key in ("proposal", "fallback")], "",
        t("The fallback makes no commitment. No cost ranking or return forecast was supplied.",
          "備案不作承諾，未提供成本排序或投資報酬預測。"), "",
        "## " + t("Scope and decision basis", "範圍與判斷依據"), "",
        term("scope"), "", term("authority"), "", term("interpretation"), "",
        "**" + t("Assumptions", "假設") + "** · " + term("assumptions"), "",
        "## " + t("Public evidence and simulated comparisons", "公開資料與模擬比較"), "",
    ]
    for n, (s, f, ev) in enumerate(zip(d["screens"], case["observations"], result["tests"], strict=True), 1):
        key = f"public-{n}"
        triggered = s.get("mode") == "trigger"
        use = t("Control trigger", "控制啟動條件") if triggered else label(findings[key]["evaluation"])
        comparison = " ".join((ev["scaled"] or "?", SIGNS[s["op"]], s["threshold"]))
        lines += [f'### {s["label"][i]}', "", f'**{use}** · {label(ev["state"])} · {ev["fit"]}', "",
                  f'{f["period"]} · {f["boundaryZh"] if i else f["scope"]} · {f["field"]}', "",
                  f'{f["value"]} {f["unit"]} × {s.get("scale", "1")} · `{comparison}`', "", s["reason"][i], "",
                  f'[{f["source"]}]({f["url"]}) · {f["version"]} · {f["locator"]} · {f["asOf"]}', "",
                  f'SHA-256 `{f["sha256"]}`', ""]
    lines += ["## " + t("Simulated control evidence", "模擬控制證據"), "",
              f'**{label(ruling["evaluation"])}** · {term("control")}', "",
              f'{term("owner")} · {label(control["state"])} · {control["fit"]} · {ruling["reason"]}', "",
              t("Scenario change", "情境調整") + " · " + result["request"]["challenge"], "",
              t("If the record needs resolution", "若證據尚待釐清") + " · " + term("next"), "",
              "## " + t("Limits", "限制"), "", term("limit"), "",
              t("Unverified site, legal or professional requirements remain outside this review.",
                "未確認的廠區、法規及專業要求不在本次評估範圍內。"), "",
              "## " + t("Trace", "追溯資料"), "", d["id"] + " · " + result["mapping"],
              "", "`" + result["decisionId"] + "`", "",
              f'Lean SHA-256 `{result["execution"]["binarySha256"]}`', "",
              f'Input SHA-256 `{result["execution"]["inputSha256"]}`', "",
              t("Identity and selected public fields", "公司身分及部分公開欄位") +
              " · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)",
              ""]
    return "\n".join(lines)
