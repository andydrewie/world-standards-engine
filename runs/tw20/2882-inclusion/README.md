# 2882-inclusion

[Decision file](../../../cases/tw20/issuers/2882.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | ready-within-assessed-scope | satisfied |
| 2026-12-19 | review-required | unresolved |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2882-inclusion", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Reuse the small business lending figures?

**Ready within scope** · Cathay Financial Holding · TWSE 2882 · 70827406

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Include both figures with a limited assurance citation
- **Ready within scope** · Withhold the figures from the draft

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

An internal Cathay FHC inclusion brief citing the bank’s 31 December 2025 book, including overseas branches. No parent-only or domestic-only claim.

A fictional reporting editor requires exact agreement with table 24 and item 4 of the issuer-hosted PwC limited assurance schedule.

Item 4 uses the bank’s small business definition, including affiliates and the NT$500m consolidated revenue ceiling. Counts are loans, not borrowers. Limited assurance covers selected indicators only.

**Assumptions** · The simulated draft says 6,952 loans and NT$155.1bn outstanding. Compare the balance as 1,551 units of NT$100m without converting the displayed figure into an exact ledger amount.

## Public evidence and simulated comparisons

### Loan count matches the selected item

**Met** · Supported · matched

2025 · Cathay United Bank including overseas branches · Year-end small business loan count

6952 loans × 1 · `6952 = 6952`

Reconcile the year and population if the count differs.

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 4. See also issuer report p. 192, table 24 note 3. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

### Draft matches the report balance

**Met** · Supported · matched

2025 · Cathay United Bank including overseas branches · Year-end small business loan balance

1551 TWD 100 million × 1 · `1551 = 1551`

Use the small business row rather than the broader SME row.

[cathay-report](https://www.cathayholdings.com/holdings/-/media/1ff0f0dcc3094c478d1e747e6b4de114.pdf?sc_lang=zh-tw) · Cathay FHC FY2025 Sustainability Report, Chinese, 2026 edition · p. 192 table 24 小型企業放貸總餘額, 2025, note 3 · 2026-12-12

SHA-256 `4ed4293f049f93be59946d511f4b0eb3488a7f483fadf9bf6c7e570d6f1d9cb0`

### Limited assurance schedule matches

**Met** · Supported · matched

2025 · Cathay United Bank including overseas branches · Year-end small business loan balance in selected indicators

1551 TWD 100 million × 1 · `1551 = 1551`

Drop the assurance reference if its selected balance differs.

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 4. Conclusion and limitations on p. 3. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

## Simulated control evidence

**Met** · Editor confirms overseas branches, customer definition and limited assurance wording

Sustainability reporting editor · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Reconcile marked-up drafts and obtain one approved scope note matching item 4.

## Limits

The opinion provides no assurance on the new brief or on later loans. Reliance and reuse rights require separate review.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2882-inclusion · tw-portfolio/1.0

`TW-8b9ff88b8f623604a0ee31e737ba85c4349da69354300ad4d0cb5f2debc7afdf`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `10cd5394ede0cfaedbb46a607cf2feb8ff47f04a082abe620be9384587fcaaec`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 可沿用小型企業放貸數據嗎？

**評估範圍內可行** · 國泰金融控股股份有限公司 · TWSE 2882 · 70827406

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 附有限確信出處列入兩項數據
- **評估範圍內可行** · 草稿暫不列數字

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

國泰金控內部普惠金融摘要，引用銀行二〇二五年底含海外分行的部位。排除母公司個體或僅國內數據。

假設報告編輯要求數值符合表二十四及公司刊載的資誠有限確信附表第四項。

第四項依銀行小型企業定義，含集團關聯戶，合併營收上限為新台幣五億元。件數按放貸統計，不能當作借款人數。有限確信僅涵蓋選定指標。

**假設** · 假設草稿列放貸 6,952 件、餘額新台幣 1,551 億元。依揭露的億元單位比較，不推論帳簿原額。

## 公開資料與模擬比較

### 放貸件數符合確信項目

**符合** · 支持 · matched

2025 · 國泰世華銀行含海外分行 · Year-end small business loan count

6952 loans × 1 · `6952 = 6952`

件數不符時核對年度及母體。

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 4. See also issuer report p. 192, table 24 note 3. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

### 草稿符合報告餘額

**符合** · 支持 · matched

2025 · 國泰世華銀行含海外分行 · Year-end small business loan balance

1551 TWD 100 million × 1 · `1551 = 1551`

核對小型企業列，勿誤用範圍更廣的中小企業列。

[cathay-report](https://www.cathayholdings.com/holdings/-/media/1ff0f0dcc3094c478d1e747e6b4de114.pdf?sc_lang=zh-tw) · Cathay FHC FY2025 Sustainability Report, Chinese, 2026 edition · p. 192 table 24 小型企業放貸總餘額, 2025, note 3 · 2026-12-12

SHA-256 `4ed4293f049f93be59946d511f4b0eb3488a7f483fadf9bf6c7e570d6f1d9cb0`

### 有限確信附表金額相符

**符合** · 支持 · matched

2025 · 國泰世華銀行含海外分行 · Year-end small business loan balance in selected indicators

1551 TWD 100 million × 1 · `1551 = 1551`

若確信項目餘額有異，移除確信引用。

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 4. Conclusion and limitations on p. 3. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

## 模擬控制證據

**符合** · 編輯確認海外分行、客群定義與有限確信用語

永續報告編輯 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 釐清不同修訂稿，取得與第四項相符的核定範圍說明。

## 限制

原報告未確信新版摘要或後續放貸，依賴及再利用權利另審。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2882-inclusion · tw-portfolio/1.0

`TW-8b9ff88b8f623604a0ee31e737ba85c4349da69354300ad4d0cb5f2debc7afdf`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `10cd5394ede0cfaedbb46a607cf2feb8ff47f04a082abe620be9384587fcaaec`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Reuse the small business lending figures?

**Review required** · Cathay Financial Holding · TWSE 2882 · 70827406

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Include both figures with a limited assurance citation
- **Ready within scope** · Withhold the figures from the draft

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

An internal Cathay FHC inclusion brief citing the bank’s 31 December 2025 book, including overseas branches. No parent-only or domestic-only claim.

A fictional reporting editor requires exact agreement with table 24 and item 4 of the issuer-hosted PwC limited assurance schedule.

Item 4 uses the bank’s small business definition, including affiliates and the NT$500m consolidated revenue ceiling. Counts are loans, not borrowers. Limited assurance covers selected indicators only.

**Assumptions** · The simulated draft says 6,952 loans and NT$155.1bn outstanding. Compare the balance as 1,551 units of NT$100m without converting the displayed figure into an exact ledger amount.

## Public evidence and simulated comparisons

### Loan count matches the selected item

**Met** · Supported · matched

2025 · Cathay United Bank including overseas branches · Year-end small business loan count

6952 loans × 1 · `6952 = 6952`

Reconcile the year and population if the count differs.

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 4. See also issuer report p. 192, table 24 note 3. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

### Draft matches the report balance

**Met** · Supported · matched

2025 · Cathay United Bank including overseas branches · Year-end small business loan balance

1551 TWD 100 million × 1 · `1551 = 1551`

Use the small business row rather than the broader SME row.

[cathay-report](https://www.cathayholdings.com/holdings/-/media/1ff0f0dcc3094c478d1e747e6b4de114.pdf?sc_lang=zh-tw) · Cathay FHC FY2025 Sustainability Report, Chinese, 2026 edition · p. 192 table 24 小型企業放貸總餘額, 2025, note 3 · 2026-12-12

SHA-256 `4ed4293f049f93be59946d511f4b0eb3488a7f483fadf9bf6c7e570d6f1d9cb0`

### Limited assurance schedule matches

**Met** · Supported · matched

2025 · Cathay United Bank including overseas branches · Year-end small business loan balance in selected indicators

1551 TWD 100 million × 1 · `1551 = 1551`

Drop the assurance reference if its selected balance differs.

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 4. Conclusion and limitations on p. 3. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

## Simulated control evidence

**Unresolved** · Editor confirms overseas branches, customer definition and limited assurance wording

Sustainability reporting editor · Conflicting · matched · requirement-evidence-conflicting

Scenario change · none

If the record needs resolution · Reconcile marked-up drafts and obtain one approved scope note matching item 4.

## Limits

The opinion provides no assurance on the new brief or on later loans. Reliance and reuse rights require separate review.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2882-inclusion · tw-portfolio/1.0

`TW-3d712e37b1b7c0f3ae81c390ed2fe1086382dd1e095b778087731d3bb8789d76`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `542b00553c14174c401fd664f44f79bac0cdc661597ddcda219e15db8fc88e89`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 可沿用小型企業放貸數據嗎？

**待複核** · 國泰金融控股股份有限公司 · TWSE 2882 · 70827406

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 附有限確信出處列入兩項數據
- **評估範圍內可行** · 草稿暫不列數字

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

國泰金控內部普惠金融摘要，引用銀行二〇二五年底含海外分行的部位。排除母公司個體或僅國內數據。

假設報告編輯要求數值符合表二十四及公司刊載的資誠有限確信附表第四項。

第四項依銀行小型企業定義，含集團關聯戶，合併營收上限為新台幣五億元。件數按放貸統計，不能當作借款人數。有限確信僅涵蓋選定指標。

**假設** · 假設草稿列放貸 6,952 件、餘額新台幣 1,551 億元。依揭露的億元單位比較，不推論帳簿原額。

## 公開資料與模擬比較

### 放貸件數符合確信項目

**符合** · 支持 · matched

2025 · 國泰世華銀行含海外分行 · Year-end small business loan count

6952 loans × 1 · `6952 = 6952`

件數不符時核對年度及母體。

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 4. See also issuer report p. 192, table 24 note 3. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

### 草稿符合報告餘額

**符合** · 支持 · matched

2025 · 國泰世華銀行含海外分行 · Year-end small business loan balance

1551 TWD 100 million × 1 · `1551 = 1551`

核對小型企業列，勿誤用範圍更廣的中小企業列。

[cathay-report](https://www.cathayholdings.com/holdings/-/media/1ff0f0dcc3094c478d1e747e6b4de114.pdf?sc_lang=zh-tw) · Cathay FHC FY2025 Sustainability Report, Chinese, 2026 edition · p. 192 table 24 小型企業放貸總餘額, 2025, note 3 · 2026-12-12

SHA-256 `4ed4293f049f93be59946d511f4b0eb3488a7f483fadf9bf6c7e570d6f1d9cb0`

### 有限確信附表金額相符

**符合** · 支持 · matched

2025 · 國泰世華銀行含海外分行 · Year-end small business loan balance in selected indicators

1551 TWD 100 million × 1 · `1551 = 1551`

若確信項目餘額有異，移除確信引用。

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 4. Conclusion and limitations on p. 3. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

## 模擬控制證據

**未釐清** · 編輯確認海外分行、客群定義與有限確信用語

永續報告編輯 · 矛盾 · matched · requirement-evidence-conflicting

情境調整 · none

若證據尚待釐清 · 釐清不同修訂稿，取得與第四項相符的核定範圍說明。

## 限制

原報告未確信新版摘要或後續放貸，依賴及再利用權利另審。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2882-inclusion · tw-portfolio/1.0

`TW-3d712e37b1b7c0f3ae81c390ed2fe1086382dd1e095b778087731d3bb8789d76`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `542b00553c14174c401fd664f44f79bac0cdc661597ddcda219e15db8fc88e89`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Reuse the small business lending figures?

**Review required** · Cathay Financial Holding · TWSE 2882 · 70827406

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Include both figures with a limited assurance citation
- **Ready within scope** · Withhold the figures from the draft

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

An internal Cathay FHC inclusion brief citing the bank’s 31 December 2025 book, including overseas branches. No parent-only or domestic-only claim.

A fictional reporting editor requires exact agreement with table 24 and item 4 of the issuer-hosted PwC limited assurance schedule.

Item 4 uses the bank’s small business definition, including affiliates and the NT$500m consolidated revenue ceiling. Counts are loans, not borrowers. Limited assurance covers selected indicators only.

**Assumptions** · The simulated draft says 6,952 loans and NT$155.1bn outstanding. Compare the balance as 1,551 units of NT$100m without converting the displayed figure into an exact ledger amount.

## Public evidence and simulated comparisons

### Loan count matches the selected item

**Met** · Supported · matched

2025 · Cathay United Bank including overseas branches · Year-end small business loan count

6952 loans × 1 · `6952 = 6952`

Reconcile the year and population if the count differs.

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 4. See also issuer report p. 192, table 24 note 3. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

### Draft matches the report balance

**Met** · Supported · matched

2025 · Cathay United Bank including overseas branches · Year-end small business loan balance

1551 TWD 100 million × 1 · `1551 = 1551`

Use the small business row rather than the broader SME row.

[cathay-report](https://www.cathayholdings.com/holdings/-/media/1ff0f0dcc3094c478d1e747e6b4de114.pdf?sc_lang=zh-tw) · Cathay FHC FY2025 Sustainability Report, Chinese, 2026 edition · p. 192 table 24 小型企業放貸總餘額, 2025, note 3 · 2026-12-12

SHA-256 `4ed4293f049f93be59946d511f4b0eb3488a7f483fadf9bf6c7e570d6f1d9cb0`

### Limited assurance schedule matches

**Met** · Supported · matched

2025 · Cathay United Bank including overseas branches · Year-end small business loan balance in selected indicators

1551 TWD 100 million × 1 · `1551 = 1551`

Drop the assurance reference if its selected balance differs.

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 4. Conclusion and limitations on p. 3. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

## Simulated control evidence

**Unresolved** · Editor confirms overseas branches, customer definition and limited assurance wording

Sustainability reporting editor · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Reconcile marked-up drafts and obtain one approved scope note matching item 4.

## Limits

The opinion provides no assurance on the new brief or on later loans. Reliance and reuse rights require separate review.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2882-inclusion · tw-portfolio/1.0

`TW-7df136a770f6c241da1954edcca26943855ca938a88ca35cd773da946e48588c`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `f5e03bcbc4383575728b5ff2ab0fdddacd90d1ff9ef113080f6098c3119c17a5`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 可沿用小型企業放貸數據嗎？

**待複核** · 國泰金融控股股份有限公司 · TWSE 2882 · 70827406

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 附有限確信出處列入兩項數據
- **評估範圍內可行** · 草稿暫不列數字

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

國泰金控內部普惠金融摘要，引用銀行二〇二五年底含海外分行的部位。排除母公司個體或僅國內數據。

假設報告編輯要求數值符合表二十四及公司刊載的資誠有限確信附表第四項。

第四項依銀行小型企業定義，含集團關聯戶，合併營收上限為新台幣五億元。件數按放貸統計，不能當作借款人數。有限確信僅涵蓋選定指標。

**假設** · 假設草稿列放貸 6,952 件、餘額新台幣 1,551 億元。依揭露的億元單位比較，不推論帳簿原額。

## 公開資料與模擬比較

### 放貸件數符合確信項目

**符合** · 支持 · matched

2025 · 國泰世華銀行含海外分行 · Year-end small business loan count

6952 loans × 1 · `6952 = 6952`

件數不符時核對年度及母體。

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 4. See also issuer report p. 192, table 24 note 3. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

### 草稿符合報告餘額

**符合** · 支持 · matched

2025 · 國泰世華銀行含海外分行 · Year-end small business loan balance

1551 TWD 100 million × 1 · `1551 = 1551`

核對小型企業列，勿誤用範圍更廣的中小企業列。

[cathay-report](https://www.cathayholdings.com/holdings/-/media/1ff0f0dcc3094c478d1e747e6b4de114.pdf?sc_lang=zh-tw) · Cathay FHC FY2025 Sustainability Report, Chinese, 2026 edition · p. 192 table 24 小型企業放貸總餘額, 2025, note 3 · 2026-12-12

SHA-256 `4ed4293f049f93be59946d511f4b0eb3488a7f483fadf9bf6c7e570d6f1d9cb0`

### 有限確信附表金額相符

**符合** · 支持 · matched

2025 · 國泰世華銀行含海外分行 · Year-end small business loan balance in selected indicators

1551 TWD 100 million × 1 · `1551 = 1551`

若確信項目餘額有異，移除確信引用。

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 4. Conclusion and limitations on p. 3. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

## 模擬控制證據

**未釐清** · 編輯確認海外分行、客群定義與有限確信用語

永續報告編輯 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 釐清不同修訂稿，取得與第四項相符的核定範圍說明。

## 限制

原報告未確信新版摘要或後續放貸，依賴及再利用權利另審。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2882-inclusion · tw-portfolio/1.0

`TW-7df136a770f6c241da1954edcca26943855ca938a88ca35cd773da946e48588c`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `f5e03bcbc4383575728b5ff2ab0fdddacd90d1ff9ef113080f6098c3119c17a5`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
