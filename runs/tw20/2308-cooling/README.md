# 2308-cooling

[Decision file](../../../cases/tw20/issuers/2308.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | ready-within-assessed-scope | satisfied |
| 2026-12-19 | review-required | unresolved |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2308-cooling", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Can a retrofit use liquid-to-air cooling?

**Ready within scope** · Delta · TWSE 2308 · 34051920

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Advance the liquid-to-air retrofit design
- **Ready within scope** · Hold the design and compare existing site drawings

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Delta solution design for a hypothetical data hall without a facility water loop. This is a design review of liquid-to-air cooling for a few racks.

A simulated design team adopts Delta’s published planning interval for this bid. The facility engineer must also confirm that room air can carry the rejected heat.

The three-to-five-year interval concerns capacity planning. It gives no cooling rating. An air-cooled retrofit still depends on room airflow and total air-conditioning capacity.

**Assumptions** · The buyer supplies a fictional four-year rack plan and requests a proposal within the published planning interval. Treat both endpoints as inclusive for this review.

## Public evidence and simulated comparisons

### Four years meets the lower horizon

**Met** · Supported · matched

2026-11-05 · Delta data center cooling guidance, lower end of planning horizon · Suggested planning interval, lower endpoint

3 years × 1 · `3 ≤ 4`

Extend the demand plan if it stops before the lower endpoint.

[2308-delta-liq](https://www.deltaww.com/en-US/company/insights-stories/insights/41217) · 2026-11-05 liquid cooling guidance, part 2 · How to choose a cooling architecture for AI data centers, opening paragraph · 2026-12-12

SHA-256 `66cdc73b2f83264699ddf2d176c8c0dc2a5c5cb108d7335b1e9c70ca06e593da`

### Four years stays within the upper horizon

**Met** · Supported · matched

2026-11-05 · Delta data center cooling guidance, upper end of planning horizon · Suggested planning interval, upper endpoint

5 years × 1 · `5 ≥ 4`

Split a longer program into reviewable phases.

[2308-delta-liq](https://www.deltaww.com/en-US/company/insights-stories/insights/41217) · 2026-11-05 liquid cooling guidance, part 2 · Liquid cooling deployment starts with a heat load assessment, first paragraph · 2026-12-12

SHA-256 `66cdc73b2f83264699ddf2d176c8c0dc2a5c5cb108d7335b1e9c70ca06e593da`

## Simulated control evidence

**Met** · Signed heat balance confirms airflow and cooling margin across the four-year rack plan

Data hall facilities engineer · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Match projected rack loads to the room cooling envelope and resolve conflicting measurements before approval.

## Limits

Leak testing, installation constraints, energy cost and commissioning are outside the design decision.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2308-cooling · tw-portfolio/1.0

`TW-a526c218847f1fb05f19cfed2dc5e1ce4c438d6b15fae3a5e76bb1744cf912bc`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `3935b9f5c5217118c4175f066bc31ae33bea65bc3ce9a62cc441200f2a068e36`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 改裝案可採用液對氣冷卻嗎？

**評估範圍內可行** · 台達電子工業股份有限公司 · TWSE 2308 · 34051920

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 續審液對氣改裝設計
- **評估範圍內可行** · 暫緩設計，僅比對既有機房圖面

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設既有機房無設施冷卻水迴路，評估台達液對氣冷卻方案，限少數機櫃的設計審查。

假設設計團隊在本案採用台達公布的規劃期間。機房工程師另須確認室內空氣能帶走排熱。

三至五年是容量規劃期間，並非散熱額定值。液對氣改裝仍取決於機房氣流及總空調容量。

**假設** · 假設買方提供四年機櫃計畫，要求提案符合公開規劃區間。本例包含上下界。

## 公開資料與模擬比較

### 四年達到規劃年限下界

**符合** · 支持 · matched

2026-11-05 · 台達資料中心散熱指引的規劃年限下界 · Suggested planning interval, lower endpoint

3 years × 1 · `3 ≤ 4`

計畫短於下界時應延長需求規劃。

[2308-delta-liq](https://www.deltaww.com/en-US/company/insights-stories/insights/41217) · 2026-11-05 liquid cooling guidance, part 2 · How to choose a cooling architecture for AI data centers, opening paragraph · 2026-12-12

SHA-256 `66cdc73b2f83264699ddf2d176c8c0dc2a5c5cb108d7335b1e9c70ca06e593da`

### 四年未超出規劃年限上界

**符合** · 支持 · matched

2026-11-05 · 台達資料中心散熱指引的規劃年限上界 · Suggested planning interval, upper endpoint

5 years × 1 · `5 ≥ 4`

超出上界時應分階段審查。

[2308-delta-liq](https://www.deltaww.com/en-US/company/insights-stories/insights/41217) · 2026-11-05 liquid cooling guidance, part 2 · Liquid cooling deployment starts with a heat load assessment, first paragraph · 2026-12-12

SHA-256 `66cdc73b2f83264699ddf2d176c8c0dc2a5c5cb108d7335b1e9c70ca06e593da`

## 模擬控制證據

**符合** · 簽署的熱平衡表已確認四年機櫃計畫的氣流及冷卻餘裕

機房設施工程師 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 將預估機櫃負載與機房冷卻能力核對，核准前釐清量測衝突。

## 限制

洩漏測試、安裝限制、能源費用及試運轉不在本次設計決策範圍。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2308-cooling · tw-portfolio/1.0

`TW-a526c218847f1fb05f19cfed2dc5e1ce4c438d6b15fae3a5e76bb1744cf912bc`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `3935b9f5c5217118c4175f066bc31ae33bea65bc3ce9a62cc441200f2a068e36`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Can a retrofit use liquid-to-air cooling?

**Review required** · Delta · TWSE 2308 · 34051920

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Advance the liquid-to-air retrofit design
- **Ready within scope** · Hold the design and compare existing site drawings

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Delta solution design for a hypothetical data hall without a facility water loop. This is a design review of liquid-to-air cooling for a few racks.

A simulated design team adopts Delta’s published planning interval for this bid. The facility engineer must also confirm that room air can carry the rejected heat.

The three-to-five-year interval concerns capacity planning. It gives no cooling rating. An air-cooled retrofit still depends on room airflow and total air-conditioning capacity.

**Assumptions** · The buyer supplies a fictional four-year rack plan and requests a proposal within the published planning interval. Treat both endpoints as inclusive for this review.

## Public evidence and simulated comparisons

### Four years meets the lower horizon

**Met** · Supported · matched

2026-11-05 · Delta data center cooling guidance, lower end of planning horizon · Suggested planning interval, lower endpoint

3 years × 1 · `3 ≤ 4`

Extend the demand plan if it stops before the lower endpoint.

[2308-delta-liq](https://www.deltaww.com/en-US/company/insights-stories/insights/41217) · 2026-11-05 liquid cooling guidance, part 2 · How to choose a cooling architecture for AI data centers, opening paragraph · 2026-12-12

SHA-256 `66cdc73b2f83264699ddf2d176c8c0dc2a5c5cb108d7335b1e9c70ca06e593da`

### Four years stays within the upper horizon

**Met** · Supported · matched

2026-11-05 · Delta data center cooling guidance, upper end of planning horizon · Suggested planning interval, upper endpoint

5 years × 1 · `5 ≥ 4`

Split a longer program into reviewable phases.

[2308-delta-liq](https://www.deltaww.com/en-US/company/insights-stories/insights/41217) · 2026-11-05 liquid cooling guidance, part 2 · Liquid cooling deployment starts with a heat load assessment, first paragraph · 2026-12-12

SHA-256 `66cdc73b2f83264699ddf2d176c8c0dc2a5c5cb108d7335b1e9c70ca06e593da`

## Simulated control evidence

**Unresolved** · Signed heat balance confirms airflow and cooling margin across the four-year rack plan

Data hall facilities engineer · Conflicting · matched · requirement-evidence-conflicting

Scenario change · none

If the record needs resolution · Match projected rack loads to the room cooling envelope and resolve conflicting measurements before approval.

## Limits

Leak testing, installation constraints, energy cost and commissioning are outside the design decision.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2308-cooling · tw-portfolio/1.0

`TW-421fe1056000c3532c22630d2500acd1f87deaa7c3fc30956bb6c3fea8bc46dc`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `c814d7806930781d9cb96c96e05a63a74fb72303a274f53fe7d9ac760163940c`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 改裝案可採用液對氣冷卻嗎？

**待複核** · 台達電子工業股份有限公司 · TWSE 2308 · 34051920

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 續審液對氣改裝設計
- **評估範圍內可行** · 暫緩設計，僅比對既有機房圖面

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設既有機房無設施冷卻水迴路，評估台達液對氣冷卻方案，限少數機櫃的設計審查。

假設設計團隊在本案採用台達公布的規劃期間。機房工程師另須確認室內空氣能帶走排熱。

三至五年是容量規劃期間，並非散熱額定值。液對氣改裝仍取決於機房氣流及總空調容量。

**假設** · 假設買方提供四年機櫃計畫，要求提案符合公開規劃區間。本例包含上下界。

## 公開資料與模擬比較

### 四年達到規劃年限下界

**符合** · 支持 · matched

2026-11-05 · 台達資料中心散熱指引的規劃年限下界 · Suggested planning interval, lower endpoint

3 years × 1 · `3 ≤ 4`

計畫短於下界時應延長需求規劃。

[2308-delta-liq](https://www.deltaww.com/en-US/company/insights-stories/insights/41217) · 2026-11-05 liquid cooling guidance, part 2 · How to choose a cooling architecture for AI data centers, opening paragraph · 2026-12-12

SHA-256 `66cdc73b2f83264699ddf2d176c8c0dc2a5c5cb108d7335b1e9c70ca06e593da`

### 四年未超出規劃年限上界

**符合** · 支持 · matched

2026-11-05 · 台達資料中心散熱指引的規劃年限上界 · Suggested planning interval, upper endpoint

5 years × 1 · `5 ≥ 4`

超出上界時應分階段審查。

[2308-delta-liq](https://www.deltaww.com/en-US/company/insights-stories/insights/41217) · 2026-11-05 liquid cooling guidance, part 2 · Liquid cooling deployment starts with a heat load assessment, first paragraph · 2026-12-12

SHA-256 `66cdc73b2f83264699ddf2d176c8c0dc2a5c5cb108d7335b1e9c70ca06e593da`

## 模擬控制證據

**未釐清** · 簽署的熱平衡表已確認四年機櫃計畫的氣流及冷卻餘裕

機房設施工程師 · 矛盾 · matched · requirement-evidence-conflicting

情境調整 · none

若證據尚待釐清 · 將預估機櫃負載與機房冷卻能力核對，核准前釐清量測衝突。

## 限制

洩漏測試、安裝限制、能源費用及試運轉不在本次設計決策範圍。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2308-cooling · tw-portfolio/1.0

`TW-421fe1056000c3532c22630d2500acd1f87deaa7c3fc30956bb6c3fea8bc46dc`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `c814d7806930781d9cb96c96e05a63a74fb72303a274f53fe7d9ac760163940c`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Can a retrofit use liquid-to-air cooling?

**Review required** · Delta · TWSE 2308 · 34051920

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Advance the liquid-to-air retrofit design
- **Ready within scope** · Hold the design and compare existing site drawings

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Delta solution design for a hypothetical data hall without a facility water loop. This is a design review of liquid-to-air cooling for a few racks.

A simulated design team adopts Delta’s published planning interval for this bid. The facility engineer must also confirm that room air can carry the rejected heat.

The three-to-five-year interval concerns capacity planning. It gives no cooling rating. An air-cooled retrofit still depends on room airflow and total air-conditioning capacity.

**Assumptions** · The buyer supplies a fictional four-year rack plan and requests a proposal within the published planning interval. Treat both endpoints as inclusive for this review.

## Public evidence and simulated comparisons

### Four years meets the lower horizon

**Met** · Supported · matched

2026-11-05 · Delta data center cooling guidance, lower end of planning horizon · Suggested planning interval, lower endpoint

3 years × 1 · `3 ≤ 4`

Extend the demand plan if it stops before the lower endpoint.

[2308-delta-liq](https://www.deltaww.com/en-US/company/insights-stories/insights/41217) · 2026-11-05 liquid cooling guidance, part 2 · How to choose a cooling architecture for AI data centers, opening paragraph · 2026-12-12

SHA-256 `66cdc73b2f83264699ddf2d176c8c0dc2a5c5cb108d7335b1e9c70ca06e593da`

### Four years stays within the upper horizon

**Met** · Supported · matched

2026-11-05 · Delta data center cooling guidance, upper end of planning horizon · Suggested planning interval, upper endpoint

5 years × 1 · `5 ≥ 4`

Split a longer program into reviewable phases.

[2308-delta-liq](https://www.deltaww.com/en-US/company/insights-stories/insights/41217) · 2026-11-05 liquid cooling guidance, part 2 · Liquid cooling deployment starts with a heat load assessment, first paragraph · 2026-12-12

SHA-256 `66cdc73b2f83264699ddf2d176c8c0dc2a5c5cb108d7335b1e9c70ca06e593da`

## Simulated control evidence

**Unresolved** · Signed heat balance confirms airflow and cooling margin across the four-year rack plan

Data hall facilities engineer · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Match projected rack loads to the room cooling envelope and resolve conflicting measurements before approval.

## Limits

Leak testing, installation constraints, energy cost and commissioning are outside the design decision.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2308-cooling · tw-portfolio/1.0

`TW-5aa2bccd59e5f6ac75dac48590ecdf6aa1f35b8dbb4ecc75fc71edf40b134a15`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `4a4627edeec283e8bcd3e74985bbb06d25d066889d807d2aa4587e55fe338688`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 改裝案可採用液對氣冷卻嗎？

**待複核** · 台達電子工業股份有限公司 · TWSE 2308 · 34051920

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 續審液對氣改裝設計
- **評估範圍內可行** · 暫緩設計，僅比對既有機房圖面

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設既有機房無設施冷卻水迴路，評估台達液對氣冷卻方案，限少數機櫃的設計審查。

假設設計團隊在本案採用台達公布的規劃期間。機房工程師另須確認室內空氣能帶走排熱。

三至五年是容量規劃期間，並非散熱額定值。液對氣改裝仍取決於機房氣流及總空調容量。

**假設** · 假設買方提供四年機櫃計畫，要求提案符合公開規劃區間。本例包含上下界。

## 公開資料與模擬比較

### 四年達到規劃年限下界

**符合** · 支持 · matched

2026-11-05 · 台達資料中心散熱指引的規劃年限下界 · Suggested planning interval, lower endpoint

3 years × 1 · `3 ≤ 4`

計畫短於下界時應延長需求規劃。

[2308-delta-liq](https://www.deltaww.com/en-US/company/insights-stories/insights/41217) · 2026-11-05 liquid cooling guidance, part 2 · How to choose a cooling architecture for AI data centers, opening paragraph · 2026-12-12

SHA-256 `66cdc73b2f83264699ddf2d176c8c0dc2a5c5cb108d7335b1e9c70ca06e593da`

### 四年未超出規劃年限上界

**符合** · 支持 · matched

2026-11-05 · 台達資料中心散熱指引的規劃年限上界 · Suggested planning interval, upper endpoint

5 years × 1 · `5 ≥ 4`

超出上界時應分階段審查。

[2308-delta-liq](https://www.deltaww.com/en-US/company/insights-stories/insights/41217) · 2026-11-05 liquid cooling guidance, part 2 · Liquid cooling deployment starts with a heat load assessment, first paragraph · 2026-12-12

SHA-256 `66cdc73b2f83264699ddf2d176c8c0dc2a5c5cb108d7335b1e9c70ca06e593da`

## 模擬控制證據

**未釐清** · 簽署的熱平衡表已確認四年機櫃計畫的氣流及冷卻餘裕

機房設施工程師 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 將預估機櫃負載與機房冷卻能力核對，核准前釐清量測衝突。

## 限制

洩漏測試、安裝限制、能源費用及試運轉不在本次設計決策範圍。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2308-cooling · tw-portfolio/1.0

`TW-5aa2bccd59e5f6ac75dac48590ecdf6aa1f35b8dbb4ecc75fc71edf40b134a15`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `4a4627edeec283e8bcd3e74985bbb06d25d066889d807d2aa4587e55fe338688`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
