# 2881-underwrite

[Decision file](../../../cases/tw20/issuers/2881.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | review-required | unresolved |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2881-underwrite", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Submit four green bond mandates together?

**Review required** · Fubon Financial Holding · TWSE 2881 · 03374805

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Submit one combined underwriting file
- **Ready within scope** · Keep four unsubmitted drafts

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Fubon Securities underwriting pipeline in a holding-company review. Excludes the parent’s portfolio and bank bond issuance.

A fictional transaction committee permits an experienced subsidiary to submit a batch, with extra sign-off above one fifth of last year’s participating cases.

The published rate measures participation across market cases. It is neither market value share nor proof that proposed proceeds qualify. The deal count sizes the review workload.

**Assumptions** · Four distinct mandates. The fictional team uses FY2025 as its fixed reference, requires participation in at least three quarters of market cases and tests the unrounded 20% review threshold.

## Public evidence and simulated comparisons

### Participation meets batch-review floor

**Met** · Supported · matched

2025 · Fubon Securities green bond underwriting participation · Participation rate in green bond underwriting cases

79 % × 1 · `79 ≥ 75`

If below the assumed experience threshold, prepare separate reviews.

[fubon-report](https://www.fubon.com/financialholdings/citizenship/downloadlist/downloadlist_report/Fubon_ESGreport_2025_CH.pdf) · Fubon FHC 2025 Sustainability Report, Chinese, issued July 2026 (p. 5) · p. 49 key results and p. 10 綠色債券承銷率, cases participated divided by market cases · 2026-12-12

SHA-256 `c4f7984a5b1209faca2dfcb65056a766ba398f4e7bff129057279f74abfb2b60`

### Four cases exceed one fifth of prior volume

**Control trigger** · Supported · matched

2025 · Fubon Securities green bond underwriting participation · Green bond underwriting cases with Fubon Securities participation

19 deals × 0.2 · `3.8 < 4`

Require independent challenge of the issuer and proposed funding use for each case.

[fubon-report](https://www.fubon.com/financialholdings/citizenship/downloadlist/downloadlist_report/Fubon_ESGreport_2025_CH.pdf) · Fubon FHC 2025 Sustainability Report, Chinese, issued July 2026 (p. 5) · §3.2.2 p. 56 綠債承銷 and p. 49 key results · 2026-12-12

SHA-256 `c4f7984a5b1209faca2dfcb65056a766ba398f4e7bff129057279f74abfb2b60`

## Simulated control evidence

**Unresolved** · Independent second review covers all four mandates and uses of proceeds

Underwriting risk officer · Unknown · matched · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Collect a countersigned four-item schedule identifying each issuer and its supporting project documents.

## Limits

No underwriting commitment, green designation, credit assessment or fee estimate is established.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2881-underwrite · tw-portfolio/1.0

`TW-37363b44b2bb6aed70299f3683399e351dbc0980c46c89ebdb50870742185def`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `7ff92a410ec05c07ead1455f86bc955d17c9a28d6d3304e7f1727e13bf8e76e9`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 四件綠債承銷案可合併送審嗎？

**待複核** · 富邦金融控股股份有限公司 · TWSE 2881 · 03374805

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 合併送審承銷文件
- **評估範圍內可行** · 分列四份未送審草案

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

金控審查富邦證券承銷案源，不含母公司投資組合及銀行發債。

假設交易委員會允許具經驗的子公司合併送件。超過前一基準年度參與件數的五分之一，須加簽。

公開比率衡量市場案件參與情形，無法推算金額市占率或證明募集用途合格。件數用於界定審查工作量。

**假設** · 假設四件不同委任案。以二〇二五年為固定基準，參與率須達市場案件四分之三，且以未取整的 20% 為加簽門檻。

## 公開資料與模擬比較

### 參與率達批次審查門檻

**符合** · 支持 · matched

2025 · 富邦證券參與綠色債券承銷 · Participation rate in green bond underwriting cases

79 % × 1 · `79 ≥ 75`

低於假設經驗門檻時改為逐案準備。

[fubon-report](https://www.fubon.com/financialholdings/citizenship/downloadlist/downloadlist_report/Fubon_ESGreport_2025_CH.pdf) · Fubon FHC 2025 Sustainability Report, Chinese, issued July 2026 (p. 5) · p. 49 key results and p. 10 綠色債券承銷率, cases participated divided by market cases · 2026-12-12

SHA-256 `c4f7984a5b1209faca2dfcb65056a766ba398f4e7bff129057279f74abfb2b60`

### 四案超過基準件數五分之一

**控制啟動條件** · 支持 · matched

2025 · 富邦證券參與綠色債券承銷 · Green bond underwriting cases with Fubon Securities participation

19 deals × 0.2 · `3.8 < 4`

須逐案獨立覆核發行人與預計資金用途。

[fubon-report](https://www.fubon.com/financialholdings/citizenship/downloadlist/downloadlist_report/Fubon_ESGreport_2025_CH.pdf) · Fubon FHC 2025 Sustainability Report, Chinese, issued July 2026 (p. 5) · §3.2.2 p. 56 綠債承銷 and p. 49 key results · 2026-12-12

SHA-256 `c4f7984a5b1209faca2dfcb65056a766ba398f4e7bff129057279f74abfb2b60`

## 模擬控制證據

**未釐清** · 獨立複核涵蓋四件委任案與募集用途

承銷風險主管 · 未知 · matched · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 取得列明各發行人及計畫佐證的四案會簽清單。

## 限制

尚未作成承銷承諾、綠色認定、信用評估或費用估算。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2881-underwrite · tw-portfolio/1.0

`TW-37363b44b2bb6aed70299f3683399e351dbc0980c46c89ebdb50870742185def`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `7ff92a410ec05c07ead1455f86bc955d17c9a28d6d3304e7f1727e13bf8e76e9`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Submit four green bond mandates together?

**Ready within scope** · Fubon Financial Holding · TWSE 2881 · 03374805

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Submit one combined underwriting file
- **Ready within scope** · Keep four unsubmitted drafts

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Fubon Securities underwriting pipeline in a holding-company review. Excludes the parent’s portfolio and bank bond issuance.

A fictional transaction committee permits an experienced subsidiary to submit a batch, with extra sign-off above one fifth of last year’s participating cases.

The published rate measures participation across market cases. It is neither market value share nor proof that proposed proceeds qualify. The deal count sizes the review workload.

**Assumptions** · Four distinct mandates. The fictional team uses FY2025 as its fixed reference, requires participation in at least three quarters of market cases and tests the unrounded 20% review threshold.

## Public evidence and simulated comparisons

### Participation meets batch-review floor

**Met** · Supported · matched

2025 · Fubon Securities green bond underwriting participation · Participation rate in green bond underwriting cases

79 % × 1 · `79 ≥ 75`

If below the assumed experience threshold, prepare separate reviews.

[fubon-report](https://www.fubon.com/financialholdings/citizenship/downloadlist/downloadlist_report/Fubon_ESGreport_2025_CH.pdf) · Fubon FHC 2025 Sustainability Report, Chinese, issued July 2026 (p. 5) · p. 49 key results and p. 10 綠色債券承銷率, cases participated divided by market cases · 2026-12-12

SHA-256 `c4f7984a5b1209faca2dfcb65056a766ba398f4e7bff129057279f74abfb2b60`

### Four cases exceed one fifth of prior volume

**Control trigger** · Supported · matched

2025 · Fubon Securities green bond underwriting participation · Green bond underwriting cases with Fubon Securities participation

19 deals × 0.2 · `3.8 < 4`

Require independent challenge of the issuer and proposed funding use for each case.

[fubon-report](https://www.fubon.com/financialholdings/citizenship/downloadlist/downloadlist_report/Fubon_ESGreport_2025_CH.pdf) · Fubon FHC 2025 Sustainability Report, Chinese, issued July 2026 (p. 5) · §3.2.2 p. 56 綠債承銷 and p. 49 key results · 2026-12-12

SHA-256 `c4f7984a5b1209faca2dfcb65056a766ba398f4e7bff129057279f74abfb2b60`

## Simulated control evidence

**Met** · Independent second review covers all four mandates and uses of proceeds

Underwriting risk officer · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Collect a countersigned four-item schedule identifying each issuer and its supporting project documents.

## Limits

No underwriting commitment, green designation, credit assessment or fee estimate is established.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2881-underwrite · tw-portfolio/1.0

`TW-b12f746a711cf2529504cd4d50d632b7ebc291174a7f1134f56e7f8d5f2f661d`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `d951b8f6056b71ca72ad48be3d6348a7680909b41c299e2a2ddee886b417ae5c`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 四件綠債承銷案可合併送審嗎？

**評估範圍內可行** · 富邦金融控股股份有限公司 · TWSE 2881 · 03374805

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 合併送審承銷文件
- **評估範圍內可行** · 分列四份未送審草案

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

金控審查富邦證券承銷案源，不含母公司投資組合及銀行發債。

假設交易委員會允許具經驗的子公司合併送件。超過前一基準年度參與件數的五分之一，須加簽。

公開比率衡量市場案件參與情形，無法推算金額市占率或證明募集用途合格。件數用於界定審查工作量。

**假設** · 假設四件不同委任案。以二〇二五年為固定基準，參與率須達市場案件四分之三，且以未取整的 20% 為加簽門檻。

## 公開資料與模擬比較

### 參與率達批次審查門檻

**符合** · 支持 · matched

2025 · 富邦證券參與綠色債券承銷 · Participation rate in green bond underwriting cases

79 % × 1 · `79 ≥ 75`

低於假設經驗門檻時改為逐案準備。

[fubon-report](https://www.fubon.com/financialholdings/citizenship/downloadlist/downloadlist_report/Fubon_ESGreport_2025_CH.pdf) · Fubon FHC 2025 Sustainability Report, Chinese, issued July 2026 (p. 5) · p. 49 key results and p. 10 綠色債券承銷率, cases participated divided by market cases · 2026-12-12

SHA-256 `c4f7984a5b1209faca2dfcb65056a766ba398f4e7bff129057279f74abfb2b60`

### 四案超過基準件數五分之一

**控制啟動條件** · 支持 · matched

2025 · 富邦證券參與綠色債券承銷 · Green bond underwriting cases with Fubon Securities participation

19 deals × 0.2 · `3.8 < 4`

須逐案獨立覆核發行人與預計資金用途。

[fubon-report](https://www.fubon.com/financialholdings/citizenship/downloadlist/downloadlist_report/Fubon_ESGreport_2025_CH.pdf) · Fubon FHC 2025 Sustainability Report, Chinese, issued July 2026 (p. 5) · §3.2.2 p. 56 綠債承銷 and p. 49 key results · 2026-12-12

SHA-256 `c4f7984a5b1209faca2dfcb65056a766ba398f4e7bff129057279f74abfb2b60`

## 模擬控制證據

**符合** · 獨立複核涵蓋四件委任案與募集用途

承銷風險主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 取得列明各發行人及計畫佐證的四案會簽清單。

## 限制

尚未作成承銷承諾、綠色認定、信用評估或費用估算。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2881-underwrite · tw-portfolio/1.0

`TW-b12f746a711cf2529504cd4d50d632b7ebc291174a7f1134f56e7f8d5f2f661d`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `d951b8f6056b71ca72ad48be3d6348a7680909b41c299e2a2ddee886b417ae5c`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Submit four green bond mandates together?

**Review required** · Fubon Financial Holding · TWSE 2881 · 03374805

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Submit one combined underwriting file
- **Ready within scope** · Keep four unsubmitted drafts

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Fubon Securities underwriting pipeline in a holding-company review. Excludes the parent’s portfolio and bank bond issuance.

A fictional transaction committee permits an experienced subsidiary to submit a batch, with extra sign-off above one fifth of last year’s participating cases.

The published rate measures participation across market cases. It is neither market value share nor proof that proposed proceeds qualify. The deal count sizes the review workload.

**Assumptions** · Four distinct mandates. The fictional team uses FY2025 as its fixed reference, requires participation in at least three quarters of market cases and tests the unrounded 20% review threshold.

## Public evidence and simulated comparisons

### Participation meets batch-review floor

**Met** · Supported · matched

2025 · Fubon Securities green bond underwriting participation · Participation rate in green bond underwriting cases

79 % × 1 · `79 ≥ 75`

If below the assumed experience threshold, prepare separate reviews.

[fubon-report](https://www.fubon.com/financialholdings/citizenship/downloadlist/downloadlist_report/Fubon_ESGreport_2025_CH.pdf) · Fubon FHC 2025 Sustainability Report, Chinese, issued July 2026 (p. 5) · p. 49 key results and p. 10 綠色債券承銷率, cases participated divided by market cases · 2026-12-12

SHA-256 `c4f7984a5b1209faca2dfcb65056a766ba398f4e7bff129057279f74abfb2b60`

### Four cases exceed one fifth of prior volume

**Control trigger** · Supported · matched

2025 · Fubon Securities green bond underwriting participation · Green bond underwriting cases with Fubon Securities participation

19 deals × 0.2 · `3.8 < 4`

Require independent challenge of the issuer and proposed funding use for each case.

[fubon-report](https://www.fubon.com/financialholdings/citizenship/downloadlist/downloadlist_report/Fubon_ESGreport_2025_CH.pdf) · Fubon FHC 2025 Sustainability Report, Chinese, issued July 2026 (p. 5) · §3.2.2 p. 56 綠債承銷 and p. 49 key results · 2026-12-12

SHA-256 `c4f7984a5b1209faca2dfcb65056a766ba398f4e7bff129057279f74abfb2b60`

## Simulated control evidence

**Unresolved** · Independent second review covers all four mandates and uses of proceeds

Underwriting risk officer · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Collect a countersigned four-item schedule identifying each issuer and its supporting project documents.

## Limits

No underwriting commitment, green designation, credit assessment or fee estimate is established.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2881-underwrite · tw-portfolio/1.0

`TW-c882a7f709171a25cf073bf59b94347753d9142f42c6f229fbf144af232754bb`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `86dad67163db95adf3707bb34da7f4941041ea59af9be5935571f4c27b8beda0`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 四件綠債承銷案可合併送審嗎？

**待複核** · 富邦金融控股股份有限公司 · TWSE 2881 · 03374805

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 合併送審承銷文件
- **評估範圍內可行** · 分列四份未送審草案

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

金控審查富邦證券承銷案源，不含母公司投資組合及銀行發債。

假設交易委員會允許具經驗的子公司合併送件。超過前一基準年度參與件數的五分之一，須加簽。

公開比率衡量市場案件參與情形，無法推算金額市占率或證明募集用途合格。件數用於界定審查工作量。

**假設** · 假設四件不同委任案。以二〇二五年為固定基準，參與率須達市場案件四分之三，且以未取整的 20% 為加簽門檻。

## 公開資料與模擬比較

### 參與率達批次審查門檻

**符合** · 支持 · matched

2025 · 富邦證券參與綠色債券承銷 · Participation rate in green bond underwriting cases

79 % × 1 · `79 ≥ 75`

低於假設經驗門檻時改為逐案準備。

[fubon-report](https://www.fubon.com/financialholdings/citizenship/downloadlist/downloadlist_report/Fubon_ESGreport_2025_CH.pdf) · Fubon FHC 2025 Sustainability Report, Chinese, issued July 2026 (p. 5) · p. 49 key results and p. 10 綠色債券承銷率, cases participated divided by market cases · 2026-12-12

SHA-256 `c4f7984a5b1209faca2dfcb65056a766ba398f4e7bff129057279f74abfb2b60`

### 四案超過基準件數五分之一

**控制啟動條件** · 支持 · matched

2025 · 富邦證券參與綠色債券承銷 · Green bond underwriting cases with Fubon Securities participation

19 deals × 0.2 · `3.8 < 4`

須逐案獨立覆核發行人與預計資金用途。

[fubon-report](https://www.fubon.com/financialholdings/citizenship/downloadlist/downloadlist_report/Fubon_ESGreport_2025_CH.pdf) · Fubon FHC 2025 Sustainability Report, Chinese, issued July 2026 (p. 5) · §3.2.2 p. 56 綠債承銷 and p. 49 key results · 2026-12-12

SHA-256 `c4f7984a5b1209faca2dfcb65056a766ba398f4e7bff129057279f74abfb2b60`

## 模擬控制證據

**未釐清** · 獨立複核涵蓋四件委任案與募集用途

承銷風險主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 取得列明各發行人及計畫佐證的四案會簽清單。

## 限制

尚未作成承銷承諾、綠色認定、信用評估或費用估算。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2881-underwrite · tw-portfolio/1.0

`TW-c882a7f709171a25cf073bf59b94347753d9142f42c6f229fbf144af232754bb`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `86dad67163db95adf3707bb34da7f4941041ea59af9be5935571f4c27b8beda0`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
