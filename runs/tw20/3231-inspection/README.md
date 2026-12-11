# 3231-inspection

[Decision file](../../../cases/tw20/issuers/3231.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | review-required | unresolved |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "3231-inspection", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Advance a defect model to shadow inspection?

**Review required** · Wistron · TWSE 3231 · 12868358

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Admit this build to shadow inspection
- **Ready within scope** · Keep the model in offline comparison

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

One hypothetical model revision for surface-mount optical inspection. The June example names no specific line. A shadow run cannot release product.

Fictional quality lab protocol. Screen the entire reported improvement range before requiring an independent check with real defects.

Wistron reports a 5–20% accuracy gain from a synthetic defect pipeline. Its lower end screens precedent only. Baseline definition and generalization to another line remain unknown.

**Assumptions** · Assume the lab shortlists approaches whose reported minimum gain reaches 5% on the reported scale. No conversion to percentage points.

## Public evidence and simulated comparisons

### Reported gain starts at 5% or more

**Met** · Supported · matched

2026-06-02 · Wistron surface defect detection example, no site or model revision specified · Lower end of the stated detection accuracy improvement range

5 % × 1 · `5 ≥ 5`

Use the lower endpoint. A higher best case cannot rescue an insufficient lower bound.

[3231-cosmos](https://www.wistron.com/en/Newsroom/Cosmos-Smart-Manufacturing) · Wistron newsroom, Cosmos and SMT inspection, 2 June 2026 · Generative AI Slashes Sample Preparation from Days to Seconds, final paragraph · 2026-06-02

SHA-256 `3fb023ad9bcae7745e91ed245addbb43808b3c2246453ab01e13e4a1ba20481d`

## Simulated control evidence

**Unresolved** · Independent validation on held-out real defects for the exact model build

Inspection quality lead · Conflicting · matched · requirement-evidence-conflicting

Scenario change · none

If the record needs resolution · Resolve conflicting test logs against model hashes and a segregated set of actual defect images.

## Limits

The public percentage cannot establish false-negative risk, image rights or production release fitness.

Unverified site, legal or professional requirements remain outside this review.

## Trace

3231-inspection · tw-portfolio/1.0

`TW-16467d3f90d6aef0c8b2409a1ff75cbacc867845ebfa28e7f337de863ff996a5`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `1171c22abf17f86ef813336d112ef57fe58443f4436cc2bccfb5f8ead5aa3cca`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 缺陷模型能進入平行檢測嗎？

**待複核** · 緯創資通股份有限公司 · TWSE 3231 · 12868358

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 此版本進入平行檢測
- **評估範圍內可行** · 僅保留離線模型比對

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設表面黏著光學檢測模型改版。六月案例未指定產線，平行測試不具產品放行效力。

假設品保實驗室流程先檢查揭露的改善幅度區間，再要求以真實缺陷獨立驗證。

緯創表示合成缺陷流程使準確度提升 5% 至 20%。僅以區間下限篩選先例，基準定義及移轉至別條產線的效果仍未知。

**假設** · 假設實驗室僅將揭露增幅下限達 5% 的方法列入候選，沿用原尺度，不換算百分點。

## 公開資料與模擬比較

### 公開改善幅度下限達 5%

**符合** · 支持 · matched

2026-06-02 · 緯創表面缺陷偵測案例，未指明據點或模型版本 · Lower end of the stated detection accuracy improvement range

5 % × 1 · `5 ≥ 5`

採區間下限判斷，最佳表現不能彌補下限不足。

[3231-cosmos](https://www.wistron.com/en/Newsroom/Cosmos-Smart-Manufacturing) · Wistron newsroom, Cosmos and SMT inspection, 2 June 2026 · Generative AI Slashes Sample Preparation from Days to Seconds, final paragraph · 2026-06-02

SHA-256 `3fb023ad9bcae7745e91ed245addbb43808b3c2246453ab01e13e4a1ba20481d`

## 模擬控制證據

**未釐清** · 本版模型已用保留的真實缺陷完成獨立驗證

檢測品保主管 · 矛盾 · matched · requirement-evidence-conflicting

情境調整 · none

若證據尚待釐清 · 以模型雜湊值及隔離的真實缺陷影像集釐清測試紀錄差異。

## 限制

公開百分比無法證明漏檢風險、影像使用權或量產放行資格。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

3231-inspection · tw-portfolio/1.0

`TW-16467d3f90d6aef0c8b2409a1ff75cbacc867845ebfa28e7f337de863ff996a5`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `1171c22abf17f86ef813336d112ef57fe58443f4436cc2bccfb5f8ead5aa3cca`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Advance a defect model to shadow inspection?

**Ready within scope** · Wistron · TWSE 3231 · 12868358

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Admit this build to shadow inspection
- **Ready within scope** · Keep the model in offline comparison

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

One hypothetical model revision for surface-mount optical inspection. The June example names no specific line. A shadow run cannot release product.

Fictional quality lab protocol. Screen the entire reported improvement range before requiring an independent check with real defects.

Wistron reports a 5–20% accuracy gain from a synthetic defect pipeline. Its lower end screens precedent only. Baseline definition and generalization to another line remain unknown.

**Assumptions** · Assume the lab shortlists approaches whose reported minimum gain reaches 5% on the reported scale. No conversion to percentage points.

## Public evidence and simulated comparisons

### Reported gain starts at 5% or more

**Met** · Supported · matched

2026-06-02 · Wistron surface defect detection example, no site or model revision specified · Lower end of the stated detection accuracy improvement range

5 % × 1 · `5 ≥ 5`

Use the lower endpoint. A higher best case cannot rescue an insufficient lower bound.

[3231-cosmos](https://www.wistron.com/en/Newsroom/Cosmos-Smart-Manufacturing) · Wistron newsroom, Cosmos and SMT inspection, 2 June 2026 · Generative AI Slashes Sample Preparation from Days to Seconds, final paragraph · 2026-06-02

SHA-256 `3fb023ad9bcae7745e91ed245addbb43808b3c2246453ab01e13e4a1ba20481d`

## Simulated control evidence

**Met** · Independent validation on held-out real defects for the exact model build

Inspection quality lead · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Resolve conflicting test logs against model hashes and a segregated set of actual defect images.

## Limits

The public percentage cannot establish false-negative risk, image rights or production release fitness.

Unverified site, legal or professional requirements remain outside this review.

## Trace

3231-inspection · tw-portfolio/1.0

`TW-96032eef3839bf57c138d334f1cfce250ec645491a266e1c3614e8c9dcf7baf0`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `db45f9cd19e21a8cf31cb1aee788ee9dabe95cbe832e9ed38f1ea850e43bc192`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 缺陷模型能進入平行檢測嗎？

**評估範圍內可行** · 緯創資通股份有限公司 · TWSE 3231 · 12868358

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 此版本進入平行檢測
- **評估範圍內可行** · 僅保留離線模型比對

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設表面黏著光學檢測模型改版。六月案例未指定產線，平行測試不具產品放行效力。

假設品保實驗室流程先檢查揭露的改善幅度區間，再要求以真實缺陷獨立驗證。

緯創表示合成缺陷流程使準確度提升 5% 至 20%。僅以區間下限篩選先例，基準定義及移轉至別條產線的效果仍未知。

**假設** · 假設實驗室僅將揭露增幅下限達 5% 的方法列入候選，沿用原尺度，不換算百分點。

## 公開資料與模擬比較

### 公開改善幅度下限達 5%

**符合** · 支持 · matched

2026-06-02 · 緯創表面缺陷偵測案例，未指明據點或模型版本 · Lower end of the stated detection accuracy improvement range

5 % × 1 · `5 ≥ 5`

採區間下限判斷，最佳表現不能彌補下限不足。

[3231-cosmos](https://www.wistron.com/en/Newsroom/Cosmos-Smart-Manufacturing) · Wistron newsroom, Cosmos and SMT inspection, 2 June 2026 · Generative AI Slashes Sample Preparation from Days to Seconds, final paragraph · 2026-06-02

SHA-256 `3fb023ad9bcae7745e91ed245addbb43808b3c2246453ab01e13e4a1ba20481d`

## 模擬控制證據

**符合** · 本版模型已用保留的真實缺陷完成獨立驗證

檢測品保主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 以模型雜湊值及隔離的真實缺陷影像集釐清測試紀錄差異。

## 限制

公開百分比無法證明漏檢風險、影像使用權或量產放行資格。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

3231-inspection · tw-portfolio/1.0

`TW-96032eef3839bf57c138d334f1cfce250ec645491a266e1c3614e8c9dcf7baf0`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `db45f9cd19e21a8cf31cb1aee788ee9dabe95cbe832e9ed38f1ea850e43bc192`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Advance a defect model to shadow inspection?

**Review required** · Wistron · TWSE 3231 · 12868358

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Admit this build to shadow inspection
- **Ready within scope** · Keep the model in offline comparison

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

One hypothetical model revision for surface-mount optical inspection. The June example names no specific line. A shadow run cannot release product.

Fictional quality lab protocol. Screen the entire reported improvement range before requiring an independent check with real defects.

Wistron reports a 5–20% accuracy gain from a synthetic defect pipeline. Its lower end screens precedent only. Baseline definition and generalization to another line remain unknown.

**Assumptions** · Assume the lab shortlists approaches whose reported minimum gain reaches 5% on the reported scale. No conversion to percentage points.

## Public evidence and simulated comparisons

### Reported gain starts at 5% or more

**Met** · Supported · matched

2026-06-02 · Wistron surface defect detection example, no site or model revision specified · Lower end of the stated detection accuracy improvement range

5 % × 1 · `5 ≥ 5`

Use the lower endpoint. A higher best case cannot rescue an insufficient lower bound.

[3231-cosmos](https://www.wistron.com/en/Newsroom/Cosmos-Smart-Manufacturing) · Wistron newsroom, Cosmos and SMT inspection, 2 June 2026 · Generative AI Slashes Sample Preparation from Days to Seconds, final paragraph · 2026-06-02

SHA-256 `3fb023ad9bcae7745e91ed245addbb43808b3c2246453ab01e13e4a1ba20481d`

## Simulated control evidence

**Unresolved** · Independent validation on held-out real defects for the exact model build

Inspection quality lead · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Resolve conflicting test logs against model hashes and a segregated set of actual defect images.

## Limits

The public percentage cannot establish false-negative risk, image rights or production release fitness.

Unverified site, legal or professional requirements remain outside this review.

## Trace

3231-inspection · tw-portfolio/1.0

`TW-0494c9f14a9e006e8173d9cbbcdf3bcab6b5ea8ac095b9325065eef2631e17ee`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `7d16be91526b743ff28f9f1e97062d7adc73dddf9e39e932498e10ca87d51ba2`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 缺陷模型能進入平行檢測嗎？

**待複核** · 緯創資通股份有限公司 · TWSE 3231 · 12868358

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 此版本進入平行檢測
- **評估範圍內可行** · 僅保留離線模型比對

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設表面黏著光學檢測模型改版。六月案例未指定產線，平行測試不具產品放行效力。

假設品保實驗室流程先檢查揭露的改善幅度區間，再要求以真實缺陷獨立驗證。

緯創表示合成缺陷流程使準確度提升 5% 至 20%。僅以區間下限篩選先例，基準定義及移轉至別條產線的效果仍未知。

**假設** · 假設實驗室僅將揭露增幅下限達 5% 的方法列入候選，沿用原尺度，不換算百分點。

## 公開資料與模擬比較

### 公開改善幅度下限達 5%

**符合** · 支持 · matched

2026-06-02 · 緯創表面缺陷偵測案例，未指明據點或模型版本 · Lower end of the stated detection accuracy improvement range

5 % × 1 · `5 ≥ 5`

採區間下限判斷，最佳表現不能彌補下限不足。

[3231-cosmos](https://www.wistron.com/en/Newsroom/Cosmos-Smart-Manufacturing) · Wistron newsroom, Cosmos and SMT inspection, 2 June 2026 · Generative AI Slashes Sample Preparation from Days to Seconds, final paragraph · 2026-06-02

SHA-256 `3fb023ad9bcae7745e91ed245addbb43808b3c2246453ab01e13e4a1ba20481d`

## 模擬控制證據

**未釐清** · 本版模型已用保留的真實缺陷完成獨立驗證

檢測品保主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 以模型雜湊值及隔離的真實缺陷影像集釐清測試紀錄差異。

## 限制

公開百分比無法證明漏檢風險、影像使用權或量產放行資格。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

3231-inspection · tw-portfolio/1.0

`TW-0494c9f14a9e006e8173d9cbbcdf3bcab6b5ea8ac095b9325065eef2631e17ee`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `7d16be91526b743ff28f9f1e97062d7adc73dddf9e39e932498e10ca87d51ba2`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
