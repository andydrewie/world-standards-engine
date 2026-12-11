# ECO-17 · TSMC · 製程化學品變更決策

**改用 R2 · 受阻**

試驗線指定查核 · TW-PILOT-7 · 試驗日期 2027-01-15 · 資料截止 2026-12-18

本案為臺灣試驗線假設情境，參考買方公開資料。此結果不構成任何操作授權。

## 合格方案中成本最低 · 沿用 R1

| 方案 | 供應商與批次 | 交期天數 | 結果 | 合格 | 改善估計 | 加價 | 合計 |
| --- | --- | ---: | --- | --- | ---: | ---: | ---: |
| 改用 R2 | Fictional North · N-204 | 5 | 受阻 | 否 | NT$160,000 | NT$0 | NT$160,000 |
| 沿用 R1 | Fictional North · N-118 | 7 | 評估範圍內可行 | 是 | NT$220,000 | NT$0 | NT$220,000 |
| 啟用備援 B1 | Fictional East · E-302 | 3 | 評估範圍內可行 | 是 | NT$310,000 | NT$0 | NT$310,000 |

估價日 2026-12-12 · 估算截止 2027-02-15

庫存可支應 10 天。僅合格方案參與成本比較。總額含首月改善成本估計，R2 另計加價。情境估算未經校準，未計停工損失。

## 決策前待辦事項

- **改用 R2 · 控制器版本 · 受阻** · 營運技術資安 · 核對 DC-7 清單與已驗證的韌體雜湊，或重新驗證。 (`mandatory-constraint-unmet`)

實際採用前，請核對簽署條款、實際配方與現場證據，並完成專業審查。

## 查核結果與判讀

| 規則 | 改用 R2 | 沿用 R1 | 啟用備援 B1 | 判讀 |
| --- | --- | --- | --- | --- |
| 客戶同意 · `contract.change.consent` | 符合 | 不適用 | 不適用 | `trial.C1` |
| 庫存保障 · `internal.change.continuity` | 符合 | 符合 | 符合 | `trial.BC1` |
| 控制器版本 · `internal.change.controller` | 受阻 | 符合 | 符合 | `trial.OT1` |
| 供應商及批次放行 · `internal.change.quality` | 符合 | 符合 | 符合 | `trial.Q1` |
| 短鏈揭露 · `tsmc.change.disclosure` | 不適用 | 不適用 | 不適用 | `tsmc.pfas` |
| 公司及廠區審查 · `tsmc.change.esh` | 符合 | 不適用 | 不適用 | `tsmc.esh` |
| 實驗室報告 · `tsmc.change.lab` | 符合 | 不適用 | 不適用 | `tsmc.lab` |
| PFAS 聲明 · `tsmc.change.pfas` | 符合 | 不適用 | 不適用 | `tsmc.pfas` |
| 工作場所取用 · `tw.change.access` | 符合 | 符合 | 符合 | `tw.sds.provision.1` |
| 供應商安全資料表 · `tw.change.sheet` | 符合 | 符合 | 符合 | `tw.sds.provision.1` |
| 變更文件簽收 · `umc.change.ack` | 不適用 | 不適用 | 不適用 | `umc.change` |
| PFAS 聲明 · `umc.change.pfas` | 不適用 | 不適用 | 不適用 | `umc.pfas` |

- **`trial.BC1`** · 1.0.0 · 試驗不得中斷生產。庫存可用天數必須大於或等於假設的交期天數，無額外緩衝。
  - BC1 · `urn:wse:trial:terms:1` · `cases/change/terms.json`
- **`trial.C1`** · 1.0.0 · 虛構客戶要求在試用新配方前取得書面同意。同意僅涵蓋指定配方及試驗線。
  - C1 · `urn:wse:trial:terms:1` · `cases/change/terms.json`
- **`trial.OT1`** · 1.0.0 · 試驗用加藥控制器清單必須與已驗證的硬體、韌體版本及獨立參照雜湊相符。確認不符即停止該方案。僅查核清單。
  - OT1 · `urn:wse:trial:terms:1` · `cases/change/terms.json`
- **`trial.Q1`** · 1.0.0 · 試驗廠要求有相符版本的供應商核准報告，並確認特定批次已通過品質放行。其他版本不能代替。
  - Q1 · `urn:wse:trial:terms:1` · `cases/change/terms.json`
- **`tsmc.esh`** · 1.0.0 · 本案要求取得企業環安衛及廠區工安環保審核的紀錄。已知尚未完成時，後續評估須待審核通過。
  - pp. 62, 64 and 173 · New Material Review and Chemical Management · [tsmc-sustainability-fy2025-zh @ 1.0.0](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-c.pdf) · [tsmc-sustainability-fy2025-en @ 1.0.0](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf)
- **`tsmc.lab`** · 1.0.0 · 檢查這次變更的適用實驗室報告。環安衛審核及 PFAS 聲明須另行確認。
  - p. 64 · Raw Material Hazardous Substance Testing · [tsmc-sustainability-fy2025-zh @ 1.0.0](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-c.pdf) · [tsmc-sustainability-fy2025-en @ 1.0.0](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf)
- **`tsmc.pfas`** · 1.0.0 · 僅就新引進製程原料判斷。已確認含大於四個碳氟鏈的 PFAS 時，不符合篩選條件。若僅含四個碳氟鏈及以下的 PFAS，仍須揭露。分類不明或證據衝突時需複核。
  - pp. 62–63 · Green Procurement Program and PFAS Source Control · [tsmc-sustainability-fy2025-zh @ 1.0.0](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-c.pdf) · [tsmc-sustainability-fy2025-en @ 1.0.0](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf)
- **`tw.sds.provision.1`** · 1.0.0 · 本案假設混合物適用本規則。供應者應於供應前提供適用的安全資料表。雇主應提供給勞工，並置於工作場所易取得之處。符合第十四條條件時得共用同一份資料表。
  - N0060054 Articles 1–4, 12–15, 15-1, 17(1)(3), 23 · N0060001 Articles 1–4, 10 · A0030133 Articles 13–14 · [tw.mol.sds.2026 @ 2026-08-26](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=N0060054) · [tw.osh.10 @ 2025-12-19](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=N0060001) · [tw.time.13 @ 2004-05-19](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=A0030133)
- **`umc.change`** · 1.0.0 · 確認已收件後，檢查供應商是否已簽署並回傳文件。客戶對變更案的同意另行評估。
  - p. 89 (PDF 90) · §2.2.2 Quality Management System · [umc-sustainability-fy2025-zh @ 1.0.0](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Reports/CS_Reort_chinese_pdf/2025_CSR_report_chi/UMC-2025-CH-elink.pdf) · [umc-sustainability-fy2025-en @ 1.0.0](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Reports/CS_Report_English_pdf/2025_CSR_report_eng/UMC-2025-EN-elink.pdf)
- **`umc.pfas`** · 1.0.0 · 已確定屬聯電 C5 以上（含 C5）的 PFAS 時，不符合新引進條件。低於 C5 只代表通過這項篩選，分類缺漏或衝突時須複核。
  - p. 94 (PDF 95) · PFAS Management · [umc-sustainability-fy2025-zh @ 1.0.0](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Reports/CS_Reort_chinese_pdf/2025_CSR_report_chi/UMC-2025-CH-elink.pdf) · [umc-sustainability-fy2025-en @ 1.0.0](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Reports/CS_Report_English_pdf/2025_CSR_report_eng/UMC-2025-EN-elink.pdf)

## 前提

- 境內批發商提供含兩種危害成分的工業清洗液。假設適用臺灣健康危害分類，無第四條排除或保密例外。
- 假設勞工能閱讀中文，不需補充外文。其餘內容及定期檢討已完成。分開檢查供應前提供與現場取用。
- 僅為模擬採用兩家公司 2025 年報告所述做法。假設期間內規範未變，只有 R2 為新導入且收到變更程序。
- 假設證據在試驗前持續有效，除非有新紀錄取代。兩家公司均未證實此項試驗或相關合約、客戶及核准。

## 未涵蓋事項

- 廠區許可、工程控制、訓練與其他勞安義務
- 完整供應規格、已簽合約、實際配方與設備驗收
- 排放、市場規範、生命週期足跡及完整營運成本

## 證據與重現

`ECO-17-5308728d02693428b93cbd070703259e84f79f52f1054cc64b5d15503c3c3967` · `tsmc-trial` · `cases/change/pilot.json`

```json
{"access":"yes","acknowledgment":"yes","approval":"current","company":"tsmc","composition":"clear","consent":"dated","days":10,"esh":"yes","firmware":"dated","knowledge":"2026-12-18","lab":"yes","premium":0,"quality":"yes","scope":"pilot","sheet":"dated"}
```

### 改用 R2 · N-204

- `sheet` · 2026-12-12 `old` → 2026-12-15 `exact`
- `consent` · 2026-12-12 `no` → 2026-12-15 `yes`
- `firmware` · 2026-12-12 `current` → 2026-12-18 `changed`
- 供應商核准 · 2026-12-12 · `cases/change/evidence/approval-current.json` · `2fe6fcbf80876a0d7d06b36278a8c60af3b2b494375eeb5b35e4d62be1a63dca`
  - SupplierApprovalPresent · R2 · 相符事實 `tsmc-R2=true`
- 改善成本 · 2026-12-12 · `cases/change/evidence/estimate-switch.json` · `87157f61df99b23e2a2fe7e5356c33ac66f73da72c58f5c5b6a96c91ab4fe81f`
  - RemediationCostEstimate · `tsmc-R2` · 2027-01-15T00:00:00/2027-02-15T00:00:00 · TWD 160000
  - `cases/change/evidence/estimate-scope.json` · Arelle 2.48.1 · `wse-xbrl-json@1.0.0`
- 控制器清單 · 2026-12-18 · `cases/change/evidence/controller-changed.cdx.json` · `d28b124aa12102f73ba82b5523a01f063d3adae722a321542d203a67218214a5`
  - `firmwareDigestMismatch`
  - trial:dc7 · H2 · 3.2.1
  - 參照 `cases/change/evidence/qualified-controller.json` · SHA-256 `900b9497d6c7115143c9fe8a240fe6f100918b2600f2af1cd605c0ea5c765760`
  - 清單聲明 `e1528e7b405ebd6aa05d6a307c0d4c376ad1783dd803da04c5eb44434b8cad05`

### 沿用 R1 · N-118

- `sheet` · `exact`
- `consent` · `unknown`
- `firmware` · `current`
- 供應商核准 · 2026-12-12 · `cases/change/evidence/approval-current.json` · `2fe6fcbf80876a0d7d06b36278a8c60af3b2b494375eeb5b35e4d62be1a63dca`
  - SupplierApprovalPresent · R1 · 相符事實 `tsmc-R1=true`
- 改善成本 · 2026-12-12 · `cases/change/evidence/estimate-retain.json` · `4a6441d59c3c1f4a6cec4af52a3b6df7a0f822e54819a3c480ef85ba395cc386`
  - RemediationCostEstimate · `tsmc-R1` · 2027-01-15T00:00:00/2027-02-15T00:00:00 · TWD 220000
  - `cases/change/evidence/estimate-scope.json` · Arelle 2.48.1 · `wse-xbrl-json@1.0.0`
- 控制器清單 · 2026-12-12 · `cases/change/evidence/controller-current.cdx.json` · `2cf5a1af197d6ae827d4f6e17205b5c578497c980706c48ee8de73852c8cdf76`
  - trial:dc7 · H2 · 3.2.1
  - 參照 `cases/change/evidence/qualified-controller.json` · SHA-256 `900b9497d6c7115143c9fe8a240fe6f100918b2600f2af1cd605c0ea5c765760`
  - 清單聲明 `900b9497d6c7115143c9fe8a240fe6f100918b2600f2af1cd605c0ea5c765760`

### 啟用備援 B1 · E-302

- `sheet` · `exact`
- `consent` · `unknown`
- `firmware` · `current`
- 供應商核准 · 2026-12-12 · `cases/change/evidence/approval-current.json` · `2fe6fcbf80876a0d7d06b36278a8c60af3b2b494375eeb5b35e4d62be1a63dca`
  - SupplierApprovalPresent · B1 · 相符事實 `tsmc-B1=true`
- 改善成本 · 2026-12-12 · `cases/change/evidence/estimate-backup.json` · `c1a3fb0c726670670a2caa16f959e18ee47c6368485b27aff756ea2a1ebac65d`
  - RemediationCostEstimate · `tsmc-B1` · 2027-01-15T00:00:00/2027-02-15T00:00:00 · TWD 310000
  - `cases/change/evidence/estimate-scope.json` · Arelle 2.48.1 · `wse-xbrl-json@1.0.0`
- 控制器清單 · 2026-12-12 · `cases/change/evidence/controller-current.cdx.json` · `2cf5a1af197d6ae827d4f6e17205b5c578497c980706c48ee8de73852c8cdf76`
  - trial:dc7 · H2 · 3.2.1
  - 參照 `cases/change/evidence/qualified-controller.json` · SHA-256 `900b9497d6c7115143c9fe8a240fe6f100918b2600f2af1cd605c0ea5c765760`
  - 清單聲明 `900b9497d6c7115143c9fe8a240fe6f100918b2600f2af1cd605c0ea5c765760`

### 傳入 Lean 的事實

| 事實 | 改用 R2 | 沿用 R1 | 啟用備援 B1 |
| --- | --- | --- | --- |
| `access` | yes | yes | yes |
| `acknowledgment` | yes | yes | yes |
| `configuration` | yes | yes | yes |
| `consent` | yes | unknown | unknown |
| `covered` | yes | yes | yes |
| `coversLead` | yes | yes | yes |
| `differentConcentration` | unknown | unknown | unknown |
| `digest` | no | yes | yes |
| `disclosed` | unknown | unknown | unknown |
| `esh` | yes | yes | yes |
| `exact` | yes | yes | yes |
| `lab` | yes | yes | yes |
| `language` | yes | yes | yes |
| `names` | unknown | unknown | unknown |
| `new` | yes | no | no |
| `provided` | yes | yes | yes |
| `quality` | yes | yes | yes |
| `received` | yes | no | no |
| `sameConstituents` | unknown | unknown | unknown |
| `sameHazards` | unknown | unknown | unknown |
| `sameType` | unknown | unknown | unknown |
| `sameUse` | unknown | unknown | unknown |
| `short` | no | no | no |
| `supplierApproved` | yes | yes | yes |
| `tsmc` | yes | yes | yes |
| `tsmcScreen` | yes | yes | yes |
| `umc` | no | no | no |
| `umcScreen` | yes | yes | yes |
| `workerLanguage` | yes | yes | yes |

## 驗證界限

Lean 依模型前提檢查合格條件及未決要求對資格的影響。判讀、來源時效與輸入正確性仍需專業查核。證明無法確認紀錄真偽、資料轉換正確性或工廠安全。

- `research/enterprise/safety.json` · `research/enterprise/buyers.json` · `cases/change/terms.json`
- `cases/change/rules.json` · `wse/change_inputs.py` · `engine/Wse/ChangeTargets.lean`
- Lean SHA-256 · `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`
- 評估輸入 SHA-256 · `5ac257ced7a81d5f2b3a782a0509ef22bd7046fe10ec9f2f59f6934d03674fd3`
- `Wse.ChangeProofs.eligibleRequiresCompleteAssessment`
- `Wse.ChangeProofs.unsettledRequirementExcludesOption`
- `Wse.ChangeProofs.rankingRequiresReadyId`
