# Dated legal-entity leads for twenty issuers

[Paper](README.md) · [Rebuild](register.py) · [20 × 2 example IDs and source keys](crosswalk.json) · [LEI data and direct URLs](gleif.json) · [Primary ledger](sources.json)

**Observation cutoff 17 December 2026.** The labels come from the Taiwan study. The exact Chinese names, row indices and two invented proposal IDs per issuer are in the JSON. These real organizations have no role in the fictional transaction tests. The table says nothing about the conduct of any organization or individual.

N, P and C are the literal API exception codes `NO_KNOWN_PERSON`, `NATURAL_PERSONS` and `NON_CONSOLIDATING` respectively. Direct and ultimate return the same code per issuer here. A question mark means the search did not resolve. † marks a lapsed registration and a nonidentical primary legal-name string. ‡ marks partial corroboration. Other returned candidates have ACTIVE entity status, ISSUED registration, full entity corroboration and a literally matching name. None of those fields identifies the natural persons ultimately benefiting or controlling.

L gives a page in Apple's FY2022 supplier list, E a page in its March 2022 electricity commitment report and G a page in its March 2025 fluorinated gas commitment disclosure. A dash means no lead in these selections. 20-F marks a filing in the pinned [four-issuer coverage](../../../cases/tw20/filings/coverage.json). Coverage outside that extraction is undetermined.

| TWSE | Study label | Business ID | Candidate LEI | Direct & ultimate | Apple pages | Other leads |
| --- | --- | --- | --- | --- | --- | --- |
| 1101 | TCC Group Holdings | 11913502 | 529900C56C3PB9X9ZO58 | N | — | — |
| 1216 | Uni-President | 73251209 | 254900DAXBDMVEXU5959 † | P | — | — |
| 2002 | China Steel | 30414175 | 529900D3N7UIJMVJ9120 | N | — | — |
| 2303 | UMC | 47217677 | 391200YJCAGH9LF96P73 | N | G32 | 20-F |
| 2308 | Delta | 34051920 | 529900UVZWNWGDLJSM52 ‡ | N | L6 | — |
| 2317 | Hon Hai | 04541302 | 30030004CM3GSZXX7O56 † | P | L8 E6 | — |
| 2324 | Compal | 21222725 | 529900ZPKWFDL21LW166 | P | L5 E6 | — |
| 2330 | TSMC | 22099131 | 549300KB6NK5SBD14S87 | N | L21 E7 G32 | 20-F, 5 buyers |
| 2382 | Quanta | 22822281 | 529900DE8BIV3XOXIK04 | N | L16 E6 | — |
| 2412 | Chunghwa Telecom | 96979933 | ? | ? | — | 20-F |
| 2454 | MediaTek | 84149961 | 254900UEGBK1I4DM4E14 | C | — | — |
| 2603 | Evergreen Marine | 11337775 | 254900EIJA0A39C5SO15 | P | — | — |
| 2618 | EVA Airways | 23225229 | 254900S1P4XOXV67GC07 | N | — | — |
| 2881 | Fubon Financial Holding | 03374805 | 549300G7Y2TS2XNIB476 | N | — | — |
| 2882 | Cathay Financial Holding | 70827406 | 5299009XR1QLFAMQ3X77 | N | — | — |
| 2891 | CTBC Financial Holding | 80333992 | 549300IWDYIFW6JXM387 | P | — | — |
| 3231 | Wistron | 12868358 | 254900DIEONKUALBFM06 | N | L23 E7 | — |
| 3711 | ASE Technology Holding | 29187308 | 300300GO8QHPMV87NZ73 | C | L2 E6 | 20-F |
| 4938 | Pegatron | 28689155 | 529900M87JQS8TUO0L66 | N | L16 E6 | IT award |
| 6505 | Formosa Petrochemical | 86522210 | 529900UWWAOQ8470E792 | N | — | — |

## Where the legal person changes

Numbers below come from the [bank directory extraction](../../board/bank-sources.json) and the ISSUED bank LEI candidates. The financial holding company, bank, and offshore banking unit answer different questions. The same bank appears under both its group affiliation code and its banking code. A unit code identifies a service location in this source. It supplies no separate legal personality, account, authority, or right to receive funds.

| Holding company | Group · affiliate code | Bank | Bank business ID | Bank · OBU code | Bank LEI | Direct and ultimate outside the group table |
| --- | --- | --- | --- | --- | --- | --- |
| 2881 | 252 · 2521012 | 台北富邦商業銀行股份有限公司 | 03750168 | 012 · 0125608 | 549300RMHF1NLJ25CP94 | Both identify 2881 |
| 2882 | 254 · 2541013 | 國泰世華商業銀行股份有限公司 | 04231910 | 013 · 0130338 | 5493006DVOBII1E8FK30 | Both return C |
| 2891 | 255 · 2551822 | 中國信託商業銀行股份有限公司 | 03077208 | 822 · 8220244 | 549300JI5RKNDKC3GU44 | Both identify 2891, review start date |

For each bank, follow `banks[].rows` in [crosswalk.json](crosswalk.json) in order to find the group, affiliate, bank and OBU records. The additional FSC references provide dated public identifier anchors only. The treasury service requires its own contracting entity, place of booking, operator, agency and named account evidence. See [bank research](../../board/banks.md) for the original boundaries.

For each issuer, join by code to [matrix.json](../../tw20/matrix.json). For 2330 open `2330-spares` or `2330-tool-review` as an exercise. Public statements about a supplier group do not resolve authority for either exercise. For 4938 test whether an IT-services award is evidence about `4938-radio-bench`. No item, order or lot join was established. For 2891 the exercise `2891-outsourcing-drill` requires a separate decision on which legal person outsources a service. For 2412, the exact business-ID miss leaves both exercises intact. Independently review the company register and filing before relying.

## Receipt trail

1. Locate the corresponding issuer file under [Taiwan public projections](../../../cases/tw20/public). Check `native.t187ap03_L.fields` against the Chinese name and 統一編號 in the [entity directory](../../board/entities.json). Preserve leading zeros. The TWSE row date is ROC 1151211. This is a dated projection, with the earlier whole-table digest carried forward.
2. Read `records["lei-<eight digits>"]` and then `records["<eight digits>-direct"]` and `…-ultimate` in [gleif.json](gleif.json). Every receipt has its own URL, acquisition time, original byte count and SHA-256. GLEIF's authority entry RA000551 maps the registration authority to 經濟部. This step does not query the underlying ministry.
3. For listed manufacturing matches use the page keys in [Apple list](../../decision/network/apple-list.json) and [commitments](../../decision/apple/supplier.json). For named customers and awards open [foundry.json](../../decision/network/foundry.json) at the IDs in `sourceIdsByCustomer` and the matching TWSE code in `selectedSupplierAwards`. The award-name comparison uses its separate 12 December table. Read each author's date and scope in the primary ledger.
4. `python research/commerce/counterparty/register.py` rechecks the two package IDs per issuer, legal-ID projections, code-to-row joins, customer references, award bases, API subject and relation types, checksum syntax, these issuer rows and the entire generated crosswalk. For new observations, keep a new dated edition. Keep later observations out of earlier decisions.

Taiwan FSC Securities and Futures Bureau via TWSE, FSC Banking Bureau and FSC identifier sources under [Open Government Data License Taiwan 1.0](https://data.gov.tw/license) where applicable. GLEIF LEI and reference data under [CC0 terms](https://www.gleif.org/en/meta/lei-data-terms-of-use). WSE selected and compared the data. No endorsement. Separate issuer and publisher rights remain.
