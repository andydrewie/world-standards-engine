# 2308-renewable-bid

[Decision file](../../../cases/tw20/issuers/2308.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | conditional | condition-unmet |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2308-renewable-bid", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Can the bid cite the group’s 90% energy benchmark?

**Conditional** · Delta · TWSE 2308 · 34051920

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Conditional** · Use the qualified group statement
- **Ready within scope** · Omit the energy statement pending scope review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Delta Electronics and consolidated subsidiaries, FY2025 renewable energy share for a hypothetical power supply bid. No plant or product allocation.

A fictional buyer’s corporate qualification screen requires at least 90% renewable energy and review of the tender wording to prevent attribution to a specific power supply.

The 91% TWSE figure covers the reported group and total energy. It cannot establish what fraction of the energy used for a given order was renewable.

**Assumptions** · The simulated qualification accepts the latest full-year disclosure available at review and treats 90% as an inclusive procurement floor.

## Public evidence and simulated comparisons

### Group renewable share reaches 90%

**Met** · Supported · matched

2025 · group · 使用率(再生能源/總能源)

91.0000 percent × 1 · `91.0000 ≥ 90`

If the corporate figure misses the bid floor, omit the qualification statement.

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2308 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## Simulated control evidence

**Unmet** · Bid reviewer confirms the corporate boundary is explicit and removes unit-level claims

Power systems bid manager · Adverse · matched · prerequisite-unmet

Scenario change · none

If the record needs resolution · Submit the exact tender text and the group disclosure together for a boundary review.

## Limits

No embedded emissions result, renewable certificate allocation or product assurance is established.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2308-renewable-bid · tw-portfolio/1.0

`TW-a9334b4d05bf491483a35b11b4aa52b7ef859ad81b6f82e8b65fb4fb16c63606`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `7f5e262cee3383e02de56beb985ef2a6d0cad5f216600ba196cfc3df7754f7c6`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 投標書可引用集團達到九成再生能源門檻嗎？

**有條件可行** · 台達電子工業股份有限公司 · TWSE 2308 · 34051920

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **有條件可行** · 採用附範圍說明的集團聲明
- **評估範圍內可行** · 暫不列能源聲明，等待範圍審查

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

台達電子及合併子公司 2025 年再生能源比率，用於假設的電源供應器標案，未分配至廠區或產品。

假設買方要求企業再生能源占比至少九成，並審閱投標用語以避免歸屬至特定電源產品。

證交所的 91% 以申報集團的總能源為基礎，不能證明個別訂單耗能的再生能源占比。

**假設** · 假設資格審查採覆核時可得的最近完整年度揭露，採購下限為含本數的 90%。

## 公開資料與模擬比較

### 集團再生能源占比達 90%

**符合** · 支持 · matched

2025 · 合併財務報表之母子公司 · 使用率(再生能源/總能源)

91.0000 percent × 1 · `91.0000 ≥ 90`

集團比率未達標案門檻時應刪除資格聲明。

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2308 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## 模擬控制證據

**待補** · 標案覆核人已確認集團邊界標示清楚，且移除單品宣稱

電源系統投標主管 · 不支持 · matched · prerequisite-unmet

情境調整 · none

若證據尚待釐清 · 將投標原稿與集團揭露一併送交範圍覆核。

## 限制

無法據此確立產品隱含排放、再生能源憑證分配或產品確信。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2308-renewable-bid · tw-portfolio/1.0

`TW-a9334b4d05bf491483a35b11b4aa52b7ef859ad81b6f82e8b65fb4fb16c63606`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `7f5e262cee3383e02de56beb985ef2a6d0cad5f216600ba196cfc3df7754f7c6`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Can the bid cite the group’s 90% energy benchmark?

**Ready within scope** · Delta · TWSE 2308 · 34051920

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Use the qualified group statement
- **Ready within scope** · Omit the energy statement pending scope review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Delta Electronics and consolidated subsidiaries, FY2025 renewable energy share for a hypothetical power supply bid. No plant or product allocation.

A fictional buyer’s corporate qualification screen requires at least 90% renewable energy and review of the tender wording to prevent attribution to a specific power supply.

The 91% TWSE figure covers the reported group and total energy. It cannot establish what fraction of the energy used for a given order was renewable.

**Assumptions** · The simulated qualification accepts the latest full-year disclosure available at review and treats 90% as an inclusive procurement floor.

## Public evidence and simulated comparisons

### Group renewable share reaches 90%

**Met** · Supported · matched

2025 · group · 使用率(再生能源/總能源)

91.0000 percent × 1 · `91.0000 ≥ 90`

If the corporate figure misses the bid floor, omit the qualification statement.

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2308 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## Simulated control evidence

**Met** · Bid reviewer confirms the corporate boundary is explicit and removes unit-level claims

Power systems bid manager · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Submit the exact tender text and the group disclosure together for a boundary review.

## Limits

No embedded emissions result, renewable certificate allocation or product assurance is established.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2308-renewable-bid · tw-portfolio/1.0

`TW-bfe48a5590717ab6311f9430c357d4dc949304560064f84f5ae41776ee2d126b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `14cdb7e63e8a67562c9b6a9161abf677517cceb9675f46e33e4c613a1c9ed5dc`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 投標書可引用集團達到九成再生能源門檻嗎？

**評估範圍內可行** · 台達電子工業股份有限公司 · TWSE 2308 · 34051920

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 採用附範圍說明的集團聲明
- **評估範圍內可行** · 暫不列能源聲明，等待範圍審查

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

台達電子及合併子公司 2025 年再生能源比率，用於假設的電源供應器標案，未分配至廠區或產品。

假設買方要求企業再生能源占比至少九成，並審閱投標用語以避免歸屬至特定電源產品。

證交所的 91% 以申報集團的總能源為基礎，不能證明個別訂單耗能的再生能源占比。

**假設** · 假設資格審查採覆核時可得的最近完整年度揭露，採購下限為含本數的 90%。

## 公開資料與模擬比較

### 集團再生能源占比達 90%

**符合** · 支持 · matched

2025 · 合併財務報表之母子公司 · 使用率(再生能源/總能源)

91.0000 percent × 1 · `91.0000 ≥ 90`

集團比率未達標案門檻時應刪除資格聲明。

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2308 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## 模擬控制證據

**符合** · 標案覆核人已確認集團邊界標示清楚，且移除單品宣稱

電源系統投標主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 將投標原稿與集團揭露一併送交範圍覆核。

## 限制

無法據此確立產品隱含排放、再生能源憑證分配或產品確信。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2308-renewable-bid · tw-portfolio/1.0

`TW-bfe48a5590717ab6311f9430c357d4dc949304560064f84f5ae41776ee2d126b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `14cdb7e63e8a67562c9b6a9161abf677517cceb9675f46e33e4c613a1c9ed5dc`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Can the bid cite the group’s 90% energy benchmark?

**Review required** · Delta · TWSE 2308 · 34051920

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Use the qualified group statement
- **Ready within scope** · Omit the energy statement pending scope review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Delta Electronics and consolidated subsidiaries, FY2025 renewable energy share for a hypothetical power supply bid. No plant or product allocation.

A fictional buyer’s corporate qualification screen requires at least 90% renewable energy and review of the tender wording to prevent attribution to a specific power supply.

The 91% TWSE figure covers the reported group and total energy. It cannot establish what fraction of the energy used for a given order was renewable.

**Assumptions** · The simulated qualification accepts the latest full-year disclosure available at review and treats 90% as an inclusive procurement floor.

## Public evidence and simulated comparisons

### Group renewable share reaches 90%

**Met** · Supported · matched

2025 · group · 使用率(再生能源/總能源)

91.0000 percent × 1 · `91.0000 ≥ 90`

If the corporate figure misses the bid floor, omit the qualification statement.

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2308 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## Simulated control evidence

**Unresolved** · Bid reviewer confirms the corporate boundary is explicit and removes unit-level claims

Power systems bid manager · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Submit the exact tender text and the group disclosure together for a boundary review.

## Limits

No embedded emissions result, renewable certificate allocation or product assurance is established.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2308-renewable-bid · tw-portfolio/1.0

`TW-f5aedc225725ba4587bae5ce982b7cebb171bb6956a2b48b679f9840cccd4d31`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `029a23bb5a49045ec6dbb30feb061fce26f1323ecf30f8a3c242d82ebb094dc1`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 投標書可引用集團達到九成再生能源門檻嗎？

**待複核** · 台達電子工業股份有限公司 · TWSE 2308 · 34051920

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 採用附範圍說明的集團聲明
- **評估範圍內可行** · 暫不列能源聲明，等待範圍審查

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

台達電子及合併子公司 2025 年再生能源比率，用於假設的電源供應器標案，未分配至廠區或產品。

假設買方要求企業再生能源占比至少九成，並審閱投標用語以避免歸屬至特定電源產品。

證交所的 91% 以申報集團的總能源為基礎，不能證明個別訂單耗能的再生能源占比。

**假設** · 假設資格審查採覆核時可得的最近完整年度揭露，採購下限為含本數的 90%。

## 公開資料與模擬比較

### 集團再生能源占比達 90%

**符合** · 支持 · matched

2025 · 合併財務報表之母子公司 · 使用率(再生能源/總能源)

91.0000 percent × 1 · `91.0000 ≥ 90`

集團比率未達標案門檻時應刪除資格聲明。

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2308 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## 模擬控制證據

**未釐清** · 標案覆核人已確認集團邊界標示清楚，且移除單品宣稱

電源系統投標主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 將投標原稿與集團揭露一併送交範圍覆核。

## 限制

無法據此確立產品隱含排放、再生能源憑證分配或產品確信。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2308-renewable-bid · tw-portfolio/1.0

`TW-f5aedc225725ba4587bae5ce982b7cebb171bb6956a2b48b679f9840cccd4d31`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `029a23bb5a49045ec6dbb30feb061fce26f1323ecf30f8a3c242d82ebb094dc1`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
