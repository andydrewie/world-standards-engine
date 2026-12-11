# 2324-water

[Decision file](../../../cases/tw20/issuers/2324.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | review-required | unresolved |
| 2026-12-19 | blocked-under-assessed-rules | blocked |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2324-water", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Add a cooling shift at a Kunshan assembly site?

**Review required** · Compal · TWSE 2324 · 21222725

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Approve the additional shift schedule
- **Ready within scope** · Hold the shift and model reduced cooling demand

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

A fictional Kunshan cooling-tower shift. Compal’s portfolio statistic selects the governance tier. It does not identify a plant or subsidiary as approved.

Fictional continuity rule. Facilities must check local water availability when at least 40% of portfolio withdrawals occur in the highest stress category.

The 46.8% refers to total withdrawal in extremely stressed areas. The report names Kunshan and discusses cooling towers. The area stress classification and a site’s water budget are separate facts.

**Assumptions** · Assume one extra shift requires make-up water. Two-fifths of withdrawals in this category triggers a dry-season review.

## Public evidence and simulated comparisons

### At least 40% of withdrawals in extremely stressed areas

**Control trigger** · Supported · matched

2025 · Compal global operational sites in the issuer water risk analysis · Share of total water withdrawal in areas of extremely high water stress

46.8 % × 1 · `46.8 ≥ 40`

Check dry-season headroom for the actual site. An aggregate percentage cannot supply it.

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed p. 131, PDF p. 132, §5.4.2, Identification and Concentration of Extremely High-Risk Areas · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

## Simulated control evidence

**Unresolved** · Site water balance covers incremental demand under dry-season restrictions

Site utilities manager · Unknown · matched · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Match the operator, withdrawal allocation and metered peak demand. Redesign the shift if the dry-season allocation is insufficient.

## Limits

Local abstraction rights, discharge conditions and facility-level stress scores remain outside this assessment.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2324-water · tw-portfolio/1.0

`TW-934365472a1a4baeb8d117ec3d3b4a65bebdf5c41a267f2bc72e2ef3eb0d77e8`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `01b857a1297e76fed242cd758e0a1f698928dea2c4689b99c33548d383a06810`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 崑山組裝據點可增加冷卻設備運轉班次嗎？

**待複核** · 仁寶電腦工業股份有限公司 · TWSE 2324 · 21222725

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 核准增加運轉班次
- **評估範圍內可行** · 暫緩增班，僅模擬降載需求

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設在崑山增開冷卻塔班次，仁寶整體統計只供決定管理層級，無法認定個別廠區或子公司已獲批准。

假設營運持續規則要求極高壓力地區占整體取水至少四成時，廠務須審查當地供水能力。

46.8% 為極高水壓力地區占總取水量的比率。報告提及崑山及冷卻塔，區域壓力分級與單一據點用水預算仍須分辨。

**假設** · 假設增加一班需補充用水，該類地區取水占比達五分之二即啟動枯水期審查。

## 公開資料與模擬比較

### 極高水壓力地區取水占比達四成

**控制啟動條件** · 支持 · matched

2025 · 仁寶水風險分析所涵蓋全球營運據點 · Share of total water withdrawal in areas of extremely high water stress

46.8 % × 1 · `46.8 ≥ 40`

核查該廠枯水期用水餘裕，整體占比無法取代廠級證據。

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed p. 131, PDF p. 132, §5.4.2, Identification and Concentration of Extremely High-Risk Areas · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

## 模擬控制證據

**未釐清** · 枯水期限制下廠級水量平衡仍可涵蓋新增需求

廠務公用系統主管 · 未知 · matched · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 核對營運主體、取水配額及尖峰計量，枯水期額度不足時重排班次。

## 限制

當地取水權、排放條件與個別廠區壓力評分未納入本次評估。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2324-water · tw-portfolio/1.0

`TW-934365472a1a4baeb8d117ec3d3b4a65bebdf5c41a267f2bc72e2ef3eb0d77e8`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `01b857a1297e76fed242cd758e0a1f698928dea2c4689b99c33548d383a06810`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Add a cooling shift at a Kunshan assembly site?

**Blocked** · Compal · TWSE 2324 · 21222725

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Blocked** · Approve the additional shift schedule
- **Ready within scope** · Hold the shift and model reduced cooling demand

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

A fictional Kunshan cooling-tower shift. Compal’s portfolio statistic selects the governance tier. It does not identify a plant or subsidiary as approved.

Fictional continuity rule. Facilities must check local water availability when at least 40% of portfolio withdrawals occur in the highest stress category.

The 46.8% refers to total withdrawal in extremely stressed areas. The report names Kunshan and discusses cooling towers. The area stress classification and a site’s water budget are separate facts.

**Assumptions** · Assume one extra shift requires make-up water. Two-fifths of withdrawals in this category triggers a dry-season review.

## Public evidence and simulated comparisons

### At least 40% of withdrawals in extremely stressed areas

**Control trigger** · Supported · matched

2025 · Compal global operational sites in the issuer water risk analysis · Share of total water withdrawal in areas of extremely high water stress

46.8 % × 1 · `46.8 ≥ 40`

Check dry-season headroom for the actual site. An aggregate percentage cannot supply it.

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed p. 131, PDF p. 132, §5.4.2, Identification and Concentration of Extremely High-Risk Areas · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

## Simulated control evidence

**Blocked** · Site water balance covers incremental demand under dry-season restrictions

Site utilities manager · Adverse · matched · mandatory-constraint-unmet

Scenario change · none

If the record needs resolution · Match the operator, withdrawal allocation and metered peak demand. Redesign the shift if the dry-season allocation is insufficient.

## Limits

Local abstraction rights, discharge conditions and facility-level stress scores remain outside this assessment.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2324-water · tw-portfolio/1.0

`TW-16eb6bda969c3a83a09ec310f3caa318e834e3b050ee2fd2e2fda34d93fa69ca`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `4d2c6f75d7c2ade30d02986fe91d5db512a94ec117558711cb7b4612a41d36ef`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 崑山組裝據點可增加冷卻設備運轉班次嗎？

**受阻** · 仁寶電腦工業股份有限公司 · TWSE 2324 · 21222725

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **受阻** · 核准增加運轉班次
- **評估範圍內可行** · 暫緩增班，僅模擬降載需求

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設在崑山增開冷卻塔班次，仁寶整體統計只供決定管理層級，無法認定個別廠區或子公司已獲批准。

假設營運持續規則要求極高壓力地區占整體取水至少四成時，廠務須審查當地供水能力。

46.8% 為極高水壓力地區占總取水量的比率。報告提及崑山及冷卻塔，區域壓力分級與單一據點用水預算仍須分辨。

**假設** · 假設增加一班需補充用水，該類地區取水占比達五分之二即啟動枯水期審查。

## 公開資料與模擬比較

### 極高水壓力地區取水占比達四成

**控制啟動條件** · 支持 · matched

2025 · 仁寶水風險分析所涵蓋全球營運據點 · Share of total water withdrawal in areas of extremely high water stress

46.8 % × 1 · `46.8 ≥ 40`

核查該廠枯水期用水餘裕，整體占比無法取代廠級證據。

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed p. 131, PDF p. 132, §5.4.2, Identification and Concentration of Extremely High-Risk Areas · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

## 模擬控制證據

**受阻** · 枯水期限制下廠級水量平衡仍可涵蓋新增需求

廠務公用系統主管 · 不支持 · matched · mandatory-constraint-unmet

情境調整 · none

若證據尚待釐清 · 核對營運主體、取水配額及尖峰計量，枯水期額度不足時重排班次。

## 限制

當地取水權、排放條件與個別廠區壓力評分未納入本次評估。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2324-water · tw-portfolio/1.0

`TW-16eb6bda969c3a83a09ec310f3caa318e834e3b050ee2fd2e2fda34d93fa69ca`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `4d2c6f75d7c2ade30d02986fe91d5db512a94ec117558711cb7b4612a41d36ef`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Add a cooling shift at a Kunshan assembly site?

**Review required** · Compal · TWSE 2324 · 21222725

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Approve the additional shift schedule
- **Ready within scope** · Hold the shift and model reduced cooling demand

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

A fictional Kunshan cooling-tower shift. Compal’s portfolio statistic selects the governance tier. It does not identify a plant or subsidiary as approved.

Fictional continuity rule. Facilities must check local water availability when at least 40% of portfolio withdrawals occur in the highest stress category.

The 46.8% refers to total withdrawal in extremely stressed areas. The report names Kunshan and discusses cooling towers. The area stress classification and a site’s water budget are separate facts.

**Assumptions** · Assume one extra shift requires make-up water. Two-fifths of withdrawals in this category triggers a dry-season review.

## Public evidence and simulated comparisons

### At least 40% of withdrawals in extremely stressed areas

**Control trigger** · Supported · matched

2025 · Compal global operational sites in the issuer water risk analysis · Share of total water withdrawal in areas of extremely high water stress

46.8 % × 1 · `46.8 ≥ 40`

Check dry-season headroom for the actual site. An aggregate percentage cannot supply it.

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed p. 131, PDF p. 132, §5.4.2, Identification and Concentration of Extremely High-Risk Areas · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

## Simulated control evidence

**Unresolved** · Site water balance covers incremental demand under dry-season restrictions

Site utilities manager · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Match the operator, withdrawal allocation and metered peak demand. Redesign the shift if the dry-season allocation is insufficient.

## Limits

Local abstraction rights, discharge conditions and facility-level stress scores remain outside this assessment.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2324-water · tw-portfolio/1.0

`TW-cb93614a224d892409a6145dc78ce6fa7d1af3180b7f852b9d5ac968e9ae4973`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `a6a18df5fe5b22f70271dbd332fc4e1bbade772859a0ca2381b6abb5efe96dda`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 崑山組裝據點可增加冷卻設備運轉班次嗎？

**待複核** · 仁寶電腦工業股份有限公司 · TWSE 2324 · 21222725

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 核准增加運轉班次
- **評估範圍內可行** · 暫緩增班，僅模擬降載需求

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設在崑山增開冷卻塔班次，仁寶整體統計只供決定管理層級，無法認定個別廠區或子公司已獲批准。

假設營運持續規則要求極高壓力地區占整體取水至少四成時，廠務須審查當地供水能力。

46.8% 為極高水壓力地區占總取水量的比率。報告提及崑山及冷卻塔，區域壓力分級與單一據點用水預算仍須分辨。

**假設** · 假設增加一班需補充用水，該類地區取水占比達五分之二即啟動枯水期審查。

## 公開資料與模擬比較

### 極高水壓力地區取水占比達四成

**控制啟動條件** · 支持 · matched

2025 · 仁寶水風險分析所涵蓋全球營運據點 · Share of total water withdrawal in areas of extremely high water stress

46.8 % × 1 · `46.8 ≥ 40`

核查該廠枯水期用水餘裕，整體占比無法取代廠級證據。

[2324-esg](https://www.compal.com/esg/media/reports/pdf-files/Compal_ESG2025_EN_Web0819.pdf) · Compal ESG Report 2025, English, August 2026 · Printed p. 131, PDF p. 132, §5.4.2, Identification and Concentration of Extremely High-Risk Areas · 2026-12-12

SHA-256 `f6f4765a246ec04114a5554e9f857020e4cabcdeb1290687e034d1035637be5d`

## 模擬控制證據

**未釐清** · 枯水期限制下廠級水量平衡仍可涵蓋新增需求

廠務公用系統主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 核對營運主體、取水配額及尖峰計量，枯水期額度不足時重排班次。

## 限制

當地取水權、排放條件與個別廠區壓力評分未納入本次評估。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2324-water · tw-portfolio/1.0

`TW-cb93614a224d892409a6145dc78ce6fa7d1af3180b7f852b9d5ac968e9ae4973`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `a6a18df5fe5b22f70271dbd332fc4e1bbade772859a0ca2381b6abb5efe96dda`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
