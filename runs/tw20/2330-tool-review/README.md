# 2330-tool-review

[Decision file](../../../cases/tw20/issuers/2330.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | review-required | unresolved |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2330-tool-review", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Can an inspection tool leave the safety review queue?

**Review required** · TSMC · TWSE 2330 · 22099131

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Close T9 safety review for handover
- **Ready within scope** · Keep T9 in document review with no handover

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

TSMC equipment review program and a hypothetical inspection tool T9 in Taiwan. The historic counts are program totals, with no site allocation.

A simulated tool office requires independent safety countersignature when annual reviews exceed its single-team capacity. Only a workload release is in scope.

The report counts 175 evaluations and 136 clearances. Evaluations drive review capacity. The difference gives neither a rejection count nor evidence about T9.

**Assumptions** · One team can review 150 tools in this exercise. A 140-place transfer register must accommodate the prior cleared population before the next intake.

## Public evidence and simulated comparisons

### Annual evaluations exceed team capacity

**Control trigger** · Supported · matched

2025 · TSMC annual new-tool adoption review population · New tools evaluated for adoption

175 tools × 1 · `175 > 150`

Escalate for independent countersignature when intake exceeds 150 tools.

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 173, occupational safety and health, Tool Management, first entry · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

### Prior clearances fit the transfer register

**Met** · Supported · matched

2025 · TSMC new tools that cleared review · New tools clearing review

136 tools × 1 · `136 ≤ 140`

Expand the register before release if 140 places do not suffice.

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 173, Tool Management, first entry, cleared subset · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

## Simulated control evidence

**Unresolved** · Independent reviewer signs T9’s safety assessment for the submitted configuration

Tool safety lead · Conflicting · matched · requirement-evidence-conflicting

Scenario change · none

If the record needs resolution · Resolve any discrepant sign-offs against one configuration and obtain an independent countersignature.

## Limits

Installation, cybersecurity certification and permission to energize remain outside this decision.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2330-tool-review · tw-portfolio/1.0

`TW-44f792ef1b27323c5214746159ce40759a5ac2a7f2dafe167819608460f3e15d`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `051a9060dad129c280e7afcddeae0f7de5aa43f12bf2248112e33dcd0a207be1`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 檢測機台可結束安全審查嗎？

**待複核** · 台灣積體電路製造股份有限公司 · TWSE 2330 · 22099131

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 完成 T9 安全審查並移交
- **評估範圍內可行** · 保留 T9 文件審查狀態，暫不移交

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

台積公司機台審查計畫與假設的臺灣檢測機 T9。過往數量為計畫統計，未分攤至單一廠區。

假設機台管理單位在年度評估量超過單一小組負荷時須取得獨立安全會簽。本案僅判斷能否結束審查。

報告記載評估 175 台、通過 136 台。負荷依評估量計算，差額不能視為退件數，也無法證明 T9 通過審查。

**假設** · 本例假設一組可審 150 台。新案受理前，140 個名額的移交登錄表須能容納上期通過的機台。

## 公開資料與模擬比較

### 年度評估量超過小組負荷

**控制啟動條件** · 支持 · matched

2025 · 台積公司年度新機台導入評估母體 · New tools evaluated for adoption

175 tools × 1 · `175 > 150`

評估超過 150 台須另送獨立會簽。

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 173, occupational safety and health, Tool Management, first entry · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

### 移交登錄表可容納上期通過量

**符合** · 支持 · matched

2025 · 台積公司通過審查的新機台 · New tools clearing review

136 tools × 1 · `136 ≤ 140`

140 個名額不足時，先擴充登錄表。

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 173, Tool Management, first entry, cleared subset · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

## 模擬控制證據

**未釐清** · 獨立審查人已就送審組態簽署 T9 安全評估

機台安全主管 · 矛盾 · matched · requirement-evidence-conflicting

情境調整 · none

若證據尚待釐清 · 按同一組態釐清簽核差異並取得獨立會簽。

## 限制

安裝、資安認證及送電許可不在本案範圍。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2330-tool-review · tw-portfolio/1.0

`TW-44f792ef1b27323c5214746159ce40759a5ac2a7f2dafe167819608460f3e15d`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `051a9060dad129c280e7afcddeae0f7de5aa43f12bf2248112e33dcd0a207be1`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Can an inspection tool leave the safety review queue?

**Ready within scope** · TSMC · TWSE 2330 · 22099131

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Close T9 safety review for handover
- **Ready within scope** · Keep T9 in document review with no handover

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

TSMC equipment review program and a hypothetical inspection tool T9 in Taiwan. The historic counts are program totals, with no site allocation.

A simulated tool office requires independent safety countersignature when annual reviews exceed its single-team capacity. Only a workload release is in scope.

The report counts 175 evaluations and 136 clearances. Evaluations drive review capacity. The difference gives neither a rejection count nor evidence about T9.

**Assumptions** · One team can review 150 tools in this exercise. A 140-place transfer register must accommodate the prior cleared population before the next intake.

## Public evidence and simulated comparisons

### Annual evaluations exceed team capacity

**Control trigger** · Supported · matched

2025 · TSMC annual new-tool adoption review population · New tools evaluated for adoption

175 tools × 1 · `175 > 150`

Escalate for independent countersignature when intake exceeds 150 tools.

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 173, occupational safety and health, Tool Management, first entry · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

### Prior clearances fit the transfer register

**Met** · Supported · matched

2025 · TSMC new tools that cleared review · New tools clearing review

136 tools × 1 · `136 ≤ 140`

Expand the register before release if 140 places do not suffice.

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 173, Tool Management, first entry, cleared subset · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

## Simulated control evidence

**Met** · Independent reviewer signs T9’s safety assessment for the submitted configuration

Tool safety lead · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Resolve any discrepant sign-offs against one configuration and obtain an independent countersignature.

## Limits

Installation, cybersecurity certification and permission to energize remain outside this decision.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2330-tool-review · tw-portfolio/1.0

`TW-5f884eb5036166da3fbbe87dcc642d16ae332228df9e507c59917aeeb09cf8d6`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `208e6feac5503ec4fe4e25b51311ea801e5e5012ccf45b8d09f5f2ec57a91458`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 檢測機台可結束安全審查嗎？

**評估範圍內可行** · 台灣積體電路製造股份有限公司 · TWSE 2330 · 22099131

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 完成 T9 安全審查並移交
- **評估範圍內可行** · 保留 T9 文件審查狀態，暫不移交

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

台積公司機台審查計畫與假設的臺灣檢測機 T9。過往數量為計畫統計，未分攤至單一廠區。

假設機台管理單位在年度評估量超過單一小組負荷時須取得獨立安全會簽。本案僅判斷能否結束審查。

報告記載評估 175 台、通過 136 台。負荷依評估量計算，差額不能視為退件數，也無法證明 T9 通過審查。

**假設** · 本例假設一組可審 150 台。新案受理前，140 個名額的移交登錄表須能容納上期通過的機台。

## 公開資料與模擬比較

### 年度評估量超過小組負荷

**控制啟動條件** · 支持 · matched

2025 · 台積公司年度新機台導入評估母體 · New tools evaluated for adoption

175 tools × 1 · `175 > 150`

評估超過 150 台須另送獨立會簽。

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 173, occupational safety and health, Tool Management, first entry · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

### 移交登錄表可容納上期通過量

**符合** · 支持 · matched

2025 · 台積公司通過審查的新機台 · New tools clearing review

136 tools × 1 · `136 ≤ 140`

140 個名額不足時，先擴充登錄表。

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 173, Tool Management, first entry, cleared subset · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

## 模擬控制證據

**符合** · 獨立審查人已就送審組態簽署 T9 安全評估

機台安全主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 按同一組態釐清簽核差異並取得獨立會簽。

## 限制

安裝、資安認證及送電許可不在本案範圍。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2330-tool-review · tw-portfolio/1.0

`TW-5f884eb5036166da3fbbe87dcc642d16ae332228df9e507c59917aeeb09cf8d6`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `208e6feac5503ec4fe4e25b51311ea801e5e5012ccf45b8d09f5f2ec57a91458`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Can an inspection tool leave the safety review queue?

**Review required** · TSMC · TWSE 2330 · 22099131

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Close T9 safety review for handover
- **Ready within scope** · Keep T9 in document review with no handover

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

TSMC equipment review program and a hypothetical inspection tool T9 in Taiwan. The historic counts are program totals, with no site allocation.

A simulated tool office requires independent safety countersignature when annual reviews exceed its single-team capacity. Only a workload release is in scope.

The report counts 175 evaluations and 136 clearances. Evaluations drive review capacity. The difference gives neither a rejection count nor evidence about T9.

**Assumptions** · One team can review 150 tools in this exercise. A 140-place transfer register must accommodate the prior cleared population before the next intake.

## Public evidence and simulated comparisons

### Annual evaluations exceed team capacity

**Control trigger** · Supported · matched

2025 · TSMC annual new-tool adoption review population · New tools evaluated for adoption

175 tools × 1 · `175 > 150`

Escalate for independent countersignature when intake exceeds 150 tools.

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 173, occupational safety and health, Tool Management, first entry · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

### Prior clearances fit the transfer register

**Met** · Supported · matched

2025 · TSMC new tools that cleared review · New tools clearing review

136 tools × 1 · `136 ≤ 140`

Expand the register before release if 140 places do not suffice.

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 173, Tool Management, first entry, cleared subset · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

## Simulated control evidence

**Unresolved** · Independent reviewer signs T9’s safety assessment for the submitted configuration

Tool safety lead · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Resolve any discrepant sign-offs against one configuration and obtain an independent countersignature.

## Limits

Installation, cybersecurity certification and permission to energize remain outside this decision.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2330-tool-review · tw-portfolio/1.0

`TW-b2b734faaaff40ef3e8dd78e903fd089a6725c981585ecf3d4be741f01e7470b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `c2134fc2a424ada21e67c6e41a4784c4f7a95fccfed60e6fa2f9b3b74a7e9959`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 檢測機台可結束安全審查嗎？

**待複核** · 台灣積體電路製造股份有限公司 · TWSE 2330 · 22099131

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 完成 T9 安全審查並移交
- **評估範圍內可行** · 保留 T9 文件審查狀態，暫不移交

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

台積公司機台審查計畫與假設的臺灣檢測機 T9。過往數量為計畫統計，未分攤至單一廠區。

假設機台管理單位在年度評估量超過單一小組負荷時須取得獨立安全會簽。本案僅判斷能否結束審查。

報告記載評估 175 台、通過 136 台。負荷依評估量計算，差額不能視為退件數，也無法證明 T9 通過審查。

**假設** · 本例假設一組可審 150 台。新案受理前，140 個名額的移交登錄表須能容納上期通過的機台。

## 公開資料與模擬比較

### 年度評估量超過小組負荷

**控制啟動條件** · 支持 · matched

2025 · 台積公司年度新機台導入評估母體 · New tools evaluated for adoption

175 tools × 1 · `175 > 150`

評估超過 150 台須另送獨立會簽。

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 173, occupational safety and health, Tool Management, first entry · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

### 移交登錄表可容納上期通過量

**符合** · 支持 · matched

2025 · 台積公司通過審查的新機台 · New tools clearing review

136 tools × 1 · `136 ≤ 140`

140 個名額不足時，先擴充登錄表。

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 173, Tool Management, first entry, cleared subset · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

## 模擬控制證據

**未釐清** · 獨立審查人已就送審組態簽署 T9 安全評估

機台安全主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 按同一組態釐清簽核差異並取得獨立會簽。

## 限制

安裝、資安認證及送電許可不在本案範圍。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2330-tool-review · tw-portfolio/1.0

`TW-b2b734faaaff40ef3e8dd78e903fd089a6725c981585ecf3d4be741f01e7470b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `c2134fc2a424ada21e67c6e41a4784c4f7a95fccfed60e6fa2f9b3b74a7e9959`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
