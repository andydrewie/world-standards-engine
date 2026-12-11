# 2002-capture

[Decision file](../../../cases/tw20/issuers/2002.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | ready-within-assessed-scope | satisfied |
| 2026-12-19 | review-required | unresolved |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2002-capture", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Can the fuel-cell package use delegated approval?

**Ready within scope** · China Steel · TWSE 2002 · 30414175

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Use the delegated review route
- **Ready within scope** · Hold award for full board review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

One hypothetical procurement tranche in CSC’s announced combined fuel-cell and carbon capture plan. Excludes other CSC Group investments.

Fictional delegation rule. Finance may route one award within 5% of the disclosed plan only after checking linked orders.

The board approved a planned combined amount in November 2026. It supplies a denominator only. An individual purchase still needs an uncommitted balance check.

**Assumptions** · Assume a proposed NT$53 million tranche and an inclusive one-twentieth delegation ceiling.

## Public evidence and simulated comparisons

### 5% ceiling covers this tranche

**Met** · Supported · matched

2026-11 · CSC board decision, combined SOFC and carbon capture project · Board-approved planned investment

1079000000 TWD × 0.05 · `53950000.00 ≥ 53000000`

Compare five percent of the combined authorized plan with the proposed tranche. Escalate any overrun.

[2002-joint](https://www.csc.com.tw/csc_e/ss/pst/pdf/2026Dec10.pdf) · CSC Group Joint Conference, 10 December 2026 · Slide 29, PDF p. 30, SOFC and CCU Project, opening sentence · 2026-12-10

SHA-256 `dd2a4c9717379df31c003003fb18a2e5c86dcc8d95d528c8c0a405a2e9608d6e`

## Simulated control evidence

**Met** · Commitment register confirms room for this tranche and linked orders

Capital controller · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Reconcile the procurement register against board minutes and open orders before signing.

## Limits

The published plan establishes neither actual spend nor statutory procurement, permitting or investment clearance.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2002-capture · tw-portfolio/1.0

`TW-50257b85f02c673ed6893a0128c690907a1dfeb349e6b2fff280bd1fe2bd2e82`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `8227f2ef40ad78ee119f103ad6e857e029fb458e11390c23041110e22039db4d`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 燃料電池分包能採授權核決嗎？

**評估範圍內可行** · 中國鋼鐵股份有限公司 · TWSE 2002 · 30414175

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 採授權核決路徑
- **評估範圍內可行** · 暫緩發包並提董事會審議

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

中鋼公告的燃料電池與碳捕捉合併計畫中一筆假設採購，排除其他集團投資。

假設授權規則要求財務部核對關聯訂單後，僅得將揭露計畫金額 5% 以內的單筆採購交付授權核決。

董事會於 2026 年 11 月核准的合併計畫金額只供計算基準。個別採購仍須核對未動支餘額。

**假設** · 假設分包金額為新臺幣 5,300 萬元，授權上限為計畫金額的二十分之一，含等額。

## 公開資料與模擬比較

### 5% 上限涵蓋本分包

**符合** · 支持 · matched

2026-11 · 中鋼董事會決議，固態氧化物燃料電池及碳捕捉合併計畫 · Board-approved planned investment

1079000000 TWD × 0.05 · `53950000.00 ≥ 53000000`

以核准合併計畫的 5% 比較分包金額，超限須提級。

[2002-joint](https://www.csc.com.tw/csc_e/ss/pst/pdf/2026Dec10.pdf) · CSC Group Joint Conference, 10 December 2026 · Slide 29, PDF p. 30, SOFC and CCU Project, opening sentence · 2026-12-10

SHA-256 `dd2a4c9717379df31c003003fb18a2e5c86dcc8d95d528c8c0a405a2e9608d6e`

## 模擬控制證據

**符合** · 承諾支出清冊確認餘額足敷本分包及關聯訂單

資本支出主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 簽約前以董事會紀錄及未結訂單核對採購清冊。

## 限制

公開計畫無法證明實際支出或採購、許可及投資法規均已符合。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2002-capture · tw-portfolio/1.0

`TW-50257b85f02c673ed6893a0128c690907a1dfeb349e6b2fff280bd1fe2bd2e82`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `8227f2ef40ad78ee119f103ad6e857e029fb458e11390c23041110e22039db4d`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Can the fuel-cell package use delegated approval?

**Review required** · China Steel · TWSE 2002 · 30414175

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Use the delegated review route
- **Ready within scope** · Hold award for full board review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

One hypothetical procurement tranche in CSC’s announced combined fuel-cell and carbon capture plan. Excludes other CSC Group investments.

Fictional delegation rule. Finance may route one award within 5% of the disclosed plan only after checking linked orders.

The board approved a planned combined amount in November 2026. It supplies a denominator only. An individual purchase still needs an uncommitted balance check.

**Assumptions** · Assume a proposed NT$53 million tranche and an inclusive one-twentieth delegation ceiling.

## Public evidence and simulated comparisons

### 5% ceiling covers this tranche

**Met** · Supported · matched

2026-11 · CSC board decision, combined SOFC and carbon capture project · Board-approved planned investment

1079000000 TWD × 0.05 · `53950000.00 ≥ 53000000`

Compare five percent of the combined authorized plan with the proposed tranche. Escalate any overrun.

[2002-joint](https://www.csc.com.tw/csc_e/ss/pst/pdf/2026Dec10.pdf) · CSC Group Joint Conference, 10 December 2026 · Slide 29, PDF p. 30, SOFC and CCU Project, opening sentence · 2026-12-10

SHA-256 `dd2a4c9717379df31c003003fb18a2e5c86dcc8d95d528c8c0a405a2e9608d6e`

## Simulated control evidence

**Unresolved** · Commitment register confirms room for this tranche and linked orders

Capital controller · Conflicting · matched · requirement-evidence-conflicting

Scenario change · none

If the record needs resolution · Reconcile the procurement register against board minutes and open orders before signing.

## Limits

The published plan establishes neither actual spend nor statutory procurement, permitting or investment clearance.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2002-capture · tw-portfolio/1.0

`TW-51e68f9ce332ad554b8fc4fca49b2939ecdc443608c43a51073de9348243c553`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `f67314d10d096784acd010bc9cd1f7a0c7db9c468e79a6b1e85d28fad25484fe`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 燃料電池分包能採授權核決嗎？

**待複核** · 中國鋼鐵股份有限公司 · TWSE 2002 · 30414175

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 採授權核決路徑
- **評估範圍內可行** · 暫緩發包並提董事會審議

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

中鋼公告的燃料電池與碳捕捉合併計畫中一筆假設採購，排除其他集團投資。

假設授權規則要求財務部核對關聯訂單後，僅得將揭露計畫金額 5% 以內的單筆採購交付授權核決。

董事會於 2026 年 11 月核准的合併計畫金額只供計算基準。個別採購仍須核對未動支餘額。

**假設** · 假設分包金額為新臺幣 5,300 萬元，授權上限為計畫金額的二十分之一，含等額。

## 公開資料與模擬比較

### 5% 上限涵蓋本分包

**符合** · 支持 · matched

2026-11 · 中鋼董事會決議，固態氧化物燃料電池及碳捕捉合併計畫 · Board-approved planned investment

1079000000 TWD × 0.05 · `53950000.00 ≥ 53000000`

以核准合併計畫的 5% 比較分包金額，超限須提級。

[2002-joint](https://www.csc.com.tw/csc_e/ss/pst/pdf/2026Dec10.pdf) · CSC Group Joint Conference, 10 December 2026 · Slide 29, PDF p. 30, SOFC and CCU Project, opening sentence · 2026-12-10

SHA-256 `dd2a4c9717379df31c003003fb18a2e5c86dcc8d95d528c8c0a405a2e9608d6e`

## 模擬控制證據

**未釐清** · 承諾支出清冊確認餘額足敷本分包及關聯訂單

資本支出主管 · 矛盾 · matched · requirement-evidence-conflicting

情境調整 · none

若證據尚待釐清 · 簽約前以董事會紀錄及未結訂單核對採購清冊。

## 限制

公開計畫無法證明實際支出或採購、許可及投資法規均已符合。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2002-capture · tw-portfolio/1.0

`TW-51e68f9ce332ad554b8fc4fca49b2939ecdc443608c43a51073de9348243c553`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `f67314d10d096784acd010bc9cd1f7a0c7db9c468e79a6b1e85d28fad25484fe`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Can the fuel-cell package use delegated approval?

**Review required** · China Steel · TWSE 2002 · 30414175

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Use the delegated review route
- **Ready within scope** · Hold award for full board review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

One hypothetical procurement tranche in CSC’s announced combined fuel-cell and carbon capture plan. Excludes other CSC Group investments.

Fictional delegation rule. Finance may route one award within 5% of the disclosed plan only after checking linked orders.

The board approved a planned combined amount in November 2026. It supplies a denominator only. An individual purchase still needs an uncommitted balance check.

**Assumptions** · Assume a proposed NT$53 million tranche and an inclusive one-twentieth delegation ceiling.

## Public evidence and simulated comparisons

### 5% ceiling covers this tranche

**Met** · Supported · matched

2026-11 · CSC board decision, combined SOFC and carbon capture project · Board-approved planned investment

1079000000 TWD × 0.05 · `53950000.00 ≥ 53000000`

Compare five percent of the combined authorized plan with the proposed tranche. Escalate any overrun.

[2002-joint](https://www.csc.com.tw/csc_e/ss/pst/pdf/2026Dec10.pdf) · CSC Group Joint Conference, 10 December 2026 · Slide 29, PDF p. 30, SOFC and CCU Project, opening sentence · 2026-12-10

SHA-256 `dd2a4c9717379df31c003003fb18a2e5c86dcc8d95d528c8c0a405a2e9608d6e`

## Simulated control evidence

**Unresolved** · Commitment register confirms room for this tranche and linked orders

Capital controller · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Reconcile the procurement register against board minutes and open orders before signing.

## Limits

The published plan establishes neither actual spend nor statutory procurement, permitting or investment clearance.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2002-capture · tw-portfolio/1.0

`TW-0fc2cb7bc270c8f0fdafe64f6f995812e8a76290edd542c824722223856e941a`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `8ca8ac768336e829037de9098b588aea43bf794d145c931c4e07a731be8ae361`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 燃料電池分包能採授權核決嗎？

**待複核** · 中國鋼鐵股份有限公司 · TWSE 2002 · 30414175

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 採授權核決路徑
- **評估範圍內可行** · 暫緩發包並提董事會審議

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

中鋼公告的燃料電池與碳捕捉合併計畫中一筆假設採購，排除其他集團投資。

假設授權規則要求財務部核對關聯訂單後，僅得將揭露計畫金額 5% 以內的單筆採購交付授權核決。

董事會於 2026 年 11 月核准的合併計畫金額只供計算基準。個別採購仍須核對未動支餘額。

**假設** · 假設分包金額為新臺幣 5,300 萬元，授權上限為計畫金額的二十分之一，含等額。

## 公開資料與模擬比較

### 5% 上限涵蓋本分包

**符合** · 支持 · matched

2026-11 · 中鋼董事會決議，固態氧化物燃料電池及碳捕捉合併計畫 · Board-approved planned investment

1079000000 TWD × 0.05 · `53950000.00 ≥ 53000000`

以核准合併計畫的 5% 比較分包金額，超限須提級。

[2002-joint](https://www.csc.com.tw/csc_e/ss/pst/pdf/2026Dec10.pdf) · CSC Group Joint Conference, 10 December 2026 · Slide 29, PDF p. 30, SOFC and CCU Project, opening sentence · 2026-12-10

SHA-256 `dd2a4c9717379df31c003003fb18a2e5c86dcc8d95d528c8c0a405a2e9608d6e`

## 模擬控制證據

**未釐清** · 承諾支出清冊確認餘額足敷本分包及關聯訂單

資本支出主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 簽約前以董事會紀錄及未結訂單核對採購清冊。

## 限制

公開計畫無法證明實際支出或採購、許可及投資法規均已符合。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2002-capture · tw-portfolio/1.0

`TW-0fc2cb7bc270c8f0fdafe64f6f995812e8a76290edd542c824722223856e941a`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `8ca8ac768336e829037de9098b588aea43bf794d145c931c4e07a731be8ae361`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
