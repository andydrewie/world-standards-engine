# WSE-027 Taiwan assurance evidence fit

Can an externally issued opinion support one selected FY2025 Scope 1 assertion? This investigation compares the evidence for the exact issuer, metric, value, unit, reporting period, site population, criteria and assurance level. The proposed option reuses the selected evidence. The second option collects missing scoped evidence and remains open until it is available.

## Public results

| Company and evidence selected | Result | Basis |
| --- | --- | --- |
| TSMC, July sustainability report assurance | Blocked for the selected direct-verification use | DNV-2026-ASR-850652 used ISAE 3000 (Revised) and DNV Verisustain for the sustainability report. Its scope excludes GHG verification and refers to two separate opinions. |
| TSMC, October GHG verification opinion | Ready for the opinion's own Scope 1 assertion | C882931-2025-AG-TWN-DNV-Rev.1 states 2,196,516 tCO₂e for 1 January through 31 December 2025, with 39 parent operating sites and 22 consolidated subsidiaries covered by the opinion. The report identifies the sites in Annex A, ISO 14064-1:2018 inventory criteria and ISO 14064-3:2019 procedure, and a reasonable-assurance conclusion for Scope 1 and 2. |
| UMC, June sustainability report assurance | Blocked for the selected direct-verification use | SGS used AA1000AS v3 Type 2 High for its report engagement. For emissions assured by others, SGS checked transcription from those sources. |
| UMC, underlying GHG verification opinion | Review required | The issuer reports 435,398 tCO₂e for the parent and FY2025 consolidated subsidiaries and describes separate verification. The exact signed scope and conclusion for that assertion were unavailable in the reviewed public material. |

Read TSMC's sustainability report at printed pages 97, 102 and 236 and the October opinion at PDF pages 1–2 and Annex A. The matching number in the sustainability report provides a cross-reference. A comparison of the report's operational-control population with the October opinion's listed population remains open. The October opinion is a separately identified document. The two earlier opinions referenced on page 236 have their own identifiers. [TSMC sustainability report](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) · [DNV verification opinion](https://esg.tsmc.com/file/public/ISO14064_TSMC_2025(1).pdf)

Read UMC's report at printed pages 104 and 213 and the SGS PDF at pages 1, 2 and 4. Page 2 limits the treatment of underlying emissions evidence. The UMC issuer report and public certificate index were checked for the separately scoped original. To clear the evidence gap, obtain the verification record or records with exact dates, entity and site coverage, Scope 1 quantity, criteria, level and intended-use terms. [UMC sustainability report](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Reports/CS_Report_English_pdf/2025_CSR_report_eng/UMC-2025-EN-elink.pdf) · [SGS assurance statement](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Chapters/2025/UMC_UMC%20report%20assurance_2025.pdf) · [UMC certificate index](https://www.umc.com/en/Download/awards_and_certificates)

## Scope and authority

The signed opinions establish which procedures and criteria their issuers name for their engagements. The WSE research policy admits direct verification evidence only when the dated evidence fits the selected assertion. Direct verification here means verification of the underlying GHG assertion rather than transcription alone. The October DNV opinion describes use of verification opinions from other bodies in its procedures. DNV's signed publication limits the opinion to the information and engagement conditions and disclaims third-party reliance.

The project records bibliographic metadata for the named standards and its own evidence-fit rules. Third-party normative text, publisher document bytes and interview or working-paper materials stay outside the repository. Actual reliance or republication requires the relevant rights and intended-use terms. Taiwanese legal adequacy would require the applicable regulatory instrument or written designation, effective dates, scope, provider eligibility and practitioner review. The separate T4 edition-verification gate remains partial. [IAASB](https://www.iaasb.org/publications/international-standard-assurance-engagements-isae-3000-revised-assurance-engagements-other-audits-or) · [AccountAbility](https://www.accountability.org/standards/aa1000-assurance-standard/) · [ISO](https://www.iso.org/standard/66455.html) · [Taiwan edition verification requirements](../../taiwan/law/edition-verification-requirements.json)

Issue, subject and observation dates serve distinct purposes. The FY2025 sources were observed on 11 December 2026. Set a knowledge date before observation or an action date before issue to see the opinion remain unresolved in that snapshot. The variants for mismatched period, criteria, population or assurance level are synthetic, independently labeled and scoped to the selected option. The related Reporting Fact Reuse workflow separately evaluates statements, scope and comparability. [Source and interpretation records](bundle.json) · [Scoped evidence mappings](evidence.json) · [Issuer source records](../../taiwan/companies)

## Reproduce

Build the pinned Lean evaluator and install repository dependencies using the reviewed setup. Start the explorer and open `/taiwan`. Select either company, then **Assurance evidence fit**. Switch between published sustainability assurance and the scoped verification opinion. Changing the requested period, population or level reruns the same evaluator. The English and Traditional Chinese briefs include the selected document's source, findings and evaluator input and binary hashes. [Repository setup](../../../docs/REPOSITORY_SETUP.md) · [Workflow choices](workflow.json) · [Lean boundary](../../../engine/README.md)

```sh
python -m wse --company tsmc --workflow assurance-evidence-fit \
  --variant underlying --brief /tmp/wse-tsmc-assurance.md
python -m wse --company umc --workflow assurance-evidence-fit \
  --variant underlying --language zh-Hant --brief /tmp/wse-umc-assurance-zh.md
python -m wse --company tsmc --workflow assurance-evidence-fit \
  --variant underlying --inputs '{"boundary":"expanded"}'
PYTHONPATH=. python cases/investigations/assurance-ethics-tw-evidence-fit/verify.py
```

The frozen matrix contains 24 source-scoped expectations for both companies, including observed exclusions, missing documents, date cutoffs and changed inputs. The verifier checks the lock, runs the application, scores both alternatives and checks both language exports. The matrix is machine research evidence. External practitioner review is pending. [Frozen expected cases](expected-cases.json) · [Lock](expected-cases.sha256)
