# 2317-camera

[Decision file](../../../cases/tw20/issuers/2317.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | conditional | condition-unmet |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2317-camera", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Can the parent reserve funding for camera assets?

**Conditional** · Hon Hai · TWSE 2317 · 04541302

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Conditional** · Reserve the parent planning allowance
- **Ready within scope** · Defer the reservation and reconcile the asset list

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

A fictional Hon Hai parent funding request related to overseas equipment and inventory. The announced camera business acquisition would run through group subsidiary Rayprus Japan.

A hypothetical treasury mandate caps each reservation at 0.5% of parent paid-in capital. Any separately discussed asset class requires its own signed schedule.

Hon Hai named two examples outside the initial estimate. The list may be longer. The announcement establishes neither final terms nor the subsidiary’s authority to draw on parent funds.

**Assumptions** · The simulated NT$700 million reservation is independent of the announced estimate. Apply the TWSE parent capital snapshot with no currency conversion.

## Public evidence and simulated comparisons

### Half a percent of parent capital covers the request

**Met** · Supported · matched

2026-12-11 · issuer · 實收資本額

140757464970 TWD × 0.005 · `703787324.850 ≥ 700000000`

Reduce or escalate the reservation if it exceeds the parent ceiling.

[t187ap03_L](https://openapi.twse.com.tw/v1/opendata/t187ap03_L) · 6b1c6a1d-144fd1 · 2317 / 實收資本額 · 2026-12-11

SHA-256 `39030f47b678fbe886567ad4c4c53cfbea2ff6f6b9660b0e46bedced65624fb0`

### Announcement identifies separately discussed asset classes

**Control trigger** · Supported · matched

2026-11-17 · Rayprus Japan transaction announcement, examples of items under discussion · Count of distinct named asset classes excluded from initial estimate

2 named asset classes × 1 · `2 > 0`

Named exclusions require a supplemental asset schedule before a reservation.

[2317-hh-camera](https://www.foxconn.com/en-us/press-center/press-releases/latest-news/2158) · 2026-11-17 automotive camera module announcement · Transaction amount paragraph, examples after the exclusion · 2026-12-12

SHA-256 `caefab99cf56d56947f6a7a3c9b597a3f3905162db7daa420e20321f3b93d8b5`

## Simulated control evidence

**Unmet** · Reviewed equipment and inventory schedules reconcile to the proposed subsidiary mandate

Group treasury controller · Adverse · matched · prerequisite-unmet

Scenario change · none

If the record needs resolution · Confirm the full exclusion list, asset owner and entity approvals, then reconcile the schedules without double counting.

## Limits

No acquisition closing, valuation, regulatory clearance, exchange rate or actual commitment is inferred.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2317-camera · tw-portfolio/1.0

`TW-bf29db10d6a896ef07a0eae9634f74b35143719aa6b5867446c8b2d98e7a124a`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `2fd5055a16c00342c6438b216c4c2aa753e560552afad8388353b1ae9f4946bd`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 母公司可為車用鏡頭資產預留額度嗎？

**有條件可行** · 鴻海精密工業股份有限公司 · TWSE 2317 · 04541302

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **有條件可行** · 預留母公司規劃額度
- **評估範圍內可行** · 暫緩預留額度，先核對資產清單

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設鴻海母公司擬為海外設備與存貨預留額度。已公告的車用鏡頭事業收購擬由集團子公司 Rayprus Japan 辦理。

假設財務授權限制單案額度為母公司實收資本額的 0.5%。另議的資產類別均須有簽署明細。

鴻海列舉兩類未計入初步估算的項目，清單可能更長。公告無法證明最終條件或子公司動用母公司資金的權限。

**假設** · 假設預留額度為新臺幣 7 億元，與公告估算金額分開。採用證交所母公司資本額快照，不作匯率換算。

## 公開資料與模擬比較

### 母公司資本額的 0.5% 可涵蓋申請額

**符合** · 支持 · matched

2026-12-11 · 上市發行人 · 實收資本額

140757464970 TWD × 0.005 · `703787324.850 ≥ 700000000`

超過母公司上限時須調降額度或提級審議。

[t187ap03_L](https://openapi.twse.com.tw/v1/opendata/t187ap03_L) · 6b1c6a1d-144fd1 · 2317 / 實收資本額 · 2026-12-11

SHA-256 `39030f47b678fbe886567ad4c4c53cfbea2ff6f6b9660b0e46bedced65624fb0`

### 公告列出另議資產類別

**控制啟動條件** · 支持 · matched

2026-11-17 · Rayprus Japan 交易公告中仍在討論的資產類別示例 · Count of distinct named asset classes excluded from initial estimate

2 named asset classes × 1 · `2 > 0`

公告列舉的排除項目須先備妥補充資產明細。

[2317-hh-camera](https://www.foxconn.com/en-us/press-center/press-releases/latest-news/2158) · 2026-11-17 automotive camera module announcement · Transaction amount paragraph, examples after the exclusion · 2026-12-12

SHA-256 `caefab99cf56d56947f6a7a3c9b597a3f3905162db7daa420e20321f3b93d8b5`

## 模擬控制證據

**待補** · 已覆核設備及存貨明細並與擬議子公司授權範圍核符

集團財務覆核主管 · 不支持 · matched · prerequisite-unmet

情境調整 · none

若證據尚待釐清 · 確認完整排除清單、資產所有人及法人核准紀錄，核對明細並防止重複計入。

## 限制

不推論交易完成、估值、主管機關准許、匯率或實際承諾。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2317-camera · tw-portfolio/1.0

`TW-bf29db10d6a896ef07a0eae9634f74b35143719aa6b5867446c8b2d98e7a124a`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `2fd5055a16c00342c6438b216c4c2aa753e560552afad8388353b1ae9f4946bd`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Can the parent reserve funding for camera assets?

**Ready within scope** · Hon Hai · TWSE 2317 · 04541302

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Reserve the parent planning allowance
- **Ready within scope** · Defer the reservation and reconcile the asset list

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

A fictional Hon Hai parent funding request related to overseas equipment and inventory. The announced camera business acquisition would run through group subsidiary Rayprus Japan.

A hypothetical treasury mandate caps each reservation at 0.5% of parent paid-in capital. Any separately discussed asset class requires its own signed schedule.

Hon Hai named two examples outside the initial estimate. The list may be longer. The announcement establishes neither final terms nor the subsidiary’s authority to draw on parent funds.

**Assumptions** · The simulated NT$700 million reservation is independent of the announced estimate. Apply the TWSE parent capital snapshot with no currency conversion.

## Public evidence and simulated comparisons

### Half a percent of parent capital covers the request

**Met** · Supported · matched

2026-12-11 · issuer · 實收資本額

140757464970 TWD × 0.005 · `703787324.850 ≥ 700000000`

Reduce or escalate the reservation if it exceeds the parent ceiling.

[t187ap03_L](https://openapi.twse.com.tw/v1/opendata/t187ap03_L) · 6b1c6a1d-144fd1 · 2317 / 實收資本額 · 2026-12-11

SHA-256 `39030f47b678fbe886567ad4c4c53cfbea2ff6f6b9660b0e46bedced65624fb0`

### Announcement identifies separately discussed asset classes

**Control trigger** · Supported · matched

2026-11-17 · Rayprus Japan transaction announcement, examples of items under discussion · Count of distinct named asset classes excluded from initial estimate

2 named asset classes × 1 · `2 > 0`

Named exclusions require a supplemental asset schedule before a reservation.

[2317-hh-camera](https://www.foxconn.com/en-us/press-center/press-releases/latest-news/2158) · 2026-11-17 automotive camera module announcement · Transaction amount paragraph, examples after the exclusion · 2026-12-12

SHA-256 `caefab99cf56d56947f6a7a3c9b597a3f3905162db7daa420e20321f3b93d8b5`

## Simulated control evidence

**Met** · Reviewed equipment and inventory schedules reconcile to the proposed subsidiary mandate

Group treasury controller · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Confirm the full exclusion list, asset owner and entity approvals, then reconcile the schedules without double counting.

## Limits

No acquisition closing, valuation, regulatory clearance, exchange rate or actual commitment is inferred.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2317-camera · tw-portfolio/1.0

`TW-b9728ea04f5fe144150e5f882a16ec688f5b4dc097996b1ff71085da591bff45`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `acecc1b0111a6a84f2e3ac9976c338e82cafa2981a437cb1abe5c152ccc1f618`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 母公司可為車用鏡頭資產預留額度嗎？

**評估範圍內可行** · 鴻海精密工業股份有限公司 · TWSE 2317 · 04541302

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 預留母公司規劃額度
- **評估範圍內可行** · 暫緩預留額度，先核對資產清單

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設鴻海母公司擬為海外設備與存貨預留額度。已公告的車用鏡頭事業收購擬由集團子公司 Rayprus Japan 辦理。

假設財務授權限制單案額度為母公司實收資本額的 0.5%。另議的資產類別均須有簽署明細。

鴻海列舉兩類未計入初步估算的項目，清單可能更長。公告無法證明最終條件或子公司動用母公司資金的權限。

**假設** · 假設預留額度為新臺幣 7 億元，與公告估算金額分開。採用證交所母公司資本額快照，不作匯率換算。

## 公開資料與模擬比較

### 母公司資本額的 0.5% 可涵蓋申請額

**符合** · 支持 · matched

2026-12-11 · 上市發行人 · 實收資本額

140757464970 TWD × 0.005 · `703787324.850 ≥ 700000000`

超過母公司上限時須調降額度或提級審議。

[t187ap03_L](https://openapi.twse.com.tw/v1/opendata/t187ap03_L) · 6b1c6a1d-144fd1 · 2317 / 實收資本額 · 2026-12-11

SHA-256 `39030f47b678fbe886567ad4c4c53cfbea2ff6f6b9660b0e46bedced65624fb0`

### 公告列出另議資產類別

**控制啟動條件** · 支持 · matched

2026-11-17 · Rayprus Japan 交易公告中仍在討論的資產類別示例 · Count of distinct named asset classes excluded from initial estimate

2 named asset classes × 1 · `2 > 0`

公告列舉的排除項目須先備妥補充資產明細。

[2317-hh-camera](https://www.foxconn.com/en-us/press-center/press-releases/latest-news/2158) · 2026-11-17 automotive camera module announcement · Transaction amount paragraph, examples after the exclusion · 2026-12-12

SHA-256 `caefab99cf56d56947f6a7a3c9b597a3f3905162db7daa420e20321f3b93d8b5`

## 模擬控制證據

**符合** · 已覆核設備及存貨明細並與擬議子公司授權範圍核符

集團財務覆核主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 確認完整排除清單、資產所有人及法人核准紀錄，核對明細並防止重複計入。

## 限制

不推論交易完成、估值、主管機關准許、匯率或實際承諾。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2317-camera · tw-portfolio/1.0

`TW-b9728ea04f5fe144150e5f882a16ec688f5b4dc097996b1ff71085da591bff45`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `acecc1b0111a6a84f2e3ac9976c338e82cafa2981a437cb1abe5c152ccc1f618`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Can the parent reserve funding for camera assets?

**Review required** · Hon Hai · TWSE 2317 · 04541302

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Reserve the parent planning allowance
- **Ready within scope** · Defer the reservation and reconcile the asset list

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

A fictional Hon Hai parent funding request related to overseas equipment and inventory. The announced camera business acquisition would run through group subsidiary Rayprus Japan.

A hypothetical treasury mandate caps each reservation at 0.5% of parent paid-in capital. Any separately discussed asset class requires its own signed schedule.

Hon Hai named two examples outside the initial estimate. The list may be longer. The announcement establishes neither final terms nor the subsidiary’s authority to draw on parent funds.

**Assumptions** · The simulated NT$700 million reservation is independent of the announced estimate. Apply the TWSE parent capital snapshot with no currency conversion.

## Public evidence and simulated comparisons

### Half a percent of parent capital covers the request

**Met** · Supported · matched

2026-12-11 · issuer · 實收資本額

140757464970 TWD × 0.005 · `703787324.850 ≥ 700000000`

Reduce or escalate the reservation if it exceeds the parent ceiling.

[t187ap03_L](https://openapi.twse.com.tw/v1/opendata/t187ap03_L) · 6b1c6a1d-144fd1 · 2317 / 實收資本額 · 2026-12-11

SHA-256 `39030f47b678fbe886567ad4c4c53cfbea2ff6f6b9660b0e46bedced65624fb0`

### Announcement identifies separately discussed asset classes

**Control trigger** · Supported · matched

2026-11-17 · Rayprus Japan transaction announcement, examples of items under discussion · Count of distinct named asset classes excluded from initial estimate

2 named asset classes × 1 · `2 > 0`

Named exclusions require a supplemental asset schedule before a reservation.

[2317-hh-camera](https://www.foxconn.com/en-us/press-center/press-releases/latest-news/2158) · 2026-11-17 automotive camera module announcement · Transaction amount paragraph, examples after the exclusion · 2026-12-12

SHA-256 `caefab99cf56d56947f6a7a3c9b597a3f3905162db7daa420e20321f3b93d8b5`

## Simulated control evidence

**Unresolved** · Reviewed equipment and inventory schedules reconcile to the proposed subsidiary mandate

Group treasury controller · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Confirm the full exclusion list, asset owner and entity approvals, then reconcile the schedules without double counting.

## Limits

No acquisition closing, valuation, regulatory clearance, exchange rate or actual commitment is inferred.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2317-camera · tw-portfolio/1.0

`TW-7780493d7a29bc8db5383f4acc0118c36a21bbd645084552648cab0231c8838c`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `449615aee1c77f3bbdbbc59d3dfc4c264a1c5260fca3d47ffc3b4e4ad1370cf5`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 母公司可為車用鏡頭資產預留額度嗎？

**待複核** · 鴻海精密工業股份有限公司 · TWSE 2317 · 04541302

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 預留母公司規劃額度
- **評估範圍內可行** · 暫緩預留額度，先核對資產清單

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設鴻海母公司擬為海外設備與存貨預留額度。已公告的車用鏡頭事業收購擬由集團子公司 Rayprus Japan 辦理。

假設財務授權限制單案額度為母公司實收資本額的 0.5%。另議的資產類別均須有簽署明細。

鴻海列舉兩類未計入初步估算的項目，清單可能更長。公告無法證明最終條件或子公司動用母公司資金的權限。

**假設** · 假設預留額度為新臺幣 7 億元，與公告估算金額分開。採用證交所母公司資本額快照，不作匯率換算。

## 公開資料與模擬比較

### 母公司資本額的 0.5% 可涵蓋申請額

**符合** · 支持 · matched

2026-12-11 · 上市發行人 · 實收資本額

140757464970 TWD × 0.005 · `703787324.850 ≥ 700000000`

超過母公司上限時須調降額度或提級審議。

[t187ap03_L](https://openapi.twse.com.tw/v1/opendata/t187ap03_L) · 6b1c6a1d-144fd1 · 2317 / 實收資本額 · 2026-12-11

SHA-256 `39030f47b678fbe886567ad4c4c53cfbea2ff6f6b9660b0e46bedced65624fb0`

### 公告列出另議資產類別

**控制啟動條件** · 支持 · matched

2026-11-17 · Rayprus Japan 交易公告中仍在討論的資產類別示例 · Count of distinct named asset classes excluded from initial estimate

2 named asset classes × 1 · `2 > 0`

公告列舉的排除項目須先備妥補充資產明細。

[2317-hh-camera](https://www.foxconn.com/en-us/press-center/press-releases/latest-news/2158) · 2026-11-17 automotive camera module announcement · Transaction amount paragraph, examples after the exclusion · 2026-12-12

SHA-256 `caefab99cf56d56947f6a7a3c9b597a3f3905162db7daa420e20321f3b93d8b5`

## 模擬控制證據

**未釐清** · 已覆核設備及存貨明細並與擬議子公司授權範圍核符

集團財務覆核主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 確認完整排除清單、資產所有人及法人核准紀錄，核對明細並防止重複計入。

## 限制

不推論交易完成、估值、主管機關准許、匯率或實際承諾。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2317-camera · tw-portfolio/1.0

`TW-7780493d7a29bc8db5383f4acc0118c36a21bbd645084552648cab0231c8838c`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `449615aee1c77f3bbdbbc59d3dfc4c264a1c5260fca3d47ffc3b4e4ad1370cf5`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
