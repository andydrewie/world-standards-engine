# 4938-demo-claim

[Decision file](../../../cases/tw20/issuers/4938.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | review-required | unresolved |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "4938-demo-claim", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Include a PR-1450 power result in the energy brief?

**Review required** · Pegatron · TWSE 4938 · 28689155

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Circulate the group mix and a separately qualified demonstration note
- **Ready within scope** · Hold the paired spread and retain separate source notes

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Pegatron internal energy brief, a historical product demonstration beside the 2025 group energy mix. Excludes customer deployments, savings forecasts and formal disclosures.

A fictional editorial panel reserves this spread for groups above 50% renewable energy. Product claims of 25% or more require an independent review of the demonstration baseline.

The 2024 PR-1450 demonstration reports a power reduction. TWSE gives a group share of total energy, with a separate list of certified sites. Neither figure measures an attributable change in the other.

**Assumptions** · The brief has a majority-renewable section and a separate product sidebar. A reduction of at least one quarter is large enough to require the original comparison conditions.

## Public evidence and simulated comparisons

### Group mix fits the majority-renewable section

**Met** · Supported · matched

2025 · reported · 使用率(再生能源/總能源)

55.4253 percent × 1 · `55.4253 > 50`

Use the calculation boundary for the group share. A certificate for one plant cannot establish the share.

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 4938 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

### Product claim triggers baseline review

**Control trigger** · Supported · matched

2024-10-18 · Pegatron 5G PR-1450 live demonstration, reported power reduction · PR-1450 power drop

40 percent × 1 · `40 ≥ 25`

Check matched traffic and measurement windows before quoting the reduction.

[pegatron-5g-imc24](https://5g.pegatroncorp.com/news/14) · Pegatron 5G PR-1450 demo news, English, 18 October 2024 · 18 October 2024 news, first sentence, PR-1450 demonstration · 2026-12-12

SHA-256 `b8d5d7885658eb794f09f982ecd2ae6b344da0c4a95f17bd3966f2e316002954`

## Simulated control evidence

**Unresolved** · An independent reviewer signs a matched-load baseline comparison for the PR-1450 note and limits the claim to the 2024 demonstration.

Product sustainability reporting lead · Conflicting · matched · requirement-evidence-conflicting

Scenario change · none

If the record needs resolution · Reconcile the baseline and test logs, then attach the signed comparison to the exact caption.

## Limits

The demo gives no annual energy savings or emissions impact for a factory or network. No inference extends to PR2850.

Unverified site, legal or professional requirements remain outside this review.

## Trace

4938-demo-claim · tw-portfolio/1.0

`TW-724f32af7a8d1396b50b8d810d4f626f9e05a07c1c809bfda921c4cab5aa7bd1`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `e3dbbdfd9fb5a980b71e29a9c631f7299ba1aa57ff58c69bad297f7e4725c247`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 在能源摘要列入 PR-1450 的功耗結果嗎？

**待複核** · 和碩聯合科技股份有限公司 · TWSE 4938 · 28689155

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 傳閱集團能源結構與另註適用條件的展示結果
- **評估範圍內可行** · 暫緩並列刊載，保留各自的來源筆記

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

和碩內部能源摘要，將歷史產品展示與 2025 年集團能源結構並列。排除客戶部署、節能預測及正式揭露。

假設編輯小組將此跨頁留給再生能源占比超過一半的集團。產品功耗降幅達 25% 時須獨立複核展示基準。

2024 年 PR-1450 展示公布功耗降幅。證交所資料列出集團再生能源占比及另一份驗證據點清單。兩項指標都無法量化對另一項的貢獻。

**假設** · 假設摘要含再生能源過半專區及獨立的產品側欄。降幅達四分之一時須核對原始比較條件。

## 公開資料與模擬比較

### 集團能源結構符合再生能源過半專區

**符合** · 支持 · matched

2025 · ISO 50001驗證範疇：PEGATRON Czech s.r.o.、和碩聯合科技股份有限公司桃園廠、名碩電腦(蘇州)有限公司、旭碩科技(重慶)有限公司、PEGATRON VIETNAM COMPANY LIMITED
再生能源使用率計算範疇：和碩全集團
 · 使用率(再生能源/總能源)

55.4253 percent × 1 · `55.4253 > 50`

使用集團比率的計算邊界，單一廠區的證書無法證明此占比。

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 4938 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

### 產品宣稱觸發基準審查

**控制啟動條件** · 支持 · matched

2024-10-18 · 和碩 5G PR-1450 現場展示公布的功耗降幅 · PR-1450 power drop

40 percent × 1 · `40 ≥ 25`

引用降幅前須核對流量及量測時段是否可比。

[pegatron-5g-imc24](https://5g.pegatroncorp.com/news/14) · Pegatron 5G PR-1450 demo news, English, 18 October 2024 · 18 October 2024 news, first sentence, PR-1450 demonstration · 2026-12-12

SHA-256 `b8d5d7885658eb794f09f982ecd2ae6b344da0c4a95f17bd3966f2e316002954`

## 模擬控制證據

**未釐清** · 獨立複核人員簽認 PR-1450 在相同負載下的基準比較，並將宣稱限於 2024 年展示。

產品永續報告主管 · 矛盾 · matched · requirement-evidence-conflicting

情境調整 · none

若證據尚待釐清 · 核對基準與測試紀錄，將簽認的比較表附在對應圖說。

## 限制

展示未提供工廠或網路的年節能量與排放影響，結果也不能推及 PR2850。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

4938-demo-claim · tw-portfolio/1.0

`TW-724f32af7a8d1396b50b8d810d4f626f9e05a07c1c809bfda921c4cab5aa7bd1`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `e3dbbdfd9fb5a980b71e29a9c631f7299ba1aa57ff58c69bad297f7e4725c247`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Include a PR-1450 power result in the energy brief?

**Ready within scope** · Pegatron · TWSE 4938 · 28689155

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Circulate the group mix and a separately qualified demonstration note
- **Ready within scope** · Hold the paired spread and retain separate source notes

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Pegatron internal energy brief, a historical product demonstration beside the 2025 group energy mix. Excludes customer deployments, savings forecasts and formal disclosures.

A fictional editorial panel reserves this spread for groups above 50% renewable energy. Product claims of 25% or more require an independent review of the demonstration baseline.

The 2024 PR-1450 demonstration reports a power reduction. TWSE gives a group share of total energy, with a separate list of certified sites. Neither figure measures an attributable change in the other.

**Assumptions** · The brief has a majority-renewable section and a separate product sidebar. A reduction of at least one quarter is large enough to require the original comparison conditions.

## Public evidence and simulated comparisons

### Group mix fits the majority-renewable section

**Met** · Supported · matched

2025 · reported · 使用率(再生能源/總能源)

55.4253 percent × 1 · `55.4253 > 50`

Use the calculation boundary for the group share. A certificate for one plant cannot establish the share.

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 4938 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

### Product claim triggers baseline review

**Control trigger** · Supported · matched

2024-10-18 · Pegatron 5G PR-1450 live demonstration, reported power reduction · PR-1450 power drop

40 percent × 1 · `40 ≥ 25`

Check matched traffic and measurement windows before quoting the reduction.

[pegatron-5g-imc24](https://5g.pegatroncorp.com/news/14) · Pegatron 5G PR-1450 demo news, English, 18 October 2024 · 18 October 2024 news, first sentence, PR-1450 demonstration · 2026-12-12

SHA-256 `b8d5d7885658eb794f09f982ecd2ae6b344da0c4a95f17bd3966f2e316002954`

## Simulated control evidence

**Met** · An independent reviewer signs a matched-load baseline comparison for the PR-1450 note and limits the claim to the 2024 demonstration.

Product sustainability reporting lead · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Reconcile the baseline and test logs, then attach the signed comparison to the exact caption.

## Limits

The demo gives no annual energy savings or emissions impact for a factory or network. No inference extends to PR2850.

Unverified site, legal or professional requirements remain outside this review.

## Trace

4938-demo-claim · tw-portfolio/1.0

`TW-34372ffa6adbaf5dc4dd5d2cbe0ce02ddee7f0bb0bcce6b8e73bb305169f5ad7`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `7085b41898483933e3b6480bcb8e7e9d889e50773f4221b1b7af6081c7d411f1`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 在能源摘要列入 PR-1450 的功耗結果嗎？

**評估範圍內可行** · 和碩聯合科技股份有限公司 · TWSE 4938 · 28689155

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 傳閱集團能源結構與另註適用條件的展示結果
- **評估範圍內可行** · 暫緩並列刊載，保留各自的來源筆記

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

和碩內部能源摘要，將歷史產品展示與 2025 年集團能源結構並列。排除客戶部署、節能預測及正式揭露。

假設編輯小組將此跨頁留給再生能源占比超過一半的集團。產品功耗降幅達 25% 時須獨立複核展示基準。

2024 年 PR-1450 展示公布功耗降幅。證交所資料列出集團再生能源占比及另一份驗證據點清單。兩項指標都無法量化對另一項的貢獻。

**假設** · 假設摘要含再生能源過半專區及獨立的產品側欄。降幅達四分之一時須核對原始比較條件。

## 公開資料與模擬比較

### 集團能源結構符合再生能源過半專區

**符合** · 支持 · matched

2025 · ISO 50001驗證範疇：PEGATRON Czech s.r.o.、和碩聯合科技股份有限公司桃園廠、名碩電腦(蘇州)有限公司、旭碩科技(重慶)有限公司、PEGATRON VIETNAM COMPANY LIMITED
再生能源使用率計算範疇：和碩全集團
 · 使用率(再生能源/總能源)

55.4253 percent × 1 · `55.4253 > 50`

使用集團比率的計算邊界，單一廠區的證書無法證明此占比。

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 4938 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

### 產品宣稱觸發基準審查

**控制啟動條件** · 支持 · matched

2024-10-18 · 和碩 5G PR-1450 現場展示公布的功耗降幅 · PR-1450 power drop

40 percent × 1 · `40 ≥ 25`

引用降幅前須核對流量及量測時段是否可比。

[pegatron-5g-imc24](https://5g.pegatroncorp.com/news/14) · Pegatron 5G PR-1450 demo news, English, 18 October 2024 · 18 October 2024 news, first sentence, PR-1450 demonstration · 2026-12-12

SHA-256 `b8d5d7885658eb794f09f982ecd2ae6b344da0c4a95f17bd3966f2e316002954`

## 模擬控制證據

**符合** · 獨立複核人員簽認 PR-1450 在相同負載下的基準比較，並將宣稱限於 2024 年展示。

產品永續報告主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 核對基準與測試紀錄，將簽認的比較表附在對應圖說。

## 限制

展示未提供工廠或網路的年節能量與排放影響，結果也不能推及 PR2850。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

4938-demo-claim · tw-portfolio/1.0

`TW-34372ffa6adbaf5dc4dd5d2cbe0ce02ddee7f0bb0bcce6b8e73bb305169f5ad7`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `7085b41898483933e3b6480bcb8e7e9d889e50773f4221b1b7af6081c7d411f1`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Include a PR-1450 power result in the energy brief?

**Review required** · Pegatron · TWSE 4938 · 28689155

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Circulate the group mix and a separately qualified demonstration note
- **Ready within scope** · Hold the paired spread and retain separate source notes

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Pegatron internal energy brief, a historical product demonstration beside the 2025 group energy mix. Excludes customer deployments, savings forecasts and formal disclosures.

A fictional editorial panel reserves this spread for groups above 50% renewable energy. Product claims of 25% or more require an independent review of the demonstration baseline.

The 2024 PR-1450 demonstration reports a power reduction. TWSE gives a group share of total energy, with a separate list of certified sites. Neither figure measures an attributable change in the other.

**Assumptions** · The brief has a majority-renewable section and a separate product sidebar. A reduction of at least one quarter is large enough to require the original comparison conditions.

## Public evidence and simulated comparisons

### Group mix fits the majority-renewable section

**Met** · Supported · matched

2025 · reported · 使用率(再生能源/總能源)

55.4253 percent × 1 · `55.4253 > 50`

Use the calculation boundary for the group share. A certificate for one plant cannot establish the share.

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 4938 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

### Product claim triggers baseline review

**Control trigger** · Supported · matched

2024-10-18 · Pegatron 5G PR-1450 live demonstration, reported power reduction · PR-1450 power drop

40 percent × 1 · `40 ≥ 25`

Check matched traffic and measurement windows before quoting the reduction.

[pegatron-5g-imc24](https://5g.pegatroncorp.com/news/14) · Pegatron 5G PR-1450 demo news, English, 18 October 2024 · 18 October 2024 news, first sentence, PR-1450 demonstration · 2026-12-12

SHA-256 `b8d5d7885658eb794f09f982ecd2ae6b344da0c4a95f17bd3966f2e316002954`

## Simulated control evidence

**Unresolved** · An independent reviewer signs a matched-load baseline comparison for the PR-1450 note and limits the claim to the 2024 demonstration.

Product sustainability reporting lead · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Reconcile the baseline and test logs, then attach the signed comparison to the exact caption.

## Limits

The demo gives no annual energy savings or emissions impact for a factory or network. No inference extends to PR2850.

Unverified site, legal or professional requirements remain outside this review.

## Trace

4938-demo-claim · tw-portfolio/1.0

`TW-cc3606d65bb27520e450cf71647fa9671e57159bc26f37b7ca62a9cf38084ab4`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `78d639faefc0c1201886eb50db8aaadaf7241f5afbac136105464dabc0d24f02`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 在能源摘要列入 PR-1450 的功耗結果嗎？

**待複核** · 和碩聯合科技股份有限公司 · TWSE 4938 · 28689155

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 傳閱集團能源結構與另註適用條件的展示結果
- **評估範圍內可行** · 暫緩並列刊載，保留各自的來源筆記

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

和碩內部能源摘要，將歷史產品展示與 2025 年集團能源結構並列。排除客戶部署、節能預測及正式揭露。

假設編輯小組將此跨頁留給再生能源占比超過一半的集團。產品功耗降幅達 25% 時須獨立複核展示基準。

2024 年 PR-1450 展示公布功耗降幅。證交所資料列出集團再生能源占比及另一份驗證據點清單。兩項指標都無法量化對另一項的貢獻。

**假設** · 假設摘要含再生能源過半專區及獨立的產品側欄。降幅達四分之一時須核對原始比較條件。

## 公開資料與模擬比較

### 集團能源結構符合再生能源過半專區

**符合** · 支持 · matched

2025 · ISO 50001驗證範疇：PEGATRON Czech s.r.o.、和碩聯合科技股份有限公司桃園廠、名碩電腦(蘇州)有限公司、旭碩科技(重慶)有限公司、PEGATRON VIETNAM COMPANY LIMITED
再生能源使用率計算範疇：和碩全集團
 · 使用率(再生能源/總能源)

55.4253 percent × 1 · `55.4253 > 50`

使用集團比率的計算邊界，單一廠區的證書無法證明此占比。

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 4938 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

### 產品宣稱觸發基準審查

**控制啟動條件** · 支持 · matched

2024-10-18 · 和碩 5G PR-1450 現場展示公布的功耗降幅 · PR-1450 power drop

40 percent × 1 · `40 ≥ 25`

引用降幅前須核對流量及量測時段是否可比。

[pegatron-5g-imc24](https://5g.pegatroncorp.com/news/14) · Pegatron 5G PR-1450 demo news, English, 18 October 2024 · 18 October 2024 news, first sentence, PR-1450 demonstration · 2026-12-12

SHA-256 `b8d5d7885658eb794f09f982ecd2ae6b344da0c4a95f17bd3966f2e316002954`

## 模擬控制證據

**未釐清** · 獨立複核人員簽認 PR-1450 在相同負載下的基準比較，並將宣稱限於 2024 年展示。

產品永續報告主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 核對基準與測試紀錄，將簽認的比較表附在對應圖說。

## 限制

展示未提供工廠或網路的年節能量與排放影響，結果也不能推及 PR2850。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

4938-demo-claim · tw-portfolio/1.0

`TW-cc3606d65bb27520e450cf71647fa9671e57159bc26f37b7ca62a9cf38084ab4`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `78d639faefc0c1201886eb50db8aaadaf7241f5afbac136105464dabc0d24f02`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
