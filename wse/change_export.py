"""Portable ECO-17 brief and deterministic, processor-validated XBRL package."""

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

from adapters.xbrl import TAXONOMY_FILES
from .change_inputs import export_result
from .records import canonical


def xbrl_zip(result):
    """Keep the entry point, definition linkbase and validation receipt together."""
    buffer = BytesIO()
    with TemporaryDirectory() as directory, ZipFile(buffer, "w") as archive:
        report = Path(directory) / "assessment.json"
        receipt = export_result(result, report)
        for name in (report.name, *TAXONOMY_FILES, "validation.json"):
            data = canonical(receipt) + b"\n" if name == "validation.json" else (report.parent / name).read_bytes()
            entry = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data)
    return buffer.getvalue()


LABELS = {
    "ready-within-assessed-scope": ("Ready within scope", "評估範圍內可行"),
    "blocked-under-assessed-rules": ("Blocked", "受阻"),
    "conditional": ("Conditional", "有條件可行"),
    "review-required": ("Review required", "待複核"),
    "satisfied": ("Met", "符合"),
    "condition-unmet": ("Unmet", "待補"),
    "unresolved": ("Unresolved", "未釐清"),
    "blocked": ("Blocked", "受阻"),
    "not-applicable": ("Outside rule scope", "不適用"),
    "recommended": ("Lowest eligible cost", "合格方案中成本最低"),
    "no-eligible-alternative": ("No eligible plan", "無合格方案"),
    "tied": ("Lowest cost tied", "最低成本相同"),
    "insufficient-comparable-costs": ("Costs cannot be compared", "成本資料不足"),
}

OWNERS = {
    "Supplier": "供應商", "Plant EHS": "廠務環安衛", "Materials": "材料管理", "Quality": "品保",
    "Account lead": "客戶經理", "OT security": "營運技術資安", "Procurement": "採購",
}


def _evidence(record, zh):
    """Show the submitted artifact and its fit, including earlier or unusable claims."""
    key, data = record["id"], record["details"]
    name = {"estimate": "改善成本", "approval": "供應商核准", "controller": "控制器清單"}[key] if zh else record["label"]
    reasons = ", ".join(record["reasonCodes"])
    if not record["path"]:
        return [f"- {name} · `{reasons}`"]
    lines = [f"- {name} · {record['recordedAt']} · `{record['path']}` · `{record['sha256']}`"]
    if reasons:
        lines.append(f"  - `{reasons}`")
    if key == "controller":
        inventory = data["inventory"]
        expected = inventory["request"]
        firmware = inventory["matchedFirmware"] or {}
        hashes = [item["content"] for item in firmware.get("hashes", []) if item["alg"] == "SHA-256"]
        lines += [
            f"  - {expected['productRef']} · {expected['productRevision']} · {expected['firmwareVersion']}",
            f"  - {'參照' if zh else 'Reference'} `{data['reference']['path']}` · SHA-256 `{expected['firmwareSha256']}`",
            f"  - {'清單聲明' if zh else 'Reported SHA-256'} " + " ".join(f"`{item}`" for item in hashes or ["—"]),
        ]
    elif key == "approval":
        ids = ", ".join(f"{claim['factId']}={claim['value']}" for claim in data["assertions"]
                        if claim["factId"] in data["matchedFactIds"]) or "—"
        lines.append(f"  - SupplierApprovalPresent · {data['revision']} · {'相符事實' if zh else 'Matched facts'} `{ids}`")
    else:
        fact = data["assertion"]
        lines.append(f"  - RemediationCostEstimate · `{fact['factId']}` · {fact['period']} · TWD {fact['value']}")
        lines.append(f"  - `{data['scope']['path']}` · {data['validation']['processor']['name']} "
                     f"{data['validation']['processor']['version']} · `{data['validation']['profile']}`")
    return lines


def _twd(minor_units):
    units, remainder = divmod(minor_units, 100)
    return f"NT${units:,}" + (f".{remainder:02d}" if remainder else "")


def brief(result, lang="en"):
    if lang not in ("en", "zh-Hant"):
        raise ValueError("Unsupported brief language")
    zh = lang == "zh-Hant"

    def tr(en, hant):
        return hant if zh else en

    def status(key):
        return LABELS.get(key, (key, key))[zh]

    request, options, recommendation = result["request"], result["options"], result["recommendation"]
    provenance = result["provenance"]
    rules, readings = provenance["rules"], provenance["interpretations"]
    names = {key: option[tr("label", "zh")] for key, option in options.items()}
    proposed = result["proposedAlternativeId"]
    # Always show the requested plan first, independent of parser key order.
    alternatives = sorted(result["alternatives"], key=lambda alt: (alt["id"] == proposed, alt["id"]), reverse=True)
    preferred = recommendation["alternativeId"]
    choice = f" · {names[preferred]}" if preferred else ""
    scope = tr("Whole site", "全廠") if request["scope"] == "site" else tr("Pilot checks", "試驗線指定查核")
    lines = [
        f"# ECO-17 · {request['company'].upper()} · {tr('Process chemical decision', '製程化學品變更決策')}",
        "",
        f"**{names[proposed]} · {status(result['status'])}**",
        "",
        f"{scope} · {result['facility']} · {tr('Trial date', '試驗日期')} {result['actionDate']} · "
        f"{tr('Evidence through', '資料截止')} {result['knowledgeDate']}",
        "",
        tr("This fictional Taiwan trial uses public descriptions of buyer practices. The result gives no authority to operate.",
           "本案為臺灣試驗線假設情境，參考買方公開資料。此結果不構成任何操作授權。"),
        "",
        f"## {status(recommendation['status'])}{choice}",
        "",
        tr("| Plan | Supplier and lot | Lead days | Result | Eligible | Estimate | Premium | Total |",
           "| 方案 | 供應商與批次 | 交期天數 | 結果 | 合格 | 改善估計 | 加價 | 合計 |"),
        "| --- | --- | ---: | --- | --- | ---: | ---: | ---: |",
    ]
    for alternative in alternatives:
        key = alternative["id"]
        option = options[key]
        eligible = tr("Yes", "是") if key in recommendation["eligibleIds"] else tr("No", "否")
        amounts = {cost["id"]: _twd(cost["minorUnits"]) for cost in option["costs"]}
        lines.append(f"| {names[key]} | {option['supplier']} · {option['lot']} | {option['leadDays']} "
                     f"| {status(alternative['status'])} | {eligible} | {amounts['estimate']} "
                     f"| {amounts['premium']} | NT${option['costTwd']:,} |")
    cost = options[proposed]["costs"][0]
    lines += [
        "",
        f"{tr('Pricing date', '估價日')} {cost['priceDate']} · {tr('Horizon', '估算截止')} {cost['horizon']}",
        "",
        tr(f"Stock covers {request['days']} days. Only eligible plans enter the cost comparison. "
           "Totals cover the first month of estimated remediation plus any R2 premium. "
           "These scenario estimates lack calibration and exclude interruption losses.",
           f"庫存可支應 {request['days']} 天。僅合格方案參與成本比較。總額含首月改善成本估計，"
           "R2 另計加價。情境估算未經校準，未計停工損失。"),
        "",
        tr("## Before committing", "## 決策前待辦事項"),
        "",
    ]
    if result["coverageGaps"]:
        lines.append(tr("The requested scope has material gaps. Resolve the open areas below before release.",
                        "要求的評估範圍仍有重大缺口，放行前須釐清下列未涵蓋事項。"))
    for alternative in alternatives:
        for finding in alternative["findings"]:
            if finding["evaluation"] in ("satisfied", "not-applicable"):
                continue
            rule = rules[finding["ruleId"]]
            owner = OWNERS.get(rule["owner"], rule["owner"]) if zh else rule["owner"]
            lines.append(f"- **{names[alternative['id']]} · {rule[tr('title', 'titleZh')]} · "
                         f"{status(finding['evaluation'])}** · {owner} · {rule[tr('next', 'nextZh')]} "
                         f"(`{finding['reason']}`)")
    lines += [
        "",
        tr("Verify the signed terms, actual formulation, site evidence and professional review before operational use.",
           "實際採用前，請核對簽署條款、實際配方與現場證據，並完成專業審查。"),
        "",
        tr("## Findings and interpretations", "## 查核結果與判讀"),
        "",
    ]
    observed = {alt["id"]: {row["ruleId"]: row for row in alt["findings"]} for alt in alternatives}
    lines += [
        "| " + " | ".join([tr("Rule", "規則"), *(names[key] for key in observed), tr("Reading", "判讀")]) + " |",
        "|" + " --- |" * (len(observed) + 2),
    ]
    for key, finding in observed[proposed].items():
        cells = [status(rows[key]["evaluation"]) for rows in observed.values()]
        title = rules[key][tr("title", "titleZh")]
        lines.append(f"| {title} · `{key}` | " + " | ".join(cells) + f" | `{finding['interpretationId']}` |")
    lines.append("")
    for key in sorted({row["interpretationId"] for row in observed[proposed].values()}):
        reading = readings[key]
        locator = reading.get("locator") or " · ".join(reading.get("articles", []))
        links = []
        for ref in reading["sourceRefs"]:
            source = provenance["sources"][ref["sourceId"]]
            url = source["url"]
            links.append(f"[{source['id']} @ {source['version']}]({url})" if url.startswith("https://")
                         else f"`{url}` · `cases/change/terms.json`")
        lines += [f"- **`{key}`** · {reading['version']} · {reading[tr('proposition', 'propositionZh')]}",
                  "  - " + " · ".join(filter(None, [locator, *links]))]
    lines += [
        "",
        tr("## Assumptions", "## 前提"),
        "",
        *("- " + item for item in result[tr("assumptions", "assumptionsZh")]),
        "",
        tr("## Open areas", "## 未涵蓋事項"),
        "",
        *("- " + item for item in result[tr("omissions", "omissionsZh")]),
        "",
        tr("## Evidence and replay", "## 證據與重現"),
        "",
        f"`{result['decisionId']}` · `{result['reportingEntity']['identifier']}` · `cases/change/pilot.json`",
        "",
        "```json", canonical(request).decode(), "```",
    ]
    for key in observed:
        option = options[key]
        lines += ["", f"### {names[key]} · {option['lot']}", ""]
        for field in ("sheet", "consent", "firmware"):
            events = option["history"].get(field, [])
            timeline = " → ".join(f"{event['recorded']} `{event['value']}`" for event in events)
            value = timeline or f"`{option['selected'][field]}`"
            lines.append(f"- `{field}` · {value}")
        for record in option["evidence"]:
            lines.extend(_evidence(record, zh))
    lines += [
        "",
        tr("### Facts sent to Lean", "### 傳入 Lean 的事實"),
        "",
        "| " + " | ".join([tr("Fact", "事實"), *(names[key] for key in observed)]) + " |",
        "|" + " --- |" * (len(observed) + 1),
    ]
    for fact in sorted({key for rule in rules.values() for key in rule["factKeys"]}):
        values = [options[key]["facts"].get(fact, "unknown") for key in observed]
        lines.append(f"| `{fact}` | " + " | ".join(values) + " |")
    execution = provenance["execution"]
    lines += [
        "",
        tr("## Verification boundary", "## 驗證界限"),
        "",
        tr("Lean checks eligibility and exclusion of unsettled requirements under declared premises. "
           "Professionals must assess the interpretation, source currency, and accuracy of inputs. "
           "The proofs do not authenticate records, validate mappings or establish plant safety.",
           "Lean 依模型前提檢查合格條件及未決要求對資格的影響。判讀、來源時效與輸入正確性仍需專業查核。"
           "證明無法確認紀錄真偽、資料轉換正確性或工廠安全。"),
        "",
        "- `research/enterprise/safety.json` · `research/enterprise/buyers.json` · `cases/change/terms.json`",
        "- `cases/change/rules.json` · `wse/change_inputs.py` · `engine/Wse/ChangeTargets.lean`",
        f"- Lean SHA-256 · `{execution['binarySha256']}`",
        f"- {tr('Evaluator input', '評估輸入')} SHA-256 · `{execution['inputSha256']}`",
        *("- `" + proof + "`" for proof in provenance["proofs"]),
        "",
    ]
    return "\n".join(lines)
