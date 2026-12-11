# 3711-reclaim

[Decision file](../../../cases/tw20/issuers/3711.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | review-required | unresolved |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "3711-reclaim", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Can a process-water pilot enter the capital plan?

**Review required** · ASE Technology Holding · TWSE 3711 · 29187308

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Nominate the reclaim pilot for capital planning
- **Ready within scope** · Defer nomination and inspect existing meter records

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

ASE Technology Holding portfolio planning. A hypothetical packaging plant requests a reclaim loop. The utility metric and consolidated financial denominator have separate boundaries.

A simulated facilities committee limits one pilot to one basis point of prior annual consolidated revenue. Below 80% process water recycling, it requires a local water balance before prioritizing a plant.

The reported 79% rate flags a portfolio gap. It says nothing about the candidate plant’s recovery potential. Only the monetary ceiling uses the issued Form 20-F amount.

**Assumptions** · The exercise tests a NT$60 million planning request against FY2025 revenue. The committee uses a four-fifths recovery benchmark. Neither figure is a vendor quote or an issuer commitment.

## Public evidence and simulated comparisons

### Process water recycling is below 80%

**Control trigger** · Supported · matched

2025 · ASEH process water as reported, no individual site attribution · Process water recycling rate

79 percent × 1 · `79 < 80`

Below the planning target, require a plant-specific water balance.

[3711-ase-green](https://www.aseglobal.com/en/pdf/2025-aseh-csr-green-manufacturing-low-carbon-transformation.pdf) · FY2025 English sustainability report · Green Manufacturing and Low-Carbon Transformation, PDF p. 25, printed p. 132, Water Saving Projects · 2026-12-12

SHA-256 `676ff11da3333e608b34cd00d97dfd8a8dd2bdd209fc933d8a26c3261b451e8e`

### One basis point of revenue covers NT$60m

**Met** · Supported · matched

2025 · group · ifrs-full:Revenue

645387710000 TWD × 0.0001 · `64538771.0000 ≥ 60000000`

If the request exceeds the planning cap, narrow the work before resubmission.

[3711-20f-fy2025](https://www.sec.gov/Archives/edgar/data/1122411/000119312526135585/d50802d20f.htm) · FY2025 Form 20-F, 0001193125-26-135585 · ixv-116053 · 2026-04-01

SHA-256 `310e0b7226eec9701ebccfe7908c619693169e75a9683629735e88e29c078372`

## Simulated control evidence

**Unresolved** · Plant engineer validates the flow balance and eligible reuse points

Water systems lead · Unknown · matched · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Reconcile site inflows, losses and reuse loops without counting recirculation twice, then obtain sign-off.

## Limits

Water quality, discharge permissions, capital approval and realized savings are unresolved.

Unverified site, legal or professional requirements remain outside this review.

## Trace

3711-reclaim · tw-portfolio/1.0

`TW-2a1dffbf87a47110474d54ead0268536724289a34e4d7291ac55e2d2386e89b4`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `d80461d3082ec6baec46626e16f72c198e74b15b93467b04fbcb51b4731f21ed`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 製程用水回收試辦案可列入資本計畫嗎？

**待複核** · 日月光投資控股股份有限公司 · TWSE 3711 · 29187308

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 將回收試辦案提報資本規劃
- **評估範圍內可行** · 暫緩提報，僅檢視既有水表紀錄

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

日月光投控整體規劃，假設封裝廠申請設置回收迴路。用水指標及合併財務分母各有範圍。

假設廠務委員會將單案上限訂為前一年度合併營收的萬分之一。製程用水回收率低於 80% 時，排定廠區優先順序前須取得當地水平衡表。

公開的 79% 顯示整體與假設目標有差距，無法判定候選廠的回收潛力。僅金額上限使用已申報的 20-F 數據。

**假設** · 假設規劃申請額為新臺幣 6,000 萬元，以 2025 年營收為基礎。委員會採五分之四為回收基準。兩者均非報價或公司承諾。

## 公開資料與模擬比較

### 製程用水回收率低於 80%

**控制啟動條件** · 支持 · matched

2025 · 日月光投控所揭露的製程用水，未分配至個別廠區 · Process water recycling rate

79 percent × 1 · `79 < 80`

低於規劃目標時須取得該廠水平衡表。

[3711-ase-green](https://www.aseglobal.com/en/pdf/2025-aseh-csr-green-manufacturing-low-carbon-transformation.pdf) · FY2025 English sustainability report · Green Manufacturing and Low-Carbon Transformation, PDF p. 25, printed p. 132, Water Saving Projects · 2026-12-12

SHA-256 `676ff11da3333e608b34cd00d97dfd8a8dd2bdd209fc933d8a26c3261b451e8e`

### 營收萬分之一可涵蓋新臺幣 6,000 萬元

**符合** · 支持 · matched

2025 · 日月光投控及合併子公司 · ifrs-full:Revenue

645387710000 TWD × 0.0001 · `64538771.0000 ≥ 60000000`

申請超過規劃上限時，先縮減範圍再送審。

[3711-20f-fy2025](https://www.sec.gov/Archives/edgar/data/1122411/000119312526135585/d50802d20f.htm) · FY2025 Form 20-F, 0001193125-26-135585 · ixv-116053 · 2026-04-01

SHA-256 `310e0b7226eec9701ebccfe7908c619693169e75a9683629735e88e29c078372`

## 模擬控制證據

**未釐清** · 廠務工程師已核實流量平衡及可回用點位

水務系統主管 · 未知 · matched · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 核對廠區進水、損失與回用迴路，避免循環水重複計算，並辦理簽核。

## 限制

水質、排放許可、資本支出核准及實際節省量尚待確認。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

3711-reclaim · tw-portfolio/1.0

`TW-2a1dffbf87a47110474d54ead0268536724289a34e4d7291ac55e2d2386e89b4`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `d80461d3082ec6baec46626e16f72c198e74b15b93467b04fbcb51b4731f21ed`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Can a process-water pilot enter the capital plan?

**Ready within scope** · ASE Technology Holding · TWSE 3711 · 29187308

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Nominate the reclaim pilot for capital planning
- **Ready within scope** · Defer nomination and inspect existing meter records

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

ASE Technology Holding portfolio planning. A hypothetical packaging plant requests a reclaim loop. The utility metric and consolidated financial denominator have separate boundaries.

A simulated facilities committee limits one pilot to one basis point of prior annual consolidated revenue. Below 80% process water recycling, it requires a local water balance before prioritizing a plant.

The reported 79% rate flags a portfolio gap. It says nothing about the candidate plant’s recovery potential. Only the monetary ceiling uses the issued Form 20-F amount.

**Assumptions** · The exercise tests a NT$60 million planning request against FY2025 revenue. The committee uses a four-fifths recovery benchmark. Neither figure is a vendor quote or an issuer commitment.

## Public evidence and simulated comparisons

### Process water recycling is below 80%

**Control trigger** · Supported · matched

2025 · ASEH process water as reported, no individual site attribution · Process water recycling rate

79 percent × 1 · `79 < 80`

Below the planning target, require a plant-specific water balance.

[3711-ase-green](https://www.aseglobal.com/en/pdf/2025-aseh-csr-green-manufacturing-low-carbon-transformation.pdf) · FY2025 English sustainability report · Green Manufacturing and Low-Carbon Transformation, PDF p. 25, printed p. 132, Water Saving Projects · 2026-12-12

SHA-256 `676ff11da3333e608b34cd00d97dfd8a8dd2bdd209fc933d8a26c3261b451e8e`

### One basis point of revenue covers NT$60m

**Met** · Supported · matched

2025 · group · ifrs-full:Revenue

645387710000 TWD × 0.0001 · `64538771.0000 ≥ 60000000`

If the request exceeds the planning cap, narrow the work before resubmission.

[3711-20f-fy2025](https://www.sec.gov/Archives/edgar/data/1122411/000119312526135585/d50802d20f.htm) · FY2025 Form 20-F, 0001193125-26-135585 · ixv-116053 · 2026-04-01

SHA-256 `310e0b7226eec9701ebccfe7908c619693169e75a9683629735e88e29c078372`

## Simulated control evidence

**Met** · Plant engineer validates the flow balance and eligible reuse points

Water systems lead · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Reconcile site inflows, losses and reuse loops without counting recirculation twice, then obtain sign-off.

## Limits

Water quality, discharge permissions, capital approval and realized savings are unresolved.

Unverified site, legal or professional requirements remain outside this review.

## Trace

3711-reclaim · tw-portfolio/1.0

`TW-d997ddccc4fde8f14cc0b960e72e43aa0228cadf0851604ccbc104f1264927da`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `aacffa5ef58c33c2e37bf6595874c19ec479e2431d61c01f63e64b60c51a77da`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 製程用水回收試辦案可列入資本計畫嗎？

**評估範圍內可行** · 日月光投資控股股份有限公司 · TWSE 3711 · 29187308

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 將回收試辦案提報資本規劃
- **評估範圍內可行** · 暫緩提報，僅檢視既有水表紀錄

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

日月光投控整體規劃，假設封裝廠申請設置回收迴路。用水指標及合併財務分母各有範圍。

假設廠務委員會將單案上限訂為前一年度合併營收的萬分之一。製程用水回收率低於 80% 時，排定廠區優先順序前須取得當地水平衡表。

公開的 79% 顯示整體與假設目標有差距，無法判定候選廠的回收潛力。僅金額上限使用已申報的 20-F 數據。

**假設** · 假設規劃申請額為新臺幣 6,000 萬元，以 2025 年營收為基礎。委員會採五分之四為回收基準。兩者均非報價或公司承諾。

## 公開資料與模擬比較

### 製程用水回收率低於 80%

**控制啟動條件** · 支持 · matched

2025 · 日月光投控所揭露的製程用水，未分配至個別廠區 · Process water recycling rate

79 percent × 1 · `79 < 80`

低於規劃目標時須取得該廠水平衡表。

[3711-ase-green](https://www.aseglobal.com/en/pdf/2025-aseh-csr-green-manufacturing-low-carbon-transformation.pdf) · FY2025 English sustainability report · Green Manufacturing and Low-Carbon Transformation, PDF p. 25, printed p. 132, Water Saving Projects · 2026-12-12

SHA-256 `676ff11da3333e608b34cd00d97dfd8a8dd2bdd209fc933d8a26c3261b451e8e`

### 營收萬分之一可涵蓋新臺幣 6,000 萬元

**符合** · 支持 · matched

2025 · 日月光投控及合併子公司 · ifrs-full:Revenue

645387710000 TWD × 0.0001 · `64538771.0000 ≥ 60000000`

申請超過規劃上限時，先縮減範圍再送審。

[3711-20f-fy2025](https://www.sec.gov/Archives/edgar/data/1122411/000119312526135585/d50802d20f.htm) · FY2025 Form 20-F, 0001193125-26-135585 · ixv-116053 · 2026-04-01

SHA-256 `310e0b7226eec9701ebccfe7908c619693169e75a9683629735e88e29c078372`

## 模擬控制證據

**符合** · 廠務工程師已核實流量平衡及可回用點位

水務系統主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 核對廠區進水、損失與回用迴路，避免循環水重複計算，並辦理簽核。

## 限制

水質、排放許可、資本支出核准及實際節省量尚待確認。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

3711-reclaim · tw-portfolio/1.0

`TW-d997ddccc4fde8f14cc0b960e72e43aa0228cadf0851604ccbc104f1264927da`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `aacffa5ef58c33c2e37bf6595874c19ec479e2431d61c01f63e64b60c51a77da`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Can a process-water pilot enter the capital plan?

**Review required** · ASE Technology Holding · TWSE 3711 · 29187308

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Nominate the reclaim pilot for capital planning
- **Ready within scope** · Defer nomination and inspect existing meter records

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

ASE Technology Holding portfolio planning. A hypothetical packaging plant requests a reclaim loop. The utility metric and consolidated financial denominator have separate boundaries.

A simulated facilities committee limits one pilot to one basis point of prior annual consolidated revenue. Below 80% process water recycling, it requires a local water balance before prioritizing a plant.

The reported 79% rate flags a portfolio gap. It says nothing about the candidate plant’s recovery potential. Only the monetary ceiling uses the issued Form 20-F amount.

**Assumptions** · The exercise tests a NT$60 million planning request against FY2025 revenue. The committee uses a four-fifths recovery benchmark. Neither figure is a vendor quote or an issuer commitment.

## Public evidence and simulated comparisons

### Process water recycling is below 80%

**Control trigger** · Supported · matched

2025 · ASEH process water as reported, no individual site attribution · Process water recycling rate

79 percent × 1 · `79 < 80`

Below the planning target, require a plant-specific water balance.

[3711-ase-green](https://www.aseglobal.com/en/pdf/2025-aseh-csr-green-manufacturing-low-carbon-transformation.pdf) · FY2025 English sustainability report · Green Manufacturing and Low-Carbon Transformation, PDF p. 25, printed p. 132, Water Saving Projects · 2026-12-12

SHA-256 `676ff11da3333e608b34cd00d97dfd8a8dd2bdd209fc933d8a26c3261b451e8e`

### One basis point of revenue covers NT$60m

**Met** · Supported · matched

2025 · group · ifrs-full:Revenue

645387710000 TWD × 0.0001 · `64538771.0000 ≥ 60000000`

If the request exceeds the planning cap, narrow the work before resubmission.

[3711-20f-fy2025](https://www.sec.gov/Archives/edgar/data/1122411/000119312526135585/d50802d20f.htm) · FY2025 Form 20-F, 0001193125-26-135585 · ixv-116053 · 2026-04-01

SHA-256 `310e0b7226eec9701ebccfe7908c619693169e75a9683629735e88e29c078372`

## Simulated control evidence

**Unresolved** · Plant engineer validates the flow balance and eligible reuse points

Water systems lead · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Reconcile site inflows, losses and reuse loops without counting recirculation twice, then obtain sign-off.

## Limits

Water quality, discharge permissions, capital approval and realized savings are unresolved.

Unverified site, legal or professional requirements remain outside this review.

## Trace

3711-reclaim · tw-portfolio/1.0

`TW-35641eee8869bb308516af9c3182aa50165e16145855708ea163041b973734c8`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `885be1075f33437238c9d436d72cdc52a615c3f169ff0607ce59fbac8046272d`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 製程用水回收試辦案可列入資本計畫嗎？

**待複核** · 日月光投資控股股份有限公司 · TWSE 3711 · 29187308

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 將回收試辦案提報資本規劃
- **評估範圍內可行** · 暫緩提報，僅檢視既有水表紀錄

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

日月光投控整體規劃，假設封裝廠申請設置回收迴路。用水指標及合併財務分母各有範圍。

假設廠務委員會將單案上限訂為前一年度合併營收的萬分之一。製程用水回收率低於 80% 時，排定廠區優先順序前須取得當地水平衡表。

公開的 79% 顯示整體與假設目標有差距，無法判定候選廠的回收潛力。僅金額上限使用已申報的 20-F 數據。

**假設** · 假設規劃申請額為新臺幣 6,000 萬元，以 2025 年營收為基礎。委員會採五分之四為回收基準。兩者均非報價或公司承諾。

## 公開資料與模擬比較

### 製程用水回收率低於 80%

**控制啟動條件** · 支持 · matched

2025 · 日月光投控所揭露的製程用水，未分配至個別廠區 · Process water recycling rate

79 percent × 1 · `79 < 80`

低於規劃目標時須取得該廠水平衡表。

[3711-ase-green](https://www.aseglobal.com/en/pdf/2025-aseh-csr-green-manufacturing-low-carbon-transformation.pdf) · FY2025 English sustainability report · Green Manufacturing and Low-Carbon Transformation, PDF p. 25, printed p. 132, Water Saving Projects · 2026-12-12

SHA-256 `676ff11da3333e608b34cd00d97dfd8a8dd2bdd209fc933d8a26c3261b451e8e`

### 營收萬分之一可涵蓋新臺幣 6,000 萬元

**符合** · 支持 · matched

2025 · 日月光投控及合併子公司 · ifrs-full:Revenue

645387710000 TWD × 0.0001 · `64538771.0000 ≥ 60000000`

申請超過規劃上限時，先縮減範圍再送審。

[3711-20f-fy2025](https://www.sec.gov/Archives/edgar/data/1122411/000119312526135585/d50802d20f.htm) · FY2025 Form 20-F, 0001193125-26-135585 · ixv-116053 · 2026-04-01

SHA-256 `310e0b7226eec9701ebccfe7908c619693169e75a9683629735e88e29c078372`

## 模擬控制證據

**未釐清** · 廠務工程師已核實流量平衡及可回用點位

水務系統主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 核對廠區進水、損失與回用迴路，避免循環水重複計算，並辦理簽核。

## 限制

水質、排放許可、資本支出核准及實際節省量尚待確認。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

3711-reclaim · tw-portfolio/1.0

`TW-35641eee8869bb308516af9c3182aa50165e16145855708ea163041b973734c8`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `885be1075f33437238c9d436d72cdc52a615c3f169ff0607ce59fbac8046272d`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
