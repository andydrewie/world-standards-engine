# 2303-solvent

[Decision file](../../../cases/tw20/issuers/2303.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | conditional | condition-unmet |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2303-solvent", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Can an eight-inch product advance to solvent substitution?

**Conditional** · UMC · TWSE 2303 · 47217677

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Conditional** · Advance L3 for product substitution review
- **Ready within scope** · Leave L3 off the release list and review prior trial summaries

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

UMC Group eight-inch fabs, fictional recipe L3 for an existing eight-inch product. No inference about Fab 12A or a twelve-inch process.

A hypothetical process board requires evidence of sustained NMP substitution at portfolio level and separate qualification for each recipe.

The 83.4% figure measures reduced N-methylpyrrolidone use in 2025 against 2022. Lower use can also reflect process simplification. Recipe performance needs its own evidence.

**Assumptions** · The fictional board calls for four fifths less NMP use than in the baseline year before it will consider the next recipe. It gives no credit for goals.

## Public evidence and simulated comparisons

### Eight-inch NMP use fell at least 80%

**Met** · Supported · matched

2025 · UMC Group eight-inch fabs, NMP use reduction versus 2022 · Reduction in NMP use against 2022

83.4 % × 1 · `83.4 ≥ 80`

Below the milestone, defer the next recipe and review substitution progress.

[umc-sustainability-fy2025-en](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Reports/CS_Report_English_pdf/2025_CSR_report_eng/UMC-2025-EN-elink.pdf) · FY2025 English sustainability report · PDF p. 95, printed p. 94, NMP Replacement Plan · 2026-12-11

SHA-256 `d791472e31dfa5098bb9457f593073cc8b35b8b4390d933ba4c69b2299f8fc1f`

## Simulated control evidence

**Unmet** · Electrical performance, yield and reliability qualification signed for L3 on the intended product

Process integration engineer · Adverse · matched · prerequisite-unmet

Scenario change · none

If the record needs resolution · Reconcile trial lots with the product and submit the three qualification results for sign-off.

## Limits

Exposure limits, chemical handling and actual production authorization require separate review.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2303-solvent · tw-portfolio/1.0

`TW-011e8ac0bae28cbb8fdfbcba660b9683a92a2893bf12a60da49e4c64ba64cf2b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `08d9ed634e44709eede10456d306db7f703d19937cdfc1b1ee1fa9a8b21fc5ab`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 八吋產品可進入溶劑替代階段嗎？

**有條件可行** · 聯華電子股份有限公司 · TWSE 2303 · 47217677

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **有條件可行** · 將 L3 送產品替代審議
- **評估範圍內可行** · 暫不將 L3 納入放行清單，僅檢視既有試驗摘要

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

聯電集團八吋廠的既有產品與假設配方 L3，不推論十二吋廠或 Fab 12A 的進度。

假設製程委員會要求整體 NMP 替代進度達標，並逐一驗證配方。

83.4% 是 2025 年較 2022 年的 N-甲基吡咯烷酮用量降幅。製程簡化也可能降低用量，配方性能須另行驗證。

**假設** · 假設委員會僅在用量較基準年降低五分之四後，才審議下一配方，未實現的目標不列入。

## 公開資料與模擬比較

### 八吋廠 NMP 用量降低至少 80%

**符合** · 支持 · matched

2025 · 聯電集團全體八吋廠相較 2022 年的 NMP 用量降幅 · Reduction in NMP use against 2022

83.4 % × 1 · `83.4 ≥ 80`

未達里程碑時暫緩新配方，檢討替代進度。

[umc-sustainability-fy2025-en](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Reports/CS_Report_English_pdf/2025_CSR_report_eng/UMC-2025-EN-elink.pdf) · FY2025 English sustainability report · PDF p. 95, printed p. 94, NMP Replacement Plan · 2026-12-11

SHA-256 `d791472e31dfa5098bb9457f593073cc8b35b8b4390d933ba4c69b2299f8fc1f`

## 模擬控制證據

**待補** · L3 在指定產品的電性、良率與可靠度驗證已簽核

製程整合工程師 · 不支持 · matched · prerequisite-unmet

情境調整 · none

若證據尚待釐清 · 核對試驗批次與產品，提交三項驗證結果辦理簽核。

## 限制

暴露限值、化學品管理與量產授權仍須另行審查。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2303-solvent · tw-portfolio/1.0

`TW-011e8ac0bae28cbb8fdfbcba660b9683a92a2893bf12a60da49e4c64ba64cf2b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `08d9ed634e44709eede10456d306db7f703d19937cdfc1b1ee1fa9a8b21fc5ab`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Can an eight-inch product advance to solvent substitution?

**Ready within scope** · UMC · TWSE 2303 · 47217677

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Advance L3 for product substitution review
- **Ready within scope** · Leave L3 off the release list and review prior trial summaries

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

UMC Group eight-inch fabs, fictional recipe L3 for an existing eight-inch product. No inference about Fab 12A or a twelve-inch process.

A hypothetical process board requires evidence of sustained NMP substitution at portfolio level and separate qualification for each recipe.

The 83.4% figure measures reduced N-methylpyrrolidone use in 2025 against 2022. Lower use can also reflect process simplification. Recipe performance needs its own evidence.

**Assumptions** · The fictional board calls for four fifths less NMP use than in the baseline year before it will consider the next recipe. It gives no credit for goals.

## Public evidence and simulated comparisons

### Eight-inch NMP use fell at least 80%

**Met** · Supported · matched

2025 · UMC Group eight-inch fabs, NMP use reduction versus 2022 · Reduction in NMP use against 2022

83.4 % × 1 · `83.4 ≥ 80`

Below the milestone, defer the next recipe and review substitution progress.

[umc-sustainability-fy2025-en](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Reports/CS_Report_English_pdf/2025_CSR_report_eng/UMC-2025-EN-elink.pdf) · FY2025 English sustainability report · PDF p. 95, printed p. 94, NMP Replacement Plan · 2026-12-11

SHA-256 `d791472e31dfa5098bb9457f593073cc8b35b8b4390d933ba4c69b2299f8fc1f`

## Simulated control evidence

**Met** · Electrical performance, yield and reliability qualification signed for L3 on the intended product

Process integration engineer · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Reconcile trial lots with the product and submit the three qualification results for sign-off.

## Limits

Exposure limits, chemical handling and actual production authorization require separate review.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2303-solvent · tw-portfolio/1.0

`TW-2818ac0316d4a0e640cb1b40c859897ad1968e589400eff6559106540dd46d7c`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `7d533ee37225e36046aec03cbaf127e4da7a67a5d0b3cdc81c37acb27c1caaac`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 八吋產品可進入溶劑替代階段嗎？

**評估範圍內可行** · 聯華電子股份有限公司 · TWSE 2303 · 47217677

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 將 L3 送產品替代審議
- **評估範圍內可行** · 暫不將 L3 納入放行清單，僅檢視既有試驗摘要

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

聯電集團八吋廠的既有產品與假設配方 L3，不推論十二吋廠或 Fab 12A 的進度。

假設製程委員會要求整體 NMP 替代進度達標，並逐一驗證配方。

83.4% 是 2025 年較 2022 年的 N-甲基吡咯烷酮用量降幅。製程簡化也可能降低用量，配方性能須另行驗證。

**假設** · 假設委員會僅在用量較基準年降低五分之四後，才審議下一配方，未實現的目標不列入。

## 公開資料與模擬比較

### 八吋廠 NMP 用量降低至少 80%

**符合** · 支持 · matched

2025 · 聯電集團全體八吋廠相較 2022 年的 NMP 用量降幅 · Reduction in NMP use against 2022

83.4 % × 1 · `83.4 ≥ 80`

未達里程碑時暫緩新配方，檢討替代進度。

[umc-sustainability-fy2025-en](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Reports/CS_Report_English_pdf/2025_CSR_report_eng/UMC-2025-EN-elink.pdf) · FY2025 English sustainability report · PDF p. 95, printed p. 94, NMP Replacement Plan · 2026-12-11

SHA-256 `d791472e31dfa5098bb9457f593073cc8b35b8b4390d933ba4c69b2299f8fc1f`

## 模擬控制證據

**符合** · L3 在指定產品的電性、良率與可靠度驗證已簽核

製程整合工程師 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 核對試驗批次與產品，提交三項驗證結果辦理簽核。

## 限制

暴露限值、化學品管理與量產授權仍須另行審查。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2303-solvent · tw-portfolio/1.0

`TW-2818ac0316d4a0e640cb1b40c859897ad1968e589400eff6559106540dd46d7c`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `7d533ee37225e36046aec03cbaf127e4da7a67a5d0b3cdc81c37acb27c1caaac`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Can an eight-inch product advance to solvent substitution?

**Review required** · UMC · TWSE 2303 · 47217677

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Advance L3 for product substitution review
- **Ready within scope** · Leave L3 off the release list and review prior trial summaries

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

UMC Group eight-inch fabs, fictional recipe L3 for an existing eight-inch product. No inference about Fab 12A or a twelve-inch process.

A hypothetical process board requires evidence of sustained NMP substitution at portfolio level and separate qualification for each recipe.

The 83.4% figure measures reduced N-methylpyrrolidone use in 2025 against 2022. Lower use can also reflect process simplification. Recipe performance needs its own evidence.

**Assumptions** · The fictional board calls for four fifths less NMP use than in the baseline year before it will consider the next recipe. It gives no credit for goals.

## Public evidence and simulated comparisons

### Eight-inch NMP use fell at least 80%

**Met** · Supported · matched

2025 · UMC Group eight-inch fabs, NMP use reduction versus 2022 · Reduction in NMP use against 2022

83.4 % × 1 · `83.4 ≥ 80`

Below the milestone, defer the next recipe and review substitution progress.

[umc-sustainability-fy2025-en](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Reports/CS_Report_English_pdf/2025_CSR_report_eng/UMC-2025-EN-elink.pdf) · FY2025 English sustainability report · PDF p. 95, printed p. 94, NMP Replacement Plan · 2026-12-11

SHA-256 `d791472e31dfa5098bb9457f593073cc8b35b8b4390d933ba4c69b2299f8fc1f`

## Simulated control evidence

**Unresolved** · Electrical performance, yield and reliability qualification signed for L3 on the intended product

Process integration engineer · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Reconcile trial lots with the product and submit the three qualification results for sign-off.

## Limits

Exposure limits, chemical handling and actual production authorization require separate review.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2303-solvent · tw-portfolio/1.0

`TW-f945c6e0823d90135042bc8197930ed11a92ba53ffefbc1578262ccba704dd6d`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `714627d7bb470611550db772662a94f268bb93269789276f244b5f7e6eb006d2`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 八吋產品可進入溶劑替代階段嗎？

**待複核** · 聯華電子股份有限公司 · TWSE 2303 · 47217677

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 將 L3 送產品替代審議
- **評估範圍內可行** · 暫不將 L3 納入放行清單，僅檢視既有試驗摘要

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

聯電集團八吋廠的既有產品與假設配方 L3，不推論十二吋廠或 Fab 12A 的進度。

假設製程委員會要求整體 NMP 替代進度達標，並逐一驗證配方。

83.4% 是 2025 年較 2022 年的 N-甲基吡咯烷酮用量降幅。製程簡化也可能降低用量，配方性能須另行驗證。

**假設** · 假設委員會僅在用量較基準年降低五分之四後，才審議下一配方，未實現的目標不列入。

## 公開資料與模擬比較

### 八吋廠 NMP 用量降低至少 80%

**符合** · 支持 · matched

2025 · 聯電集團全體八吋廠相較 2022 年的 NMP 用量降幅 · Reduction in NMP use against 2022

83.4 % × 1 · `83.4 ≥ 80`

未達里程碑時暫緩新配方，檢討替代進度。

[umc-sustainability-fy2025-en](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Reports/CS_Report_English_pdf/2025_CSR_report_eng/UMC-2025-EN-elink.pdf) · FY2025 English sustainability report · PDF p. 95, printed p. 94, NMP Replacement Plan · 2026-12-11

SHA-256 `d791472e31dfa5098bb9457f593073cc8b35b8b4390d933ba4c69b2299f8fc1f`

## 模擬控制證據

**未釐清** · L3 在指定產品的電性、良率與可靠度驗證已簽核

製程整合工程師 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 核對試驗批次與產品，提交三項驗證結果辦理簽核。

## 限制

暴露限值、化學品管理與量產授權仍須另行審查。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2303-solvent · tw-portfolio/1.0

`TW-f945c6e0823d90135042bc8197930ed11a92ba53ffefbc1578262ccba704dd6d`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `714627d7bb470611550db772662a94f268bb93269789276f244b5f7e6eb006d2`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
