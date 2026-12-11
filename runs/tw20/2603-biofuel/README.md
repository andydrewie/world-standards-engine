# 2603-biofuel

[Decision file](../../../cases/tw20/issuers/2603.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | review-required | unresolved |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2603-biofuel", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Include an Asia–Europe green fuel allocation?

**Review required** · Evergreen Marine · TWSE 2603 · 11337775

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Include the pilot allocation in the customer file
- **Ready within scope** · Leave the shipment unallocated for review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Evergreen Marine trial customer allocation for an Asia–Europe voyage. The benchmark uses consolidated Scope 1, separate from vessel emissions.

A fictional shipping desk checks the issuer’s stated green fuel project routes and verification process before allocating a trial consignment.

The project describes ISCC biofuel, ClassNK fuel verification and customer certificates verified by PwC. Group emissions size the trial only. They cannot establish fuel use or a customer reduction.

**Assumptions** · To limit trial size, the desk caps the hypothetical 1,200 tCO₂e allocation at 0.01% of FY2025 consolidated Scope 1. A listed route requires a voyage-specific verification bundle.

## Public evidence and simulated comparisons

### Pilot fits the scale cap

**Met** · Supported · matched

2025 · group · 範疇一排放量(噸CO2e)

12365411.4391 tCO2e × 0.0001 · `1236.54114391 ≥ 1200`

Reduce the proposed allocation if one ten-thousandth of the group benchmark is smaller.

[t187ap46_L_1](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_1) · 6b1c6bad-9ada8 · 2603 / 範疇一排放量(噸CO2e) · 2026-12-12

SHA-256 `7917a6121d4e17963092cde9da4e25361cfd40f201848c58a87ce5d16a970f75`

### Program names Asia–Europe

**Met** · Supported · matched

2025 · Evergreen green fuel project, Asia–Europe · Asia–Europe named for the project starting in 2025

1 documented route pair × 1 · `1 = 1`

Require matching fuel verification and an allocation certificate before attributing any reduction.

[evergreen-fuel](https://www.evergreen-marine.com/emc/aboutevergreen/jsp/EMC_GreenFuelProject.jsp?lang=en) · Issuer program from 2025, December 2026 snapshot · Green Fuel Project, Routes between Asia and Europe and Green fuels used will undergo professional verification · 2026-12-12

SHA-256 `2c0997baeaa6d5877950319e6c45750451485cba5b5f54af96a473336d5261d5`

## Simulated control evidence

**Unresolved** · Voyage, fuel and customer certificate refer to the same allocation

Green fuel allocation manager · Unknown · matched · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Match the booking to the ISCC lot, ClassNK verification and PwC-verified customer certificate. Check for prior allocations.

## Limits

No emissions reduction, accounting treatment or regulatory credit is established here.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2603-biofuel · tw-portfolio/1.0

`TW-2528c52ab9a203cf09272bd1bcce5df975fc1357db64756283736c614545265c`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `c72bba3795337b26fc1577d52e1ef6b93a2cfbe00a54f6a41d1a8d512de5cdd7`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 可納入亞歐航線綠色燃料配額嗎？

**待複核** · 長榮海運股份有限公司 · TWSE 2603 · 11337775

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 將試案配額納入客戶檔案
- **評估範圍內可行** · 暫不分配，留待複核

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

長榮海運亞歐航次客戶配額試案。採合併範疇一作規模基準，另行辨識單船排放。

假設的航運專案小組在分配試辦貨載前核對公司揭露的綠色燃料航線與查證流程。

專案提到 ISCC 生質燃料、ClassNK 燃料查證及經 PwC 查證的客戶憑證。集團排放僅用於界定試案規模，無法證明用油或客戶減量。

**假設** · 假設試案配額為 1,200 噸 CO₂e，上限為二〇二五年度合併範疇一的 0.01%。列名航線須另備該航次查證文件。

## 公開資料與模擬比較

### 試案未超規模上限

**符合** · 支持 · matched

2025 · 已完成合併財務報表之母子公司 · 範疇一排放量(噸CO2e)

12365411.4391 tCO2e × 0.0001 · `1236.54114391 ≥ 1200`

若集團基準的萬分之一較小，須下修擬議配額。

[t187ap46_L_1](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_1) · 6b1c6bad-9ada8 · 2603 / 範疇一排放量(噸CO2e) · 2026-12-12

SHA-256 `7917a6121d4e17963092cde9da4e25361cfd40f201848c58a87ce5d16a970f75`

### 專案列出亞歐航線

**符合** · 支持 · matched

2025 · 長榮海運綠色燃料專案亞洲至歐洲航線 · Asia–Europe named for the project starting in 2025

1 documented route pair × 1 · `1 = 1`

歸屬減量前須核對燃料查證及配額憑證。

[evergreen-fuel](https://www.evergreen-marine.com/emc/aboutevergreen/jsp/EMC_GreenFuelProject.jsp?lang=en) · Issuer program from 2025, December 2026 snapshot · Green Fuel Project, Routes between Asia and Europe and Green fuels used will undergo professional verification · 2026-12-12

SHA-256 `2c0997baeaa6d5877950319e6c45750451485cba5b5f54af96a473336d5261d5`

## 模擬控制證據

**未釐清** · 航次、燃料及客戶憑證對應同一配額

綠色燃料配額經理 · 未知 · matched · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 核對訂艙、生質燃料批次、ISCC 與 ClassNK 文件及經 PwC 查證的客戶憑證，並檢查是否曾分配。

## 限制

本案未認定減量成效、會計處理或法規抵減資格。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2603-biofuel · tw-portfolio/1.0

`TW-2528c52ab9a203cf09272bd1bcce5df975fc1357db64756283736c614545265c`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `c72bba3795337b26fc1577d52e1ef6b93a2cfbe00a54f6a41d1a8d512de5cdd7`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Include an Asia–Europe green fuel allocation?

**Ready within scope** · Evergreen Marine · TWSE 2603 · 11337775

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Include the pilot allocation in the customer file
- **Ready within scope** · Leave the shipment unallocated for review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Evergreen Marine trial customer allocation for an Asia–Europe voyage. The benchmark uses consolidated Scope 1, separate from vessel emissions.

A fictional shipping desk checks the issuer’s stated green fuel project routes and verification process before allocating a trial consignment.

The project describes ISCC biofuel, ClassNK fuel verification and customer certificates verified by PwC. Group emissions size the trial only. They cannot establish fuel use or a customer reduction.

**Assumptions** · To limit trial size, the desk caps the hypothetical 1,200 tCO₂e allocation at 0.01% of FY2025 consolidated Scope 1. A listed route requires a voyage-specific verification bundle.

## Public evidence and simulated comparisons

### Pilot fits the scale cap

**Met** · Supported · matched

2025 · group · 範疇一排放量(噸CO2e)

12365411.4391 tCO2e × 0.0001 · `1236.54114391 ≥ 1200`

Reduce the proposed allocation if one ten-thousandth of the group benchmark is smaller.

[t187ap46_L_1](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_1) · 6b1c6bad-9ada8 · 2603 / 範疇一排放量(噸CO2e) · 2026-12-12

SHA-256 `7917a6121d4e17963092cde9da4e25361cfd40f201848c58a87ce5d16a970f75`

### Program names Asia–Europe

**Met** · Supported · matched

2025 · Evergreen green fuel project, Asia–Europe · Asia–Europe named for the project starting in 2025

1 documented route pair × 1 · `1 = 1`

Require matching fuel verification and an allocation certificate before attributing any reduction.

[evergreen-fuel](https://www.evergreen-marine.com/emc/aboutevergreen/jsp/EMC_GreenFuelProject.jsp?lang=en) · Issuer program from 2025, December 2026 snapshot · Green Fuel Project, Routes between Asia and Europe and Green fuels used will undergo professional verification · 2026-12-12

SHA-256 `2c0997baeaa6d5877950319e6c45750451485cba5b5f54af96a473336d5261d5`

## Simulated control evidence

**Met** · Voyage, fuel and customer certificate refer to the same allocation

Green fuel allocation manager · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Match the booking to the ISCC lot, ClassNK verification and PwC-verified customer certificate. Check for prior allocations.

## Limits

No emissions reduction, accounting treatment or regulatory credit is established here.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2603-biofuel · tw-portfolio/1.0

`TW-baa882937a7f82ccc9041cbb44ceef2dbbc211efbed9b1c3f3647782ed672889`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `a77277df39364ea6aa499c0436c91455b64bdde73b75d2d38737835691b80365`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 可納入亞歐航線綠色燃料配額嗎？

**評估範圍內可行** · 長榮海運股份有限公司 · TWSE 2603 · 11337775

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 將試案配額納入客戶檔案
- **評估範圍內可行** · 暫不分配，留待複核

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

長榮海運亞歐航次客戶配額試案。採合併範疇一作規模基準，另行辨識單船排放。

假設的航運專案小組在分配試辦貨載前核對公司揭露的綠色燃料航線與查證流程。

專案提到 ISCC 生質燃料、ClassNK 燃料查證及經 PwC 查證的客戶憑證。集團排放僅用於界定試案規模，無法證明用油或客戶減量。

**假設** · 假設試案配額為 1,200 噸 CO₂e，上限為二〇二五年度合併範疇一的 0.01%。列名航線須另備該航次查證文件。

## 公開資料與模擬比較

### 試案未超規模上限

**符合** · 支持 · matched

2025 · 已完成合併財務報表之母子公司 · 範疇一排放量(噸CO2e)

12365411.4391 tCO2e × 0.0001 · `1236.54114391 ≥ 1200`

若集團基準的萬分之一較小，須下修擬議配額。

[t187ap46_L_1](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_1) · 6b1c6bad-9ada8 · 2603 / 範疇一排放量(噸CO2e) · 2026-12-12

SHA-256 `7917a6121d4e17963092cde9da4e25361cfd40f201848c58a87ce5d16a970f75`

### 專案列出亞歐航線

**符合** · 支持 · matched

2025 · 長榮海運綠色燃料專案亞洲至歐洲航線 · Asia–Europe named for the project starting in 2025

1 documented route pair × 1 · `1 = 1`

歸屬減量前須核對燃料查證及配額憑證。

[evergreen-fuel](https://www.evergreen-marine.com/emc/aboutevergreen/jsp/EMC_GreenFuelProject.jsp?lang=en) · Issuer program from 2025, December 2026 snapshot · Green Fuel Project, Routes between Asia and Europe and Green fuels used will undergo professional verification · 2026-12-12

SHA-256 `2c0997baeaa6d5877950319e6c45750451485cba5b5f54af96a473336d5261d5`

## 模擬控制證據

**符合** · 航次、燃料及客戶憑證對應同一配額

綠色燃料配額經理 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 核對訂艙、生質燃料批次、ISCC 與 ClassNK 文件及經 PwC 查證的客戶憑證，並檢查是否曾分配。

## 限制

本案未認定減量成效、會計處理或法規抵減資格。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2603-biofuel · tw-portfolio/1.0

`TW-baa882937a7f82ccc9041cbb44ceef2dbbc211efbed9b1c3f3647782ed672889`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `a77277df39364ea6aa499c0436c91455b64bdde73b75d2d38737835691b80365`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Include an Asia–Europe green fuel allocation?

**Review required** · Evergreen Marine · TWSE 2603 · 11337775

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Include the pilot allocation in the customer file
- **Ready within scope** · Leave the shipment unallocated for review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Evergreen Marine trial customer allocation for an Asia–Europe voyage. The benchmark uses consolidated Scope 1, separate from vessel emissions.

A fictional shipping desk checks the issuer’s stated green fuel project routes and verification process before allocating a trial consignment.

The project describes ISCC biofuel, ClassNK fuel verification and customer certificates verified by PwC. Group emissions size the trial only. They cannot establish fuel use or a customer reduction.

**Assumptions** · To limit trial size, the desk caps the hypothetical 1,200 tCO₂e allocation at 0.01% of FY2025 consolidated Scope 1. A listed route requires a voyage-specific verification bundle.

## Public evidence and simulated comparisons

### Pilot fits the scale cap

**Met** · Supported · matched

2025 · group · 範疇一排放量(噸CO2e)

12365411.4391 tCO2e × 0.0001 · `1236.54114391 ≥ 1200`

Reduce the proposed allocation if one ten-thousandth of the group benchmark is smaller.

[t187ap46_L_1](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_1) · 6b1c6bad-9ada8 · 2603 / 範疇一排放量(噸CO2e) · 2026-12-12

SHA-256 `7917a6121d4e17963092cde9da4e25361cfd40f201848c58a87ce5d16a970f75`

### Program names Asia–Europe

**Met** · Supported · matched

2025 · Evergreen green fuel project, Asia–Europe · Asia–Europe named for the project starting in 2025

1 documented route pair × 1 · `1 = 1`

Require matching fuel verification and an allocation certificate before attributing any reduction.

[evergreen-fuel](https://www.evergreen-marine.com/emc/aboutevergreen/jsp/EMC_GreenFuelProject.jsp?lang=en) · Issuer program from 2025, December 2026 snapshot · Green Fuel Project, Routes between Asia and Europe and Green fuels used will undergo professional verification · 2026-12-12

SHA-256 `2c0997baeaa6d5877950319e6c45750451485cba5b5f54af96a473336d5261d5`

## Simulated control evidence

**Unresolved** · Voyage, fuel and customer certificate refer to the same allocation

Green fuel allocation manager · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Match the booking to the ISCC lot, ClassNK verification and PwC-verified customer certificate. Check for prior allocations.

## Limits

No emissions reduction, accounting treatment or regulatory credit is established here.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2603-biofuel · tw-portfolio/1.0

`TW-2d8812104177ad27ad955256755b1526302bc2c8a3f93720039de373f1581761`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `117e1f0728f83393da5ea86e61f2ba54b3b0b6d0cf506f22a08bbecc53c7cbf3`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 可納入亞歐航線綠色燃料配額嗎？

**待複核** · 長榮海運股份有限公司 · TWSE 2603 · 11337775

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 將試案配額納入客戶檔案
- **評估範圍內可行** · 暫不分配，留待複核

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

長榮海運亞歐航次客戶配額試案。採合併範疇一作規模基準，另行辨識單船排放。

假設的航運專案小組在分配試辦貨載前核對公司揭露的綠色燃料航線與查證流程。

專案提到 ISCC 生質燃料、ClassNK 燃料查證及經 PwC 查證的客戶憑證。集團排放僅用於界定試案規模，無法證明用油或客戶減量。

**假設** · 假設試案配額為 1,200 噸 CO₂e，上限為二〇二五年度合併範疇一的 0.01%。列名航線須另備該航次查證文件。

## 公開資料與模擬比較

### 試案未超規模上限

**符合** · 支持 · matched

2025 · 已完成合併財務報表之母子公司 · 範疇一排放量(噸CO2e)

12365411.4391 tCO2e × 0.0001 · `1236.54114391 ≥ 1200`

若集團基準的萬分之一較小，須下修擬議配額。

[t187ap46_L_1](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_1) · 6b1c6bad-9ada8 · 2603 / 範疇一排放量(噸CO2e) · 2026-12-12

SHA-256 `7917a6121d4e17963092cde9da4e25361cfd40f201848c58a87ce5d16a970f75`

### 專案列出亞歐航線

**符合** · 支持 · matched

2025 · 長榮海運綠色燃料專案亞洲至歐洲航線 · Asia–Europe named for the project starting in 2025

1 documented route pair × 1 · `1 = 1`

歸屬減量前須核對燃料查證及配額憑證。

[evergreen-fuel](https://www.evergreen-marine.com/emc/aboutevergreen/jsp/EMC_GreenFuelProject.jsp?lang=en) · Issuer program from 2025, December 2026 snapshot · Green Fuel Project, Routes between Asia and Europe and Green fuels used will undergo professional verification · 2026-12-12

SHA-256 `2c0997baeaa6d5877950319e6c45750451485cba5b5f54af96a473336d5261d5`

## 模擬控制證據

**未釐清** · 航次、燃料及客戶憑證對應同一配額

綠色燃料配額經理 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 核對訂艙、生質燃料批次、ISCC 與 ClassNK 文件及經 PwC 查證的客戶憑證，並檢查是否曾分配。

## 限制

本案未認定減量成效、會計處理或法規抵減資格。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2603-biofuel · tw-portfolio/1.0

`TW-2d8812104177ad27ad955256755b1526302bc2c8a3f93720039de373f1581761`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `117e1f0728f83393da5ea86e61f2ba54b3b0b6d0cf506f22a08bbecc53c7cbf3`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
