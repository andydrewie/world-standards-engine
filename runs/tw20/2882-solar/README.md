# 2882-solar

[Decision file](../../../cases/tw20/issuers/2882.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | blocked-under-assessed-rules | blocked |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2882-solar", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Escalate a five-megawatt solar loan?

**Blocked** · Cathay Financial Holding · TWSE 2882 · 70827406

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Blocked** · Advance the escalated solar credit proposal
- **Ready within scope** · Keep an uncommitted feasibility note

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

One hypothetical domestic solar facility at Cathay United Bank. The holding company reviews exposure, without lending or operating a project.

A simulated credit committee caps pilot size by the cumulative portfolio and requires escalation above the entire prior domestic approval benchmark.

Use the domestic approved MW measure from item 7 for escalation and cumulative worldwide MW for size. Station counts and insurer-owned generation are separate measures.

**Assumptions** · Five MW requested, at most 1% of cumulative capacity through FY2025. The modeled review uses the lower capacity in the energy filing and power sale contract, following the selected KPI basis.

## Public evidence and simulated comparisons

### Request fits cumulative capacity cap

**Met** · Supported · matched

2025 · Cathay United Bank, cumulative domestic and overseas approvals · Cumulative approved solar capacity at end 2025

1059 MW × 0.01 · `10.59 ≥ 5`

Resize the application if five MW exceeds one percent of the bank-wide benchmark.

[cathay-report](https://www.cathayholdings.com/holdings/-/media/1ff0f0dcc3094c478d1e747e6b4de114.pdf?sc_lang=zh-tw) · Cathay FHC FY2025 Sustainability Report, Chinese, 2026 edition · p. 55 §2.1.3 挹注再生能源產業發展, bank paragraph · 2026-12-12

SHA-256 `4ed4293f049f93be59946d511f4b0eb3488a7f483fadf9bf6c7e570d6f1d9cb0`

### Request exceeds annual domestic MW

**Control trigger** · Supported · matched

2025 · Cathay United Bank, domestic approvals in 2025 · Domestic solar capacity approved during 2025

4 MW × 1 · `4 < 5`

Escalate to committee for document reconciliation and concentration review.

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 7. See issuer report p. 55 for distinction from station count. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

## Simulated control evidence

**Blocked** · Committee minute confirms the lower documented capacity covers all five MW

Project finance credit manager · Adverse · matched · mandatory-constraint-unmet

Scenario change · none

If the record needs resolution · Attach both dated capacity records for the same site and signed escalation decision.

## Limits

No project creditworthiness, permit, grid connection, actual funding or avoided emissions established.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2882-solar · tw-portfolio/1.0

`TW-3012036d1b3e212bc4070101529179833902714357eb68bdf29f07f147d741ec`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `f781cf8f1ff24b466ed4c66b8599ae8a14421b5879fa174f31bf85db05090072`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 五百萬瓦太陽能融資案須提級嗎？

**受阻** · 國泰金融控股股份有限公司 · TWSE 2882 · 70827406

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **受阻** · 推進提級審查的太陽能授信案
- **評估範圍內可行** · 僅保留未承諾的可行性說明

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

國泰世華銀行假設的單一國內太陽能案。金控僅審視曝險，不承作放貸或營運案場。

假設授信委員會依累計核貸容量限制試案規模，超過基準年度國內核貸總容量時提級審查。

提級採第七項國內核貸裝置容量，規模上限則用全球累計核貸容量。案場座數及壽險自有發電容量須另計。

**假設** · 假設申請五百萬瓦，上限為二〇二五年底累計核貸容量的 1%。審查比照指標基準，取能源備案函與售電契約容量孰低者。

## 公開資料與模擬比較

### 申請符合累計容量上限

**符合** · 支持 · matched

2025 · 國泰世華銀行國內外累計核貸 · Cumulative approved solar capacity at end 2025

1059 MW × 0.01 · `10.59 ≥ 5`

若五百萬瓦超過全行基準的百分之一，須縮減申請。

[cathay-report](https://www.cathayholdings.com/holdings/-/media/1ff0f0dcc3094c478d1e747e6b4de114.pdf?sc_lang=zh-tw) · Cathay FHC FY2025 Sustainability Report, Chinese, 2026 edition · p. 55 §2.1.3 挹注再生能源產業發展, bank paragraph · 2026-12-12

SHA-256 `4ed4293f049f93be59946d511f4b0eb3488a7f483fadf9bf6c7e570d6f1d9cb0`

### 申請超過年度國內核貸容量

**控制啟動條件** · 支持 · matched

2025 · 國泰世華銀行二〇二五年國內核貸 · Domestic solar capacity approved during 2025

4 MW × 1 · `4 < 5`

提請委員會核對文件及審查集中度。

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 7. See issuer report p. 55 for distinction from station count. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

## 模擬控制證據

**受阻** · 委員會紀錄確認兩份文件容量孰低者仍達五百萬瓦

專案融資授信主管 · 不支持 · matched · mandatory-constraint-unmet

情境調整 · none

若證據尚待釐清 · 檢附同一案場兩份有日期的容量證據及已簽署的提級決議。

## 限制

未認定專案信用、許可、併網、撥款或避免排放量。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2882-solar · tw-portfolio/1.0

`TW-3012036d1b3e212bc4070101529179833902714357eb68bdf29f07f147d741ec`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `f781cf8f1ff24b466ed4c66b8599ae8a14421b5879fa174f31bf85db05090072`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Escalate a five-megawatt solar loan?

**Ready within scope** · Cathay Financial Holding · TWSE 2882 · 70827406

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Advance the escalated solar credit proposal
- **Ready within scope** · Keep an uncommitted feasibility note

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

One hypothetical domestic solar facility at Cathay United Bank. The holding company reviews exposure, without lending or operating a project.

A simulated credit committee caps pilot size by the cumulative portfolio and requires escalation above the entire prior domestic approval benchmark.

Use the domestic approved MW measure from item 7 for escalation and cumulative worldwide MW for size. Station counts and insurer-owned generation are separate measures.

**Assumptions** · Five MW requested, at most 1% of cumulative capacity through FY2025. The modeled review uses the lower capacity in the energy filing and power sale contract, following the selected KPI basis.

## Public evidence and simulated comparisons

### Request fits cumulative capacity cap

**Met** · Supported · matched

2025 · Cathay United Bank, cumulative domestic and overseas approvals · Cumulative approved solar capacity at end 2025

1059 MW × 0.01 · `10.59 ≥ 5`

Resize the application if five MW exceeds one percent of the bank-wide benchmark.

[cathay-report](https://www.cathayholdings.com/holdings/-/media/1ff0f0dcc3094c478d1e747e6b4de114.pdf?sc_lang=zh-tw) · Cathay FHC FY2025 Sustainability Report, Chinese, 2026 edition · p. 55 §2.1.3 挹注再生能源產業發展, bank paragraph · 2026-12-12

SHA-256 `4ed4293f049f93be59946d511f4b0eb3488a7f483fadf9bf6c7e570d6f1d9cb0`

### Request exceeds annual domestic MW

**Control trigger** · Supported · matched

2025 · Cathay United Bank, domestic approvals in 2025 · Domestic solar capacity approved during 2025

4 MW × 1 · `4 < 5`

Escalate to committee for document reconciliation and concentration review.

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 7. See issuer report p. 55 for distinction from station count. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

## Simulated control evidence

**Met** · Committee minute confirms the lower documented capacity covers all five MW

Project finance credit manager · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Attach both dated capacity records for the same site and signed escalation decision.

## Limits

No project creditworthiness, permit, grid connection, actual funding or avoided emissions established.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2882-solar · tw-portfolio/1.0

`TW-b89ca295bde1a7d1fd9ca8e80d5182028c32143a5c942a377b206a441e093be9`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `d401b827a203bd4ca773b11361b365a2f482cbfc09188caf2b033d12e94c347b`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 五百萬瓦太陽能融資案須提級嗎？

**評估範圍內可行** · 國泰金融控股股份有限公司 · TWSE 2882 · 70827406

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 推進提級審查的太陽能授信案
- **評估範圍內可行** · 僅保留未承諾的可行性說明

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

國泰世華銀行假設的單一國內太陽能案。金控僅審視曝險，不承作放貸或營運案場。

假設授信委員會依累計核貸容量限制試案規模，超過基準年度國內核貸總容量時提級審查。

提級採第七項國內核貸裝置容量，規模上限則用全球累計核貸容量。案場座數及壽險自有發電容量須另計。

**假設** · 假設申請五百萬瓦，上限為二〇二五年底累計核貸容量的 1%。審查比照指標基準，取能源備案函與售電契約容量孰低者。

## 公開資料與模擬比較

### 申請符合累計容量上限

**符合** · 支持 · matched

2025 · 國泰世華銀行國內外累計核貸 · Cumulative approved solar capacity at end 2025

1059 MW × 0.01 · `10.59 ≥ 5`

若五百萬瓦超過全行基準的百分之一，須縮減申請。

[cathay-report](https://www.cathayholdings.com/holdings/-/media/1ff0f0dcc3094c478d1e747e6b4de114.pdf?sc_lang=zh-tw) · Cathay FHC FY2025 Sustainability Report, Chinese, 2026 edition · p. 55 §2.1.3 挹注再生能源產業發展, bank paragraph · 2026-12-12

SHA-256 `4ed4293f049f93be59946d511f4b0eb3488a7f483fadf9bf6c7e570d6f1d9cb0`

### 申請超過年度國內核貸容量

**控制啟動條件** · 支持 · matched

2025 · 國泰世華銀行二〇二五年國內核貸 · Domestic solar capacity approved during 2025

4 MW × 1 · `4 < 5`

提請委員會核對文件及審查集中度。

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 7. See issuer report p. 55 for distinction from station count. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

## 模擬控制證據

**符合** · 委員會紀錄確認兩份文件容量孰低者仍達五百萬瓦

專案融資授信主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 檢附同一案場兩份有日期的容量證據及已簽署的提級決議。

## 限制

未認定專案信用、許可、併網、撥款或避免排放量。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2882-solar · tw-portfolio/1.0

`TW-b89ca295bde1a7d1fd9ca8e80d5182028c32143a5c942a377b206a441e093be9`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `d401b827a203bd4ca773b11361b365a2f482cbfc09188caf2b033d12e94c347b`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Escalate a five-megawatt solar loan?

**Review required** · Cathay Financial Holding · TWSE 2882 · 70827406

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Advance the escalated solar credit proposal
- **Ready within scope** · Keep an uncommitted feasibility note

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

One hypothetical domestic solar facility at Cathay United Bank. The holding company reviews exposure, without lending or operating a project.

A simulated credit committee caps pilot size by the cumulative portfolio and requires escalation above the entire prior domestic approval benchmark.

Use the domestic approved MW measure from item 7 for escalation and cumulative worldwide MW for size. Station counts and insurer-owned generation are separate measures.

**Assumptions** · Five MW requested, at most 1% of cumulative capacity through FY2025. The modeled review uses the lower capacity in the energy filing and power sale contract, following the selected KPI basis.

## Public evidence and simulated comparisons

### Request fits cumulative capacity cap

**Met** · Supported · matched

2025 · Cathay United Bank, cumulative domestic and overseas approvals · Cumulative approved solar capacity at end 2025

1059 MW × 0.01 · `10.59 ≥ 5`

Resize the application if five MW exceeds one percent of the bank-wide benchmark.

[cathay-report](https://www.cathayholdings.com/holdings/-/media/1ff0f0dcc3094c478d1e747e6b4de114.pdf?sc_lang=zh-tw) · Cathay FHC FY2025 Sustainability Report, Chinese, 2026 edition · p. 55 §2.1.3 挹注再生能源產業發展, bank paragraph · 2026-12-12

SHA-256 `4ed4293f049f93be59946d511f4b0eb3488a7f483fadf9bf6c7e570d6f1d9cb0`

### Request exceeds annual domestic MW

**Control trigger** · Supported · matched

2025 · Cathay United Bank, domestic approvals in 2025 · Domestic solar capacity approved during 2025

4 MW × 1 · `4 < 5`

Escalate to committee for document reconciliation and concentration review.

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 7. See issuer report p. 55 for distinction from station count. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

## Simulated control evidence

**Unresolved** · Committee minute confirms the lower documented capacity covers all five MW

Project finance credit manager · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Attach both dated capacity records for the same site and signed escalation decision.

## Limits

No project creditworthiness, permit, grid connection, actual funding or avoided emissions established.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2882-solar · tw-portfolio/1.0

`TW-041dfb234beeed7699ea6dd360ccab1dc9fe380fc602f40e68b19757a845e56d`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `43e07579c95d67cc6765afa611998a02578288141280dcac1c2fd98bb2714e47`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 五百萬瓦太陽能融資案須提級嗎？

**待複核** · 國泰金融控股股份有限公司 · TWSE 2882 · 70827406

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 推進提級審查的太陽能授信案
- **評估範圍內可行** · 僅保留未承諾的可行性說明

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

國泰世華銀行假設的單一國內太陽能案。金控僅審視曝險，不承作放貸或營運案場。

假設授信委員會依累計核貸容量限制試案規模，超過基準年度國內核貸總容量時提級審查。

提級採第七項國內核貸裝置容量，規模上限則用全球累計核貸容量。案場座數及壽險自有發電容量須另計。

**假設** · 假設申請五百萬瓦，上限為二〇二五年底累計核貸容量的 1%。審查比照指標基準，取能源備案函與售電契約容量孰低者。

## 公開資料與模擬比較

### 申請符合累計容量上限

**符合** · 支持 · matched

2025 · 國泰世華銀行國內外累計核貸 · Cumulative approved solar capacity at end 2025

1059 MW × 0.01 · `10.59 ≥ 5`

若五百萬瓦超過全行基準的百分之一，須縮減申請。

[cathay-report](https://www.cathayholdings.com/holdings/-/media/1ff0f0dcc3094c478d1e747e6b4de114.pdf?sc_lang=zh-tw) · Cathay FHC FY2025 Sustainability Report, Chinese, 2026 edition · p. 55 §2.1.3 挹注再生能源產業發展, bank paragraph · 2026-12-12

SHA-256 `4ed4293f049f93be59946d511f4b0eb3488a7f483fadf9bf6c7e570d6f1d9cb0`

### 申請超過年度國內核貸容量

**控制啟動條件** · 支持 · matched

2025 · 國泰世華銀行二〇二五年國內核貸 · Domestic solar capacity approved during 2025

4 MW × 1 · `4 < 5`

提請委員會核對文件及審查集中度。

[cathay-assurance](https://www.cathayholdings.com/holdings/-/media/a8294ca1e1aa46aaa0bf75bb0bdbabd6.pdf?sc_lang=zh-tw) · PwC Taiwan limited assurance report 25013999, 2 July 2026 · PDF p. 4, Attachment 1 item 7. See issuer report p. 55 for distinction from station count. · 2026-12-12

SHA-256 `f06d4fff7899bc306aec9cb0ecf4eb1d8725e7b079646cae6d295754bf6460f4`

## 模擬控制證據

**未釐清** · 委員會紀錄確認兩份文件容量孰低者仍達五百萬瓦

專案融資授信主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 檢附同一案場兩份有日期的容量證據及已簽署的提級決議。

## 限制

未認定專案信用、許可、併網、撥款或避免排放量。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2882-solar · tw-portfolio/1.0

`TW-041dfb234beeed7699ea6dd360ccab1dc9fe380fc602f40e68b19757a845e56d`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `43e07579c95d67cc6765afa611998a02578288141280dcac1c2fd98bb2714e47`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
