# 2891-outsourcing-drill

[Decision file](../../../cases/tw20/issuers/2891.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | review-required | unresolved |
| 2026-12-19 | blocked-under-assessed-rules | blocked |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2891-outsourcing-drill", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Use one vendor sandbox for a group recovery exercise?

**Review required** · CTBC Financial Holding · TWSE 2891 · 80333992

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Schedule the vendor recovery exercise using generated records
- **Ready within scope** · Defer the vendor session and retain a paper roster only

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

CTBC Financial Holding, a simulated recovery exercise for the nine named subsidiaries. The parent observes. No customer records, production access or actual cross-border transfer.

A fictional outsourcing committee requires isolated exercise spaces. If the group spans more markets than its domestic exercise covers, the vendor must document geographic restrictions.

The public group profile lists subsidiaries and geographic reach. Neither figure specifies which entity processes particular data, where it is stored or who may access it.

**Assumptions** · Assume 20 isolated workspaces, with separate source and restore workspaces for each subsidiary. The exercise covers Taiwan alone and uses generated samples.

## Public evidence and simulated comparisons

### Two workspaces per subsidiary fit the pool

**Met** · Supported · matched

2026-12-12 snapshot · CTBC holding company, named subsidiaries in profile · Named subsidiaries

9 subsidiaries × 2 · `18 ≤ 20`

If the required space exceeds the pool, split the exercise into cohorts.

[ctbc-group-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/about-intro/about-intro.html) · CTBC Financial Holding group profile, zh-TW, observed 12 Dec 2026 Taiwan · Group profile, first paragraph after formation date, subsidiary list · 2026-12-12

SHA-256 `4b758421e8778f0e667d4496e5de8f27ea36a868fae1ca7bd900bc3d981a0ce9`

### Group footprint extends beyond the exercise

**Control trigger** · Supported · matched

2026-12-12 snapshot · CTBC financial group footprint in profile · Markets served

14 countries and regions × 1 · `14 > 1`

A wider service footprint calls for an explicit domestic boundary in the vendor plan.

[ctbc-group-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/about-intro/about-intro.html) · CTBC Financial Holding group profile, zh-TW, observed 12 Dec 2026 Taiwan · Group profile, group geography paragraph, first sentence · 2026-12-12

SHA-256 `4b758421e8778f0e667d4496e5de8f27ea36a868fae1ca7bd900bc3d981a0ce9`

## Simulated control evidence

**Unresolved** · The approved vendor plan limits the test to Taiwan, separates the nine tenants and records deletion of restored samples at close as a required step.

Group outsourcing risk manager · Unknown · matched · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Obtain the vendor’s tenant and location schedule, agree the deletion record and submit the revised plan for approval.

## Limits

The profile is an undated snapshot. Actual processing locations, regulatory review and achievable recovery times remain unknown.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2891-outsourcing-drill · tw-portfolio/1.0

`TW-42ff886dc4a3fb20735b24648bf556ad6be0e201439aa1dbebe6c866f0424b46`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `d6589f0c695b2301d35790d30846f4fda62d0fafd7641c0acd32761e97270fd5`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 集團復原演練可共用一家廠商的測試環境嗎？

**待複核** · 中國信託金融控股股份有限公司 · TWSE 2891 · 80333992

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 以模擬紀錄排定委外復原演練
- **評估範圍內可行** · 暫緩委外演練，僅保留紙上演練名冊

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

中信金控，為簡介所列九家子公司規畫模擬復原演練。母公司旁觀。排除客戶紀錄、正式環境存取與實際跨境傳輸。

假設委外委員會要求隔離演練空間。若集團市場數超出國內演練範圍，廠商須記錄地域限制。

公開簡介列出子公司及集團市場範圍，無法據以判定特定資料的處理實體、儲存地點與存取權限。

**假設** · 假設有二十個隔離工作區，每家子公司的來源與還原各占一區。演練限於台灣，採用模擬樣本。

## 公開資料與模擬比較

### 每家子公司各兩個工作區可容納於現有額度

**符合** · 支持 · matched

2026-12-12 snapshot · 中信金控簡介中列名的子公司 · Named subsidiaries

9 subsidiaries × 2 · `18 ≤ 20`

若所需空間超過額度，須將演練分批辦理。

[ctbc-group-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/about-intro/about-intro.html) · CTBC Financial Holding group profile, zh-TW, observed 12 Dec 2026 Taiwan · Group profile, first paragraph after formation date, subsidiary list · 2026-12-12

SHA-256 `4b758421e8778f0e667d4496e5de8f27ea36a868fae1ca7bd900bc3d981a0ce9`

### 集團市場範圍超出演練區域

**控制啟動條件** · 支持 · matched

2026-12-12 snapshot · 中信金控簡介所列集團金融業務版圖 · Markets served

14 countries and regions × 1 · `14 > 1`

服務範圍較廣，委外計畫須明列國內演練邊界。

[ctbc-group-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/about-intro/about-intro.html) · CTBC Financial Holding group profile, zh-TW, observed 12 Dec 2026 Taiwan · Group profile, group geography paragraph, first sentence · 2026-12-12

SHA-256 `4b758421e8778f0e667d4496e5de8f27ea36a868fae1ca7bd900bc3d981a0ce9`

## 模擬控制證據

**未釐清** · 核准的委外計畫限於台灣，隔離九個租戶，並規定結束時須記錄還原樣本的刪除情形。

集團委外風險主管 · 未知 · matched · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 取得廠商租戶與地點清冊，議定刪除紀錄格式，再送審修訂計畫。

## 限制

簡介未註明統計日期。實際處理地點、監理審查及可達成的復原時間仍未知。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2891-outsourcing-drill · tw-portfolio/1.0

`TW-42ff886dc4a3fb20735b24648bf556ad6be0e201439aa1dbebe6c866f0424b46`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `d6589f0c695b2301d35790d30846f4fda62d0fafd7641c0acd32761e97270fd5`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Use one vendor sandbox for a group recovery exercise?

**Blocked** · CTBC Financial Holding · TWSE 2891 · 80333992

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Blocked** · Schedule the vendor recovery exercise using generated records
- **Ready within scope** · Defer the vendor session and retain a paper roster only

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

CTBC Financial Holding, a simulated recovery exercise for the nine named subsidiaries. The parent observes. No customer records, production access or actual cross-border transfer.

A fictional outsourcing committee requires isolated exercise spaces. If the group spans more markets than its domestic exercise covers, the vendor must document geographic restrictions.

The public group profile lists subsidiaries and geographic reach. Neither figure specifies which entity processes particular data, where it is stored or who may access it.

**Assumptions** · Assume 20 isolated workspaces, with separate source and restore workspaces for each subsidiary. The exercise covers Taiwan alone and uses generated samples.

## Public evidence and simulated comparisons

### Two workspaces per subsidiary fit the pool

**Met** · Supported · matched

2026-12-12 snapshot · CTBC holding company, named subsidiaries in profile · Named subsidiaries

9 subsidiaries × 2 · `18 ≤ 20`

If the required space exceeds the pool, split the exercise into cohorts.

[ctbc-group-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/about-intro/about-intro.html) · CTBC Financial Holding group profile, zh-TW, observed 12 Dec 2026 Taiwan · Group profile, first paragraph after formation date, subsidiary list · 2026-12-12

SHA-256 `4b758421e8778f0e667d4496e5de8f27ea36a868fae1ca7bd900bc3d981a0ce9`

### Group footprint extends beyond the exercise

**Control trigger** · Supported · matched

2026-12-12 snapshot · CTBC financial group footprint in profile · Markets served

14 countries and regions × 1 · `14 > 1`

A wider service footprint calls for an explicit domestic boundary in the vendor plan.

[ctbc-group-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/about-intro/about-intro.html) · CTBC Financial Holding group profile, zh-TW, observed 12 Dec 2026 Taiwan · Group profile, group geography paragraph, first sentence · 2026-12-12

SHA-256 `4b758421e8778f0e667d4496e5de8f27ea36a868fae1ca7bd900bc3d981a0ce9`

## Simulated control evidence

**Blocked** · The approved vendor plan limits the test to Taiwan, separates the nine tenants and records deletion of restored samples at close as a required step.

Group outsourcing risk manager · Adverse · matched · mandatory-constraint-unmet

Scenario change · none

If the record needs resolution · Obtain the vendor’s tenant and location schedule, agree the deletion record and submit the revised plan for approval.

## Limits

The profile is an undated snapshot. Actual processing locations, regulatory review and achievable recovery times remain unknown.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2891-outsourcing-drill · tw-portfolio/1.0

`TW-76538eee60a2f144996ad0052f8c73fd9a488dcb94dc553e4f04a5e75f34c8eb`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `235cb89ceb6347215b1bb7e831b2d1dca4651db1a7b5bf10073d02683ac77288`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 集團復原演練可共用一家廠商的測試環境嗎？

**受阻** · 中國信託金融控股股份有限公司 · TWSE 2891 · 80333992

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **受阻** · 以模擬紀錄排定委外復原演練
- **評估範圍內可行** · 暫緩委外演練，僅保留紙上演練名冊

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

中信金控，為簡介所列九家子公司規畫模擬復原演練。母公司旁觀。排除客戶紀錄、正式環境存取與實際跨境傳輸。

假設委外委員會要求隔離演練空間。若集團市場數超出國內演練範圍，廠商須記錄地域限制。

公開簡介列出子公司及集團市場範圍，無法據以判定特定資料的處理實體、儲存地點與存取權限。

**假設** · 假設有二十個隔離工作區，每家子公司的來源與還原各占一區。演練限於台灣，採用模擬樣本。

## 公開資料與模擬比較

### 每家子公司各兩個工作區可容納於現有額度

**符合** · 支持 · matched

2026-12-12 snapshot · 中信金控簡介中列名的子公司 · Named subsidiaries

9 subsidiaries × 2 · `18 ≤ 20`

若所需空間超過額度，須將演練分批辦理。

[ctbc-group-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/about-intro/about-intro.html) · CTBC Financial Holding group profile, zh-TW, observed 12 Dec 2026 Taiwan · Group profile, first paragraph after formation date, subsidiary list · 2026-12-12

SHA-256 `4b758421e8778f0e667d4496e5de8f27ea36a868fae1ca7bd900bc3d981a0ce9`

### 集團市場範圍超出演練區域

**控制啟動條件** · 支持 · matched

2026-12-12 snapshot · 中信金控簡介所列集團金融業務版圖 · Markets served

14 countries and regions × 1 · `14 > 1`

服務範圍較廣，委外計畫須明列國內演練邊界。

[ctbc-group-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/about-intro/about-intro.html) · CTBC Financial Holding group profile, zh-TW, observed 12 Dec 2026 Taiwan · Group profile, group geography paragraph, first sentence · 2026-12-12

SHA-256 `4b758421e8778f0e667d4496e5de8f27ea36a868fae1ca7bd900bc3d981a0ce9`

## 模擬控制證據

**受阻** · 核准的委外計畫限於台灣，隔離九個租戶，並規定結束時須記錄還原樣本的刪除情形。

集團委外風險主管 · 不支持 · matched · mandatory-constraint-unmet

情境調整 · none

若證據尚待釐清 · 取得廠商租戶與地點清冊，議定刪除紀錄格式，再送審修訂計畫。

## 限制

簡介未註明統計日期。實際處理地點、監理審查及可達成的復原時間仍未知。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2891-outsourcing-drill · tw-portfolio/1.0

`TW-76538eee60a2f144996ad0052f8c73fd9a488dcb94dc553e4f04a5e75f34c8eb`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `235cb89ceb6347215b1bb7e831b2d1dca4651db1a7b5bf10073d02683ac77288`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Use one vendor sandbox for a group recovery exercise?

**Review required** · CTBC Financial Holding · TWSE 2891 · 80333992

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Schedule the vendor recovery exercise using generated records
- **Ready within scope** · Defer the vendor session and retain a paper roster only

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

CTBC Financial Holding, a simulated recovery exercise for the nine named subsidiaries. The parent observes. No customer records, production access or actual cross-border transfer.

A fictional outsourcing committee requires isolated exercise spaces. If the group spans more markets than its domestic exercise covers, the vendor must document geographic restrictions.

The public group profile lists subsidiaries and geographic reach. Neither figure specifies which entity processes particular data, where it is stored or who may access it.

**Assumptions** · Assume 20 isolated workspaces, with separate source and restore workspaces for each subsidiary. The exercise covers Taiwan alone and uses generated samples.

## Public evidence and simulated comparisons

### Two workspaces per subsidiary fit the pool

**Met** · Supported · matched

2026-12-12 snapshot · CTBC holding company, named subsidiaries in profile · Named subsidiaries

9 subsidiaries × 2 · `18 ≤ 20`

If the required space exceeds the pool, split the exercise into cohorts.

[ctbc-group-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/about-intro/about-intro.html) · CTBC Financial Holding group profile, zh-TW, observed 12 Dec 2026 Taiwan · Group profile, first paragraph after formation date, subsidiary list · 2026-12-12

SHA-256 `4b758421e8778f0e667d4496e5de8f27ea36a868fae1ca7bd900bc3d981a0ce9`

### Group footprint extends beyond the exercise

**Control trigger** · Supported · matched

2026-12-12 snapshot · CTBC financial group footprint in profile · Markets served

14 countries and regions × 1 · `14 > 1`

A wider service footprint calls for an explicit domestic boundary in the vendor plan.

[ctbc-group-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/about-intro/about-intro.html) · CTBC Financial Holding group profile, zh-TW, observed 12 Dec 2026 Taiwan · Group profile, group geography paragraph, first sentence · 2026-12-12

SHA-256 `4b758421e8778f0e667d4496e5de8f27ea36a868fae1ca7bd900bc3d981a0ce9`

## Simulated control evidence

**Unresolved** · The approved vendor plan limits the test to Taiwan, separates the nine tenants and records deletion of restored samples at close as a required step.

Group outsourcing risk manager · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Obtain the vendor’s tenant and location schedule, agree the deletion record and submit the revised plan for approval.

## Limits

The profile is an undated snapshot. Actual processing locations, regulatory review and achievable recovery times remain unknown.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2891-outsourcing-drill · tw-portfolio/1.0

`TW-d71e8f5c30f41533b16b3d7e83b55d184347adf5accfcf2c4247441452ad47fd`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `1c829372759fb9ae794718399d30a21a08ec9bd99e8fc76958945ff1da62180d`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 集團復原演練可共用一家廠商的測試環境嗎？

**待複核** · 中國信託金融控股股份有限公司 · TWSE 2891 · 80333992

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 以模擬紀錄排定委外復原演練
- **評估範圍內可行** · 暫緩委外演練，僅保留紙上演練名冊

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

中信金控，為簡介所列九家子公司規畫模擬復原演練。母公司旁觀。排除客戶紀錄、正式環境存取與實際跨境傳輸。

假設委外委員會要求隔離演練空間。若集團市場數超出國內演練範圍，廠商須記錄地域限制。

公開簡介列出子公司及集團市場範圍，無法據以判定特定資料的處理實體、儲存地點與存取權限。

**假設** · 假設有二十個隔離工作區，每家子公司的來源與還原各占一區。演練限於台灣，採用模擬樣本。

## 公開資料與模擬比較

### 每家子公司各兩個工作區可容納於現有額度

**符合** · 支持 · matched

2026-12-12 snapshot · 中信金控簡介中列名的子公司 · Named subsidiaries

9 subsidiaries × 2 · `18 ≤ 20`

若所需空間超過額度，須將演練分批辦理。

[ctbc-group-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/about-intro/about-intro.html) · CTBC Financial Holding group profile, zh-TW, observed 12 Dec 2026 Taiwan · Group profile, first paragraph after formation date, subsidiary list · 2026-12-12

SHA-256 `4b758421e8778f0e667d4496e5de8f27ea36a868fae1ca7bd900bc3d981a0ce9`

### 集團市場範圍超出演練區域

**控制啟動條件** · 支持 · matched

2026-12-12 snapshot · 中信金控簡介所列集團金融業務版圖 · Markets served

14 countries and regions × 1 · `14 > 1`

服務範圍較廣，委外計畫須明列國內演練邊界。

[ctbc-group-profile-zh](https://www.ctbcholding.com/content/twhoo/zh_tw/about-intro/about-intro.html) · CTBC Financial Holding group profile, zh-TW, observed 12 Dec 2026 Taiwan · Group profile, group geography paragraph, first sentence · 2026-12-12

SHA-256 `4b758421e8778f0e667d4496e5de8f27ea36a868fae1ca7bd900bc3d981a0ce9`

## 模擬控制證據

**未釐清** · 核准的委外計畫限於台灣，隔離九個租戶，並規定結束時須記錄還原樣本的刪除情形。

集團委外風險主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 取得廠商租戶與地點清冊，議定刪除紀錄格式，再送審修訂計畫。

## 限制

簡介未註明統計日期。實際處理地點、監理審查及可達成的復原時間仍未知。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2891-outsourcing-drill · tw-portfolio/1.0

`TW-d71e8f5c30f41533b16b3d7e83b55d184347adf5accfcf2c4247441452ad47fd`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `1c829372759fb9ae794718399d30a21a08ec9bd99e8fc76958945ff1da62180d`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
