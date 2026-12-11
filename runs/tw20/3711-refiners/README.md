# 3711-refiners

[Decision file](../../../cases/tw20/issuers/3711.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | ready-within-assessed-scope | satisfied |
| 2026-12-19 | review-required | unresolved |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "3711-refiners", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Can the sourcing team send one refinery register?

**Ready within scope** · ASE Technology Holding · TWSE 3711 · 29187308

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Submit the indexed register in two parts
- **Ready within scope** · Withhold the register and check file structure only

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

ASEH FY2025 minerals review covering 467 suppliers. Only the reported smelter and refiner population is in scope. This is no product-origin certification.

A fictional packaging customer accepts at most 200 facility identifiers per file. A larger annual register requires a reconciled index across files before delivery.

ASEH identified 233 smelters or refiners. The submission count follows facilities, not upstream suppliers. The historic due diligence summary cannot confirm the entries in a new file.

**Assumptions** · The exercise assigns one row per facility, covers the same investigation year and permits a single indexed register split into parts. No live supplier list is included.

## Public evidence and simulated comparisons

### Facility population exceeds one file

**Control trigger** · Supported · matched

2025 · ASEH due diligence covering 467 suppliers · Smelters or refiners identified

233 smelters or refiners × 1 · `233 > 200`

Split the register and require a completeness check across files above 200 entries.

[3711-ase-supply](https://www.aseglobal.com/en/pdf/2025-aseh-csr-responsible-procurement.pdf) · FY2025 English sustainability report · Responsible Procurement, PDF p. 21, printed p. 198, 2025 Due Diligence Results · 2026-12-12

SHA-256 `ac6281be4ebee6e9727ff8793a171cedf0c624e7354818df8e664e29443ef058`

## Simulated control evidence

**Met** · Reconciled identifier manifest accounts for every facility exactly once

Responsible minerals manager · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Remove duplicate identifiers, locate omissions and reconcile both parts back to the source list before review.

## Limits

Facility identity, actual disclosure permissions and mineral origin still need independent evidence.

Unverified site, legal or professional requirements remain outside this review.

## Trace

3711-refiners · tw-portfolio/1.0

`TW-725c2a373494de8649fbc335eae131ea10ce39ce21f29c2de1db2c21d87fd4b4`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `76c752401335bf046a76aec5c50f904e585df37dda6a901d603d7106db9c8c1a`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 採購團隊可提交整合冶煉廠名冊嗎？

**評估範圍內可行** · 日月光投資控股股份有限公司 · TWSE 3711 · 29187308

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 分兩檔提交附索引名冊
- **評估範圍內可行** · 保留名冊，僅檢查檔案格式

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

日月光投控 2025 年涵蓋 467 家供應商的礦產審查。僅處理已辨識冶煉廠及精煉廠母體，不作產品產地認證。

假設封裝客戶每檔最多接受 200 個設施代碼。年度名冊超限時，交付前須完成跨檔索引核對。

日月光投控辨識 233 家冶煉廠或精煉廠。申報以設施而非上游供應商計數，過往盡職調查摘要無法驗證新檔案的各筆資料。

**假設** · 本例每家設施一列，沿用同一調查年度，允許一份附索引的名冊分檔送交。未附真實供應商名單。

## 公開資料與模擬比較

### 設施數超過單檔容量

**控制啟動條件** · 支持 · matched

2025 · 日月光投控對 467 家供應商的盡職調查 · Smelters or refiners identified

233 smelters or refiners × 1 · `233 > 200`

超過 200 筆須分檔並核對跨檔完整性。

[3711-ase-supply](https://www.aseglobal.com/en/pdf/2025-aseh-csr-responsible-procurement.pdf) · FY2025 English sustainability report · Responsible Procurement, PDF p. 21, printed p. 198, 2025 Due Diligence Results · 2026-12-12

SHA-256 `ac6281be4ebee6e9727ff8793a171cedf0c624e7354818df8e664e29443ef058`

## 模擬控制證據

**符合** · 經核對的識別碼清單顯示每家設施恰好出現一次

責任礦產管理主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 去除重複代碼、查明漏項，將兩檔逐一核回原始名單後送審。

## 限制

設施身分、實際揭露權限及礦產來源仍須獨立證據。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

3711-refiners · tw-portfolio/1.0

`TW-725c2a373494de8649fbc335eae131ea10ce39ce21f29c2de1db2c21d87fd4b4`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `76c752401335bf046a76aec5c50f904e585df37dda6a901d603d7106db9c8c1a`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Can the sourcing team send one refinery register?

**Review required** · ASE Technology Holding · TWSE 3711 · 29187308

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Submit the indexed register in two parts
- **Ready within scope** · Withhold the register and check file structure only

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

ASEH FY2025 minerals review covering 467 suppliers. Only the reported smelter and refiner population is in scope. This is no product-origin certification.

A fictional packaging customer accepts at most 200 facility identifiers per file. A larger annual register requires a reconciled index across files before delivery.

ASEH identified 233 smelters or refiners. The submission count follows facilities, not upstream suppliers. The historic due diligence summary cannot confirm the entries in a new file.

**Assumptions** · The exercise assigns one row per facility, covers the same investigation year and permits a single indexed register split into parts. No live supplier list is included.

## Public evidence and simulated comparisons

### Facility population exceeds one file

**Control trigger** · Supported · matched

2025 · ASEH due diligence covering 467 suppliers · Smelters or refiners identified

233 smelters or refiners × 1 · `233 > 200`

Split the register and require a completeness check across files above 200 entries.

[3711-ase-supply](https://www.aseglobal.com/en/pdf/2025-aseh-csr-responsible-procurement.pdf) · FY2025 English sustainability report · Responsible Procurement, PDF p. 21, printed p. 198, 2025 Due Diligence Results · 2026-12-12

SHA-256 `ac6281be4ebee6e9727ff8793a171cedf0c624e7354818df8e664e29443ef058`

## Simulated control evidence

**Unresolved** · Reconciled identifier manifest accounts for every facility exactly once

Responsible minerals manager · Conflicting · matched · requirement-evidence-conflicting

Scenario change · none

If the record needs resolution · Remove duplicate identifiers, locate omissions and reconcile both parts back to the source list before review.

## Limits

Facility identity, actual disclosure permissions and mineral origin still need independent evidence.

Unverified site, legal or professional requirements remain outside this review.

## Trace

3711-refiners · tw-portfolio/1.0

`TW-79a97e62297dbf70728a0ea2a8b91f2d8bc9268b6ac89793dc3352edfc26a88f`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `2009a44af2451faef5d5ef946d4a46796a9f35069004609a5140f0b759a932dc`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 採購團隊可提交整合冶煉廠名冊嗎？

**待複核** · 日月光投資控股股份有限公司 · TWSE 3711 · 29187308

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 分兩檔提交附索引名冊
- **評估範圍內可行** · 保留名冊，僅檢查檔案格式

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

日月光投控 2025 年涵蓋 467 家供應商的礦產審查。僅處理已辨識冶煉廠及精煉廠母體，不作產品產地認證。

假設封裝客戶每檔最多接受 200 個設施代碼。年度名冊超限時，交付前須完成跨檔索引核對。

日月光投控辨識 233 家冶煉廠或精煉廠。申報以設施而非上游供應商計數，過往盡職調查摘要無法驗證新檔案的各筆資料。

**假設** · 本例每家設施一列，沿用同一調查年度，允許一份附索引的名冊分檔送交。未附真實供應商名單。

## 公開資料與模擬比較

### 設施數超過單檔容量

**控制啟動條件** · 支持 · matched

2025 · 日月光投控對 467 家供應商的盡職調查 · Smelters or refiners identified

233 smelters or refiners × 1 · `233 > 200`

超過 200 筆須分檔並核對跨檔完整性。

[3711-ase-supply](https://www.aseglobal.com/en/pdf/2025-aseh-csr-responsible-procurement.pdf) · FY2025 English sustainability report · Responsible Procurement, PDF p. 21, printed p. 198, 2025 Due Diligence Results · 2026-12-12

SHA-256 `ac6281be4ebee6e9727ff8793a171cedf0c624e7354818df8e664e29443ef058`

## 模擬控制證據

**未釐清** · 經核對的識別碼清單顯示每家設施恰好出現一次

責任礦產管理主管 · 矛盾 · matched · requirement-evidence-conflicting

情境調整 · none

若證據尚待釐清 · 去除重複代碼、查明漏項，將兩檔逐一核回原始名單後送審。

## 限制

設施身分、實際揭露權限及礦產來源仍須獨立證據。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

3711-refiners · tw-portfolio/1.0

`TW-79a97e62297dbf70728a0ea2a8b91f2d8bc9268b6ac89793dc3352edfc26a88f`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `2009a44af2451faef5d5ef946d4a46796a9f35069004609a5140f0b759a932dc`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Can the sourcing team send one refinery register?

**Review required** · ASE Technology Holding · TWSE 3711 · 29187308

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Submit the indexed register in two parts
- **Ready within scope** · Withhold the register and check file structure only

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

ASEH FY2025 minerals review covering 467 suppliers. Only the reported smelter and refiner population is in scope. This is no product-origin certification.

A fictional packaging customer accepts at most 200 facility identifiers per file. A larger annual register requires a reconciled index across files before delivery.

ASEH identified 233 smelters or refiners. The submission count follows facilities, not upstream suppliers. The historic due diligence summary cannot confirm the entries in a new file.

**Assumptions** · The exercise assigns one row per facility, covers the same investigation year and permits a single indexed register split into parts. No live supplier list is included.

## Public evidence and simulated comparisons

### Facility population exceeds one file

**Control trigger** · Supported · matched

2025 · ASEH due diligence covering 467 suppliers · Smelters or refiners identified

233 smelters or refiners × 1 · `233 > 200`

Split the register and require a completeness check across files above 200 entries.

[3711-ase-supply](https://www.aseglobal.com/en/pdf/2025-aseh-csr-responsible-procurement.pdf) · FY2025 English sustainability report · Responsible Procurement, PDF p. 21, printed p. 198, 2025 Due Diligence Results · 2026-12-12

SHA-256 `ac6281be4ebee6e9727ff8793a171cedf0c624e7354818df8e664e29443ef058`

## Simulated control evidence

**Unresolved** · Reconciled identifier manifest accounts for every facility exactly once

Responsible minerals manager · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Remove duplicate identifiers, locate omissions and reconcile both parts back to the source list before review.

## Limits

Facility identity, actual disclosure permissions and mineral origin still need independent evidence.

Unverified site, legal or professional requirements remain outside this review.

## Trace

3711-refiners · tw-portfolio/1.0

`TW-91aeba3fab7ea2fa56a3989415598b40072f0b60cee25ceaf53adc0428361fe2`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `668b98a4d075bc58d9472618953cecf112f4ac2eda4f71c6492e9f3c508f8ddc`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 採購團隊可提交整合冶煉廠名冊嗎？

**待複核** · 日月光投資控股股份有限公司 · TWSE 3711 · 29187308

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 分兩檔提交附索引名冊
- **評估範圍內可行** · 保留名冊，僅檢查檔案格式

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

日月光投控 2025 年涵蓋 467 家供應商的礦產審查。僅處理已辨識冶煉廠及精煉廠母體，不作產品產地認證。

假設封裝客戶每檔最多接受 200 個設施代碼。年度名冊超限時，交付前須完成跨檔索引核對。

日月光投控辨識 233 家冶煉廠或精煉廠。申報以設施而非上游供應商計數，過往盡職調查摘要無法驗證新檔案的各筆資料。

**假設** · 本例每家設施一列，沿用同一調查年度，允許一份附索引的名冊分檔送交。未附真實供應商名單。

## 公開資料與模擬比較

### 設施數超過單檔容量

**控制啟動條件** · 支持 · matched

2025 · 日月光投控對 467 家供應商的盡職調查 · Smelters or refiners identified

233 smelters or refiners × 1 · `233 > 200`

超過 200 筆須分檔並核對跨檔完整性。

[3711-ase-supply](https://www.aseglobal.com/en/pdf/2025-aseh-csr-responsible-procurement.pdf) · FY2025 English sustainability report · Responsible Procurement, PDF p. 21, printed p. 198, 2025 Due Diligence Results · 2026-12-12

SHA-256 `ac6281be4ebee6e9727ff8793a171cedf0c624e7354818df8e664e29443ef058`

## 模擬控制證據

**未釐清** · 經核對的識別碼清單顯示每家設施恰好出現一次

責任礦產管理主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 去除重複代碼、查明漏項，將兩檔逐一核回原始名單後送審。

## 限制

設施身分、實際揭露權限及礦產來源仍須獨立證據。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

3711-refiners · tw-portfolio/1.0

`TW-91aeba3fab7ea2fa56a3989415598b40072f0b60cee25ceaf53adc0428361fe2`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `668b98a4d075bc58d9472618953cecf112f4ac2eda4f71c6492e9f3c508f8ddc`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
