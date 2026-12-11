# 2412-failover

[Decision file](../../../cases/tw20/issuers/2412.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | review-required | unresolved |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2412-failover", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Test the backup mobile controller?

**Review required** · Chunghwa Telecom · TWSE 2412 · 96979933

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Admit the candidate build to the continuity trial
- **Ready within scope** · Review the test protocol offline

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

One isolated Chunghwa Telecom mobile controller trial. Fixed-line performance and production deployment are outside scope.

A simulated reliability panel uses two separate recovery measures to decide whether to admit a new controller to a continuity trial.

The 2025 system mean screens the proposed recovery target. The customer mean determines whether a second, end-to-end recovery test is necessary. Neither is a service guarantee.

**Assumptions** · The fictional trial targets seven minutes, strictly below the historical system mean. Customer recovery above four hours requires a witnessed restoration and rollback test for the build. A simulated NT$20m authorization request must fit within 0.01% of consolidated FY2025 revenue. This is a ceiling, with no cost inferred.

## Public evidence and simulated comparisons

### Seven-minute target improves on system mean

**Met** · Supported · matched

2025 · Chunghwa Telecom mobile network, system · Mean time to recovery for system

8.19 min × 1 · `8.19 > 7`

If the proposed target is no faster, revise the test objective before trial admission.

[cht-stable](https://www.cht.com.tw/en/home/cht/esg/customer-care/stable-network-services) · FY2025 mobile performance table · Stable Network Services, 2025 Mobile Network column, Mean Time to Recovery for System · 2026-12-12

SHA-256 `ebf73495ed93a539db6a9b4cfa78813db3800c3d17a5531492b8406785b0fdab`

### Customer mean exceeds four hours

**Control trigger** · Supported · matched

2025 · Chunghwa Telecom mobile network, customer · Mean time to recovery for customer

270.39 min × 1 · `270.39 > 240`

A system-only test would miss restoration at the subscriber end. Obtain witness evidence.

[cht-stable](https://www.cht.com.tw/en/home/cht/esg/customer-care/stable-network-services) · FY2025 mobile performance table · Stable Network Services, 2025 Mobile Network column, Mean Time to Recovery for Customer · 2026-12-12

SHA-256 `ebf73495ed93a539db6a9b4cfa78813db3800c3d17a5531492b8406785b0fdab`

### Trial request fits the group revenue cap

**Met** · Supported · matched

2025 · group · ifrs-full:Revenue

236114000000 TWD × 0.0001 · `23611400.0000 ≥ 20000000`

Escalate larger requests. Consolidated revenue sizes the delegation only and cannot demonstrate available cash.

[2412-20f-fy2025](https://www.sec.gov/Archives/edgar/data/1132924/000119312526155848/cht-20251231.htm) · FY2025 Form 20-F, accession 0001193125-26-155848 · F_dcfa3210-27a1-45ad-ad5a-97b2387fe0ac · 2026-04-15

SHA-256 `a776052e0bfa073139c62d20c3e086f65bfd133f32fd7c3d7eca36c2cd86a7b7`

## Simulated control evidence

**Unresolved** · Witnessed end-to-end restoration and rollback on the candidate build

Mobile resilience engineer · Conflicting · matched · requirement-evidence-conflicting

Scenario change · none

If the record needs resolution · Resolve inconsistent build references with a signed test log linking controller, version and subscriber checks.

## Limits

No proof of field performance, outage reduction, procurement value or rollout safety.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2412-failover · tw-portfolio/1.0

`TW-4e7556d2d4f994897e7983605cfdb673cfd20af8d71dcdbd5a59333e5d1ff286`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `4e7683c25bbbf027de96550f316f79631dbff84ea13e24bb108f541fdce1bd95`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 可測試備援行動網路控制器嗎？

**待複核** · 中華電信股份有限公司 · TWSE 2412 · 96979933

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 准許候選版本進入持續營運試驗
- **評估範圍內可行** · 僅離線審查測試計畫

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

中華電信單一行動網路控制器隔離試驗，排除固網及正式部署。

假設的可靠度小組依兩項復原指標決定新控制器能否進入持續營運試驗。

依二〇二五年系統平均值篩選擬議復原目標，另依客戶端平均值判斷是否需端到端復原試驗。兩者均非服務保證。

**假設** · 假設試驗以七分鐘為目標，須嚴格低於歷史系統平均值。客戶復原平均超過四小時，該版本即需見證復原與回復原版測試。 假設申請授權額度為新台幣兩千萬元，上限為二〇二五年度合併營收的 0.01%。授權額度不代表實際成本。

## 公開資料與模擬比較

### 七分鐘目標優於系統平均值

**符合** · 支持 · matched

2025 · 中華電信行動網路系統端 · Mean time to recovery for system

8.19 min × 1 · `8.19 > 7`

若擬議目標沒有加快復原，進入試驗前先修訂目標。

[cht-stable](https://www.cht.com.tw/en/home/cht/esg/customer-care/stable-network-services) · FY2025 mobile performance table · Stable Network Services, 2025 Mobile Network column, Mean Time to Recovery for System · 2026-12-12

SHA-256 `ebf73495ed93a539db6a9b4cfa78813db3800c3d17a5531492b8406785b0fdab`

### 客戶端平均復原超過四小時

**控制啟動條件** · 支持 · matched

2025 · 中華電信行動網路客戶端 · Mean time to recovery for customer

270.39 min × 1 · `270.39 > 240`

僅測試系統會漏掉用戶端復原，須取得見證紀錄。

[cht-stable](https://www.cht.com.tw/en/home/cht/esg/customer-care/stable-network-services) · FY2025 mobile performance table · Stable Network Services, 2025 Mobile Network column, Mean Time to Recovery for Customer · 2026-12-12

SHA-256 `ebf73495ed93a539db6a9b4cfa78813db3800c3d17a5531492b8406785b0fdab`

### 試驗申請額度符合集團營收上限

**符合** · 支持 · matched

2025 · 中華電信及子公司合併財務報表 · ifrs-full:Revenue

236114000000 TWD × 0.0001 · `23611400.0000 ≥ 20000000`

較大申請須提級審查。合併營收僅用於界定授權額度，無法證明可用現金。

[2412-20f-fy2025](https://www.sec.gov/Archives/edgar/data/1132924/000119312526155848/cht-20251231.htm) · FY2025 Form 20-F, accession 0001193125-26-155848 · F_dcfa3210-27a1-45ad-ad5a-97b2387fe0ac · 2026-04-15

SHA-256 `a776052e0bfa073139c62d20c3e086f65bfd133f32fd7c3d7eca36c2cd86a7b7`

## 模擬控制證據

**未釐清** · 候選版本端到端復原及回復原版的見證紀錄

行動網路韌性工程師 · 矛盾 · matched · requirement-evidence-conflicting

情境調整 · none

若證據尚待釐清 · 以簽署測試紀錄核對控制器、版本及用戶端結果，釐清不一致的版本資訊。

## 限制

尚無現場成效、中斷減少、採購價值或上線安全的證明。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2412-failover · tw-portfolio/1.0

`TW-4e7556d2d4f994897e7983605cfdb673cfd20af8d71dcdbd5a59333e5d1ff286`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `4e7683c25bbbf027de96550f316f79631dbff84ea13e24bb108f541fdce1bd95`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Test the backup mobile controller?

**Ready within scope** · Chunghwa Telecom · TWSE 2412 · 96979933

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Admit the candidate build to the continuity trial
- **Ready within scope** · Review the test protocol offline

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

One isolated Chunghwa Telecom mobile controller trial. Fixed-line performance and production deployment are outside scope.

A simulated reliability panel uses two separate recovery measures to decide whether to admit a new controller to a continuity trial.

The 2025 system mean screens the proposed recovery target. The customer mean determines whether a second, end-to-end recovery test is necessary. Neither is a service guarantee.

**Assumptions** · The fictional trial targets seven minutes, strictly below the historical system mean. Customer recovery above four hours requires a witnessed restoration and rollback test for the build. A simulated NT$20m authorization request must fit within 0.01% of consolidated FY2025 revenue. This is a ceiling, with no cost inferred.

## Public evidence and simulated comparisons

### Seven-minute target improves on system mean

**Met** · Supported · matched

2025 · Chunghwa Telecom mobile network, system · Mean time to recovery for system

8.19 min × 1 · `8.19 > 7`

If the proposed target is no faster, revise the test objective before trial admission.

[cht-stable](https://www.cht.com.tw/en/home/cht/esg/customer-care/stable-network-services) · FY2025 mobile performance table · Stable Network Services, 2025 Mobile Network column, Mean Time to Recovery for System · 2026-12-12

SHA-256 `ebf73495ed93a539db6a9b4cfa78813db3800c3d17a5531492b8406785b0fdab`

### Customer mean exceeds four hours

**Control trigger** · Supported · matched

2025 · Chunghwa Telecom mobile network, customer · Mean time to recovery for customer

270.39 min × 1 · `270.39 > 240`

A system-only test would miss restoration at the subscriber end. Obtain witness evidence.

[cht-stable](https://www.cht.com.tw/en/home/cht/esg/customer-care/stable-network-services) · FY2025 mobile performance table · Stable Network Services, 2025 Mobile Network column, Mean Time to Recovery for Customer · 2026-12-12

SHA-256 `ebf73495ed93a539db6a9b4cfa78813db3800c3d17a5531492b8406785b0fdab`

### Trial request fits the group revenue cap

**Met** · Supported · matched

2025 · group · ifrs-full:Revenue

236114000000 TWD × 0.0001 · `23611400.0000 ≥ 20000000`

Escalate larger requests. Consolidated revenue sizes the delegation only and cannot demonstrate available cash.

[2412-20f-fy2025](https://www.sec.gov/Archives/edgar/data/1132924/000119312526155848/cht-20251231.htm) · FY2025 Form 20-F, accession 0001193125-26-155848 · F_dcfa3210-27a1-45ad-ad5a-97b2387fe0ac · 2026-04-15

SHA-256 `a776052e0bfa073139c62d20c3e086f65bfd133f32fd7c3d7eca36c2cd86a7b7`

## Simulated control evidence

**Met** · Witnessed end-to-end restoration and rollback on the candidate build

Mobile resilience engineer · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Resolve inconsistent build references with a signed test log linking controller, version and subscriber checks.

## Limits

No proof of field performance, outage reduction, procurement value or rollout safety.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2412-failover · tw-portfolio/1.0

`TW-fe66c72b2d81756a0bd2518be4da3175288d370678c929b19f1156830dbfc2b7`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `26b98539ae05444833b973cffb81229d77d843a0b09e8bccaec1dbd0be8c07da`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 可測試備援行動網路控制器嗎？

**評估範圍內可行** · 中華電信股份有限公司 · TWSE 2412 · 96979933

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 准許候選版本進入持續營運試驗
- **評估範圍內可行** · 僅離線審查測試計畫

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

中華電信單一行動網路控制器隔離試驗，排除固網及正式部署。

假設的可靠度小組依兩項復原指標決定新控制器能否進入持續營運試驗。

依二〇二五年系統平均值篩選擬議復原目標，另依客戶端平均值判斷是否需端到端復原試驗。兩者均非服務保證。

**假設** · 假設試驗以七分鐘為目標，須嚴格低於歷史系統平均值。客戶復原平均超過四小時，該版本即需見證復原與回復原版測試。 假設申請授權額度為新台幣兩千萬元，上限為二〇二五年度合併營收的 0.01%。授權額度不代表實際成本。

## 公開資料與模擬比較

### 七分鐘目標優於系統平均值

**符合** · 支持 · matched

2025 · 中華電信行動網路系統端 · Mean time to recovery for system

8.19 min × 1 · `8.19 > 7`

若擬議目標沒有加快復原，進入試驗前先修訂目標。

[cht-stable](https://www.cht.com.tw/en/home/cht/esg/customer-care/stable-network-services) · FY2025 mobile performance table · Stable Network Services, 2025 Mobile Network column, Mean Time to Recovery for System · 2026-12-12

SHA-256 `ebf73495ed93a539db6a9b4cfa78813db3800c3d17a5531492b8406785b0fdab`

### 客戶端平均復原超過四小時

**控制啟動條件** · 支持 · matched

2025 · 中華電信行動網路客戶端 · Mean time to recovery for customer

270.39 min × 1 · `270.39 > 240`

僅測試系統會漏掉用戶端復原，須取得見證紀錄。

[cht-stable](https://www.cht.com.tw/en/home/cht/esg/customer-care/stable-network-services) · FY2025 mobile performance table · Stable Network Services, 2025 Mobile Network column, Mean Time to Recovery for Customer · 2026-12-12

SHA-256 `ebf73495ed93a539db6a9b4cfa78813db3800c3d17a5531492b8406785b0fdab`

### 試驗申請額度符合集團營收上限

**符合** · 支持 · matched

2025 · 中華電信及子公司合併財務報表 · ifrs-full:Revenue

236114000000 TWD × 0.0001 · `23611400.0000 ≥ 20000000`

較大申請須提級審查。合併營收僅用於界定授權額度，無法證明可用現金。

[2412-20f-fy2025](https://www.sec.gov/Archives/edgar/data/1132924/000119312526155848/cht-20251231.htm) · FY2025 Form 20-F, accession 0001193125-26-155848 · F_dcfa3210-27a1-45ad-ad5a-97b2387fe0ac · 2026-04-15

SHA-256 `a776052e0bfa073139c62d20c3e086f65bfd133f32fd7c3d7eca36c2cd86a7b7`

## 模擬控制證據

**符合** · 候選版本端到端復原及回復原版的見證紀錄

行動網路韌性工程師 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 以簽署測試紀錄核對控制器、版本及用戶端結果，釐清不一致的版本資訊。

## 限制

尚無現場成效、中斷減少、採購價值或上線安全的證明。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2412-failover · tw-portfolio/1.0

`TW-fe66c72b2d81756a0bd2518be4da3175288d370678c929b19f1156830dbfc2b7`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `26b98539ae05444833b973cffb81229d77d843a0b09e8bccaec1dbd0be8c07da`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Test the backup mobile controller?

**Review required** · Chunghwa Telecom · TWSE 2412 · 96979933

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Admit the candidate build to the continuity trial
- **Ready within scope** · Review the test protocol offline

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

One isolated Chunghwa Telecom mobile controller trial. Fixed-line performance and production deployment are outside scope.

A simulated reliability panel uses two separate recovery measures to decide whether to admit a new controller to a continuity trial.

The 2025 system mean screens the proposed recovery target. The customer mean determines whether a second, end-to-end recovery test is necessary. Neither is a service guarantee.

**Assumptions** · The fictional trial targets seven minutes, strictly below the historical system mean. Customer recovery above four hours requires a witnessed restoration and rollback test for the build. A simulated NT$20m authorization request must fit within 0.01% of consolidated FY2025 revenue. This is a ceiling, with no cost inferred.

## Public evidence and simulated comparisons

### Seven-minute target improves on system mean

**Met** · Supported · matched

2025 · Chunghwa Telecom mobile network, system · Mean time to recovery for system

8.19 min × 1 · `8.19 > 7`

If the proposed target is no faster, revise the test objective before trial admission.

[cht-stable](https://www.cht.com.tw/en/home/cht/esg/customer-care/stable-network-services) · FY2025 mobile performance table · Stable Network Services, 2025 Mobile Network column, Mean Time to Recovery for System · 2026-12-12

SHA-256 `ebf73495ed93a539db6a9b4cfa78813db3800c3d17a5531492b8406785b0fdab`

### Customer mean exceeds four hours

**Control trigger** · Supported · matched

2025 · Chunghwa Telecom mobile network, customer · Mean time to recovery for customer

270.39 min × 1 · `270.39 > 240`

A system-only test would miss restoration at the subscriber end. Obtain witness evidence.

[cht-stable](https://www.cht.com.tw/en/home/cht/esg/customer-care/stable-network-services) · FY2025 mobile performance table · Stable Network Services, 2025 Mobile Network column, Mean Time to Recovery for Customer · 2026-12-12

SHA-256 `ebf73495ed93a539db6a9b4cfa78813db3800c3d17a5531492b8406785b0fdab`

### Trial request fits the group revenue cap

**Met** · Supported · matched

2025 · group · ifrs-full:Revenue

236114000000 TWD × 0.0001 · `23611400.0000 ≥ 20000000`

Escalate larger requests. Consolidated revenue sizes the delegation only and cannot demonstrate available cash.

[2412-20f-fy2025](https://www.sec.gov/Archives/edgar/data/1132924/000119312526155848/cht-20251231.htm) · FY2025 Form 20-F, accession 0001193125-26-155848 · F_dcfa3210-27a1-45ad-ad5a-97b2387fe0ac · 2026-04-15

SHA-256 `a776052e0bfa073139c62d20c3e086f65bfd133f32fd7c3d7eca36c2cd86a7b7`

## Simulated control evidence

**Unresolved** · Witnessed end-to-end restoration and rollback on the candidate build

Mobile resilience engineer · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Resolve inconsistent build references with a signed test log linking controller, version and subscriber checks.

## Limits

No proof of field performance, outage reduction, procurement value or rollout safety.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2412-failover · tw-portfolio/1.0

`TW-d3fb37f9f51ecfb4095afbe94a5ad8579da8ca1476339fea4aa6f0585dcc91d9`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `11cbf027c76f66ee775b1748ceb6923e8905e418ebab027d4deb7d4856e7cc11`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 可測試備援行動網路控制器嗎？

**待複核** · 中華電信股份有限公司 · TWSE 2412 · 96979933

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 准許候選版本進入持續營運試驗
- **評估範圍內可行** · 僅離線審查測試計畫

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

中華電信單一行動網路控制器隔離試驗，排除固網及正式部署。

假設的可靠度小組依兩項復原指標決定新控制器能否進入持續營運試驗。

依二〇二五年系統平均值篩選擬議復原目標，另依客戶端平均值判斷是否需端到端復原試驗。兩者均非服務保證。

**假設** · 假設試驗以七分鐘為目標，須嚴格低於歷史系統平均值。客戶復原平均超過四小時，該版本即需見證復原與回復原版測試。 假設申請授權額度為新台幣兩千萬元，上限為二〇二五年度合併營收的 0.01%。授權額度不代表實際成本。

## 公開資料與模擬比較

### 七分鐘目標優於系統平均值

**符合** · 支持 · matched

2025 · 中華電信行動網路系統端 · Mean time to recovery for system

8.19 min × 1 · `8.19 > 7`

若擬議目標沒有加快復原，進入試驗前先修訂目標。

[cht-stable](https://www.cht.com.tw/en/home/cht/esg/customer-care/stable-network-services) · FY2025 mobile performance table · Stable Network Services, 2025 Mobile Network column, Mean Time to Recovery for System · 2026-12-12

SHA-256 `ebf73495ed93a539db6a9b4cfa78813db3800c3d17a5531492b8406785b0fdab`

### 客戶端平均復原超過四小時

**控制啟動條件** · 支持 · matched

2025 · 中華電信行動網路客戶端 · Mean time to recovery for customer

270.39 min × 1 · `270.39 > 240`

僅測試系統會漏掉用戶端復原，須取得見證紀錄。

[cht-stable](https://www.cht.com.tw/en/home/cht/esg/customer-care/stable-network-services) · FY2025 mobile performance table · Stable Network Services, 2025 Mobile Network column, Mean Time to Recovery for Customer · 2026-12-12

SHA-256 `ebf73495ed93a539db6a9b4cfa78813db3800c3d17a5531492b8406785b0fdab`

### 試驗申請額度符合集團營收上限

**符合** · 支持 · matched

2025 · 中華電信及子公司合併財務報表 · ifrs-full:Revenue

236114000000 TWD × 0.0001 · `23611400.0000 ≥ 20000000`

較大申請須提級審查。合併營收僅用於界定授權額度，無法證明可用現金。

[2412-20f-fy2025](https://www.sec.gov/Archives/edgar/data/1132924/000119312526155848/cht-20251231.htm) · FY2025 Form 20-F, accession 0001193125-26-155848 · F_dcfa3210-27a1-45ad-ad5a-97b2387fe0ac · 2026-04-15

SHA-256 `a776052e0bfa073139c62d20c3e086f65bfd133f32fd7c3d7eca36c2cd86a7b7`

## 模擬控制證據

**未釐清** · 候選版本端到端復原及回復原版的見證紀錄

行動網路韌性工程師 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 以簽署測試紀錄核對控制器、版本及用戶端結果，釐清不一致的版本資訊。

## 限制

尚無現場成效、中斷減少、採購價值或上線安全的證明。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2412-failover · tw-portfolio/1.0

`TW-d3fb37f9f51ecfb4095afbe94a5ad8579da8ca1476339fea4aa6f0585dcc91d9`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `11cbf027c76f66ee775b1748ceb6923e8905e418ebab027d4deb7d4856e7cc11`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
