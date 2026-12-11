# 2303-energy-claim

[Decision file](../../../cases/tw20/issuers/2303.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | review-required | unresolved |
| 2026-12-19 | conditional | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2303-energy-claim", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Can the tender state 25% renewable energy?

**Review required** · UMC · TWSE 2303 · 47217677

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Include the 25% total-energy statement
- **Ready within scope** · Withhold the claim and draft a denominator reconciliation

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

UMC FY2025 energy disclosure for the parent and the four subsidiaries named in the TWSE row. The tender asks about total energy across that boundary.

A fictional customer accepts the tender statement only at a quarter of total energy or more. The reporting team must confirm that the same entities are included.

TWSE reports 23.7% on total energy. Its boundary note separately gives 25.1% on electricity. Switching the denominator would change the claim.

**Assumptions** · The buyer requires FY2025 total energy and accepts no substitute period or electricity-only percentage. The fictional reconciliation changes no historical value.

## Public evidence and simulated comparisons

### Renewables cover at least one quarter of total energy

**Unmet** · Adverse · matched

2025 · reported · 使用率(再生能源/總能源)

23.7000 percent × 1 · `23.7000 ≥ 25`

The electricity ratio cannot cure a shortfall on total energy. Keep the two bases separate.

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2303 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## Simulated control evidence

**Unresolved** · Reviewed match of tender entities to the named energy reporters

Sustainability reporting controller · Unknown · matched · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Obtain a signed entity reconciliation. If the percentage is short, remove the claim or seek a different tender criterion.

## Limits

No supplier-specific electricity allocation or third-party assurance conclusion follows.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2303-energy-claim · tw-portfolio/1.0

`TW-ef17f3cf4c0142e6d18af1e89191b8c5bc402a282b887d8aaa3c5c7322ea732b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `6ed1fadb6250e28ac750237d7f3bc10bce2329fde490f600cc1c3b7df1c4dc46`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 標案可宣稱再生能源占比達 25% 嗎？

**待複核** · 聯華電子股份有限公司 · TWSE 2303 · 47217677

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 列入總能源占比達 25% 的聲明
- **評估範圍內可行** · 保留聲明，先擬定分母調節表

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

聯電 2025 年能源揭露，範圍為母公司及證交所資料列所列四家子公司。標案分母為此範圍的能源總量。

假設客戶要求再生能源占總能源至少四分之一。報告團隊須確認涵蓋相同法人。

證交所揭露以總能源為分母的占比為 23.7%。資料範圍附註另列以總用電計算為 25.1%，變更分母即改變聲明內容。

**假設** · 買方限定 2025 年總能源，不接受其他期間或僅計用電的比率。假設的範圍核對不會改變歷史數據。

## 公開資料與模擬比較

### 再生能源占總能源至少四分之一

**待補** · 不支持 · matched

2025 · 母公司、子公司和艦、聯芯、聯穎、USJC(再生能源使用率依SASB準則定義，以再生能源/總能源比例計算；若以再生能源/總用電比例計算則為25.1%) · 使用率(再生能源/總能源)

23.7000 percent × 1 · `23.7000 ≥ 25`

用電占比不能彌補總能源占比不足，兩者須分列。

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2303 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## 模擬控制證據

**未釐清** · 已核對標案法人與能源資料所列申報範圍

永續報告覆核主管 · 未知 · matched · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 取得簽署的法人範圍核對表。比率不足時刪除聲明或洽請調整投標條件。

## 限制

無法推論特定供應商用電分配或第三方確信結論。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2303-energy-claim · tw-portfolio/1.0

`TW-ef17f3cf4c0142e6d18af1e89191b8c5bc402a282b887d8aaa3c5c7322ea732b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `6ed1fadb6250e28ac750237d7f3bc10bce2329fde490f600cc1c3b7df1c4dc46`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Can the tender state 25% renewable energy?

**Conditional** · UMC · TWSE 2303 · 47217677

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Conditional** · Include the 25% total-energy statement
- **Ready within scope** · Withhold the claim and draft a denominator reconciliation

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

UMC FY2025 energy disclosure for the parent and the four subsidiaries named in the TWSE row. The tender asks about total energy across that boundary.

A fictional customer accepts the tender statement only at a quarter of total energy or more. The reporting team must confirm that the same entities are included.

TWSE reports 23.7% on total energy. Its boundary note separately gives 25.1% on electricity. Switching the denominator would change the claim.

**Assumptions** · The buyer requires FY2025 total energy and accepts no substitute period or electricity-only percentage. The fictional reconciliation changes no historical value.

## Public evidence and simulated comparisons

### Renewables cover at least one quarter of total energy

**Unmet** · Adverse · matched

2025 · reported · 使用率(再生能源/總能源)

23.7000 percent × 1 · `23.7000 ≥ 25`

The electricity ratio cannot cure a shortfall on total energy. Keep the two bases separate.

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2303 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## Simulated control evidence

**Met** · Reviewed match of tender entities to the named energy reporters

Sustainability reporting controller · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Obtain a signed entity reconciliation. If the percentage is short, remove the claim or seek a different tender criterion.

## Limits

No supplier-specific electricity allocation or third-party assurance conclusion follows.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2303-energy-claim · tw-portfolio/1.0

`TW-a3777b1f1e53d06d06a76c0d939939a013cf4cdfff00e5a5ec8abd32eb3aa228`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `a1a82593f721fba6720d9c6e56d755e183212335a687db773227381f6e5ea5a9`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 標案可宣稱再生能源占比達 25% 嗎？

**有條件可行** · 聯華電子股份有限公司 · TWSE 2303 · 47217677

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **有條件可行** · 列入總能源占比達 25% 的聲明
- **評估範圍內可行** · 保留聲明，先擬定分母調節表

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

聯電 2025 年能源揭露，範圍為母公司及證交所資料列所列四家子公司。標案分母為此範圍的能源總量。

假設客戶要求再生能源占總能源至少四分之一。報告團隊須確認涵蓋相同法人。

證交所揭露以總能源為分母的占比為 23.7%。資料範圍附註另列以總用電計算為 25.1%，變更分母即改變聲明內容。

**假設** · 買方限定 2025 年總能源，不接受其他期間或僅計用電的比率。假設的範圍核對不會改變歷史數據。

## 公開資料與模擬比較

### 再生能源占總能源至少四分之一

**待補** · 不支持 · matched

2025 · 母公司、子公司和艦、聯芯、聯穎、USJC(再生能源使用率依SASB準則定義，以再生能源/總能源比例計算；若以再生能源/總用電比例計算則為25.1%) · 使用率(再生能源/總能源)

23.7000 percent × 1 · `23.7000 ≥ 25`

用電占比不能彌補總能源占比不足，兩者須分列。

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2303 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## 模擬控制證據

**符合** · 已核對標案法人與能源資料所列申報範圍

永續報告覆核主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 取得簽署的法人範圍核對表。比率不足時刪除聲明或洽請調整投標條件。

## 限制

無法推論特定供應商用電分配或第三方確信結論。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2303-energy-claim · tw-portfolio/1.0

`TW-a3777b1f1e53d06d06a76c0d939939a013cf4cdfff00e5a5ec8abd32eb3aa228`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `a1a82593f721fba6720d9c6e56d755e183212335a687db773227381f6e5ea5a9`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Can the tender state 25% renewable energy?

**Review required** · UMC · TWSE 2303 · 47217677

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Include the 25% total-energy statement
- **Ready within scope** · Withhold the claim and draft a denominator reconciliation

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

UMC FY2025 energy disclosure for the parent and the four subsidiaries named in the TWSE row. The tender asks about total energy across that boundary.

A fictional customer accepts the tender statement only at a quarter of total energy or more. The reporting team must confirm that the same entities are included.

TWSE reports 23.7% on total energy. Its boundary note separately gives 25.1% on electricity. Switching the denominator would change the claim.

**Assumptions** · The buyer requires FY2025 total energy and accepts no substitute period or electricity-only percentage. The fictional reconciliation changes no historical value.

## Public evidence and simulated comparisons

### Renewables cover at least one quarter of total energy

**Unmet** · Adverse · matched

2025 · reported · 使用率(再生能源/總能源)

23.7000 percent × 1 · `23.7000 ≥ 25`

The electricity ratio cannot cure a shortfall on total energy. Keep the two bases separate.

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2303 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## Simulated control evidence

**Unresolved** · Reviewed match of tender entities to the named energy reporters

Sustainability reporting controller · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Obtain a signed entity reconciliation. If the percentage is short, remove the claim or seek a different tender criterion.

## Limits

No supplier-specific electricity allocation or third-party assurance conclusion follows.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2303-energy-claim · tw-portfolio/1.0

`TW-6ff7273594ab177417f3483c2c86d2c41a539a19f288dbf6a834aafacf73ff5e`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `1d8d4938855c38a5df0e8ca5a8663298ccd0f2b82d61fa394f619686f79d212b`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 標案可宣稱再生能源占比達 25% 嗎？

**待複核** · 聯華電子股份有限公司 · TWSE 2303 · 47217677

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 列入總能源占比達 25% 的聲明
- **評估範圍內可行** · 保留聲明，先擬定分母調節表

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

聯電 2025 年能源揭露，範圍為母公司及證交所資料列所列四家子公司。標案分母為此範圍的能源總量。

假設客戶要求再生能源占總能源至少四分之一。報告團隊須確認涵蓋相同法人。

證交所揭露以總能源為分母的占比為 23.7%。資料範圍附註另列以總用電計算為 25.1%，變更分母即改變聲明內容。

**假設** · 買方限定 2025 年總能源，不接受其他期間或僅計用電的比率。假設的範圍核對不會改變歷史數據。

## 公開資料與模擬比較

### 再生能源占總能源至少四分之一

**待補** · 不支持 · matched

2025 · 母公司、子公司和艦、聯芯、聯穎、USJC(再生能源使用率依SASB準則定義，以再生能源/總能源比例計算；若以再生能源/總用電比例計算則為25.1%) · 使用率(再生能源/總能源)

23.7000 percent × 1 · `23.7000 ≥ 25`

用電占比不能彌補總能源占比不足，兩者須分列。

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2303 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## 模擬控制證據

**未釐清** · 已核對標案法人與能源資料所列申報範圍

永續報告覆核主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 取得簽署的法人範圍核對表。比率不足時刪除聲明或洽請調整投標條件。

## 限制

無法推論特定供應商用電分配或第三方確信結論。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2303-energy-claim · tw-portfolio/1.0

`TW-6ff7273594ab177417f3483c2c86d2c41a539a19f288dbf6a834aafacf73ff5e`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `1d8d4938855c38a5df0e8ca5a8663298ccd0f2b82d61fa394f619686f79d212b`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
