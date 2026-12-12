# Taiwan evidence coverage · 臺灣企業證據範圍

[Legal identities](entities.json) · [Factory registrations](factories.json) · [Labor search](labor-search.json) · [Environment cuts](env-sources.json) · [Bank sources](banks.md) · [US investigation](rights.md)

The fixed universe contains 20 TWSE issuers and three separately identified subsidiary banks. Display names such as TCC Group Holdings and ASE Technology Holding describe the selected cohort. Match legal actors with Chinese names and eight-digit business IDs. A bank order belongs to its bank. A parent, group, joint venture, branch, registered factory and project holder can have different roles. A site match cannot establish the responsible employer or identify a particular worker.

本表列出20家上市公司及3家另行比對的子銀行。以法定中文名稱及八位數統一編號辨識主體。列名、集團關係或廠址相符均不足以認定責任或授權。零筆僅表示本次資料範圍未命中，不代表無違規。歷史案件不得作為未來方案已獲准的依據。

## Read across a row

**Factory** counts distinct registrations in the retrieved register. **Labor / OSH** counts candidate groups matching a legal name in the Ministry of Labor releases. **Held** combines mixed and substring-only groups pending identification. Counts describe research coverage. Some notices reflect multiple stages of one proceeding. A zero can reflect names, timing, data omissions or an inapplicable registry. **Selected cases** links to curated historical records for the named legal actor or an expressly identified site. **Model** denotes eligible actor configurations for specific prospective exercises under [the source mappings](../../wse/board_rules.py). All require fresh proposal evidence.

| Issuer | Legal actor | Business ID | Factory | Labor / OSH | Held | Selected cases | Model |
| --- | --- | --- | ---: | ---: | ---: | --- | --- |
| 1101 | 臺灣水泥股份有限公司 | 11913502 | 20 | 0 / 10 | 2 | — | EIA |
| 1216 | 統一企業股份有限公司 | 73251209 | 13 | 0 / 5 | 0 | — | — |
| 2002 | 中國鋼鐵股份有限公司 | 30414175 | 5 | 1 / 6 | 0 | [env](incidents/env.json) | — |
| 2303 | 聯華電子股份有限公司 | 47217677 | 7 | 9 / 0 | 0 | [labor](incidents/labor.json), [rights](incidents/rights.json) | overtime, sublicense |
| 2308 | 台達電子工業股份有限公司 | 34051920 | 12 | 0 / 2 | 1 | — | — |
| 2317 | 鴻海精密工業股份有限公司 | 04541302 | 15 | 3 / 0 | 0 | — | — |
| 2324 | 仁寶電腦工業股份有限公司 | 21222725 | 1 | 0 / 1 | 0 | — | — |
| 2330 | 台灣積體電路製造股份有限公司 | 22099131 | 41 | 7 / 1 | 2 | [labor](incidents/labor.json) | overtime, EIA, sublicense |
| 2382 | 廣達電腦股份有限公司 | 22822281 | 4 | 1 / 1 | 0 | — | — |
| 2412 | 中華電信股份有限公司 | 96979933 | 0 | 26 / 12 | 1 | [labor](incidents/labor.json) | — |
| 2454 | 聯發科技股份有限公司 | 84149961 | 1 | 1 / 0 | 0 | — | — |
| 2603 | 長榮海運股份有限公司 | 11337775 | 0 | 1 / 1 | 0 | — | — |
| 2618 | 長榮航空股份有限公司 | 23225229 | 1 | 15 / 0 | 0 | — | — |
| 2881 | 富邦金融控股股份有限公司 | 03374805 | 0 | 0 / 0 | 0 | — | — |
| 2881 ↳ bank | 台北富邦商業銀行股份有限公司 | 03750168 | 0 | 3 / 0 | 0 | [banks](incidents/banks.json) | outsourcing, OBU limits |
| 2882 | 國泰金融控股股份有限公司 | 70827406 | 0 | 0 / 0 | 0 | — | — |
| 2882 ↳ bank | 國泰世華商業銀行股份有限公司 | 04231910 | 0 | 0 / 0 | 0 | [banks](incidents/banks.json) | outsourcing, OBU limits |
| 2891 | 中國信託金融控股股份有限公司 | 80333992 | 0 | 0 / 0 | 0 | — | — |
| 2891 ↳ bank | 中國信託商業銀行股份有限公司 | 03077208 | 0 | 0 / 0 | 0 | [banks](incidents/banks.json) | outsourcing, OBU limits |
| 3231 | 緯創資通股份有限公司 | 12868358 | 6 | 6 / 2 | 2 | [labor](incidents/labor.json) | overtime |
| 3711 | 日月光投資控股股份有限公司 | 29187308 | 0 | 0 / 0 | 0 | — | — |
| 4938 | 和碩聯合科技股份有限公司 | 28689155 | 5 | 1 / 2 | 0 | — | — |
| 6505 | 台塑石化股份有限公司 | 86522210 | 4 | 0 / 3 | 6 | [env](incidents/env.json) | EIA |

## Audit boundaries on 12 December 2026

- **TWSE and FSC Securities and Futures Bureau.** [Dataset 18419](https://data.gov.tw/dataset/18419), version `6b1c6a1d-144fd1`, report date ROC 1151211. [Receipt](../../cases/tw20/public/sources.json) under `t187ap03_L`, [issuer projections](../../cases/tw20/public) preserve original fields, row indices and hashes. The [standard open data terms](https://data.gov.tw/license) apply to these Taiwan government data selections. English display names and sectors are WSE annotations. The bank relationships use the Banking Bureau group and affiliate codes, and each FSC disposition identifies its own named bank and ID. See [bank register](incidents/banks.json). The current relationship cannot prove ownership at all historical dates.
- **MOEA Industrial Development Administration.** Scanned 101,527 data rows in [factory dataset 6569](https://data.gov.tw/dataset/6569) for all 23 IDs. Required exact ID plus normalized legal-name prefix. Unicode NFKC, strip whitespace and treat 臺 as 台. Recorded 135 distinct registrations across 14 issuers. Only business names, registration identifiers, listed status and data row numbers are retained in this projection. The index says ROC 113 but delivered archive member `11510.csv` and modification date 19 November 2026 differ. [Source receipt and selected sites](labor-sites.json) preserve the discrepancy. The separate Hoping branch ID 70749465 is outside the 23 IDs. Its plant registration does not replace developer 11913502 on the [EIA record](env-sources.json).
- **Ministry of Labor, Taiwan.** Publication window 1 January 2024 to 11 December 2026 inclusive. [Labor Standards Act 109896](https://data.gov.tw/dataset/109896) and [OSH 155978](https://data.gov.tw/dataset/155978). Searched all 23 legal names across two overlapping labor resources and one OSH resource. The files lack business IDs. Allow a final parenthesized representative field. Deduplicate by subject, authority and disposition ID. Keep conflicting observations. Distinguish mixed groups and suffixes. [Evidence and exclusions](labor.md) describe site and party checks.
- **Ministry of Environment, Taiwan.** All 23 subjects screened on the published downloads. [EMS_P_46](https://data.gov.tw/dataset/34101) exposed 1,000 import-ordered rows covering penalty dates 1 July to 20 November 2026 in this snapshot. One exact business ID hit for China Steel at row 594. A further guest offset required a valid API key. [DOC_P_15](https://data.gov.tw/dataset/34106) supplied 195 rows with dates 23 March 2015 to 12 December 2023. Name search uses normalized issuer name without the final corporate suffix as a candidate substring. Rows 65, 97 and 156 matched Formosa Petrochemical’s full name. Row 103 remains abbreviated. A revoked order and the later follow-up are distinct. [Environment investigation](env.md) also checks Mailiao and EIA sources. None of these windows is a complete penalty history.
- **FSC Banking Bureau, Taiwan.** Three bank subsidiaries only. The [first index page](https://www.fsc.gov.tw/ch/home.jsp?id=131&parentpath=0,2) showed 15 titles dated 8 May 2025 to 24 September 2026. Targeted older lookups plus the recent titles yielded four [selected orders](incidents/banks.json) from 2012, 2022, 2025 and 2026. `fscReferences` are page serials. Use the orders’ own numbers and dates for legal references.
- **US federal investigation.** Targeted UMC only, Northern District of California docket 3:18-cr-00465-MMC, SEC project filing in 2016, DOJ announcements in 2018 and 2020, related later issuer disclosures, and selected GovInfo entries through January 2025. See [jurisdiction and date limits](rights.md). No cohort-wide US or other foreign enforcement search.

## Reproduce or challenge the joins

Run `python research/board/check_coverage.py` from the repository root. It checks the retained TWSE identities, labor group counts, MOENV candidate slices, FSC subsidiary and order references, US defendant mapping, factory name prefixes, uniqueness and selected labor sites. It does not re-fetch live documents. To repeat the complete factory screen, use `python research/board/check_coverage.py --registry /path/to/archive.zip` with the exact archive identified by `labor-sites.json → sources.registrycsv`. A changed digest requires a newly dated projection and review. Keep personal fields out of the repository.

Further research should prioritize the status of the Chunghwa Telecom appeal, actor and working-time regime checks for EVA Airways, and a wider authorized environmental extract with complete amendment and withdrawal histories. A labor name match at an airline does not justify transferring an ordinary manufacturing shift rule to flight crews.
