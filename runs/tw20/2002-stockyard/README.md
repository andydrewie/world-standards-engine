# 2002-stockyard

[Decision file](../../../cases/tw20/issuers/2002.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | review-required | unresolved |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2002-stockyard", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Can a new inspection unit cover the indoor stockyard?

**Review required** · China Steel · TWSE 2002 · 30414175

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Accept one unit for the return route
- **Ready within scope** · Keep route design under review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

One replacement LiDAR unit for the 735 m stockyard described by CSC. Other group yards are excluded.

Fictional engineering acceptance plan. The controls lead must check path length and prove indoor localization before signing off.

Use the published length for a straight return trip. Indoor operation without GPS makes the actual route test material even when nominal range suffices.

**Assumptions** · Assume one full outbound and return pass, no detours and a guaranteed 1,500 m inspection range after reserve.

## Public evidence and simulated comparisons

### Round trip fits usable range

**Met** · Supported · matched

2026-12-10 · CSC indoor stockyard in digital transformation case · Reported stockyard length

735 m × 2 · `1470 ≤ 1500`

Double the reported length. If it exceeds the range, split the route and reassess.

[2002-joint](https://www.csc.com.tw/csc_e/ss/pst/pdf/2026Dec10.pdf) · CSC Group Joint Conference, 10 December 2026 · Slide 17, PDF p. 18, Digital Green Stockyard, operating challenges · 2026-12-10

SHA-256 `dd2a4c9717379df31c003003fb18a2e5c86dcc8d95d528c8c0a405a2e9608d6e`

## Simulated control evidence

**Unresolved** · Witnessed return run without GPS on the proposed build

Controls lead · Unknown · matched · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Obtain the signed trial log identifying the device, software build and full path.

## Limits

No finding on collision protection, real route geometry or workplace safety authorization.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2002-stockyard · tw-portfolio/1.0

`TW-00417fb78d7be2bb862e813ba93a232298bbf13d313525b84bfabe58502db47d`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `0fe0e9509a3b763e6f0a3bc420e7253dfc9767a93578c771664bc1f64086b727`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 新巡檢設備能涵蓋整座室內料場嗎？

**待複核** · 中國鋼鐵股份有限公司 · TWSE 2002 · 30414175

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 驗收單機往返方案
- **評估範圍內可行** · 僅續審路徑設計

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

中鋼揭露的 735 公尺室內料場，評估單一替換光達設備，排除集團其他料場。

假設工程驗收計畫要求控制主管簽核前比對路徑長度並證實室內定位能力。

以揭露長度計算直線往返里程。室內無 GPS 訊號，標示續航距離足夠仍須實測路徑。

**假設** · 假設完整往返一次、不繞道，扣除預留電量後保證可巡檢 1,500 公尺。

## 公開資料與模擬比較

### 往返距離在可用續航範圍內

**符合** · 支持 · matched

2026-12-10 · 中鋼數位轉型案例的室內料場 · Reported stockyard length

735 m × 2 · `1470 ≤ 1500`

將揭露長度加倍。若超過續航距離，須分段後重新評估。

[2002-joint](https://www.csc.com.tw/csc_e/ss/pst/pdf/2026Dec10.pdf) · CSC Group Joint Conference, 10 December 2026 · Slide 17, PDF p. 18, Digital Green Stockyard, operating challenges · 2026-12-10

SHA-256 `dd2a4c9717379df31c003003fb18a2e5c86dcc8d95d528c8c0a405a2e9608d6e`

## 模擬控制證據

**未釐清** · 擬用版本無 GPS 往返測試見證紀錄

控制主管 · 未知 · matched · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 取得載明設備、軟體版本及完整路徑的簽署試驗紀錄。

## 限制

尚未判定防撞、真實路徑幾何或作業安全許可。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2002-stockyard · tw-portfolio/1.0

`TW-00417fb78d7be2bb862e813ba93a232298bbf13d313525b84bfabe58502db47d`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `0fe0e9509a3b763e6f0a3bc420e7253dfc9767a93578c771664bc1f64086b727`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Can a new inspection unit cover the indoor stockyard?

**Ready within scope** · China Steel · TWSE 2002 · 30414175

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Accept one unit for the return route
- **Ready within scope** · Keep route design under review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

One replacement LiDAR unit for the 735 m stockyard described by CSC. Other group yards are excluded.

Fictional engineering acceptance plan. The controls lead must check path length and prove indoor localization before signing off.

Use the published length for a straight return trip. Indoor operation without GPS makes the actual route test material even when nominal range suffices.

**Assumptions** · Assume one full outbound and return pass, no detours and a guaranteed 1,500 m inspection range after reserve.

## Public evidence and simulated comparisons

### Round trip fits usable range

**Met** · Supported · matched

2026-12-10 · CSC indoor stockyard in digital transformation case · Reported stockyard length

735 m × 2 · `1470 ≤ 1500`

Double the reported length. If it exceeds the range, split the route and reassess.

[2002-joint](https://www.csc.com.tw/csc_e/ss/pst/pdf/2026Dec10.pdf) · CSC Group Joint Conference, 10 December 2026 · Slide 17, PDF p. 18, Digital Green Stockyard, operating challenges · 2026-12-10

SHA-256 `dd2a4c9717379df31c003003fb18a2e5c86dcc8d95d528c8c0a405a2e9608d6e`

## Simulated control evidence

**Met** · Witnessed return run without GPS on the proposed build

Controls lead · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Obtain the signed trial log identifying the device, software build and full path.

## Limits

No finding on collision protection, real route geometry or workplace safety authorization.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2002-stockyard · tw-portfolio/1.0

`TW-e7d57ba3eb2beddcc37aa5e1da673d4f497e0da470666f64d5058179e2b32160`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `52fbaf7bcc9fa562c4250b9f8d30f71385a22acd5a54151f50a4d4c8ce216e13`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 新巡檢設備能涵蓋整座室內料場嗎？

**評估範圍內可行** · 中國鋼鐵股份有限公司 · TWSE 2002 · 30414175

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 驗收單機往返方案
- **評估範圍內可行** · 僅續審路徑設計

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

中鋼揭露的 735 公尺室內料場，評估單一替換光達設備，排除集團其他料場。

假設工程驗收計畫要求控制主管簽核前比對路徑長度並證實室內定位能力。

以揭露長度計算直線往返里程。室內無 GPS 訊號，標示續航距離足夠仍須實測路徑。

**假設** · 假設完整往返一次、不繞道，扣除預留電量後保證可巡檢 1,500 公尺。

## 公開資料與模擬比較

### 往返距離在可用續航範圍內

**符合** · 支持 · matched

2026-12-10 · 中鋼數位轉型案例的室內料場 · Reported stockyard length

735 m × 2 · `1470 ≤ 1500`

將揭露長度加倍。若超過續航距離，須分段後重新評估。

[2002-joint](https://www.csc.com.tw/csc_e/ss/pst/pdf/2026Dec10.pdf) · CSC Group Joint Conference, 10 December 2026 · Slide 17, PDF p. 18, Digital Green Stockyard, operating challenges · 2026-12-10

SHA-256 `dd2a4c9717379df31c003003fb18a2e5c86dcc8d95d528c8c0a405a2e9608d6e`

## 模擬控制證據

**符合** · 擬用版本無 GPS 往返測試見證紀錄

控制主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 取得載明設備、軟體版本及完整路徑的簽署試驗紀錄。

## 限制

尚未判定防撞、真實路徑幾何或作業安全許可。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2002-stockyard · tw-portfolio/1.0

`TW-e7d57ba3eb2beddcc37aa5e1da673d4f497e0da470666f64d5058179e2b32160`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `52fbaf7bcc9fa562c4250b9f8d30f71385a22acd5a54151f50a4d4c8ce216e13`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Can a new inspection unit cover the indoor stockyard?

**Review required** · China Steel · TWSE 2002 · 30414175

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Accept one unit for the return route
- **Ready within scope** · Keep route design under review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

One replacement LiDAR unit for the 735 m stockyard described by CSC. Other group yards are excluded.

Fictional engineering acceptance plan. The controls lead must check path length and prove indoor localization before signing off.

Use the published length for a straight return trip. Indoor operation without GPS makes the actual route test material even when nominal range suffices.

**Assumptions** · Assume one full outbound and return pass, no detours and a guaranteed 1,500 m inspection range after reserve.

## Public evidence and simulated comparisons

### Round trip fits usable range

**Met** · Supported · matched

2026-12-10 · CSC indoor stockyard in digital transformation case · Reported stockyard length

735 m × 2 · `1470 ≤ 1500`

Double the reported length. If it exceeds the range, split the route and reassess.

[2002-joint](https://www.csc.com.tw/csc_e/ss/pst/pdf/2026Dec10.pdf) · CSC Group Joint Conference, 10 December 2026 · Slide 17, PDF p. 18, Digital Green Stockyard, operating challenges · 2026-12-10

SHA-256 `dd2a4c9717379df31c003003fb18a2e5c86dcc8d95d528c8c0a405a2e9608d6e`

## Simulated control evidence

**Unresolved** · Witnessed return run without GPS on the proposed build

Controls lead · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Obtain the signed trial log identifying the device, software build and full path.

## Limits

No finding on collision protection, real route geometry or workplace safety authorization.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2002-stockyard · tw-portfolio/1.0

`TW-aca6e5bf8fe3cd00590cd0a6fcf9a15204f4e1bbd140dc81427020566d42cfff`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `ba3a634117f463a836a44487abd454d7b363ac25b18ad2bf2ac266d60268e348`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 新巡檢設備能涵蓋整座室內料場嗎？

**待複核** · 中國鋼鐵股份有限公司 · TWSE 2002 · 30414175

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 驗收單機往返方案
- **評估範圍內可行** · 僅續審路徑設計

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

中鋼揭露的 735 公尺室內料場，評估單一替換光達設備，排除集團其他料場。

假設工程驗收計畫要求控制主管簽核前比對路徑長度並證實室內定位能力。

以揭露長度計算直線往返里程。室內無 GPS 訊號，標示續航距離足夠仍須實測路徑。

**假設** · 假設完整往返一次、不繞道，扣除預留電量後保證可巡檢 1,500 公尺。

## 公開資料與模擬比較

### 往返距離在可用續航範圍內

**符合** · 支持 · matched

2026-12-10 · 中鋼數位轉型案例的室內料場 · Reported stockyard length

735 m × 2 · `1470 ≤ 1500`

將揭露長度加倍。若超過續航距離，須分段後重新評估。

[2002-joint](https://www.csc.com.tw/csc_e/ss/pst/pdf/2026Dec10.pdf) · CSC Group Joint Conference, 10 December 2026 · Slide 17, PDF p. 18, Digital Green Stockyard, operating challenges · 2026-12-10

SHA-256 `dd2a4c9717379df31c003003fb18a2e5c86dcc8d95d528c8c0a405a2e9608d6e`

## 模擬控制證據

**未釐清** · 擬用版本無 GPS 往返測試見證紀錄

控制主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 取得載明設備、軟體版本及完整路徑的簽署試驗紀錄。

## 限制

尚未判定防撞、真實路徑幾何或作業安全許可。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2002-stockyard · tw-portfolio/1.0

`TW-aca6e5bf8fe3cd00590cd0a6fcf9a15204f4e1bbd140dc81427020566d42cfff`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `ba3a634117f463a836a44487abd454d7b363ac25b18ad2bf2ac266d60268e348`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
