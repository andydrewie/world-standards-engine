# ECO-17 · UMC · Process chemical decision

**Switch to R2 · Review required**

Pilot checks · TW-PILOT-7 · Trial date 2027-01-15 · Evidence through 2026-12-12

This fictional Taiwan trial uses public descriptions of buyer practices. The result gives no authority to operate.

## Lowest eligible cost · Keep R1

| Plan | Supplier and lot | Lead days | Result | Eligible | Estimate | Premium | Total |
| --- | --- | ---: | --- | --- | ---: | ---: | ---: |
| Switch to R2 | Fictional North · N-204 | 5 | Review required | No | NT$160,000 | NT$0 | NT$160,000 |
| Keep R1 | Fictional North · N-118 | 7 | Ready within scope | Yes | NT$220,000 | NT$0 | NT$220,000 |
| Use reserve B1 | Fictional East · E-302 | 3 | Ready within scope | Yes | NT$310,000 | NT$0 | NT$310,000 |

Pricing date 2026-12-12 · Horizon 2027-02-15

Stock covers 10 days. Only eligible plans enter the cost comparison. Totals cover the first month of estimated remediation plus any R2 premium. These scenario estimates lack calibration and exclude interruption losses.

## Before committing

- **Switch to R2 · Customer consent · Unmet** · Account lead · Request written consent for this formulation and pilot line. (`prerequisite-unmet`)
- **Switch to R2 · Supplier safety sheet · Unresolved** · Supplier · Obtain the matching safety data sheet before supply or verify every shared-sheet condition in Article 14. (`requirement-evidence-missing`)

Verify the signed terms, actual formulation, site evidence and professional review before operational use.

## Findings and interpretations

| Rule | Switch to R2 | Keep R1 | Use reserve B1 | Reading |
| --- | --- | --- | --- | --- |
| Customer consent · `contract.change.consent` | Unmet | Outside rule scope | Outside rule scope | `trial.C1` |
| Stock cover · `internal.change.continuity` | Met | Met | Met | `trial.BC1` |
| Controller build · `internal.change.controller` | Met | Met | Met | `trial.OT1` |
| Supplier & lot release · `internal.change.quality` | Met | Met | Met | `trial.Q1` |
| Short-chain disclosure · `tsmc.change.disclosure` | Outside rule scope | Outside rule scope | Outside rule scope | `tsmc.pfas` |
| Corporate and fab review · `tsmc.change.esh` | Outside rule scope | Outside rule scope | Outside rule scope | `tsmc.esh` |
| Laboratory report · `tsmc.change.lab` | Outside rule scope | Outside rule scope | Outside rule scope | `tsmc.lab` |
| PFAS declaration · `tsmc.change.pfas` | Outside rule scope | Outside rule scope | Outside rule scope | `tsmc.pfas` |
| Workplace access · `tw.change.access` | Met | Met | Met | `tw.sds.provision.1` |
| Supplier safety sheet · `tw.change.sheet` | Unresolved | Met | Met | `tw.sds.provision.1` |
| Change acknowledgment · `umc.change.ack` | Met | Outside rule scope | Outside rule scope | `umc.change` |
| PFAS declaration · `umc.change.pfas` | Met | Outside rule scope | Outside rule scope | `umc.pfas` |

- **`trial.BC1`** · 1.0.0 · Do not schedule a trial with an interruption. The measured days of available stock must cover the assumed delivery lead time, including the last day. No buffer is imposed in this example.
  - BC1 · `urn:wse:trial:terms:1` · `cases/change/terms.json`
- **`trial.C1`** · 1.0.0 · The fictional customer requires written consent before the trial of a newly introduced formulation. Consent covers the named formulation and line only.
  - C1 · `urn:wse:trial:terms:1` · `cases/change/terms.json`
- **`trial.OT1`** · 1.0.0 · Use only a dosing controller whose scoped inventory matches the qualified hardware and firmware version and the independently supplied reference digest. A confirmed mismatch stops this plan. Only inventory fit is tested.
  - OT1 · `urn:wse:trial:terms:1` · `cases/change/terms.json`
- **`trial.Q1`** · 1.0.0 · The fictitious plant requires an affirmative supplier-approval report for the exact revision and a quality release against the proposed pilot lot. An approval for another revision does not answer this question.
  - Q1 · `urn:wse:trial:terms:1` · `cases/change/terms.json`
- **`tsmc.esh`** · 1.0.0 · Require recorded corporate and fab environmental, safety and health review for the proposed material change. A confirmed pending review prevents progression.
  - pp. 62, 64 and 173 · New Material Review and Chemical Management · [tsmc-sustainability-fy2025-zh @ 1.0.0](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-c.pdf) · [tsmc-sustainability-fy2025-en @ 1.0.0](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf)
- **`tsmc.lab`** · 1.0.0 · Check for evidence of an applicable laboratory report separately from environmental and safety review and the PFAS declaration.
  - p. 64 · Raw Material Hazardous Substance Testing · [tsmc-sustainability-fy2025-zh @ 1.0.0](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-c.pdf) · [tsmc-sustainability-fy2025-en @ 1.0.0](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf)
- **`tsmc.pfas`** · 1.0.0 · For a new raw material, an established longer-chain finding defeats the screen. If only shorter PFAS are present, disclosure is a separate prerequisite. Missing or conflicting classification leaves fit unresolved.
  - pp. 62–63 · Green Procurement Program and PFAS Source Control · [tsmc-sustainability-fy2025-zh @ 1.0.0](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-c.pdf) · [tsmc-sustainability-fy2025-en @ 1.0.0](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf)
- **`tw.sds.provision.1`** · 1.0.0 · For this covered mixture, the supplier must provide the applicable safety data sheet before supply. The employer must provide it to workers and place it within easy reach at the workplace. A shared sheet is possible under Article 14.
  - N0060054 Articles 1–4, 12–15, 15-1, 17(1)(3), 23 · N0060001 Articles 1–4, 10 · A0030133 Articles 13–14 · [tw.mol.sds.2026 @ 2026-08-26](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=N0060054) · [tw.osh.10 @ 2025-12-19](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=N0060001) · [tw.time.13 @ 2004-05-19](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=A0030133)
- **`umc.change`** · 1.0.0 · Check signed return for a known distribution and receipt. Treat customer approval of the proposed change as an independent question.
  - p. 89 (PDF 90) · §2.2.2 Quality Management System · [umc-sustainability-fy2025-zh @ 1.0.0](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Reports/CS_Reort_chinese_pdf/2025_CSR_report_chi/UMC-2025-CH-elink.pdf) · [umc-sustainability-fy2025-en @ 1.0.0](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Reports/CS_Report_English_pdf/2025_CSR_report_eng/UMC-2025-EN-elink.pdf)
- **`umc.pfas`** · 1.0.0 · A confirmed UMC C5 or higher finding defeats new introduction. Below C5 clears only this narrow screen. Missing or conflicting classification requires review.
  - p. 94 (PDF 95) · PFAS Management · [umc-sustainability-fy2025-zh @ 1.0.0](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Reports/CS_Reort_chinese_pdf/2025_CSR_report_chi/UMC-2025-CH-elink.pdf) · [umc-sustainability-fy2025-en @ 1.0.0](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Reports/CS_Report_English_pdf/2025_CSR_report_eng/UMC-2025-EN-elink.pdf)

## Assumptions

- Domestic wholesaler supplies industrial cleaning mixtures with two hazardous constituents to a Taiwanese employing fab. Independent health-hazard classification, no Article 4 exclusion or secrecy claim.
- Workers read Chinese. No supplementary language needed. Timely sheet review and other content fields assumed. The workplace and pre-supply checks are separate.
- Published FY2025 practices are adopted only for the simulated screen. No intervening changes assumed. New introduction and receipt of the change procedure apply to R2 only.
- Evidence on file is assumed valid through trial start unless replaced. Neither public company has represented the pilot, its customer, the terms or any private approval.

## Open areas

- Site permits, engineering controls, training and other worker duties
- Full supplier specifications, signed contracts, actual formulation and plant commissioning
- Environmental releases, market rules, lifecycle footprint and full business costs

## Evidence and replay

`ECO-17-81bdaf33fb048a788353994dda4d5ba1af4ac36c620ef728876c89882214e66f` · `umc-trial` · `cases/change/pilot.json`

```json
{"access":"yes","acknowledgment":"yes","approval":"current","company":"umc","composition":"clear","consent":"dated","days":10,"esh":"yes","firmware":"dated","knowledge":"2026-12-12","lab":"yes","premium":0,"quality":"yes","scope":"pilot","sheet":"dated"}
```

### Switch to R2 · N-204

- `sheet` · 2026-12-12 `old`
- `consent` · 2026-12-12 `no`
- `firmware` · 2026-12-12 `current`
- Supplier approval · xBRL-JSON · 2026-12-12 · `cases/change/evidence/approval-current.json` · `2fe6fcbf80876a0d7d06b36278a8c60af3b2b494375eeb5b35e4d62be1a63dca`
  - SupplierApprovalPresent · R2 · Matched facts `umc-R2=true`
- Remediation estimate · xBRL-JSON · 2026-12-12 · `cases/change/evidence/estimate-switch.json` · `87157f61df99b23e2a2fe7e5356c33ac66f73da72c58f5c5b6a96c91ab4fe81f`
  - RemediationCostEstimate · `umc-R2` · 2027-01-15T00:00:00/2027-02-15T00:00:00 · TWD 160000
  - `cases/change/evidence/estimate-scope.json` · Arelle 2.48.1 · `wse-xbrl-json@1.0.0`
- DC-7 dosing controller · CycloneDX 1.6 · 2026-12-12 · `cases/change/evidence/controller-current.cdx.json` · `2cf5a1af197d6ae827d4f6e17205b5c578497c980706c48ee8de73852c8cdf76`
  - trial:dc7 · H2 · 3.2.1
  - Reference `cases/change/evidence/qualified-controller.json` · SHA-256 `900b9497d6c7115143c9fe8a240fe6f100918b2600f2af1cd605c0ea5c765760`
  - Reported SHA-256 `900b9497d6c7115143c9fe8a240fe6f100918b2600f2af1cd605c0ea5c765760`

### Keep R1 · N-118

- `sheet` · `exact`
- `consent` · `unknown`
- `firmware` · `current`
- Supplier approval · xBRL-JSON · 2026-12-12 · `cases/change/evidence/approval-current.json` · `2fe6fcbf80876a0d7d06b36278a8c60af3b2b494375eeb5b35e4d62be1a63dca`
  - SupplierApprovalPresent · R1 · Matched facts `umc-R1=true`
- Remediation estimate · xBRL-JSON · 2026-12-12 · `cases/change/evidence/estimate-retain.json` · `4a6441d59c3c1f4a6cec4af52a3b6df7a0f822e54819a3c480ef85ba395cc386`
  - RemediationCostEstimate · `umc-R1` · 2027-01-15T00:00:00/2027-02-15T00:00:00 · TWD 220000
  - `cases/change/evidence/estimate-scope.json` · Arelle 2.48.1 · `wse-xbrl-json@1.0.0`
- DC-7 dosing controller · CycloneDX 1.6 · 2026-12-12 · `cases/change/evidence/controller-current.cdx.json` · `2cf5a1af197d6ae827d4f6e17205b5c578497c980706c48ee8de73852c8cdf76`
  - trial:dc7 · H2 · 3.2.1
  - Reference `cases/change/evidence/qualified-controller.json` · SHA-256 `900b9497d6c7115143c9fe8a240fe6f100918b2600f2af1cd605c0ea5c765760`
  - Reported SHA-256 `900b9497d6c7115143c9fe8a240fe6f100918b2600f2af1cd605c0ea5c765760`

### Use reserve B1 · E-302

- `sheet` · `exact`
- `consent` · `unknown`
- `firmware` · `current`
- Supplier approval · xBRL-JSON · 2026-12-12 · `cases/change/evidence/approval-current.json` · `2fe6fcbf80876a0d7d06b36278a8c60af3b2b494375eeb5b35e4d62be1a63dca`
  - SupplierApprovalPresent · B1 · Matched facts `umc-B1=true`
- Remediation estimate · xBRL-JSON · 2026-12-12 · `cases/change/evidence/estimate-backup.json` · `c1a3fb0c726670670a2caa16f959e18ee47c6368485b27aff756ea2a1ebac65d`
  - RemediationCostEstimate · `umc-B1` · 2027-01-15T00:00:00/2027-02-15T00:00:00 · TWD 310000
  - `cases/change/evidence/estimate-scope.json` · Arelle 2.48.1 · `wse-xbrl-json@1.0.0`
- DC-7 dosing controller · CycloneDX 1.6 · 2026-12-12 · `cases/change/evidence/controller-current.cdx.json` · `2cf5a1af197d6ae827d4f6e17205b5c578497c980706c48ee8de73852c8cdf76`
  - trial:dc7 · H2 · 3.2.1
  - Reference `cases/change/evidence/qualified-controller.json` · SHA-256 `900b9497d6c7115143c9fe8a240fe6f100918b2600f2af1cd605c0ea5c765760`
  - Reported SHA-256 `900b9497d6c7115143c9fe8a240fe6f100918b2600f2af1cd605c0ea5c765760`

### Facts sent to Lean

| Fact | Switch to R2 | Keep R1 | Use reserve B1 |
| --- | --- | --- | --- |
| `access` | yes | yes | yes |
| `acknowledgment` | yes | yes | yes |
| `configuration` | yes | yes | yes |
| `consent` | no | unknown | unknown |
| `covered` | yes | yes | yes |
| `coversLead` | yes | yes | yes |
| `differentConcentration` | unknown | unknown | unknown |
| `digest` | yes | yes | yes |
| `disclosed` | unknown | unknown | unknown |
| `esh` | yes | yes | yes |
| `exact` | no | yes | yes |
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
| `tsmc` | no | no | no |
| `tsmcScreen` | yes | yes | yes |
| `umc` | yes | yes | yes |
| `umcScreen` | yes | yes | yes |
| `workerLanguage` | yes | yes | yes |

## Verification boundary

Lean checks eligibility and exclusion of unsettled requirements under declared premises. Professionals must assess the interpretation, source currency, and accuracy of inputs. The proofs do not authenticate records, validate mappings or establish plant safety.

- `research/enterprise/safety.json` · `research/enterprise/buyers.json` · `cases/change/terms.json`
- `cases/change/rules.json` · `wse/change_inputs.py` · `engine/Wse/ChangeTargets.lean`
- Lean SHA-256 · `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`
- Evaluator input SHA-256 · `5448c58bd22dc9a92bb209e23238f8c2688d07e091bab3cecab0561e9286d18d`
- `Wse.ChangeProofs.eligibleRequiresCompleteAssessment`
- `Wse.ChangeProofs.unsettledRequirementExcludesOption`
- `Wse.ChangeProofs.rankingRequiresReadyId`
