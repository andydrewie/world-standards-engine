# Taiwan 20 public evidence

**Credit** — Financial Supervisory Commission, Securities and Futures Bureau (金融監督管理委員會證券期貨局), via the [Taiwan Stock Exchange OpenAPI](https://openapi.twse.com.tw/v1/swagger.json), under [Open Government Data License Taiwan 1.0](https://data.gov.tw/license). WSE selected and mapped fields for this research. Keep this attribution with derivatives. No regulatory endorsement, private approvals or project license follow from the data license.

On 12 December 2026 in Taiwan we obtained seven original JSON responses by HTTPS. The [source ledger](sources.json) gives each response's URL, version (ETag), byte length, SHA-256, HTTP response and last-modification times in UTC, and table issue date in Taiwan. The [acquisition record](acquisition.json) matches each table to a free licensed dataset in the [government catalog](https://data.gov.tw/datasets/export/csv?type=dataset), whose notes reference the same TWSE OpenAPI specification. See the open-data exception in the [TWSE terms](https://www.twse.com.tw/zh/page/terms/use.html). These permissions concern the named datasets only.

| TWSE table | Table date | Cohort rows | What it supports |
| --- | --- | ---: | --- |
| [t187ap03_L](https://data.gov.tw/dataset/18419) | 2026-12-11 | 20 | Listed issuer name, business ID, industry code, capital and shares |
| [t187ap05_L](https://data.gov.tw/dataset/18420) | 2026-12-11 | 17 | November 2026 sales, comparatives, industry and issuer notes |
| [t187ap07_L_ci](https://data.gov.tw/dataset/94831) | 2026-12-12 | 17 | Q3 2026 balance sheet, general industry |
| [t187ap07_L_fh](https://data.gov.tw/dataset/94832) | 2026-12-12 | 3 | Q3 2026 balance sheet, financial holdings |
| [t187ap46_L_1](https://data.gov.tw/dataset/155865) | 2026-12-12 | 20 | 2025 emissions, scope-specific boundaries and verification indicators |
| [t187ap46_L_2](https://data.gov.tw/dataset/155866) | 2026-12-12 | 20 | 2025 share of renewable energy in total energy, scope notes and verification field |
| [t187ap46_L_5](https://data.gov.tw/dataset/155869) | 2026-12-12 | 20 | 2025 average employee salary in thousands per person |

## Read a record

Open [2303.json](2303.json). Each fact points to its exact source key, Chinese field, table date, period, unit and boundary. Find the same source key under `native` for original field strings and a zero-based row index. Personal contacts and unused workforce details are omitted. The full row and retained projection have distinct hashes when fields were omitted. Row digests use sorted, compact UTF-8 JSON with non-ASCII text preserved. Body digests use the original response bytes. These are exchange disclosures. A WSE XBRL transformation must stay identified separately from an issued filing.

* ROC dates 1151211 and 1151212 become 11 and 12 December 2026. Report year 114 is 2025. The moment observed can be later than the table date. A date in the decision scenario is separately specified.
* The listed issuer's paid-in capital reconciles with the reported TWD 10 par value times ordinary **plus preferred** shares for all 20. Financial holding industry names use the dedicated balance sheet title. The three holdings have no row in this monthly sales table.
* The API schema omits the sales and balance sheet monetary scale. Compare like units within each table and observe that a financial statement amount cannot establish funds available to a parent, subsidiary or site. Reconcile with the original filing and units before any currency conversion or legal threshold test.
* For emissions, the numeric observation and the reported verification flag are separate. A flag cannot establish opinion criteria, population, engagement terms or permitted reliance. For energy, preserve the distinction between covered operations and certified sites. UMC's 23.7% of energy differs from the 25.1% electricity figure in its boundary note. Only exact full-boundary phrases map to group or parent. Read the full field for all narrower, mixed or qualified populations.
* Quanta reports N/A for Scope 3 and Evergreen Marine for renewable share. Both are retained as absent. Missing information never becomes a numerical zero. With these exclusions the 117 rows yield 392 numeric observations.

## Replay and update

From the repository root run `python cases/tw20/public/verify.py` to check the pinned extracts, source references, field mappings, cohort and arithmetic offline. The release also ran `python cases/tw20/public/verify.py --originals PATH` against a private local directory holding each exact HTTPS body as `<table>.json`. That mode checks all seven full digests and projects rows again. A public extract cannot independently recreate omitted rows.

For a separate new acquisition, use `python cases/tw20/public/verify.py --acquire NEW_PRIVATE_DIRECTORY` outside the checkout. It prints current response hashes without substituting them for this release. Rolling tables may already differ. Keep full files private, preserve this vintage, review any new date, boundary, field and rights changes, then create new versioned records and replay dependent decisions.

The [access log](acquisition.json) also lists optional ESG feeds excluded from this investigation. Eleven OpenAPI requests returned HTTP 307 with denial pages. Seven alternative government-listed CSV resources returned denial HTML despite HTTP 200 and two returned HTTP 403. No contents from those requests entered the assessments. Obtain authorized dated files or a newly permitted official route before using those datasets.
