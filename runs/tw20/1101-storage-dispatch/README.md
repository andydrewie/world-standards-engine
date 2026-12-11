# 1101-storage-dispatch

[Decision file](../../../cases/tw20/issuers/1101.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | blocked-under-assessed-rules | blocked |
| 2026-12-19 | conditional | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "1101-storage-dispatch", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Test a common 6 MWh dispatch profile at two plants?

**Blocked** · TCC Group Holdings · TWSE 1101 · 11913502

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Blocked** · Admit the shared 6 MWh profile to the offline test plan
- **Ready within scope** · Hold the shared profile and retain separate capacity worksheets

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

TCC Hoping and Suao plants, offline test of storage scheduling software. No connection to live controls, market bids or physical dispatch.

A fictional energy systems board requires each plant to support the full test independently and reserves 60% for emergency use. It also requires an approved offline test configuration.

The 2025 report explicitly dates both commissions to 2026 and describes backup power for kiln operations. MWh measures energy. Combining capacities or using an MW power rating would mask a local shortfall.

**Assumptions** · Each simulation requires three 2 MWh intervals. The 40% planning allowance is a hypothetical cap on nameplate energy before losses. Neither plant may borrow the other’s allocation.

## Public evidence and simulated comparisons

### Hoping retains 6 MWh after reserve

**Met** · Supported · matched

2026 commissioning · TCC Hoping plant, behind-the-meter storage commissioned · Hoping storage capacity

28.62 MWh × 0.4 · `11.448 ≥ 6`

If Hoping falls short, rescope its test. The national total cannot close a plant gap.

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 112, Integrating Solar and Energy Storage, first column, first of two capacities respectively · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

### Suao retains 6 MWh after reserve

**Unmet** · Adverse · matched

2026 commissioning · TCC Suao plant, behind-the-meter storage commissioned · Suao storage capacity

12.876 MWh × 0.4 · `5.1504 ≥ 6`

If Suao falls short, reduce the common profile or evaluate separate profiles before testing.

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 112, Integrating Solar and Energy Storage, first column, second of two capacities respectively · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

## Simulated control evidence

**Blocked** · The software release owner approves an isolated simulator configuration with separate plant identifiers and enforced reserve settings.

Storage software release owner · Adverse · matched · mandatory-constraint-unmet

Scenario change · none

If the record needs resolution · Record the simulator build and plant-specific reserve settings for review. Approval cannot enlarge either plant’s allowance.

## Limits

Usable energy, degradation, conversion losses, power limits and actual emergency requirements are unverified.

Unverified site, legal or professional requirements remain outside this review.

## Trace

1101-storage-dispatch · tw-portfolio/1.0

`TW-ed61ee1d77896be55f2f6045d2e50cf676417c1fb12aad6d242aa00e4b0f46e0`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `459c24ab1d787305a8f24e493ae666d17048b69d00b578ab9279282a087bac2f`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 兩廠可測試同一套 6 MWh 調度方案嗎？

**受阻** · 臺灣水泥股份有限公司 · TWSE 1101 · 11913502

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **受阻** · 將共用 6 MWh 方案納入離線測試計畫
- **評估範圍內可行** · 暫緩共用方案，保留各廠容量試算表

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

台泥和平與蘇澳廠，離線測試儲能排程軟體。排除連接現場控制系統、市場競價與實際調度。

假設能源系統小組要求各廠獨立支應完整測試，並預留 60% 作緊急使用。另須核准離線測試配置。

2025 年報告明載兩廠於 2026 年啟用系統，並說明水泥窯備援供電用途。MWh 是能量單位。合併兩廠容量或套用 MW 功率會掩蓋個別廠區的缺口。

**假設** · 每廠模擬三個時段，各需 2 MWh。假設可用上限為未扣損耗的標稱儲能量之 40%，兩廠不得互相挪用。

## 公開資料與模擬比較

### 和平廠預留後仍有 6 MWh

**符合** · 支持 · matched

2026 commissioning · 台泥和平廠，2026 年啟用的表後儲能系統 · Hoping storage capacity

28.62 MWh × 0.4 · `11.448 ≥ 6`

若和平廠不足，須調整其測試規模。全台合計容量無法補足單廠缺口。

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 112, Integrating Solar and Energy Storage, first column, first of two capacities respectively · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

### 蘇澳廠預留後仍有 6 MWh

**待補** · 不支持 · matched

2026 commissioning · 台泥蘇澳廠，2026 年啟用的表後儲能系統 · Suao storage capacity

12.876 MWh × 0.4 · `5.1504 ≥ 6`

若蘇澳廠不足，須縮小共用調度量或先分廠評估。

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 112, Integrating Solar and Energy Storage, first column, second of two capacities respectively · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

## 模擬控制證據

**受阻** · 軟體版本負責人核准隔離的模擬器配置，分列兩廠識別碼並強制套用預留設定。

儲能軟體版本負責人 · 不支持 · matched · mandatory-constraint-unmet

情境調整 · none

若證據尚待釐清 · 記錄模擬器版本及各廠預留設定並送審。核准無法提高任一廠的額度。

## 限制

可用能量、衰減、轉換損耗、功率限制與實際緊急需求均未驗證。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

1101-storage-dispatch · tw-portfolio/1.0

`TW-ed61ee1d77896be55f2f6045d2e50cf676417c1fb12aad6d242aa00e4b0f46e0`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `459c24ab1d787305a8f24e493ae666d17048b69d00b578ab9279282a087bac2f`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Test a common 6 MWh dispatch profile at two plants?

**Conditional** · TCC Group Holdings · TWSE 1101 · 11913502

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Conditional** · Admit the shared 6 MWh profile to the offline test plan
- **Ready within scope** · Hold the shared profile and retain separate capacity worksheets

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

TCC Hoping and Suao plants, offline test of storage scheduling software. No connection to live controls, market bids or physical dispatch.

A fictional energy systems board requires each plant to support the full test independently and reserves 60% for emergency use. It also requires an approved offline test configuration.

The 2025 report explicitly dates both commissions to 2026 and describes backup power for kiln operations. MWh measures energy. Combining capacities or using an MW power rating would mask a local shortfall.

**Assumptions** · Each simulation requires three 2 MWh intervals. The 40% planning allowance is a hypothetical cap on nameplate energy before losses. Neither plant may borrow the other’s allocation.

## Public evidence and simulated comparisons

### Hoping retains 6 MWh after reserve

**Met** · Supported · matched

2026 commissioning · TCC Hoping plant, behind-the-meter storage commissioned · Hoping storage capacity

28.62 MWh × 0.4 · `11.448 ≥ 6`

If Hoping falls short, rescope its test. The national total cannot close a plant gap.

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 112, Integrating Solar and Energy Storage, first column, first of two capacities respectively · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

### Suao retains 6 MWh after reserve

**Unmet** · Adverse · matched

2026 commissioning · TCC Suao plant, behind-the-meter storage commissioned · Suao storage capacity

12.876 MWh × 0.4 · `5.1504 ≥ 6`

If Suao falls short, reduce the common profile or evaluate separate profiles before testing.

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 112, Integrating Solar and Energy Storage, first column, second of two capacities respectively · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

## Simulated control evidence

**Met** · The software release owner approves an isolated simulator configuration with separate plant identifiers and enforced reserve settings.

Storage software release owner · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Record the simulator build and plant-specific reserve settings for review. Approval cannot enlarge either plant’s allowance.

## Limits

Usable energy, degradation, conversion losses, power limits and actual emergency requirements are unverified.

Unverified site, legal or professional requirements remain outside this review.

## Trace

1101-storage-dispatch · tw-portfolio/1.0

`TW-900ce96a8b0736ab4c43ff212c8672ef0cbfa3126cf1f65c1dbe73cf5e15b31b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `ef6cd03bddd5648d709b591c0b588f9d86128c57594d0f0d903dbf7c7e339803`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 兩廠可測試同一套 6 MWh 調度方案嗎？

**有條件可行** · 臺灣水泥股份有限公司 · TWSE 1101 · 11913502

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **有條件可行** · 將共用 6 MWh 方案納入離線測試計畫
- **評估範圍內可行** · 暫緩共用方案，保留各廠容量試算表

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

台泥和平與蘇澳廠，離線測試儲能排程軟體。排除連接現場控制系統、市場競價與實際調度。

假設能源系統小組要求各廠獨立支應完整測試，並預留 60% 作緊急使用。另須核准離線測試配置。

2025 年報告明載兩廠於 2026 年啟用系統，並說明水泥窯備援供電用途。MWh 是能量單位。合併兩廠容量或套用 MW 功率會掩蓋個別廠區的缺口。

**假設** · 每廠模擬三個時段，各需 2 MWh。假設可用上限為未扣損耗的標稱儲能量之 40%，兩廠不得互相挪用。

## 公開資料與模擬比較

### 和平廠預留後仍有 6 MWh

**符合** · 支持 · matched

2026 commissioning · 台泥和平廠，2026 年啟用的表後儲能系統 · Hoping storage capacity

28.62 MWh × 0.4 · `11.448 ≥ 6`

若和平廠不足，須調整其測試規模。全台合計容量無法補足單廠缺口。

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 112, Integrating Solar and Energy Storage, first column, first of two capacities respectively · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

### 蘇澳廠預留後仍有 6 MWh

**待補** · 不支持 · matched

2026 commissioning · 台泥蘇澳廠，2026 年啟用的表後儲能系統 · Suao storage capacity

12.876 MWh × 0.4 · `5.1504 ≥ 6`

若蘇澳廠不足，須縮小共用調度量或先分廠評估。

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 112, Integrating Solar and Energy Storage, first column, second of two capacities respectively · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

## 模擬控制證據

**符合** · 軟體版本負責人核准隔離的模擬器配置，分列兩廠識別碼並強制套用預留設定。

儲能軟體版本負責人 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 記錄模擬器版本及各廠預留設定並送審。核准無法提高任一廠的額度。

## 限制

可用能量、衰減、轉換損耗、功率限制與實際緊急需求均未驗證。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

1101-storage-dispatch · tw-portfolio/1.0

`TW-900ce96a8b0736ab4c43ff212c8672ef0cbfa3126cf1f65c1dbe73cf5e15b31b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `ef6cd03bddd5648d709b591c0b588f9d86128c57594d0f0d903dbf7c7e339803`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Test a common 6 MWh dispatch profile at two plants?

**Review required** · TCC Group Holdings · TWSE 1101 · 11913502

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Admit the shared 6 MWh profile to the offline test plan
- **Ready within scope** · Hold the shared profile and retain separate capacity worksheets

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

TCC Hoping and Suao plants, offline test of storage scheduling software. No connection to live controls, market bids or physical dispatch.

A fictional energy systems board requires each plant to support the full test independently and reserves 60% for emergency use. It also requires an approved offline test configuration.

The 2025 report explicitly dates both commissions to 2026 and describes backup power for kiln operations. MWh measures energy. Combining capacities or using an MW power rating would mask a local shortfall.

**Assumptions** · Each simulation requires three 2 MWh intervals. The 40% planning allowance is a hypothetical cap on nameplate energy before losses. Neither plant may borrow the other’s allocation.

## Public evidence and simulated comparisons

### Hoping retains 6 MWh after reserve

**Met** · Supported · matched

2026 commissioning · TCC Hoping plant, behind-the-meter storage commissioned · Hoping storage capacity

28.62 MWh × 0.4 · `11.448 ≥ 6`

If Hoping falls short, rescope its test. The national total cannot close a plant gap.

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 112, Integrating Solar and Energy Storage, first column, first of two capacities respectively · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

### Suao retains 6 MWh after reserve

**Unmet** · Adverse · matched

2026 commissioning · TCC Suao plant, behind-the-meter storage commissioned · Suao storage capacity

12.876 MWh × 0.4 · `5.1504 ≥ 6`

If Suao falls short, reduce the common profile or evaluate separate profiles before testing.

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 112, Integrating Solar and Energy Storage, first column, second of two capacities respectively · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

## Simulated control evidence

**Unresolved** · The software release owner approves an isolated simulator configuration with separate plant identifiers and enforced reserve settings.

Storage software release owner · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Record the simulator build and plant-specific reserve settings for review. Approval cannot enlarge either plant’s allowance.

## Limits

Usable energy, degradation, conversion losses, power limits and actual emergency requirements are unverified.

Unverified site, legal or professional requirements remain outside this review.

## Trace

1101-storage-dispatch · tw-portfolio/1.0

`TW-2606443b2431f1fddfea0113c5033648a7fe910099a4ac4cf8052ce9ae6bc87b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `2c54d90363e203da15311e31267b2a7a88b571b0b3655367da04809a3558ea0d`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 兩廠可測試同一套 6 MWh 調度方案嗎？

**待複核** · 臺灣水泥股份有限公司 · TWSE 1101 · 11913502

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 將共用 6 MWh 方案納入離線測試計畫
- **評估範圍內可行** · 暫緩共用方案，保留各廠容量試算表

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

台泥和平與蘇澳廠，離線測試儲能排程軟體。排除連接現場控制系統、市場競價與實際調度。

假設能源系統小組要求各廠獨立支應完整測試，並預留 60% 作緊急使用。另須核准離線測試配置。

2025 年報告明載兩廠於 2026 年啟用系統，並說明水泥窯備援供電用途。MWh 是能量單位。合併兩廠容量或套用 MW 功率會掩蓋個別廠區的缺口。

**假設** · 每廠模擬三個時段，各需 2 MWh。假設可用上限為未扣損耗的標稱儲能量之 40%，兩廠不得互相挪用。

## 公開資料與模擬比較

### 和平廠預留後仍有 6 MWh

**符合** · 支持 · matched

2026 commissioning · 台泥和平廠，2026 年啟用的表後儲能系統 · Hoping storage capacity

28.62 MWh × 0.4 · `11.448 ≥ 6`

若和平廠不足，須調整其測試規模。全台合計容量無法補足單廠缺口。

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 112, Integrating Solar and Energy Storage, first column, first of two capacities respectively · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

### 蘇澳廠預留後仍有 6 MWh

**待補** · 不支持 · matched

2026 commissioning · 台泥蘇澳廠，2026 年啟用的表後儲能系統 · Suao storage capacity

12.876 MWh × 0.4 · `5.1504 ≥ 6`

若蘇澳廠不足，須縮小共用調度量或先分廠評估。

[tcc-2025-sr-en](https://media.taiwancement.com/web_tcc/comm/pdf/Sustainability_Report/2025/EN/TCC%202025%20Sustainability%20Report.pdf) · TCC Group Holdings 2025 Sustainability Report, English, August 2026 edition, 2 November file · p. 112, Integrating Solar and Energy Storage, first column, second of two capacities respectively · 2026-12-12

SHA-256 `d7d38d9f6fedb3624e431ab61bcb575fd32773d4f0a0d89a6e876a39f2462b42`

## 模擬控制證據

**未釐清** · 軟體版本負責人核准隔離的模擬器配置，分列兩廠識別碼並強制套用預留設定。

儲能軟體版本負責人 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 記錄模擬器版本及各廠預留設定並送審。核准無法提高任一廠的額度。

## 限制

可用能量、衰減、轉換損耗、功率限制與實際緊急需求均未驗證。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

1101-storage-dispatch · tw-portfolio/1.0

`TW-2606443b2431f1fddfea0113c5033648a7fe910099a4ac4cf8052ce9ae6bc87b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `2c54d90363e203da15311e31267b2a7a88b571b0b3655367da04809a3558ea0d`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
