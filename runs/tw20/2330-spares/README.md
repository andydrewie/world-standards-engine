# 2330-spares

[Decision file](../../../cases/tw20/issuers/2330.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | review-required | unresolved |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2330-spares", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Can a local spare enter the second-source shortlist?

**Review required** · TSMC · TWSE 2330 · 22099131

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Shortlist the proposed domestic seal
- **Ready within scope** · Defer nomination and compare existing seal drawings only

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

TSMC Taiwan procurement, a simulated replacement pump seal. Excludes overseas subsidiaries and indirect raw materials.

A fictional sourcing committee opens its local spares lane only after the prior annual mix meets its reference floor. The buyer must also substantiate origin.

The report separates spare parts from indirect materials. The published share describes the Taiwan portfolio. It cannot establish where a replacement seal was made.

**Assumptions** · The committee borrows the reported FY2025 target of 45% as its own minimum for a new shortlist. No quota or purchase order is assumed.

## Public evidence and simulated comparisons

### Taiwan spare parts sourcing reaches 45%

**Met** · Supported · matched

2025 · TSMC Taiwan spare parts sourcing · Taiwan local sourcing of spare parts

45.3 % × 1 · `45.3 ≥ 45`

If the mix falls short, reopen the sourcing plan before adding a local candidate.

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 71, Responsible Purchaser, Taiwan spare parts row, 2025 achievement · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

## Simulated control evidence

**Unresolved** · Reviewed lot-to-plant origin declaration for seal S7

Taiwan category buyer · Unknown · matched · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Obtain the maker’s lot declaration and reconcile its factory address to the proposed source.

## Limits

Tool compatibility, service life and commercial terms still need separate qualification.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2330-spares · tw-portfolio/1.0

`TW-8ad32d8b2051a7282ec0b6293b5eee3b2181ae023a63eef8331294926ace716a`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `fb8e9f6eb290cc91c4ce2fe7415152c106fd0e0ac87bac9f9202060b23fbdf43`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 在地備品可列入第二供應商候選名單嗎？

**待複核** · 台灣積體電路製造股份有限公司 · TWSE 2330 · 22099131

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 將擬採用的國產密封件列入初選
- **評估範圍內可行** · 暫緩提名，僅比對現有密封件圖面

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

台積公司臺灣採購的假設替換泵浦密封件，不含海外子公司或間接原料。

假設採購委員會在上期在地採購比率達基準後才開放在地備品管道，採購人員另須證明產地。

報告分列備品與間接原料。臺灣整體占比無法證明個別密封件的製造地。

**假設** · 委員會假設採用報告中的 2025 年目標 45% 作為新一輪初選下限，未假設採購配額或訂單。

## 公開資料與模擬比較

### 臺灣備品在地採購率達 45%

**符合** · 支持 · matched

2025 · 台積公司臺灣備品在地採購 · Taiwan local sourcing of spare parts

45.3 % × 1 · `45.3 ≥ 45`

占比不足時，先重審採購計畫再增列在地候選者。

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 71, Responsible Purchaser, Taiwan spare parts row, 2025 achievement · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

## 模擬控制證據

**未釐清** · 密封件 S7 批號與工廠對照的產地聲明已審核

臺灣備品採購主管 · 未知 · matched · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 索取製造商批次聲明，核對工廠地址與候選供應地。

## 限制

機台相容性、使用壽命及商務條件仍須另行確認。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2330-spares · tw-portfolio/1.0

`TW-8ad32d8b2051a7282ec0b6293b5eee3b2181ae023a63eef8331294926ace716a`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `fb8e9f6eb290cc91c4ce2fe7415152c106fd0e0ac87bac9f9202060b23fbdf43`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Can a local spare enter the second-source shortlist?

**Ready within scope** · TSMC · TWSE 2330 · 22099131

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Shortlist the proposed domestic seal
- **Ready within scope** · Defer nomination and compare existing seal drawings only

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

TSMC Taiwan procurement, a simulated replacement pump seal. Excludes overseas subsidiaries and indirect raw materials.

A fictional sourcing committee opens its local spares lane only after the prior annual mix meets its reference floor. The buyer must also substantiate origin.

The report separates spare parts from indirect materials. The published share describes the Taiwan portfolio. It cannot establish where a replacement seal was made.

**Assumptions** · The committee borrows the reported FY2025 target of 45% as its own minimum for a new shortlist. No quota or purchase order is assumed.

## Public evidence and simulated comparisons

### Taiwan spare parts sourcing reaches 45%

**Met** · Supported · matched

2025 · TSMC Taiwan spare parts sourcing · Taiwan local sourcing of spare parts

45.3 % × 1 · `45.3 ≥ 45`

If the mix falls short, reopen the sourcing plan before adding a local candidate.

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 71, Responsible Purchaser, Taiwan spare parts row, 2025 achievement · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

## Simulated control evidence

**Met** · Reviewed lot-to-plant origin declaration for seal S7

Taiwan category buyer · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Obtain the maker’s lot declaration and reconcile its factory address to the proposed source.

## Limits

Tool compatibility, service life and commercial terms still need separate qualification.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2330-spares · tw-portfolio/1.0

`TW-5531381b42432265801022d61fd9ff5f9db85378379ede43d5c0ee14048e6bde`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `47c8dd7535c8c99a39aa0d1490a53eb43d8f2d804da4c47ba90488048960330e`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 在地備品可列入第二供應商候選名單嗎？

**評估範圍內可行** · 台灣積體電路製造股份有限公司 · TWSE 2330 · 22099131

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 將擬採用的國產密封件列入初選
- **評估範圍內可行** · 暫緩提名，僅比對現有密封件圖面

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

台積公司臺灣採購的假設替換泵浦密封件，不含海外子公司或間接原料。

假設採購委員會在上期在地採購比率達基準後才開放在地備品管道，採購人員另須證明產地。

報告分列備品與間接原料。臺灣整體占比無法證明個別密封件的製造地。

**假設** · 委員會假設採用報告中的 2025 年目標 45% 作為新一輪初選下限，未假設採購配額或訂單。

## 公開資料與模擬比較

### 臺灣備品在地採購率達 45%

**符合** · 支持 · matched

2025 · 台積公司臺灣備品在地採購 · Taiwan local sourcing of spare parts

45.3 % × 1 · `45.3 ≥ 45`

占比不足時，先重審採購計畫再增列在地候選者。

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 71, Responsible Purchaser, Taiwan spare parts row, 2025 achievement · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

## 模擬控制證據

**符合** · 密封件 S7 批號與工廠對照的產地聲明已審核

臺灣備品採購主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 索取製造商批次聲明，核對工廠地址與候選供應地。

## 限制

機台相容性、使用壽命及商務條件仍須另行確認。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2330-spares · tw-portfolio/1.0

`TW-5531381b42432265801022d61fd9ff5f9db85378379ede43d5c0ee14048e6bde`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `47c8dd7535c8c99a39aa0d1490a53eb43d8f2d804da4c47ba90488048960330e`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Can a local spare enter the second-source shortlist?

**Review required** · TSMC · TWSE 2330 · 22099131

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Shortlist the proposed domestic seal
- **Ready within scope** · Defer nomination and compare existing seal drawings only

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

TSMC Taiwan procurement, a simulated replacement pump seal. Excludes overseas subsidiaries and indirect raw materials.

A fictional sourcing committee opens its local spares lane only after the prior annual mix meets its reference floor. The buyer must also substantiate origin.

The report separates spare parts from indirect materials. The published share describes the Taiwan portfolio. It cannot establish where a replacement seal was made.

**Assumptions** · The committee borrows the reported FY2025 target of 45% as its own minimum for a new shortlist. No quota or purchase order is assumed.

## Public evidence and simulated comparisons

### Taiwan spare parts sourcing reaches 45%

**Met** · Supported · matched

2025 · TSMC Taiwan spare parts sourcing · Taiwan local sourcing of spare parts

45.3 % × 1 · `45.3 ≥ 45`

If the mix falls short, reopen the sourcing plan before adding a local candidate.

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 71, Responsible Purchaser, Taiwan spare parts row, 2025 achievement · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

## Simulated control evidence

**Unresolved** · Reviewed lot-to-plant origin declaration for seal S7

Taiwan category buyer · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Obtain the maker’s lot declaration and reconcile its factory address to the proposed source.

## Limits

Tool compatibility, service life and commercial terms still need separate qualification.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2330-spares · tw-portfolio/1.0

`TW-485c433bd09594e1480419b292c136f0263125820c180b7c06e93306381904b5`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `4862de1918fdc8f9590eb5ea955b1c04964f72e08bf3874c57c2bf1acdc4f20d`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 在地備品可列入第二供應商候選名單嗎？

**待複核** · 台灣積體電路製造股份有限公司 · TWSE 2330 · 22099131

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 將擬採用的國產密封件列入初選
- **評估範圍內可行** · 暫緩提名，僅比對現有密封件圖面

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

台積公司臺灣採購的假設替換泵浦密封件，不含海外子公司或間接原料。

假設採購委員會在上期在地採購比率達基準後才開放在地備品管道，採購人員另須證明產地。

報告分列備品與間接原料。臺灣整體占比無法證明個別密封件的製造地。

**假設** · 委員會假設採用報告中的 2025 年目標 45% 作為新一輪初選下限，未假設採購配額或訂單。

## 公開資料與模擬比較

### 臺灣備品在地採購率達 45%

**符合** · 支持 · matched

2025 · 台積公司臺灣備品在地採購 · Taiwan local sourcing of spare parts

45.3 % × 1 · `45.3 ≥ 45`

占比不足時，先重審採購計畫再增列在地候選者。

[tsmc-sustainability-fy2025-en](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · FY2025 English sustainability report · p. 71, Responsible Purchaser, Taiwan spare parts row, 2025 achievement · 2026-12-11

SHA-256 `98a4f939d0a437d4253e81713bd7590f1487b8ce40af4847e0b72bb676716783`

## 模擬控制證據

**未釐清** · 密封件 S7 批號與工廠對照的產地聲明已審核

臺灣備品採購主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 索取製造商批次聲明，核對工廠地址與候選供應地。

## 限制

機台相容性、使用壽命及商務條件仍須另行確認。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2330-spares · tw-portfolio/1.0

`TW-485c433bd09594e1480419b292c136f0263125820c180b7c06e93306381904b5`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `4862de1918fdc8f9590eb5ea955b1c04964f72e08bf3874c57c2bf1acdc4f20d`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
