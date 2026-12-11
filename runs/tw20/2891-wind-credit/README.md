# 2891-wind-credit

[Decision file](../../../cases/tw20/issuers/2891.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | conditional | condition-unmet |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2891-wind-credit", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Advance a Taiwan Life offshore wind loan proposal?

**Conditional** · CTBC Financial Holding · TWSE 2891 · 80333992

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Conditional** · Route the participation to expedited group review
- **Ready within scope** · Hold the proposal for a separate full credit review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

CTBC Financial Holding, internal review of a hypothetical Taiwan Life participation in an offshore wind syndicate. Excludes funding, binding terms and bank exposures.

A fictional group investment committee caps each new participation submitted for expedited review at 1% of Taiwan Life’s historical approved sustainable finance amount. It also requires a concentration opinion.

CTBC describes Taiwan Life’s offshore wind syndication experience. The cumulative approvals as of 2025 span sustainable finance assets. They cannot establish 2025 originations, undrawn capacity or wind exposure.

**Assumptions** · Assume a TWD 1.2 billion participation, or 12 units of TWD 100 million. The committee uses a one-in-a-hundred sizing rule against approvals as of 2025, without assuming a budget.

## Public evidence and simulated comparisons

### One percent covers the proposed TWD 1.2 billion

**Met** · Supported · matched

as of 2025 · Taiwan Life, sustainable finance assets approved as of ROC 114 · Sustainable finance asset approvals

1228.88 TWD 100 million × 0.01 · `12.2888 ≥ 12`

Keep the published unit. A larger ticket requires the full review path or a smaller participation.

[ctbc-taiwanlife-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/ctbc-bank/ctbc-taiwanlife.html) · CTBC Financial Holding profile of Taiwan Life, zh-TW, observed 12 Dec 2026 Taiwan · Taiwan Life profile, paragraph 3 on sustainable finance, ROC 114 figure in 億元 · 2026-12-12

SHA-256 `c4e143e2c586138ece3310f00b1d2e765a782c979031232566dc1de46a68b183`

## Simulated control evidence

**Unmet** · The insurer’s risk function signs a look-through review of developer, guarantor and existing project exposures for the proposed tranche.

Insurance portfolio risk officer · Adverse · matched · prerequisite-unmet

Scenario change · none

If the record needs resolution · Reconcile connected obligors and existing exposure with the insurer’s register and obtain a current opinion for this tranche.

## Limits

Investment authority, capital requirements, environmental eligibility, loss risk and pricing are unassessed.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2891-wind-credit · tw-portfolio/1.0

`TW-26d682d80c7b4c56e9f39732417984918567d43f4e2e0661d7468e41a1217560`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `13c786d3e84e6124a65e7dde296c7e133050cfb958bbbd7322b06d746c8959ca`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 將台灣人壽離岸風電聯貸提案送交審議嗎？

**有條件可行** · 中國信託金融控股股份有限公司 · TWSE 2891 · 80333992

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **有條件可行** · 將參貸提案送集團快速審議
- **評估範圍內可行** · 暫緩提案，留待另案完整授信審查

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

中信金控內部審查台灣人壽參與假設離岸風電聯貸的提案。排除撥款、具拘束力的承諾及銀行部位。

假設集團投資委員會將每案快速審議額度上限定為台灣人壽歷史永續金融資產核准金額的 1%，另須集中度審查意見。

中信金控簡介提及台灣人壽的離岸風電聯貸經驗。截至 2025 年的累計核准金額涵蓋永續金融資產，無法推算當年新增額度、可動用餘額或風電曝險。

**假設** · 假設參貸額為新台幣 12 億元。委員會以截至 2025 年的核准基數的百分之一限制單案規模，不預設可用預算。

## 公開資料與模擬比較

### 核准基數的 1% 足以涵蓋擬議的 12 億元

**符合** · 支持 · matched

as of 2025 · 台灣人壽，截至民國 114 年的永續金融資產核准金額 · Sustainable finance asset approvals

1228.88 TWD 100 million × 0.01 · `12.2888 ≥ 12`

沿用公布的億元單位。若單案超額，須改採完整審查或縮小參貸額。

[ctbc-taiwanlife-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/ctbc-bank/ctbc-taiwanlife.html) · CTBC Financial Holding profile of Taiwan Life, zh-TW, observed 12 Dec 2026 Taiwan · Taiwan Life profile, paragraph 3 on sustainable finance, ROC 114 figure in 億元 · 2026-12-12

SHA-256 `c4e143e2c586138ece3310f00b1d2e765a782c979031232566dc1de46a68b183`

## 模擬控制證據

**待補** · 保險子公司的風險單位簽認本案參貸部位的穿透審查，涵蓋開發商、保證人及既有專案曝險。

保險投資組合風險主管 · 不支持 · matched · prerequisite-unmet

情境調整 · none

若證據尚待釐清 · 依保險公司的清冊核對關聯債務人及現有曝險，取得本案部位的最新審查意見。

## 限制

投資權限、資本要求、環境資格、損失風險與定價均未評估。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2891-wind-credit · tw-portfolio/1.0

`TW-26d682d80c7b4c56e9f39732417984918567d43f4e2e0661d7468e41a1217560`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `13c786d3e84e6124a65e7dde296c7e133050cfb958bbbd7322b06d746c8959ca`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Advance a Taiwan Life offshore wind loan proposal?

**Ready within scope** · CTBC Financial Holding · TWSE 2891 · 80333992

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Route the participation to expedited group review
- **Ready within scope** · Hold the proposal for a separate full credit review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

CTBC Financial Holding, internal review of a hypothetical Taiwan Life participation in an offshore wind syndicate. Excludes funding, binding terms and bank exposures.

A fictional group investment committee caps each new participation submitted for expedited review at 1% of Taiwan Life’s historical approved sustainable finance amount. It also requires a concentration opinion.

CTBC describes Taiwan Life’s offshore wind syndication experience. The cumulative approvals as of 2025 span sustainable finance assets. They cannot establish 2025 originations, undrawn capacity or wind exposure.

**Assumptions** · Assume a TWD 1.2 billion participation, or 12 units of TWD 100 million. The committee uses a one-in-a-hundred sizing rule against approvals as of 2025, without assuming a budget.

## Public evidence and simulated comparisons

### One percent covers the proposed TWD 1.2 billion

**Met** · Supported · matched

as of 2025 · Taiwan Life, sustainable finance assets approved as of ROC 114 · Sustainable finance asset approvals

1228.88 TWD 100 million × 0.01 · `12.2888 ≥ 12`

Keep the published unit. A larger ticket requires the full review path or a smaller participation.

[ctbc-taiwanlife-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/ctbc-bank/ctbc-taiwanlife.html) · CTBC Financial Holding profile of Taiwan Life, zh-TW, observed 12 Dec 2026 Taiwan · Taiwan Life profile, paragraph 3 on sustainable finance, ROC 114 figure in 億元 · 2026-12-12

SHA-256 `c4e143e2c586138ece3310f00b1d2e765a782c979031232566dc1de46a68b183`

## Simulated control evidence

**Met** · The insurer’s risk function signs a look-through review of developer, guarantor and existing project exposures for the proposed tranche.

Insurance portfolio risk officer · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Reconcile connected obligors and existing exposure with the insurer’s register and obtain a current opinion for this tranche.

## Limits

Investment authority, capital requirements, environmental eligibility, loss risk and pricing are unassessed.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2891-wind-credit · tw-portfolio/1.0

`TW-4bde35ef26e26a47e8fbb79e7c9233fa4867b13b161e47815111e610ec651b61`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `0352173b08005753b95ceb11f85b78eaf49a282fe5bea31d1bce8741667e62d1`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 將台灣人壽離岸風電聯貸提案送交審議嗎？

**評估範圍內可行** · 中國信託金融控股股份有限公司 · TWSE 2891 · 80333992

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 將參貸提案送集團快速審議
- **評估範圍內可行** · 暫緩提案，留待另案完整授信審查

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

中信金控內部審查台灣人壽參與假設離岸風電聯貸的提案。排除撥款、具拘束力的承諾及銀行部位。

假設集團投資委員會將每案快速審議額度上限定為台灣人壽歷史永續金融資產核准金額的 1%，另須集中度審查意見。

中信金控簡介提及台灣人壽的離岸風電聯貸經驗。截至 2025 年的累計核准金額涵蓋永續金融資產，無法推算當年新增額度、可動用餘額或風電曝險。

**假設** · 假設參貸額為新台幣 12 億元。委員會以截至 2025 年的核准基數的百分之一限制單案規模，不預設可用預算。

## 公開資料與模擬比較

### 核准基數的 1% 足以涵蓋擬議的 12 億元

**符合** · 支持 · matched

as of 2025 · 台灣人壽，截至民國 114 年的永續金融資產核准金額 · Sustainable finance asset approvals

1228.88 TWD 100 million × 0.01 · `12.2888 ≥ 12`

沿用公布的億元單位。若單案超額，須改採完整審查或縮小參貸額。

[ctbc-taiwanlife-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/ctbc-bank/ctbc-taiwanlife.html) · CTBC Financial Holding profile of Taiwan Life, zh-TW, observed 12 Dec 2026 Taiwan · Taiwan Life profile, paragraph 3 on sustainable finance, ROC 114 figure in 億元 · 2026-12-12

SHA-256 `c4e143e2c586138ece3310f00b1d2e765a782c979031232566dc1de46a68b183`

## 模擬控制證據

**符合** · 保險子公司的風險單位簽認本案參貸部位的穿透審查，涵蓋開發商、保證人及既有專案曝險。

保險投資組合風險主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 依保險公司的清冊核對關聯債務人及現有曝險，取得本案部位的最新審查意見。

## 限制

投資權限、資本要求、環境資格、損失風險與定價均未評估。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2891-wind-credit · tw-portfolio/1.0

`TW-4bde35ef26e26a47e8fbb79e7c9233fa4867b13b161e47815111e610ec651b61`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `0352173b08005753b95ceb11f85b78eaf49a282fe5bea31d1bce8741667e62d1`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Advance a Taiwan Life offshore wind loan proposal?

**Review required** · CTBC Financial Holding · TWSE 2891 · 80333992

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Route the participation to expedited group review
- **Ready within scope** · Hold the proposal for a separate full credit review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

CTBC Financial Holding, internal review of a hypothetical Taiwan Life participation in an offshore wind syndicate. Excludes funding, binding terms and bank exposures.

A fictional group investment committee caps each new participation submitted for expedited review at 1% of Taiwan Life’s historical approved sustainable finance amount. It also requires a concentration opinion.

CTBC describes Taiwan Life’s offshore wind syndication experience. The cumulative approvals as of 2025 span sustainable finance assets. They cannot establish 2025 originations, undrawn capacity or wind exposure.

**Assumptions** · Assume a TWD 1.2 billion participation, or 12 units of TWD 100 million. The committee uses a one-in-a-hundred sizing rule against approvals as of 2025, without assuming a budget.

## Public evidence and simulated comparisons

### One percent covers the proposed TWD 1.2 billion

**Met** · Supported · matched

as of 2025 · Taiwan Life, sustainable finance assets approved as of ROC 114 · Sustainable finance asset approvals

1228.88 TWD 100 million × 0.01 · `12.2888 ≥ 12`

Keep the published unit. A larger ticket requires the full review path or a smaller participation.

[ctbc-taiwanlife-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/ctbc-bank/ctbc-taiwanlife.html) · CTBC Financial Holding profile of Taiwan Life, zh-TW, observed 12 Dec 2026 Taiwan · Taiwan Life profile, paragraph 3 on sustainable finance, ROC 114 figure in 億元 · 2026-12-12

SHA-256 `c4e143e2c586138ece3310f00b1d2e765a782c979031232566dc1de46a68b183`

## Simulated control evidence

**Unresolved** · The insurer’s risk function signs a look-through review of developer, guarantor and existing project exposures for the proposed tranche.

Insurance portfolio risk officer · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Reconcile connected obligors and existing exposure with the insurer’s register and obtain a current opinion for this tranche.

## Limits

Investment authority, capital requirements, environmental eligibility, loss risk and pricing are unassessed.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2891-wind-credit · tw-portfolio/1.0

`TW-f4e1126258b68f11473c5a57139ce2fae7c6ae7166e3f59f7040dbeaaed0659b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `870f0aa1d57495efa673885a7d94aa26ea785539a5124c804ff61dbda54a835e`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 將台灣人壽離岸風電聯貸提案送交審議嗎？

**待複核** · 中國信託金融控股股份有限公司 · TWSE 2891 · 80333992

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 將參貸提案送集團快速審議
- **評估範圍內可行** · 暫緩提案，留待另案完整授信審查

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

中信金控內部審查台灣人壽參與假設離岸風電聯貸的提案。排除撥款、具拘束力的承諾及銀行部位。

假設集團投資委員會將每案快速審議額度上限定為台灣人壽歷史永續金融資產核准金額的 1%，另須集中度審查意見。

中信金控簡介提及台灣人壽的離岸風電聯貸經驗。截至 2025 年的累計核准金額涵蓋永續金融資產，無法推算當年新增額度、可動用餘額或風電曝險。

**假設** · 假設參貸額為新台幣 12 億元。委員會以截至 2025 年的核准基數的百分之一限制單案規模，不預設可用預算。

## 公開資料與模擬比較

### 核准基數的 1% 足以涵蓋擬議的 12 億元

**符合** · 支持 · matched

as of 2025 · 台灣人壽，截至民國 114 年的永續金融資產核准金額 · Sustainable finance asset approvals

1228.88 TWD 100 million × 0.01 · `12.2888 ≥ 12`

沿用公布的億元單位。若單案超額，須改採完整審查或縮小參貸額。

[ctbc-taiwanlife-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/ctbc-bank/ctbc-taiwanlife.html) · CTBC Financial Holding profile of Taiwan Life, zh-TW, observed 12 Dec 2026 Taiwan · Taiwan Life profile, paragraph 3 on sustainable finance, ROC 114 figure in 億元 · 2026-12-12

SHA-256 `c4e143e2c586138ece3310f00b1d2e765a782c979031232566dc1de46a68b183`

## 模擬控制證據

**未釐清** · 保險子公司的風險單位簽認本案參貸部位的穿透審查，涵蓋開發商、保證人及既有專案曝險。

保險投資組合風險主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 依保險公司的清冊核對關聯債務人及現有曝險，取得本案部位的最新審查意見。

## 限制

投資權限、資本要求、環境資格、損失風險與定價均未評估。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2891-wind-credit · tw-portfolio/1.0

`TW-f4e1126258b68f11473c5a57139ce2fae7c6ae7166e3f59f7040dbeaaed0659b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `870f0aa1d57495efa673885a7d94aa26ea785539a5124c804ff61dbda54a835e`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
