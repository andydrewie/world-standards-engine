# 2382-energy

[Decision file](../../../cases/tw20/issuers/2382.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | review-required | unresolved |
| 2026-12-19 | conditional | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2382-energy", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Can a 58% renewables claim cover all energy?

**Review required** · Quanta · TWSE 2382 · 22822281

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Extend the claim to all energy
- **Ready within scope** · Withhold the claim and draft separate percentages

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

A hypothetical buyer questionnaire for Quanta’s reported main manufacturing sites in 2025. Excludes a single server, plant and the full consolidation perimeter.

Fictional disclosure policy. The reporting lead may extend an electricity claim only when both published denominators meet the buyer’s floor and the site lists reconcile.

The issuer reports 58.43% for electricity. TWSE shows 56.11% for all energy including fuels. Matching site lists cannot fix the lower all-energy share.

**Assumptions** · Assume a buyer asks for at least 58% under both definitions without rounding up. This is a simulated condition, separate from company targets.

## Public evidence and simulated comparisons

### Electricity clears the 58% floor

**Met** · Supported · matched

2025 · Quanta main manufacturing sites, electricity denominator · 再生能源使用率（電力）

58.43 percent × 1 · `58.43 ≥ 58`

Check the electricity premise first. It cannot settle the all-energy question.

[2382-esg](https://www.quantatw.com/Quanta/chinese/esg/ESG2025/Quanta_ESG_CN_2025.pdf) · 廣達電腦 2025 年永續報告書, Traditional Chinese · Printed pp. 89–90, PDF pp. 90–91, energy table, 2025 percentage and notes 1 and 4 · 2026-12-12

SHA-256 `ad66eb53587366a534eb4ac39c91821363658e3899af857998f8916f9ac820e7`

### All energy reaches 58%

**Unmet** · Adverse · matched

2025 · reported · 使用率(再生能源/總能源)

56.1100 percent × 1 · `56.1100 ≥ 58`

If the total energy share is short, keep the two statements separate even with a signed reconciliation.

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2382 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## Simulated control evidence

**Unresolved** · Signed mapping aligns both disclosed site lists with the customer’s requested facilities

Sustainability reporting lead · Unknown · matched · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Resolve site naming differences and obtain a signed crosswalk. Revise any unsupported all-energy wording separately.

## Limits

No assurance opinion, certificate allocation to individual servers or environmental marketing clearance is assessed.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2382-energy · tw-portfolio/1.0

`TW-ed7b856c8210c3bf586e65a3d32643c633874a8c3ec4bc5e2f45a8510bffa099`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `f4a69178e0e67088e29f83691f11360cfb92de531ac09a5f43c679af2ba107a0`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 58% 再生能源主張能涵蓋所有能源嗎？

**待複核** · 廣達電腦股份有限公司 · TWSE 2382 · 22822281

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 主張擴至所有能源
- **評估範圍內可行** · 暫不主張，分列兩種比率供審

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設客戶問卷涵蓋廣達 2025 年揭露的主要製造廠區，排除單台伺服器、單一廠區與完整合併範圍。

假設揭露政策要求兩種分母各自達到客戶門檻，且廠區清冊相符，申報主管才能擴大用電主張。

公司揭露再生電力占 58.43%，證交所資料顯示含燃料的全部能源占比為 56.11%。即使廠區清冊吻合也不能補足差距。

**假設** · 假設客戶要求兩項比率皆達 58%，不得進位。此為模擬條件，與公司目標分開。

## 公開資料與模擬比較

### 再生電力占比達 58%

**符合** · 支持 · matched

2025 · 廣達主要製造廠區，以總用電量為分母 · 再生能源使用率（電力）

58.43 percent × 1 · `58.43 ≥ 58`

先檢查用電前提，仍須另核所有能源占比。

[2382-esg](https://www.quantatw.com/Quanta/chinese/esg/ESG2025/Quanta_ESG_CN_2025.pdf) · 廣達電腦 2025 年永續報告書, Traditional Chinese · Printed pp. 89–90, PDF pp. 90–91, energy table, 2025 percentage and notes 1 and 4 · 2026-12-12

SHA-256 `ad66eb53587366a534eb4ac39c91821363658e3899af857998f8916f9ac820e7`

### 所有能源口徑達 58%

**待補** · 不支持 · matched

2025 · 能源使用消耗量僅涵蓋集團主要製造廠區：廣達電腦股份有限公司臺灣總部（QRDC, Quanta Research & Development Complex）、台灣製造城（QTMC, Quanta Taiwan Manufacturing City）、上海製造城（QSMC, Quanta Shanghai Manufacturing City）、重慶製造城（QCMC, Quanta Chongqing Manufacturing City）、泰國廠（QMB, QMB Co., Ltd）、越南廠（QMH, QMH Computer Co., Ltd.）、美國田納西廠（QMN, Quanta Manufacturing Nashville）、美國加州廠（QMF, Quanta Manufacturing Fremont）、德國廠（QCG, QCG Computer GmbH）及墨西哥廠（QMMC, Quanta Mexico Manufacturing Center）等據點 · 使用率(再生能源/總能源)

56.1100 percent × 1 · `56.1100 ≥ 58`

若整體能源比率不足，即使核對已簽署也須分列。

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2382 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## 模擬控制證據

**未釐清** · 已簽署對照表確認兩份廠區清冊皆與客戶指定範圍一致

永續申報主管 · 未知 · matched · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 釐清廠區名稱差異並取得簽署的對照表。另行修正依據不足的整體能源敘述。

## 限制

未評估確信意見、個別伺服器憑證分攤或環境行銷核准。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2382-energy · tw-portfolio/1.0

`TW-ed7b856c8210c3bf586e65a3d32643c633874a8c3ec4bc5e2f45a8510bffa099`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `f4a69178e0e67088e29f83691f11360cfb92de531ac09a5f43c679af2ba107a0`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Can a 58% renewables claim cover all energy?

**Conditional** · Quanta · TWSE 2382 · 22822281

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Conditional** · Extend the claim to all energy
- **Ready within scope** · Withhold the claim and draft separate percentages

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

A hypothetical buyer questionnaire for Quanta’s reported main manufacturing sites in 2025. Excludes a single server, plant and the full consolidation perimeter.

Fictional disclosure policy. The reporting lead may extend an electricity claim only when both published denominators meet the buyer’s floor and the site lists reconcile.

The issuer reports 58.43% for electricity. TWSE shows 56.11% for all energy including fuels. Matching site lists cannot fix the lower all-energy share.

**Assumptions** · Assume a buyer asks for at least 58% under both definitions without rounding up. This is a simulated condition, separate from company targets.

## Public evidence and simulated comparisons

### Electricity clears the 58% floor

**Met** · Supported · matched

2025 · Quanta main manufacturing sites, electricity denominator · 再生能源使用率（電力）

58.43 percent × 1 · `58.43 ≥ 58`

Check the electricity premise first. It cannot settle the all-energy question.

[2382-esg](https://www.quantatw.com/Quanta/chinese/esg/ESG2025/Quanta_ESG_CN_2025.pdf) · 廣達電腦 2025 年永續報告書, Traditional Chinese · Printed pp. 89–90, PDF pp. 90–91, energy table, 2025 percentage and notes 1 and 4 · 2026-12-12

SHA-256 `ad66eb53587366a534eb4ac39c91821363658e3899af857998f8916f9ac820e7`

### All energy reaches 58%

**Unmet** · Adverse · matched

2025 · reported · 使用率(再生能源/總能源)

56.1100 percent × 1 · `56.1100 ≥ 58`

If the total energy share is short, keep the two statements separate even with a signed reconciliation.

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2382 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## Simulated control evidence

**Met** · Signed mapping aligns both disclosed site lists with the customer’s requested facilities

Sustainability reporting lead · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Resolve site naming differences and obtain a signed crosswalk. Revise any unsupported all-energy wording separately.

## Limits

No assurance opinion, certificate allocation to individual servers or environmental marketing clearance is assessed.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2382-energy · tw-portfolio/1.0

`TW-1b3293a1466c7351cc567f5792335a44fce86629be193967ea6df9f4f66d6ca2`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `2c59ae9ac710b959e0ea3a5c11992f0ff3247d58b187e3c2e72bbf8396cc5c34`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 58% 再生能源主張能涵蓋所有能源嗎？

**有條件可行** · 廣達電腦股份有限公司 · TWSE 2382 · 22822281

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **有條件可行** · 主張擴至所有能源
- **評估範圍內可行** · 暫不主張，分列兩種比率供審

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設客戶問卷涵蓋廣達 2025 年揭露的主要製造廠區，排除單台伺服器、單一廠區與完整合併範圍。

假設揭露政策要求兩種分母各自達到客戶門檻，且廠區清冊相符，申報主管才能擴大用電主張。

公司揭露再生電力占 58.43%，證交所資料顯示含燃料的全部能源占比為 56.11%。即使廠區清冊吻合也不能補足差距。

**假設** · 假設客戶要求兩項比率皆達 58%，不得進位。此為模擬條件，與公司目標分開。

## 公開資料與模擬比較

### 再生電力占比達 58%

**符合** · 支持 · matched

2025 · 廣達主要製造廠區，以總用電量為分母 · 再生能源使用率（電力）

58.43 percent × 1 · `58.43 ≥ 58`

先檢查用電前提，仍須另核所有能源占比。

[2382-esg](https://www.quantatw.com/Quanta/chinese/esg/ESG2025/Quanta_ESG_CN_2025.pdf) · 廣達電腦 2025 年永續報告書, Traditional Chinese · Printed pp. 89–90, PDF pp. 90–91, energy table, 2025 percentage and notes 1 and 4 · 2026-12-12

SHA-256 `ad66eb53587366a534eb4ac39c91821363658e3899af857998f8916f9ac820e7`

### 所有能源口徑達 58%

**待補** · 不支持 · matched

2025 · 能源使用消耗量僅涵蓋集團主要製造廠區：廣達電腦股份有限公司臺灣總部（QRDC, Quanta Research & Development Complex）、台灣製造城（QTMC, Quanta Taiwan Manufacturing City）、上海製造城（QSMC, Quanta Shanghai Manufacturing City）、重慶製造城（QCMC, Quanta Chongqing Manufacturing City）、泰國廠（QMB, QMB Co., Ltd）、越南廠（QMH, QMH Computer Co., Ltd.）、美國田納西廠（QMN, Quanta Manufacturing Nashville）、美國加州廠（QMF, Quanta Manufacturing Fremont）、德國廠（QCG, QCG Computer GmbH）及墨西哥廠（QMMC, Quanta Mexico Manufacturing Center）等據點 · 使用率(再生能源/總能源)

56.1100 percent × 1 · `56.1100 ≥ 58`

若整體能源比率不足，即使核對已簽署也須分列。

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2382 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## 模擬控制證據

**符合** · 已簽署對照表確認兩份廠區清冊皆與客戶指定範圍一致

永續申報主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 釐清廠區名稱差異並取得簽署的對照表。另行修正依據不足的整體能源敘述。

## 限制

未評估確信意見、個別伺服器憑證分攤或環境行銷核准。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2382-energy · tw-portfolio/1.0

`TW-1b3293a1466c7351cc567f5792335a44fce86629be193967ea6df9f4f66d6ca2`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `2c59ae9ac710b959e0ea3a5c11992f0ff3247d58b187e3c2e72bbf8396cc5c34`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Can a 58% renewables claim cover all energy?

**Review required** · Quanta · TWSE 2382 · 22822281

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Extend the claim to all energy
- **Ready within scope** · Withhold the claim and draft separate percentages

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

A hypothetical buyer questionnaire for Quanta’s reported main manufacturing sites in 2025. Excludes a single server, plant and the full consolidation perimeter.

Fictional disclosure policy. The reporting lead may extend an electricity claim only when both published denominators meet the buyer’s floor and the site lists reconcile.

The issuer reports 58.43% for electricity. TWSE shows 56.11% for all energy including fuels. Matching site lists cannot fix the lower all-energy share.

**Assumptions** · Assume a buyer asks for at least 58% under both definitions without rounding up. This is a simulated condition, separate from company targets.

## Public evidence and simulated comparisons

### Electricity clears the 58% floor

**Met** · Supported · matched

2025 · Quanta main manufacturing sites, electricity denominator · 再生能源使用率（電力）

58.43 percent × 1 · `58.43 ≥ 58`

Check the electricity premise first. It cannot settle the all-energy question.

[2382-esg](https://www.quantatw.com/Quanta/chinese/esg/ESG2025/Quanta_ESG_CN_2025.pdf) · 廣達電腦 2025 年永續報告書, Traditional Chinese · Printed pp. 89–90, PDF pp. 90–91, energy table, 2025 percentage and notes 1 and 4 · 2026-12-12

SHA-256 `ad66eb53587366a534eb4ac39c91821363658e3899af857998f8916f9ac820e7`

### All energy reaches 58%

**Unmet** · Adverse · matched

2025 · reported · 使用率(再生能源/總能源)

56.1100 percent × 1 · `56.1100 ≥ 58`

If the total energy share is short, keep the two statements separate even with a signed reconciliation.

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2382 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## Simulated control evidence

**Unresolved** · Signed mapping aligns both disclosed site lists with the customer’s requested facilities

Sustainability reporting lead · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Resolve site naming differences and obtain a signed crosswalk. Revise any unsupported all-energy wording separately.

## Limits

No assurance opinion, certificate allocation to individual servers or environmental marketing clearance is assessed.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2382-energy · tw-portfolio/1.0

`TW-63cc452953b169fb901af23297240b87992cef8e6e53f2257ed0467d3eb1332b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `3cc70c402a73d7ac3eea955a1194c044bc870ed92756d38cfedf2ef657d43436`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 58% 再生能源主張能涵蓋所有能源嗎？

**待複核** · 廣達電腦股份有限公司 · TWSE 2382 · 22822281

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 主張擴至所有能源
- **評估範圍內可行** · 暫不主張，分列兩種比率供審

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設客戶問卷涵蓋廣達 2025 年揭露的主要製造廠區，排除單台伺服器、單一廠區與完整合併範圍。

假設揭露政策要求兩種分母各自達到客戶門檻，且廠區清冊相符，申報主管才能擴大用電主張。

公司揭露再生電力占 58.43%，證交所資料顯示含燃料的全部能源占比為 56.11%。即使廠區清冊吻合也不能補足差距。

**假設** · 假設客戶要求兩項比率皆達 58%，不得進位。此為模擬條件，與公司目標分開。

## 公開資料與模擬比較

### 再生電力占比達 58%

**符合** · 支持 · matched

2025 · 廣達主要製造廠區，以總用電量為分母 · 再生能源使用率（電力）

58.43 percent × 1 · `58.43 ≥ 58`

先檢查用電前提，仍須另核所有能源占比。

[2382-esg](https://www.quantatw.com/Quanta/chinese/esg/ESG2025/Quanta_ESG_CN_2025.pdf) · 廣達電腦 2025 年永續報告書, Traditional Chinese · Printed pp. 89–90, PDF pp. 90–91, energy table, 2025 percentage and notes 1 and 4 · 2026-12-12

SHA-256 `ad66eb53587366a534eb4ac39c91821363658e3899af857998f8916f9ac820e7`

### 所有能源口徑達 58%

**待補** · 不支持 · matched

2025 · 能源使用消耗量僅涵蓋集團主要製造廠區：廣達電腦股份有限公司臺灣總部（QRDC, Quanta Research & Development Complex）、台灣製造城（QTMC, Quanta Taiwan Manufacturing City）、上海製造城（QSMC, Quanta Shanghai Manufacturing City）、重慶製造城（QCMC, Quanta Chongqing Manufacturing City）、泰國廠（QMB, QMB Co., Ltd）、越南廠（QMH, QMH Computer Co., Ltd.）、美國田納西廠（QMN, Quanta Manufacturing Nashville）、美國加州廠（QMF, Quanta Manufacturing Fremont）、德國廠（QCG, QCG Computer GmbH）及墨西哥廠（QMMC, Quanta Mexico Manufacturing Center）等據點 · 使用率(再生能源/總能源)

56.1100 percent × 1 · `56.1100 ≥ 58`

若整體能源比率不足，即使核對已簽署也須分列。

[t187ap46_L_2](https://openapi.twse.com.tw/v1/opendata/t187ap46_L_2) · 6b1c6bb2-38ceb · 2382 / 使用率(再生能源/總能源) · 2026-12-12

SHA-256 `e223edf51b54dece54d67cf2a06ba6bdcff4cbf1a47f48096058794b8e4efc72`

## 模擬控制證據

**未釐清** · 已簽署對照表確認兩份廠區清冊皆與客戶指定範圍一致

永續申報主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 釐清廠區名稱差異並取得簽署的對照表。另行修正依據不足的整體能源敘述。

## 限制

未評估確信意見、個別伺服器憑證分攤或環境行銷核准。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2382-energy · tw-portfolio/1.0

`TW-63cc452953b169fb901af23297240b87992cef8e6e53f2257ed0467d3eb1332b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `3cc70c402a73d7ac3eea955a1194c044bc870ed92756d38cfedf2ef657d43436`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
