# 1216-ingredient-audit

[Decision file](../../../cases/tw20/issuers/1216.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | conditional | condition-unmet |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "1216-ingredient-audit", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Open a three-site review for a new bakery filling?

**Conditional** · Uni-President · TWSE 1216 · 73251209

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Conditional** · Add all three filling makers to the assessment plan
- **Ready within scope** · Defer additions and retain the existing desk review scope

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Uni-President Taiwan, three prospective domestic manufacturers of a processed filling. Excludes raw milk farms, direct imports, orders and product release.

A fictional procurement panel limits first-round reviews to 2% of prior annual field assessments. Below 40% coverage of suppliers subject to the procedure, food safety must approve a traceability plan.

The published 38.72% uses 175 domestic visits by supplier over 452 eligible suppliers. The 31.14% rate includes a wider population of 562. Neither rate establishes a candidate’s status.

**Assumptions** · Use 2025 as a workload proxy. Reserve 98% for routine work and treat fewer than two in five covered suppliers as a reason to check second-tier ingredient records. Assume one plant per candidate.

## Public evidence and simulated comparisons

### Three suppliers fit the 2% limit

**Met** · Supported · matched

2025 · Uni-President Taiwan, domestic food raw material suppliers assessed on site · C. 執行實地評鑑國內協力廠商家數

175 suppliers × 0.02 · `3.50 ≥ 3`

If the allowance is below three, narrow the batch. Fractions cannot fund another visit.

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 70 (PDF 36), 2025 column C and note 2 · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

### Limited on-site coverage triggers traceability review

**Control trigger** · Supported · matched

2025 · Uni-President Taiwan, field assessments per supplier subject to evaluation · C/B

38.72 percent × 1 · `38.72 < 40`

Use the procedure population to decide whether to check each candidate’s upstream ingredient records.

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 70 (PDF 36), 2025 column C/B, rows B and C · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

## Simulated control evidence

**Unmet** · Food safety approves a plan linking sample batches at all three sites to second-tier ingredient lots, allergen declarations and certificates of analysis.

Ingredient traceability lead · Adverse · matched · prerequisite-unmet

Scenario change · none

If the record needs resolution · Add a lot trace for each missing manufacturer and obtain a dated food safety review.

## Limits

Actual audit slots, test results, allergens and supplier acceptance remain open.

Unverified site, legal or professional requirements remain outside this review.

## Trace

1216-ingredient-audit · tw-portfolio/1.0

`TW-cbb89aab6cc86c8f229953ec2910226466f3b77f5c13f7425da4c5b79dd433ae`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `64e95f511d89f312a571786972538adbf6ca74c7d1745b422089e26e97b02046`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 啟動新烘焙餡料的三廠評鑑嗎？

**有條件可行** · 統一企業股份有限公司 · TWSE 1216 · 73251209

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **有條件可行** · 將三家餡料製造廠納入評鑑計畫
- **評估範圍內可行** · 暫緩新增廠商，維持原書面審查範圍

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

統一企業台灣，評估三家國內加工餡料候選製造廠。排除生乳酪農、自辦進口、下單與產品放行。

假設採購小組將首輪審查限制在過往年度實地評鑑家數的 2% 內。適用評鑑程序的廠商實評率低於 40% 時，食安單位須核准追溯計畫。

公布的 38.72% 以 175 家國內實評廠商除以 452 家適用廠商。31.14% 則以更廣的 562 家為分母。兩項比率均不能證明候選廠商資格。

**假設** · 以 2025 年作業量為參照，保留 98% 給例行作業。每五家中實評不足兩家時，須查核二階原料紀錄。假設每家候選廠商各有一座工廠。

## 公開資料與模擬比較

### 三家廠商符合 2% 上限

**符合** · 支持 · matched

2025 · 統一企業台灣，完成實地評鑑的國內食品原物料協力廠商 · C. 執行實地評鑑國內協力廠商家數

175 suppliers × 0.02 · `3.50 ≥ 3`

若額度不足三家，須縮小批次。未滿一家的額度不進位。

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 70 (PDF 36), 2025 column C and note 2 · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

### 實評涵蓋率偏低觸發追溯審查

**控制啟動條件** · 支持 · matched

2025 · 統一企業台灣，國內實地評鑑家數除以適用評鑑程序的協力廠商家數 · C/B

38.72 percent × 1 · `38.72 < 40`

以適用評鑑程序的母體判斷是否須逐家核對上游原料紀錄。

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 70 (PDF 36), 2025 column C/B, rows B and C · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

## 模擬控制證據

**待補** · 食安單位核准抽查計畫，可由三廠樣本批次追溯至二階原料批號、過敏原聲明及檢驗報告。

原料追溯主管 · 不支持 · matched · prerequisite-unmet

情境調整 · none

若證據尚待釐清 · 補齊缺漏廠商的批次追溯資料，取得註明日期的食安審查紀錄。

## 限制

實際稽核名額、檢測結果、過敏原及廠商是否合格仍待確認。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

1216-ingredient-audit · tw-portfolio/1.0

`TW-cbb89aab6cc86c8f229953ec2910226466f3b77f5c13f7425da4c5b79dd433ae`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `64e95f511d89f312a571786972538adbf6ca74c7d1745b422089e26e97b02046`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Open a three-site review for a new bakery filling?

**Ready within scope** · Uni-President · TWSE 1216 · 73251209

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Add all three filling makers to the assessment plan
- **Ready within scope** · Defer additions and retain the existing desk review scope

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Uni-President Taiwan, three prospective domestic manufacturers of a processed filling. Excludes raw milk farms, direct imports, orders and product release.

A fictional procurement panel limits first-round reviews to 2% of prior annual field assessments. Below 40% coverage of suppliers subject to the procedure, food safety must approve a traceability plan.

The published 38.72% uses 175 domestic visits by supplier over 452 eligible suppliers. The 31.14% rate includes a wider population of 562. Neither rate establishes a candidate’s status.

**Assumptions** · Use 2025 as a workload proxy. Reserve 98% for routine work and treat fewer than two in five covered suppliers as a reason to check second-tier ingredient records. Assume one plant per candidate.

## Public evidence and simulated comparisons

### Three suppliers fit the 2% limit

**Met** · Supported · matched

2025 · Uni-President Taiwan, domestic food raw material suppliers assessed on site · C. 執行實地評鑑國內協力廠商家數

175 suppliers × 0.02 · `3.50 ≥ 3`

If the allowance is below three, narrow the batch. Fractions cannot fund another visit.

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 70 (PDF 36), 2025 column C and note 2 · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

### Limited on-site coverage triggers traceability review

**Control trigger** · Supported · matched

2025 · Uni-President Taiwan, field assessments per supplier subject to evaluation · C/B

38.72 percent × 1 · `38.72 < 40`

Use the procedure population to decide whether to check each candidate’s upstream ingredient records.

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 70 (PDF 36), 2025 column C/B, rows B and C · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

## Simulated control evidence

**Met** · Food safety approves a plan linking sample batches at all three sites to second-tier ingredient lots, allergen declarations and certificates of analysis.

Ingredient traceability lead · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Add a lot trace for each missing manufacturer and obtain a dated food safety review.

## Limits

Actual audit slots, test results, allergens and supplier acceptance remain open.

Unverified site, legal or professional requirements remain outside this review.

## Trace

1216-ingredient-audit · tw-portfolio/1.0

`TW-92f0a3bf0254688800d45f9b12d8c80b968a12b3514547abe7b45377e500f1b9`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `8e87a6073cf3e02ffda751bf752470369fcceb3aa414e1900f27e90c1cae6e5e`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 啟動新烘焙餡料的三廠評鑑嗎？

**評估範圍內可行** · 統一企業股份有限公司 · TWSE 1216 · 73251209

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 將三家餡料製造廠納入評鑑計畫
- **評估範圍內可行** · 暫緩新增廠商，維持原書面審查範圍

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

統一企業台灣，評估三家國內加工餡料候選製造廠。排除生乳酪農、自辦進口、下單與產品放行。

假設採購小組將首輪審查限制在過往年度實地評鑑家數的 2% 內。適用評鑑程序的廠商實評率低於 40% 時，食安單位須核准追溯計畫。

公布的 38.72% 以 175 家國內實評廠商除以 452 家適用廠商。31.14% 則以更廣的 562 家為分母。兩項比率均不能證明候選廠商資格。

**假設** · 以 2025 年作業量為參照，保留 98% 給例行作業。每五家中實評不足兩家時，須查核二階原料紀錄。假設每家候選廠商各有一座工廠。

## 公開資料與模擬比較

### 三家廠商符合 2% 上限

**符合** · 支持 · matched

2025 · 統一企業台灣，完成實地評鑑的國內食品原物料協力廠商 · C. 執行實地評鑑國內協力廠商家數

175 suppliers × 0.02 · `3.50 ≥ 3`

若額度不足三家，須縮小批次。未滿一家的額度不進位。

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 70 (PDF 36), 2025 column C and note 2 · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

### 實評涵蓋率偏低觸發追溯審查

**控制啟動條件** · 支持 · matched

2025 · 統一企業台灣，國內實地評鑑家數除以適用評鑑程序的協力廠商家數 · C/B

38.72 percent × 1 · `38.72 < 40`

以適用評鑑程序的母體判斷是否須逐家核對上游原料紀錄。

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 70 (PDF 36), 2025 column C/B, rows B and C · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

## 模擬控制證據

**符合** · 食安單位核准抽查計畫，可由三廠樣本批次追溯至二階原料批號、過敏原聲明及檢驗報告。

原料追溯主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 補齊缺漏廠商的批次追溯資料，取得註明日期的食安審查紀錄。

## 限制

實際稽核名額、檢測結果、過敏原及廠商是否合格仍待確認。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

1216-ingredient-audit · tw-portfolio/1.0

`TW-92f0a3bf0254688800d45f9b12d8c80b968a12b3514547abe7b45377e500f1b9`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `8e87a6073cf3e02ffda751bf752470369fcceb3aa414e1900f27e90c1cae6e5e`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Open a three-site review for a new bakery filling?

**Review required** · Uni-President · TWSE 1216 · 73251209

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Add all three filling makers to the assessment plan
- **Ready within scope** · Defer additions and retain the existing desk review scope

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Uni-President Taiwan, three prospective domestic manufacturers of a processed filling. Excludes raw milk farms, direct imports, orders and product release.

A fictional procurement panel limits first-round reviews to 2% of prior annual field assessments. Below 40% coverage of suppliers subject to the procedure, food safety must approve a traceability plan.

The published 38.72% uses 175 domestic visits by supplier over 452 eligible suppliers. The 31.14% rate includes a wider population of 562. Neither rate establishes a candidate’s status.

**Assumptions** · Use 2025 as a workload proxy. Reserve 98% for routine work and treat fewer than two in five covered suppliers as a reason to check second-tier ingredient records. Assume one plant per candidate.

## Public evidence and simulated comparisons

### Three suppliers fit the 2% limit

**Met** · Supported · matched

2025 · Uni-President Taiwan, domestic food raw material suppliers assessed on site · C. 執行實地評鑑國內協力廠商家數

175 suppliers × 0.02 · `3.50 ≥ 3`

If the allowance is below three, narrow the batch. Fractions cannot fund another visit.

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 70 (PDF 36), 2025 column C and note 2 · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

### Limited on-site coverage triggers traceability review

**Control trigger** · Supported · matched

2025 · Uni-President Taiwan, field assessments per supplier subject to evaluation · C/B

38.72 percent × 1 · `38.72 < 40`

Use the procedure population to decide whether to check each candidate’s upstream ingredient records.

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 70 (PDF 36), 2025 column C/B, rows B and C · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

## Simulated control evidence

**Unresolved** · Food safety approves a plan linking sample batches at all three sites to second-tier ingredient lots, allergen declarations and certificates of analysis.

Ingredient traceability lead · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Add a lot trace for each missing manufacturer and obtain a dated food safety review.

## Limits

Actual audit slots, test results, allergens and supplier acceptance remain open.

Unverified site, legal or professional requirements remain outside this review.

## Trace

1216-ingredient-audit · tw-portfolio/1.0

`TW-b7ffbf3c4e85d066211ed1fe538a49b1286046ceb3d923cfde380b0c9f198324`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `d6916cda8e062bd6c342bc38eae0ad60ad82a4f0570ffd9b24bf9ff5b911d995`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 啟動新烘焙餡料的三廠評鑑嗎？

**待複核** · 統一企業股份有限公司 · TWSE 1216 · 73251209

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 將三家餡料製造廠納入評鑑計畫
- **評估範圍內可行** · 暫緩新增廠商，維持原書面審查範圍

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

統一企業台灣，評估三家國內加工餡料候選製造廠。排除生乳酪農、自辦進口、下單與產品放行。

假設採購小組將首輪審查限制在過往年度實地評鑑家數的 2% 內。適用評鑑程序的廠商實評率低於 40% 時，食安單位須核准追溯計畫。

公布的 38.72% 以 175 家國內實評廠商除以 452 家適用廠商。31.14% 則以更廣的 562 家為分母。兩項比率均不能證明候選廠商資格。

**假設** · 以 2025 年作業量為參照，保留 98% 給例行作業。每五家中實評不足兩家時，須查核二階原料紀錄。假設每家候選廠商各有一座工廠。

## 公開資料與模擬比較

### 三家廠商符合 2% 上限

**符合** · 支持 · matched

2025 · 統一企業台灣，完成實地評鑑的國內食品原物料協力廠商 · C. 執行實地評鑑國內協力廠商家數

175 suppliers × 0.02 · `3.50 ≥ 3`

若額度不足三家，須縮小批次。未滿一家的額度不進位。

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 70 (PDF 36), 2025 column C and note 2 · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

### 實評涵蓋率偏低觸發追溯審查

**控制啟動條件** · 支持 · matched

2025 · 統一企業台灣，國內實地評鑑家數除以適用評鑑程序的協力廠商家數 · C/B

38.72 percent × 1 · `38.72 < 40`

以適用評鑑程序的母體判斷是否須逐家核對上游原料紀錄。

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 70 (PDF 36), 2025 column C/B, rows B and C · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

## 模擬控制證據

**未釐清** · 食安單位核准抽查計畫，可由三廠樣本批次追溯至二階原料批號、過敏原聲明及檢驗報告。

原料追溯主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 補齊缺漏廠商的批次追溯資料，取得註明日期的食安審查紀錄。

## 限制

實際稽核名額、檢測結果、過敏原及廠商是否合格仍待確認。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

1216-ingredient-audit · tw-portfolio/1.0

`TW-b7ffbf3c4e85d066211ed1fe538a49b1286046ceb3d923cfde380b0c9f198324`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `d6916cda8e062bd6c342bc38eae0ad60ad82a4f0570ffd9b24bf9ff5b911d995`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
