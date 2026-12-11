# 1101-daka-window

[Decision file](../../../cases/tw20/issuers/1101.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | review-required | unresolved |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "1101-daka-window", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Plan a ten-day Hualien waste window at DAKA?

**Review required** · TCC Group Holdings · TWSE 1101 · 11913502

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Enter the ten-day allocation in the draft DAKA schedule
- **Ready within scope** · Leave the dates unallocated pending a smaller plan

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

TCC’s DAKA center, a hypothetical ten-day allocation for local household waste. No new waste class, hauling contract, delivery or operating permit is approved.

A fictional intake planner reserves 10% of maximum daily capacity and limits any single window to 5% of the historical annual volume. A local allocation record is mandatory.

The published maximum limits daily planning. The DAKA row gives annual throughput. The four-plant total includes mainland plants and cannot establish capacity in Hualien.

**Assumptions** · Plan 180 tons per day for ten days within existing intake. Reserve daily headroom for fluctuations and limit one window to one twentieth of annual activity to spread allocations.

## Public evidence and simulated comparisons

### Daily limit after the reserve covers 180 tons

**Met** · Supported · matched

2025 report · DAKA Renewable Resource Recycling Center, Hualien household waste treatment ceiling · Daily maximum

200 tons/day × 0.9 · `180.0 ≥ 180`

A lower ceiling requires smaller daily loads even if the annual figure is large.

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 107, Household Waste Treatment, text spanning first and second columns, up to daily amount · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

### Five percent of annual throughput covers 1,800 tons

**Met** · Supported · matched

2025 · DAKA Renewable Resource Recycling Center, domestic waste treated · Domestic Waste Treatment Volume

42117 tons × 0.05 · `2105.85 ≥ 1800`

If the window is too large, shorten it or reduce daily loads. Past throughput gives no assurance of free slots.

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 107, 2025 Cement Kiln Co-processing Household Waste Status, TCC DAKA RRRC row · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

## Simulated control evidence

**Unresolved** · A reconciled county and plant schedule identifies ten receiving days, 180 tons each, within existing allocations and outside planned outages.

DAKA intake coordinator · Unknown · matched · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Match the dated county dispatch list to the plant outage calendar and existing bookings.

## Limits

Waste composition, actual downtime, permit conditions and emissions effects remain outside this exercise.

Unverified site, legal or professional requirements remain outside this review.

## Trace

1101-daka-window · tw-portfolio/1.0

`TW-aa95c8f9973be9caaa96d4df6f846b44b61f5e1e09d8922c8b8ab43b79e52221`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `4926b68b4a60a65e7637e6f7c5bc2c20a352b1ef605998643c4d10fbf1188988`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 在 DAKA 規畫十天花蓮家戶廢棄物處理時段嗎？

**待複核** · 臺灣水泥股份有限公司 · TWSE 1101 · 11913502

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 將十天調度案列入 DAKA 排程草案
- **評估範圍內可行** · 暫不安排日期，等待縮小規模的方案

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

台泥 DAKA 中心，假設為當地家戶廢棄物安排十天處理時段。排除核准新廢棄物類別、清運合約、進場或營運許可。

假設進料規畫人員保留每日最大處理量的 10%，單次時段上限為歷史年處理量的 5%。另須有地方調度紀錄。

公布的日上限用於每日規畫。DAKA 該列為年度實際處理量。四廠總量包含中國大陸廠區，無法證明花蓮處理能力。

**假設** · 假設於既有進料安排內連續十天每天處理 180 噸。每日預留應變空間，單次時段不超過年處理量的二十分之一，以分散調度。

## 公開資料與模擬比較

### 扣除預留量後每日仍可涵蓋 180 噸

**符合** · 支持 · matched

2025 report · 花蓮台泥 DAKA 再生資源利用中心，家戶廢棄物日處理量上限 · Daily maximum

200 tons/day × 0.9 · `180.0 ≥ 180`

即使年處理量很大，若日上限較低仍須縮小每日進料量。

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 107, Household Waste Treatment, text spanning first and second columns, up to daily amount · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

### 年處理量的 5% 足以涵蓋 1,800 噸

**符合** · 支持 · matched

2025 · 台泥 DAKA 再生資源利用中心，家戶廢棄物處理量 · Domestic Waste Treatment Volume

42117 tons × 0.05 · `2105.85 ≥ 1800`

若本次時段占比過大，須縮短天數或減少每日進料量。歷史處理量無法保證目前有空檔。

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 107, 2025 Cement Kiln Co-processing Household Waste Status, TCC DAKA RRRC row · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

## 模擬控制證據

**未釐清** · 縣府與廠方已核對調度表，確認十天各收 180 噸，均在既有配額內且避開計畫停機。

DAKA 進料調度主管 · 未知 · matched · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 核對縣府派運日期、廠方停機日曆與既有預約。

## 限制

本次未評估廢棄物成分、實際停機、許可條件與排放影響。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

1101-daka-window · tw-portfolio/1.0

`TW-aa95c8f9973be9caaa96d4df6f846b44b61f5e1e09d8922c8b8ab43b79e52221`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `4926b68b4a60a65e7637e6f7c5bc2c20a352b1ef605998643c4d10fbf1188988`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Plan a ten-day Hualien waste window at DAKA?

**Ready within scope** · TCC Group Holdings · TWSE 1101 · 11913502

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Enter the ten-day allocation in the draft DAKA schedule
- **Ready within scope** · Leave the dates unallocated pending a smaller plan

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

TCC’s DAKA center, a hypothetical ten-day allocation for local household waste. No new waste class, hauling contract, delivery or operating permit is approved.

A fictional intake planner reserves 10% of maximum daily capacity and limits any single window to 5% of the historical annual volume. A local allocation record is mandatory.

The published maximum limits daily planning. The DAKA row gives annual throughput. The four-plant total includes mainland plants and cannot establish capacity in Hualien.

**Assumptions** · Plan 180 tons per day for ten days within existing intake. Reserve daily headroom for fluctuations and limit one window to one twentieth of annual activity to spread allocations.

## Public evidence and simulated comparisons

### Daily limit after the reserve covers 180 tons

**Met** · Supported · matched

2025 report · DAKA Renewable Resource Recycling Center, Hualien household waste treatment ceiling · Daily maximum

200 tons/day × 0.9 · `180.0 ≥ 180`

A lower ceiling requires smaller daily loads even if the annual figure is large.

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 107, Household Waste Treatment, text spanning first and second columns, up to daily amount · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

### Five percent of annual throughput covers 1,800 tons

**Met** · Supported · matched

2025 · DAKA Renewable Resource Recycling Center, domestic waste treated · Domestic Waste Treatment Volume

42117 tons × 0.05 · `2105.85 ≥ 1800`

If the window is too large, shorten it or reduce daily loads. Past throughput gives no assurance of free slots.

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 107, 2025 Cement Kiln Co-processing Household Waste Status, TCC DAKA RRRC row · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

## Simulated control evidence

**Met** · A reconciled county and plant schedule identifies ten receiving days, 180 tons each, within existing allocations and outside planned outages.

DAKA intake coordinator · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Match the dated county dispatch list to the plant outage calendar and existing bookings.

## Limits

Waste composition, actual downtime, permit conditions and emissions effects remain outside this exercise.

Unverified site, legal or professional requirements remain outside this review.

## Trace

1101-daka-window · tw-portfolio/1.0

`TW-786adb4664bc3d0640a979768d7d60b63a32151bd2dcc7d03d42d8429df51392`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `521da39e4eee672be12b7b90f26e4da9eddbcece65b8ea8b2f3bbd86ec95adce`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 在 DAKA 規畫十天花蓮家戶廢棄物處理時段嗎？

**評估範圍內可行** · 臺灣水泥股份有限公司 · TWSE 1101 · 11913502

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 將十天調度案列入 DAKA 排程草案
- **評估範圍內可行** · 暫不安排日期，等待縮小規模的方案

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

台泥 DAKA 中心，假設為當地家戶廢棄物安排十天處理時段。排除核准新廢棄物類別、清運合約、進場或營運許可。

假設進料規畫人員保留每日最大處理量的 10%，單次時段上限為歷史年處理量的 5%。另須有地方調度紀錄。

公布的日上限用於每日規畫。DAKA 該列為年度實際處理量。四廠總量包含中國大陸廠區，無法證明花蓮處理能力。

**假設** · 假設於既有進料安排內連續十天每天處理 180 噸。每日預留應變空間，單次時段不超過年處理量的二十分之一，以分散調度。

## 公開資料與模擬比較

### 扣除預留量後每日仍可涵蓋 180 噸

**符合** · 支持 · matched

2025 report · 花蓮台泥 DAKA 再生資源利用中心，家戶廢棄物日處理量上限 · Daily maximum

200 tons/day × 0.9 · `180.0 ≥ 180`

即使年處理量很大，若日上限較低仍須縮小每日進料量。

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 107, Household Waste Treatment, text spanning first and second columns, up to daily amount · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

### 年處理量的 5% 足以涵蓋 1,800 噸

**符合** · 支持 · matched

2025 · 台泥 DAKA 再生資源利用中心，家戶廢棄物處理量 · Domestic Waste Treatment Volume

42117 tons × 0.05 · `2105.85 ≥ 1800`

若本次時段占比過大，須縮短天數或減少每日進料量。歷史處理量無法保證目前有空檔。

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 107, 2025 Cement Kiln Co-processing Household Waste Status, TCC DAKA RRRC row · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

## 模擬控制證據

**符合** · 縣府與廠方已核對調度表，確認十天各收 180 噸，均在既有配額內且避開計畫停機。

DAKA 進料調度主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 核對縣府派運日期、廠方停機日曆與既有預約。

## 限制

本次未評估廢棄物成分、實際停機、許可條件與排放影響。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

1101-daka-window · tw-portfolio/1.0

`TW-786adb4664bc3d0640a979768d7d60b63a32151bd2dcc7d03d42d8429df51392`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `521da39e4eee672be12b7b90f26e4da9eddbcece65b8ea8b2f3bbd86ec95adce`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Plan a ten-day Hualien waste window at DAKA?

**Review required** · TCC Group Holdings · TWSE 1101 · 11913502

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Enter the ten-day allocation in the draft DAKA schedule
- **Ready within scope** · Leave the dates unallocated pending a smaller plan

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

TCC’s DAKA center, a hypothetical ten-day allocation for local household waste. No new waste class, hauling contract, delivery or operating permit is approved.

A fictional intake planner reserves 10% of maximum daily capacity and limits any single window to 5% of the historical annual volume. A local allocation record is mandatory.

The published maximum limits daily planning. The DAKA row gives annual throughput. The four-plant total includes mainland plants and cannot establish capacity in Hualien.

**Assumptions** · Plan 180 tons per day for ten days within existing intake. Reserve daily headroom for fluctuations and limit one window to one twentieth of annual activity to spread allocations.

## Public evidence and simulated comparisons

### Daily limit after the reserve covers 180 tons

**Met** · Supported · matched

2025 report · DAKA Renewable Resource Recycling Center, Hualien household waste treatment ceiling · Daily maximum

200 tons/day × 0.9 · `180.0 ≥ 180`

A lower ceiling requires smaller daily loads even if the annual figure is large.

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 107, Household Waste Treatment, text spanning first and second columns, up to daily amount · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

### Five percent of annual throughput covers 1,800 tons

**Met** · Supported · matched

2025 · DAKA Renewable Resource Recycling Center, domestic waste treated · Domestic Waste Treatment Volume

42117 tons × 0.05 · `2105.85 ≥ 1800`

If the window is too large, shorten it or reduce daily loads. Past throughput gives no assurance of free slots.

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 107, 2025 Cement Kiln Co-processing Household Waste Status, TCC DAKA RRRC row · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

## Simulated control evidence

**Unresolved** · A reconciled county and plant schedule identifies ten receiving days, 180 tons each, within existing allocations and outside planned outages.

DAKA intake coordinator · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Match the dated county dispatch list to the plant outage calendar and existing bookings.

## Limits

Waste composition, actual downtime, permit conditions and emissions effects remain outside this exercise.

Unverified site, legal or professional requirements remain outside this review.

## Trace

1101-daka-window · tw-portfolio/1.0

`TW-430b8acc52535b62471fd4a87afbd9e4f97f007262470a1eb909d29075175505`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `4ba960bb34168464c65cffa53fe3b51ce46e35c1715d5924e4c9af64437f1d19`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 在 DAKA 規畫十天花蓮家戶廢棄物處理時段嗎？

**待複核** · 臺灣水泥股份有限公司 · TWSE 1101 · 11913502

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 將十天調度案列入 DAKA 排程草案
- **評估範圍內可行** · 暫不安排日期，等待縮小規模的方案

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

台泥 DAKA 中心，假設為當地家戶廢棄物安排十天處理時段。排除核准新廢棄物類別、清運合約、進場或營運許可。

假設進料規畫人員保留每日最大處理量的 10%，單次時段上限為歷史年處理量的 5%。另須有地方調度紀錄。

公布的日上限用於每日規畫。DAKA 該列為年度實際處理量。四廠總量包含中國大陸廠區，無法證明花蓮處理能力。

**假設** · 假設於既有進料安排內連續十天每天處理 180 噸。每日預留應變空間，單次時段不超過年處理量的二十分之一，以分散調度。

## 公開資料與模擬比較

### 扣除預留量後每日仍可涵蓋 180 噸

**符合** · 支持 · matched

2025 report · 花蓮台泥 DAKA 再生資源利用中心，家戶廢棄物日處理量上限 · Daily maximum

200 tons/day × 0.9 · `180.0 ≥ 180`

即使年處理量很大，若日上限較低仍須縮小每日進料量。

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 107, Household Waste Treatment, text spanning first and second columns, up to daily amount · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

### 年處理量的 5% 足以涵蓋 1,800 噸

**符合** · 支持 · matched

2025 · 台泥 DAKA 再生資源利用中心，家戶廢棄物處理量 · Domestic Waste Treatment Volume

42117 tons × 0.05 · `2105.85 ≥ 1800`

若本次時段占比過大，須縮短天數或減少每日進料量。歷史處理量無法保證目前有空檔。

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 107, 2025 Cement Kiln Co-processing Household Waste Status, TCC DAKA RRRC row · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

## 模擬控制證據

**未釐清** · 縣府與廠方已核對調度表，確認十天各收 180 噸，均在既有配額內且避開計畫停機。

DAKA 進料調度主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 核對縣府派運日期、廠方停機日曆與既有預約。

## 限制

本次未評估廢棄物成分、實際停機、許可條件與排放影響。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

1101-daka-window · tw-portfolio/1.0

`TW-430b8acc52535b62471fd4a87afbd9e4f97f007262470a1eb909d29075175505`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `4ba960bb34168464c65cffa53fe3b51ce46e35c1715d5924e4c9af64437f1d19`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
