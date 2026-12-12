# Would the brief have changed the delivery promise?
# 這份簡報會改變交期承諾嗎？

**Fictional rehearsal · 虛構演練**

A factory can restore every promised date or hold two unconfirmed orders for review. A different recommendation is worth investigating. Whether it would have changed a loss remains unknown. No issuer or sponsor participated.

工廠可選擇全面恢復交期承諾，或暫緩承諾兩筆尚未確認的訂單。建議不同，值得追查原因。是否能減少損失仍屬未知。本例沒有企業或贊助方參與。

Run the example and tests offline from the repository root. The demo reads both files, so use separate commands for a blinded comparison.

請在專案根目錄離線執行。示範會讀取兩份資料，盲測請分兩步進行。

```sh
python -m research.replay.trial.run demo
python -m unittest discover -s research/replay/trial
```

| R17 · same quarter, TWD 同一季，新臺幣 | Record 紀錄 |
| --- | --- |
| [Initial packet](initial.txt) · [事前假設](plan.json) | 100,000 exposure, 5–20% incremental prevention beyond existing controls, 12,000 added cost. 風險金額 100,000 元，在既有管控之外假設額外避免 5% 至 20%，新增成本 12,000 元。 |
| WSE scenario · 情境試算 | Net −7,000 to +8,000. Break-even 12% (3/25). 淨效益介於負 7,000 元至正 8,000 元，損益兩平需額外避免 12%。 |
| [Later packet](later.txt) · [揭盲後](outcome.json) | 80,000 charges on the one observed path. The other outcome is unknown. 單一路徑產生 80,000 元費用，另一方案的結果未知。 |

The difference of 20,000 between assumed exposure and observed charges leaves **savings unknown**. The tool calls [WSE economics](../../../wse/retrospective.py) on the frozen assumptions only. `wseSavings` remains null.

情境風險金額與事後費用之差不能算成節省。試算只使用封存的假設，WSE 可歸因的節省金額維持未知。

## Run a paired retrospective · 配對回測

1. **Prepare · 準備。** Follow the [existing review protocol](../../commitment/pilot/README.md). Obtain authorization and work outside this repository in an approved private directory. Use opaque IDs. A custodian withholds the outcome and gives both teams the same cutoff packet. Record existing controls, action IDs, sponsor, permission and the rationale for the range. Include incremental review and implementation costs. Use whole currency units, decimal shares as strings and null for unknown amounts.

   先取得授權，在專案外的核准私密環境操作。只用代碼。保管人封存結果，兩組取得同一截止日的資料。記下既有管控、行動、負責人、授權、區間依據及額外審查與執行成本。金額用整數，比例用小數字串，未知填 null。
2. **Freeze · 封存。** The plan's `cutoff` and `horizon` are historical. The exercise takes place later. Record actual UTC study times separately. Keep the printed digest with an independent reviewer before disclosing the outcome.

   截止日與觀察期末屬歷史日期，另記回測的實際 UTC 時間。揭盲前先由獨立審查人保存輸出的摘要值。
3. **Reveal · 揭盲。** Check the packet SHA-256 values against the original files and use the same case, period and currency. Record the action, observed loss, dissent or gaps and optional follow-up. A second proposal needs a distinct ID and independent confirmation. Retain incomplete and withdrawn cases.

   核對檔案 SHA-256、案件、期間與幣別。記錄實際行動、損失、異議或缺口及後續追蹤。第二案須另有代碼並獨立查證。保留未完成及撤回的案件。

Separate commands with synthetic inputs · 使用虛構資料分步執行

```sh
study="$(mktemp -d)"
mark=$(python -m research.replay.trial.run freeze research/replay/trial/plan.json "$study/before.json")
printf '%s\n' "$mark"
python -m research.replay.trial.run reveal "$study/before.json" research/replay/trial/outcome.json "$study/after.json" --expect "$mark"
```

Outputs use new files only. Each comparison checks the independently retained hash of the canonical frozen record. Corrections need a new record and a documented reason. A hash cannot authenticate permission, establish when a packet was actually seen, enforce blinding, prove adoption or authorize action.

只建立新檔並檢查事前紀錄的摘要值。更正須另存並註明原因。摘要值無法證實授權、閱卷時間、盲測執行或企業採用，也不能核准行動。
