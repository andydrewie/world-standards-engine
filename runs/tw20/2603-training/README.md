# 2603-training

[Decision file](../../../cases/tw20/issuers/2603.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | ready-within-assessed-scope | satisfied |
| 2026-12-19 | blocked-under-assessed-rules | blocked |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2603-training", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Move security testing to a training vendor?

**Ready within scope** · Evergreen Marine · TWSE 2603 · 11337775

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Accept the vendor trial design
- **Ready within scope** · Retain the draft in internal review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Evergreen Marine employee security training platform. The exercise excludes crew rosters, affiliates and live account transfers.

A hypothetical security owner evaluates vendor capacity and retention of test records under the issuer’s stated annual course and test practice.

Prior completions size a historical replay. The issuer’s reported certification date only screens the planned review window. The provider needs its own evidence.

**Assumptions** · Replay the 2025 cohort on 2,600 seats, with an issuer management review on 31 December 2027 within its stated certificate term. Each completion needs a linked pass record.

## Public evidence and simulated comparisons

### Seats cover historical completions

**Met** · Supported · matched

2025 · Evergreen Marine company training completions · Employees completing information security training

2532 employees × 1 · `2532 ≤ 2600`

Resize before procurement if the cohort exceeds capacity. Participation cannot prove an individual pass.

[evergreen-security](https://www.evergreen-marine.com/emc/policy/jsp/EMC_InformationSecurity.jsp?lang=en) · FY2025 training disclosure · Information Security, Education and training, first paragraph · 2026-12-12

SHA-256 `975bbffe30637936c72960e0c3d99a5863a9c2436790a1a8ae7dc57123bc0ab8`

### Issuer term covers planned review

**Met** · Supported · matched

2026-12-12 · Evergreen Marine issuer ISMS statement · Last stated date of ISO 27001 validity

20281208 YYYYMMDD × 1 · `20281208 ≥ 20271231`

Obtain current issuer evidence if the review falls after stated expiry. It never extends to the supplier.

[evergreen-security](https://www.evergreen-marine.com/emc/policy/jsp/EMC_InformationSecurity.jsp?lang=en) · 2022–2028 stated certificate interval · Information Security, Obtained ISO27001 certificate · 2026-12-12

SHA-256 `975bbffe30637936c72960e0c3d99a5863a9c2436790a1a8ae7dc57123bc0ab8`

## Simulated control evidence

**Met** · Vendor replay exports each test outcome with its learner and course version

Information security training owner · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Require an export from the proposed platform and reconcile every pass with the correct simulated learner.

## Limits

Current headcount, actual certification scope, data processing terms and migration cost remain open.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2603-training · tw-portfolio/1.0

`TW-50e89df5f20266ba6dcda2581afbc520353e60c5dfcfcae13a9132774090acbf`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `e614301b826c7e5736afaa7bf24cc8f3381ab0592845953788520bc9db762232`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 可委外辦理資安測驗嗎？

**評估範圍內可行** · 長榮海運股份有限公司 · TWSE 2603 · 11337775

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 接受委外測試設計
- **評估範圍內可行** · 草案留在內部審查

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

長榮海運員工資安訓練平台。排除船員名冊、關係企業及實際帳號移交。

假設資安負責人依公開年度課程與測驗做法，審查廠商容量和測驗紀錄保存方式。

歷史完訓數用來估算重播規模。公司揭露的認證日期僅供核對審查時程，廠商仍須獨立舉證。

**假設** · 假設以 2,600 席重播二〇二五年完訓群組。公司預計於二〇二七年十二月三十一日管理審查，須在其聲明的憑證效期內。每筆完訓須能連結及格紀錄。

## 公開資料與模擬比較

### 席次可容納歷史完訓人數

**符合** · 支持 · matched

2025 · 長榮海運公司資安訓練完訓員工 · Employees completing information security training

2532 employees × 1 · `2532 ≤ 2600`

若人數超過容量，採購前調整席次。參與不代表測驗及格。

[evergreen-security](https://www.evergreen-marine.com/emc/policy/jsp/EMC_InformationSecurity.jsp?lang=en) · FY2025 training disclosure · Information Security, Education and training, first paragraph · 2026-12-12

SHA-256 `975bbffe30637936c72960e0c3d99a5863a9c2436790a1a8ae7dc57123bc0ab8`

### 公司聲明的效期涵蓋預定審查日

**符合** · 支持 · matched

2026-12-12 · 長榮海運就自身資訊安全管理制度之聲明 · Last stated date of ISO 27001 validity

20281208 YYYYMMDD × 1 · `20281208 ≥ 20271231`

若審查日晚於聲明效期，補取最新公司證明。效期不延伸至供應商。

[evergreen-security](https://www.evergreen-marine.com/emc/policy/jsp/EMC_InformationSecurity.jsp?lang=en) · 2022–2028 stated certificate interval · Information Security, Obtained ISO27001 certificate · 2026-12-12

SHA-256 `975bbffe30637936c72960e0c3d99a5863a9c2436790a1a8ae7dc57123bc0ab8`

## 模擬控制證據

**符合** · 廠商重播能匯出對應學員及課程版本的逐筆成績

資安訓練主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 向候選平台索取匯出檔，逐筆核對及格紀錄與模擬學員。

## 限制

現有人數、實際認證範圍、資料處理條款及移轉成本待查。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2603-training · tw-portfolio/1.0

`TW-50e89df5f20266ba6dcda2581afbc520353e60c5dfcfcae13a9132774090acbf`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `e614301b826c7e5736afaa7bf24cc8f3381ab0592845953788520bc9db762232`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Move security testing to a training vendor?

**Blocked** · Evergreen Marine · TWSE 2603 · 11337775

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Blocked** · Accept the vendor trial design
- **Ready within scope** · Retain the draft in internal review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Evergreen Marine employee security training platform. The exercise excludes crew rosters, affiliates and live account transfers.

A hypothetical security owner evaluates vendor capacity and retention of test records under the issuer’s stated annual course and test practice.

Prior completions size a historical replay. The issuer’s reported certification date only screens the planned review window. The provider needs its own evidence.

**Assumptions** · Replay the 2025 cohort on 2,600 seats, with an issuer management review on 31 December 2027 within its stated certificate term. Each completion needs a linked pass record.

## Public evidence and simulated comparisons

### Seats cover historical completions

**Met** · Supported · matched

2025 · Evergreen Marine company training completions · Employees completing information security training

2532 employees × 1 · `2532 ≤ 2600`

Resize before procurement if the cohort exceeds capacity. Participation cannot prove an individual pass.

[evergreen-security](https://www.evergreen-marine.com/emc/policy/jsp/EMC_InformationSecurity.jsp?lang=en) · FY2025 training disclosure · Information Security, Education and training, first paragraph · 2026-12-12

SHA-256 `975bbffe30637936c72960e0c3d99a5863a9c2436790a1a8ae7dc57123bc0ab8`

### Issuer term covers planned review

**Met** · Supported · matched

2026-12-12 · Evergreen Marine issuer ISMS statement · Last stated date of ISO 27001 validity

20281208 YYYYMMDD × 1 · `20281208 ≥ 20271231`

Obtain current issuer evidence if the review falls after stated expiry. It never extends to the supplier.

[evergreen-security](https://www.evergreen-marine.com/emc/policy/jsp/EMC_InformationSecurity.jsp?lang=en) · 2022–2028 stated certificate interval · Information Security, Obtained ISO27001 certificate · 2026-12-12

SHA-256 `975bbffe30637936c72960e0c3d99a5863a9c2436790a1a8ae7dc57123bc0ab8`

## Simulated control evidence

**Blocked** · Vendor replay exports each test outcome with its learner and course version

Information security training owner · Adverse · matched · mandatory-constraint-unmet

Scenario change · none

If the record needs resolution · Require an export from the proposed platform and reconcile every pass with the correct simulated learner.

## Limits

Current headcount, actual certification scope, data processing terms and migration cost remain open.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2603-training · tw-portfolio/1.0

`TW-690c8b7f6967370d67c0dde86dd3a5b20644246cf71835fa1342664819edbe12`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `5b348c28eef206dc3f04bbb1b3c35264f200201b5580129073577ade725ef455`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 可委外辦理資安測驗嗎？

**受阻** · 長榮海運股份有限公司 · TWSE 2603 · 11337775

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **受阻** · 接受委外測試設計
- **評估範圍內可行** · 草案留在內部審查

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

長榮海運員工資安訓練平台。排除船員名冊、關係企業及實際帳號移交。

假設資安負責人依公開年度課程與測驗做法，審查廠商容量和測驗紀錄保存方式。

歷史完訓數用來估算重播規模。公司揭露的認證日期僅供核對審查時程，廠商仍須獨立舉證。

**假設** · 假設以 2,600 席重播二〇二五年完訓群組。公司預計於二〇二七年十二月三十一日管理審查，須在其聲明的憑證效期內。每筆完訓須能連結及格紀錄。

## 公開資料與模擬比較

### 席次可容納歷史完訓人數

**符合** · 支持 · matched

2025 · 長榮海運公司資安訓練完訓員工 · Employees completing information security training

2532 employees × 1 · `2532 ≤ 2600`

若人數超過容量，採購前調整席次。參與不代表測驗及格。

[evergreen-security](https://www.evergreen-marine.com/emc/policy/jsp/EMC_InformationSecurity.jsp?lang=en) · FY2025 training disclosure · Information Security, Education and training, first paragraph · 2026-12-12

SHA-256 `975bbffe30637936c72960e0c3d99a5863a9c2436790a1a8ae7dc57123bc0ab8`

### 公司聲明的效期涵蓋預定審查日

**符合** · 支持 · matched

2026-12-12 · 長榮海運就自身資訊安全管理制度之聲明 · Last stated date of ISO 27001 validity

20281208 YYYYMMDD × 1 · `20281208 ≥ 20271231`

若審查日晚於聲明效期，補取最新公司證明。效期不延伸至供應商。

[evergreen-security](https://www.evergreen-marine.com/emc/policy/jsp/EMC_InformationSecurity.jsp?lang=en) · 2022–2028 stated certificate interval · Information Security, Obtained ISO27001 certificate · 2026-12-12

SHA-256 `975bbffe30637936c72960e0c3d99a5863a9c2436790a1a8ae7dc57123bc0ab8`

## 模擬控制證據

**受阻** · 廠商重播能匯出對應學員及課程版本的逐筆成績

資安訓練主管 · 不支持 · matched · mandatory-constraint-unmet

情境調整 · none

若證據尚待釐清 · 向候選平台索取匯出檔，逐筆核對及格紀錄與模擬學員。

## 限制

現有人數、實際認證範圍、資料處理條款及移轉成本待查。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2603-training · tw-portfolio/1.0

`TW-690c8b7f6967370d67c0dde86dd3a5b20644246cf71835fa1342664819edbe12`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `5b348c28eef206dc3f04bbb1b3c35264f200201b5580129073577ade725ef455`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Move security testing to a training vendor?

**Review required** · Evergreen Marine · TWSE 2603 · 11337775

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Accept the vendor trial design
- **Ready within scope** · Retain the draft in internal review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Evergreen Marine employee security training platform. The exercise excludes crew rosters, affiliates and live account transfers.

A hypothetical security owner evaluates vendor capacity and retention of test records under the issuer’s stated annual course and test practice.

Prior completions size a historical replay. The issuer’s reported certification date only screens the planned review window. The provider needs its own evidence.

**Assumptions** · Replay the 2025 cohort on 2,600 seats, with an issuer management review on 31 December 2027 within its stated certificate term. Each completion needs a linked pass record.

## Public evidence and simulated comparisons

### Seats cover historical completions

**Met** · Supported · matched

2025 · Evergreen Marine company training completions · Employees completing information security training

2532 employees × 1 · `2532 ≤ 2600`

Resize before procurement if the cohort exceeds capacity. Participation cannot prove an individual pass.

[evergreen-security](https://www.evergreen-marine.com/emc/policy/jsp/EMC_InformationSecurity.jsp?lang=en) · FY2025 training disclosure · Information Security, Education and training, first paragraph · 2026-12-12

SHA-256 `975bbffe30637936c72960e0c3d99a5863a9c2436790a1a8ae7dc57123bc0ab8`

### Issuer term covers planned review

**Met** · Supported · matched

2026-12-12 · Evergreen Marine issuer ISMS statement · Last stated date of ISO 27001 validity

20281208 YYYYMMDD × 1 · `20281208 ≥ 20271231`

Obtain current issuer evidence if the review falls after stated expiry. It never extends to the supplier.

[evergreen-security](https://www.evergreen-marine.com/emc/policy/jsp/EMC_InformationSecurity.jsp?lang=en) · 2022–2028 stated certificate interval · Information Security, Obtained ISO27001 certificate · 2026-12-12

SHA-256 `975bbffe30637936c72960e0c3d99a5863a9c2436790a1a8ae7dc57123bc0ab8`

## Simulated control evidence

**Unresolved** · Vendor replay exports each test outcome with its learner and course version

Information security training owner · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Require an export from the proposed platform and reconcile every pass with the correct simulated learner.

## Limits

Current headcount, actual certification scope, data processing terms and migration cost remain open.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2603-training · tw-portfolio/1.0

`TW-cbf3d6f1033c5f448c2c49dd8c82f9b0848af765a7c00bf0b05ad7e641ef7494`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `5831d1fc59f1b99d9bf5944e6cf47980266cc7ae4ae55496e6b902c4f27a7516`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 可委外辦理資安測驗嗎？

**待複核** · 長榮海運股份有限公司 · TWSE 2603 · 11337775

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 接受委外測試設計
- **評估範圍內可行** · 草案留在內部審查

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

長榮海運員工資安訓練平台。排除船員名冊、關係企業及實際帳號移交。

假設資安負責人依公開年度課程與測驗做法，審查廠商容量和測驗紀錄保存方式。

歷史完訓數用來估算重播規模。公司揭露的認證日期僅供核對審查時程，廠商仍須獨立舉證。

**假設** · 假設以 2,600 席重播二〇二五年完訓群組。公司預計於二〇二七年十二月三十一日管理審查，須在其聲明的憑證效期內。每筆完訓須能連結及格紀錄。

## 公開資料與模擬比較

### 席次可容納歷史完訓人數

**符合** · 支持 · matched

2025 · 長榮海運公司資安訓練完訓員工 · Employees completing information security training

2532 employees × 1 · `2532 ≤ 2600`

若人數超過容量，採購前調整席次。參與不代表測驗及格。

[evergreen-security](https://www.evergreen-marine.com/emc/policy/jsp/EMC_InformationSecurity.jsp?lang=en) · FY2025 training disclosure · Information Security, Education and training, first paragraph · 2026-12-12

SHA-256 `975bbffe30637936c72960e0c3d99a5863a9c2436790a1a8ae7dc57123bc0ab8`

### 公司聲明的效期涵蓋預定審查日

**符合** · 支持 · matched

2026-12-12 · 長榮海運就自身資訊安全管理制度之聲明 · Last stated date of ISO 27001 validity

20281208 YYYYMMDD × 1 · `20281208 ≥ 20271231`

若審查日晚於聲明效期，補取最新公司證明。效期不延伸至供應商。

[evergreen-security](https://www.evergreen-marine.com/emc/policy/jsp/EMC_InformationSecurity.jsp?lang=en) · 2022–2028 stated certificate interval · Information Security, Obtained ISO27001 certificate · 2026-12-12

SHA-256 `975bbffe30637936c72960e0c3d99a5863a9c2436790a1a8ae7dc57123bc0ab8`

## 模擬控制證據

**未釐清** · 廠商重播能匯出對應學員及課程版本的逐筆成績

資安訓練主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 向候選平台索取匯出檔，逐筆核對及格紀錄與模擬學員。

## 限制

現有人數、實際認證範圍、資料處理條款及移轉成本待查。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2603-training · tw-portfolio/1.0

`TW-cbf3d6f1033c5f448c2c49dd8c82f9b0848af765a7c00bf0b05ad7e641ef7494`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `5831d1fc59f1b99d9bf5944e6cf47980266cc7ae4ae55496e6b902c4f27a7516`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
