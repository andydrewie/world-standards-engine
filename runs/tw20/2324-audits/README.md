# 2324-audits

[Decision file](../../../cases/tw20/issuers/2324.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | conditional | condition-unmet |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2324-audits", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Keep the supplier follow-up sample at 25?

**Conditional** · Compal · TWSE 2324 · 21222725

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Conditional** · Approve the 25-supplier follow-up sample
- **Ready within scope** · Defer sampling and reconcile every prior finding

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Compal supplier assessment programme. A follow-up sample from the prior on-site cohort cannot qualify a new vendor.

Fictional audit charter. Use the issuer’s reported high-risk target to decide if sampling is allowed. Prior findings requiring individual follow-up must be covered.

Compal reported 4.1% high-risk suppliers against a target below 5% and 26 suppliers audited on site. The two figures describe different populations.

**Assumptions** · Assume 25 follow-up slots for a risk-based review. Require the strict target and at least 25 prior audited suppliers. No random-sampling assurance is claimed.

## Public evidence and simulated comparisons

### High-risk share stays below 5%

**Met** · Supported · matched

2025 · Compal supplier assessment programme in the ESG report · High-risk supplier proportion

4.1 % × 1 · `4.1 < 5`

Equality fails the strict criterion. Escalate to a full population review if necessary.

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed p. 21, PDF p. 22, Sustainable Achievements in 2025, supplier assessment, outcomes item 1 · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

### Prior on-site cohort contains at least 25 suppliers

**Met** · Supported · matched

2025 · Compal suppliers subject to on-site audit · Suppliers receiving on-site audits

26 suppliers × 1 · `26 ≥ 25`

Check the sampling frame before allocating slots. Do not add unrelated survey respondents.

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed pp. 21 and 28, PDF pp. 22 and 29, supplier assessment and stakeholder engagement · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

## Simulated control evidence

**Unmet** · Roster includes all mandatory corrective-action follow-ups

Supply chain audit manager · Adverse · matched · prerequisite-unmet

Scenario change · none

If the record needs resolution · Cross-check audited vendor IDs with the corrective-action register and revise the sample if anyone was omitted.

## Limits

Risk classification quality, supplier-level results and remaining audit capacity are unverified.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2324-audits · tw-portfolio/1.0

`TW-61069d2a1f122bfb8f0d8fe972072a19e13107fbb81b6e708fbfe88e6ebc6955`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `feb83cdb3f419f032ff653978900488d0c297f64b9c195f626a2d7d12fc04e25`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 供應商追蹤樣本可維持 25 家嗎？

**有條件可行** · 仁寶電腦工業股份有限公司 · TWSE 2324 · 21222725

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **有條件可行** · 核准追蹤 25 家供應商
- **評估範圍內可行** · 暫緩抽樣並逐項核對前次缺失

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

仁寶供應商評鑑計畫，前次實地稽核群體的追蹤抽樣不能作為新供應商資格認定。

假設稽核章程以公司揭露的高風險占比目標決定能否抽樣，須納入前次所有應個別追蹤的缺失。

仁寶揭露高風險供應商占 4.1%，目標低於 5%，並實地稽核 26 家。兩項數據母體不同。

**假設** · 假設有 25 個風險導向追蹤名額，須達嚴格目標且前次實地稽核至少 25 家。不主張具隨機抽樣確信效果。

## 公開資料與模擬比較

### 高風險占比低於 5%

**符合** · 支持 · matched

2025 · 仁寶永續報告供應商評鑑計畫 · High-risk supplier proportion

4.1 % × 1 · `4.1 < 5`

剛好 5% 仍未達標，必要時提報全面檢視。

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed p. 21, PDF p. 22, Sustainable Achievements in 2025, supplier assessment, outcomes item 1 · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

### 前次實地稽核至少 25 家

**符合** · 支持 · matched

2025 · 仁寶實地稽核供應商 · Suppliers receiving on-site audits

26 suppliers × 1 · `26 ≥ 25`

分派名額前應核對抽樣母體，不得混入無關問卷回覆者。

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed pp. 21 and 28, PDF pp. 22 and 29, supplier assessment and stakeholder engagement · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

## 模擬控制證據

**待補** · 抽樣名冊已涵蓋所有必追蹤的改善事項

供應鏈稽核經理 · 不支持 · matched · prerequisite-unmet

情境調整 · none

若證據尚待釐清 · 以改善清冊核對受稽廠商代號，漏列時應重訂樣本。

## 限制

尚未核實風險分類品質、個別供應商結果及剩餘稽核能量。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2324-audits · tw-portfolio/1.0

`TW-61069d2a1f122bfb8f0d8fe972072a19e13107fbb81b6e708fbfe88e6ebc6955`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `feb83cdb3f419f032ff653978900488d0c297f64b9c195f626a2d7d12fc04e25`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Keep the supplier follow-up sample at 25?

**Ready within scope** · Compal · TWSE 2324 · 21222725

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Approve the 25-supplier follow-up sample
- **Ready within scope** · Defer sampling and reconcile every prior finding

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Compal supplier assessment programme. A follow-up sample from the prior on-site cohort cannot qualify a new vendor.

Fictional audit charter. Use the issuer’s reported high-risk target to decide if sampling is allowed. Prior findings requiring individual follow-up must be covered.

Compal reported 4.1% high-risk suppliers against a target below 5% and 26 suppliers audited on site. The two figures describe different populations.

**Assumptions** · Assume 25 follow-up slots for a risk-based review. Require the strict target and at least 25 prior audited suppliers. No random-sampling assurance is claimed.

## Public evidence and simulated comparisons

### High-risk share stays below 5%

**Met** · Supported · matched

2025 · Compal supplier assessment programme in the ESG report · High-risk supplier proportion

4.1 % × 1 · `4.1 < 5`

Equality fails the strict criterion. Escalate to a full population review if necessary.

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed p. 21, PDF p. 22, Sustainable Achievements in 2025, supplier assessment, outcomes item 1 · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

### Prior on-site cohort contains at least 25 suppliers

**Met** · Supported · matched

2025 · Compal suppliers subject to on-site audit · Suppliers receiving on-site audits

26 suppliers × 1 · `26 ≥ 25`

Check the sampling frame before allocating slots. Do not add unrelated survey respondents.

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed pp. 21 and 28, PDF pp. 22 and 29, supplier assessment and stakeholder engagement · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

## Simulated control evidence

**Met** · Roster includes all mandatory corrective-action follow-ups

Supply chain audit manager · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Cross-check audited vendor IDs with the corrective-action register and revise the sample if anyone was omitted.

## Limits

Risk classification quality, supplier-level results and remaining audit capacity are unverified.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2324-audits · tw-portfolio/1.0

`TW-f4b635bd4b50a45a835823e663c6daf7a45c1530aa45b71496f1f3503a684199`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `9ae6c64a50427d028001029f51ca09432d75b95aa0142bb8dd15e550bde4a8d6`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 供應商追蹤樣本可維持 25 家嗎？

**評估範圍內可行** · 仁寶電腦工業股份有限公司 · TWSE 2324 · 21222725

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 核准追蹤 25 家供應商
- **評估範圍內可行** · 暫緩抽樣並逐項核對前次缺失

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

仁寶供應商評鑑計畫，前次實地稽核群體的追蹤抽樣不能作為新供應商資格認定。

假設稽核章程以公司揭露的高風險占比目標決定能否抽樣，須納入前次所有應個別追蹤的缺失。

仁寶揭露高風險供應商占 4.1%，目標低於 5%，並實地稽核 26 家。兩項數據母體不同。

**假設** · 假設有 25 個風險導向追蹤名額，須達嚴格目標且前次實地稽核至少 25 家。不主張具隨機抽樣確信效果。

## 公開資料與模擬比較

### 高風險占比低於 5%

**符合** · 支持 · matched

2025 · 仁寶永續報告供應商評鑑計畫 · High-risk supplier proportion

4.1 % × 1 · `4.1 < 5`

剛好 5% 仍未達標，必要時提報全面檢視。

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed p. 21, PDF p. 22, Sustainable Achievements in 2025, supplier assessment, outcomes item 1 · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

### 前次實地稽核至少 25 家

**符合** · 支持 · matched

2025 · 仁寶實地稽核供應商 · Suppliers receiving on-site audits

26 suppliers × 1 · `26 ≥ 25`

分派名額前應核對抽樣母體，不得混入無關問卷回覆者。

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed pp. 21 and 28, PDF pp. 22 and 29, supplier assessment and stakeholder engagement · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

## 模擬控制證據

**符合** · 抽樣名冊已涵蓋所有必追蹤的改善事項

供應鏈稽核經理 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 以改善清冊核對受稽廠商代號，漏列時應重訂樣本。

## 限制

尚未核實風險分類品質、個別供應商結果及剩餘稽核能量。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2324-audits · tw-portfolio/1.0

`TW-f4b635bd4b50a45a835823e663c6daf7a45c1530aa45b71496f1f3503a684199`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `9ae6c64a50427d028001029f51ca09432d75b95aa0142bb8dd15e550bde4a8d6`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Keep the supplier follow-up sample at 25?

**Review required** · Compal · TWSE 2324 · 21222725

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Approve the 25-supplier follow-up sample
- **Ready within scope** · Defer sampling and reconcile every prior finding

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Compal supplier assessment programme. A follow-up sample from the prior on-site cohort cannot qualify a new vendor.

Fictional audit charter. Use the issuer’s reported high-risk target to decide if sampling is allowed. Prior findings requiring individual follow-up must be covered.

Compal reported 4.1% high-risk suppliers against a target below 5% and 26 suppliers audited on site. The two figures describe different populations.

**Assumptions** · Assume 25 follow-up slots for a risk-based review. Require the strict target and at least 25 prior audited suppliers. No random-sampling assurance is claimed.

## Public evidence and simulated comparisons

### High-risk share stays below 5%

**Met** · Supported · matched

2025 · Compal supplier assessment programme in the ESG report · High-risk supplier proportion

4.1 % × 1 · `4.1 < 5`

Equality fails the strict criterion. Escalate to a full population review if necessary.

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed p. 21, PDF p. 22, Sustainable Achievements in 2025, supplier assessment, outcomes item 1 · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

### Prior on-site cohort contains at least 25 suppliers

**Met** · Supported · matched

2025 · Compal suppliers subject to on-site audit · Suppliers receiving on-site audits

26 suppliers × 1 · `26 ≥ 25`

Check the sampling frame before allocating slots. Do not add unrelated survey respondents.

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed pp. 21 and 28, PDF pp. 22 and 29, supplier assessment and stakeholder engagement · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

## Simulated control evidence

**Unresolved** · Roster includes all mandatory corrective-action follow-ups

Supply chain audit manager · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Cross-check audited vendor IDs with the corrective-action register and revise the sample if anyone was omitted.

## Limits

Risk classification quality, supplier-level results and remaining audit capacity are unverified.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2324-audits · tw-portfolio/1.0

`TW-0823d22a118089198524a9257671a9d3c81f9a1980c5c4a556a4094809d7e9d3`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `be4affc331b858102d5d402a6b8628af7db05a69d109025cb669bcf7461f0447`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 供應商追蹤樣本可維持 25 家嗎？

**待複核** · 仁寶電腦工業股份有限公司 · TWSE 2324 · 21222725

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 核准追蹤 25 家供應商
- **評估範圍內可行** · 暫緩抽樣並逐項核對前次缺失

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

仁寶供應商評鑑計畫，前次實地稽核群體的追蹤抽樣不能作為新供應商資格認定。

假設稽核章程以公司揭露的高風險占比目標決定能否抽樣，須納入前次所有應個別追蹤的缺失。

仁寶揭露高風險供應商占 4.1%，目標低於 5%，並實地稽核 26 家。兩項數據母體不同。

**假設** · 假設有 25 個風險導向追蹤名額，須達嚴格目標且前次實地稽核至少 25 家。不主張具隨機抽樣確信效果。

## 公開資料與模擬比較

### 高風險占比低於 5%

**符合** · 支持 · matched

2025 · 仁寶永續報告供應商評鑑計畫 · High-risk supplier proportion

4.1 % × 1 · `4.1 < 5`

剛好 5% 仍未達標，必要時提報全面檢視。

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed p. 21, PDF p. 22, Sustainable Achievements in 2025, supplier assessment, outcomes item 1 · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

### 前次實地稽核至少 25 家

**符合** · 支持 · matched

2025 · 仁寶實地稽核供應商 · Suppliers receiving on-site audits

26 suppliers × 1 · `26 ≥ 25`

分派名額前應核對抽樣母體，不得混入無關問卷回覆者。

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed pp. 21 and 28, PDF pp. 22 and 29, supplier assessment and stakeholder engagement · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

## 模擬控制證據

**未釐清** · 抽樣名冊已涵蓋所有必追蹤的改善事項

供應鏈稽核經理 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 以改善清冊核對受稽廠商代號，漏列時應重訂樣本。

## 限制

尚未核實風險分類品質、個別供應商結果及剩餘稽核能量。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2324-audits · tw-portfolio/1.0

`TW-0823d22a118089198524a9257671a9d3c81f9a1980c5c4a556a4094809d7e9d3`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `be4affc331b858102d5d402a6b8628af7db05a69d109025cb669bcf7461f0447`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
