# How to inspect and replay the financial evidence

[Decision](README.md) · [Source index](sources.md) · [Positions](positions.md) · [Contracts](contracts.md) · [Economic tests](economics.md)

This is a dated financial research module. It performs **no** transaction screening, legal classification, credit approval, accounting entry or external request. It does not alter an engine decision. There are two verification levels. Everyone with the repository can rerun the joins, arithmetic, dates, sensitivities and tests offline. Anyone with the exact primary files can additionally re-extract the selected inline facts and verify the source passages.

## Reproduce from the repository

Use Python 3.11 or later with the standard library. From the repository root run the following commands.

```sh
cd research/commerce/nv-finance
python3 -B verify.py
python3 -B -m unittest -q test_model
python3 -B model.py --through 2025-04-15 --section conditionalTests
python3 -B model.py --through 2025-08-27 --section reconciliations
```

Without a section filter [model.py](model.py) emits an object containing the cutoff, limitation, published inputs, working-capital diagnostics, reconciliations and conditional tests. The other section names are `published` and `diagnostics`. Use a full ISO calendar date. The default and maximum date are 2026-12-17. Earlier than the first observation the series are empty. April 15 returns only the option family of scenarios. August 27 additionally permits the H20 first-half bridge. [results.json](results.json) fixes the full-cutoff output except for the separately stored published inputs. Numbers in the input files keep their observed scopes and precision. Calculations use integer or decimal operations, 38-digit decimal precision within the report and half-even rounding to six places for displayed fractional results. Trailing zeros do not imply measured accuracy.

The default verifier also reads the earlier [NVIDIA register](../nvidia/sources.json) to check shared documents. Keep that sibling file when moving this study. [pins.json](pins.json) checks the local JSON and Python files listed there for accidental changes. The pins, extraction receipts and source digests travel with the work. They do not provide an independent timestamp, signature or guarantee against someone replacing the entire package. The Markdown text is interpretive and outside the pin set.

### Recheck exact originals

The source files are intentionally excluded. Obtain authorized copies from the [primary links](sources.md) or a lawful archive. For the complete check, place each original HTTP response body in a local directory as an ordinary file ending in `.body`, without a viewer wrapper, conversion, decoding and resaving, or added newline. Names before the suffix are arbitrary. The verifier looks only at direct children, skips symlinks and resolves by SHA-256. For a single original, use its source ID and local path. The following paths are examples.

```sh
python3 -B verify.py --one NV-H20 /local/collection/notice.body
python3 -B verify.py --originals /local/collection
```

The commands use **no network**. A different byte sequence, even for a semantically equivalent live page, fails the byte check. Keep changed versions separate and re-establish publication dates, passage references and interpretations. Missing originals prevent the full re-extraction. The default run intentionally reports zeros for the three `raw…ReopenedThisRun` fields. The retained [receipts](receipts.json) report the prior exact-original check, separately from the current run.

| Verification | Result for this edition |
|---|---:|
| Distinct originals reopened by SHA-256 and byte count | 94 of 94 |
| Normalized text intervals rechecked against originals | 183 of 183 |
| Selected inline facts checked against K/Q originals | 595 of 595 |
| Matches to earlier study by URL and body digest | 27 |
| Aligned results, CFO and financial filing periods | 20 |
| Results dates earlier than the K/Q date | 9 |
| Dated financial events and bilingual map rows | 55 and 61 |
| Conditional rows reproduced | 100 |
| [Unit tests](test_model.py) | 22 passed |

These counts measure the selected evidence and checks. They cannot measure transaction coverage, legal accuracy, the completeness of disclosures or the effectiveness of WSE. No independent accounting, valuation, legal or lender review is claimed.

## Source choice and dates

The [register](sources.json) contains 77 NVIDIA, 14 CoreWeave and three OpenAI documents. Eighty-eight are public EDGAR documents including exhibits, and six are corporate announcements. The core panel covers all 20 NVIDIA quarter ends from 30 January 2022 through 25 October 2026. Financing documents are selected around identified capital commitments, bank roles, customer terms and contingent risks. This is not a census of subsidiaries, creditors, supply contracts, investments or announcements.

* For SEC records, the source URL points directly to the filing or exhibit. The accession, official filing date, report date where present and acceptance timestamp come from the reporting company’s [NVIDIA](https://data.sec.gov/submissions/CIK0001045810.json) or [CoreWeave](https://data.sec.gov/submissions/CIK0001769628.json) submissions metadata. These rolling indexes are discovery aids. The accession and exact document digest identify the selected edition. An exhibit inherits the submission’s metadata, even where its economic period differs.
* `known` is an inclusive public date at day resolution. It uses the **later** of the SEC filing day and the UTC calendar date of acceptance. [FY2024 Q2](sources.md#nv-fy2024q2) was accepted at 23:36:34 UTC on Friday 25 August 2023 and carries the filing date Monday 28 August. The study waits until the 28th. Corporate pages use their displayed publication dates. They were retrieved on 17 December 2026 and may have changed since publication. No captured same-day historical web snapshot is asserted.
* A record supported by several passages waits for the last required original. The period, contract date, effective date, notice and publication can differ. An SEC report of a notice to NVIDIA can establish what NVIDIA says it received earlier. It cannot make a public observer aware on that earlier date. A known date is a defensible date for using the selected source, without proving no one had published the information before. The method makes no within-day ordering claim and no claim about material published after retrieval on 17 December.
* `root` groups related evidence, including the CFO release and SEC reporting period. It can point to a common reporting lineage even when the release predates the filing in its label. Neither matching hashes nor repeated issuer assertions supply independent corroboration. Earlier public data are not overwritten with recast comparisons.
* The 8-K earnings exhibits are issuer releases or management commentary. Annual financial statements include the auditor’s report as scoped there. Interim statements, risk factors, outlooks, incomplete forms and executed agreements carry different authority. The agreements can contain redactions, omissions, incorporation by reference, conditions or later amendments. The SEC hosting a document does not authenticate its commercial performance or turn issuer commentary into an agency ruling.

Public HTTPS retrieval requested identity encoding. Source digests cover the response body before text extraction. Initial isolated network access was unavailable. Retrieval continued through the approved public path. No private notices, personal records, credentials, paid information, transaction feeds or bank confirmations were used. Under the register’s `ED` and `IR` categories, public access does not establish a redistribution right. Source wording remains with each author. This study preserves URLs, hashes, factual extracts, passage coordinates, attribution, paraphrases and analysis. It grants no additional rights in those originals.

## Reading the datasets

| File | Unit and time | Interpretation |
|---|---|---|
| [earnings.json](earnings.json) | USD millions, quarter flows and closing stocks | First current-quarter and quarter-end columns in the earnings exhibits, including Q4 under each plain fiscal-year key. Operating cash is the quarterly amount. |
| [releases.json](releases.json) | CFO days and management’s USD billions as printed | Strings preserve precision. A null denotes no separate comparable observation captured. The July 2025 broad amount is kept out of the narrower supply series. |
| [statements.json](statements.json) | USD millions and percentage points | Original K/Q inline values. The plain fiscal-year key has **annual** income flows. Other income flows cover the indicated quarter. Keys ending in YTD cover fiscal year to date. Other monetary balances are at the close. |
| [events.json](events.json) | Dates and units in field names | Observations, qualifications and selected typed inputs. Each anchor resolves to the passage register. Terms across different instruments must be read with their own documents. |
| [ecosystem.json](ecosystem.json) | Selected dated bilingual records | A documented edge identifies a public statement or disclosed relationship, including self-reported metrics. Direction follows the named role. No identified payment, unredacted relationship or ultimate beneficiary follows unless explicitly supported. |
| [assumptions.json](assumptions.json) | Fictional stress inputs | Day numbers run from a hypothetical decision. The public date controls when the question is available. It is never a claim that an actual right started on publication. |

### The financial statement triples

Each observation in the monetary, geography, customer sales and receivable arrays is `[value, ordinal, decimals]`. For example, the FY2022 inventory triple `[2605,90,-6]` identifies $2,605m at the 90th `ix:nonFraction` start tag of [that filing](sources.md#nv-fy2022), with reported precision of a million dollars. Ordinals start at one and include hidden facts. `decimals` is separate from the scale applied to the displayed text. Percentage facts are converted from pure fractions to percentage points.

[evidence.py](evidence.py) parses the local UTF-8 HTML, retaining nested numeric tags, context dates and dimensions. [verify.py](verify.py) checks the chosen [concept identifiers](concepts.json), ordinal, normalized amount, unit reference, decimals, dates and selected context restrictions. It checks geographic members, separates receivable and sales denominators, and rejects duplicate ordinals in a row. This limited reader handles the selected forms, transformations and signs. It does not validate whole taxonomies, resolve external linkbases, certify SEC compliance or replace a general XBRL processor.

* `arGroups` is the count of customers represented by each corresponding `arPct` observation. FY2022 and FY2023 Q2 each have one combined observation for two customers. No split is inferred. `customerSalesPct` retains selected customer concentrations for the indicated sales period. Separate indirect estimates are outside this array. Empty arrays and missing keys imply no observation here. The letter or rank in one statement is not a stable customer identifier.
* `geoBasis` distinguishes original billing from direct-customer headquarters. The same geography field can have a changed denominator definition. The headquarters bridge is separately dated. The combined residual includes Singapore if that location was reported separately.
* `allPurchaseObligations` can contain several classes of purchase, `prepaidSupplyNoncurrent` only the long-term portion and `excessPurchaseAccrual` a current liability. `writeDown` is the selected inventory write-down fact, with its own scope and precision. It cannot substitute for a combined inventory and excess-order charge. `debtCarrying` refers to reported debt after applicable discounts and issue costs. An amount repaid is a positive magnitude in this dataset.
* Through FY2026 the earnings panel combines cash and marketable securities. Starting with FY2027 Q1 it separates cash, marketable debt and marketable equity. Do not splice a cash-plus-debt series to a broader total without disclosing the definition change.

### Location and interpretation are separate checks

The [passage register](passages.json) covers narrative and table locations. Its offsets are zero-based Unicode character positions, start inclusive and stop exclusive, **after normalization**. The parser resolves HTML character references, concatenates text nodes in source order, skips script, style, noscript and inline header content for this purpose, and removes whitespace using Python string splitting. The interval hash covers the UTF-8 encoding of that slice. This representation is for stable location checks. It discards visual formatting. Read original headings, adjacent cells, footnotes, signs and units in the linked filing. Additional contract discussion cites sections directly in [contracts.md](contracts.md).

The source hash checks the exact document. The passage hash checks its selected text. Neither automatically verifies the analyst’s interpretation, completeness, assignment of a name, or transcription from a table. The filing observations receive the separate numeric check above. The releases and event values also have selected arithmetic checks including stock composition, regional totals, gross profit, quarterly DSO and DSI, the H20 bridge, underwriting allocations, debt balance, commitment schedules and guarantees. Changes to dates, source joins, incompatible bases, thresholds and scenario timing have explicit negative tests.

## Negative findings and residuals

1. **H20 before April.** A case-insensitive standalone search for H20, allowing a space or hyphen, in 45 selected NVIDIA financial documents public before 1 April 2025 found no match. This includes 13 K/Q documents and 13 each of earnings releases and CFO commentaries. H200 and GH200 are different strings. Public technical references elsewhere can establish a product name. This financial series gives no corresponding order book, margin or reserve before the April disclosure.
2. **Availability in November.** The [17 November CFO commentary](sources.md#cfo-fy2027q3) points to a supplemental financial document. The investor relations pages checked exposed a dynamic report list. This collection did not independently verify a dated copy of that supplement. It gives full credit to the contemporaneous earnings statements and commentary and conservatively uses 9 December for finer financial filing details. Absence from the extracted series cannot establish a 22-day information advantage.
3. **Rounding and revisions.** Subtracting quarterly operating cash amounts as first published from the corresponding cumulative K/Q figures gives the nonzero residuals below. They are retained, without allocating a balancing amount to Q4 or attributing every discrepancy to rounding. FY2022 lacks earlier quarters in this window.

| Fiscal year | Q2 cumulative | Q3 cumulative | Annual |
|---|---:|---:|---:|
| 2023 | 0 | 0 | −1 |
| 2024 | 0 | −1 | −1 |
| 2025 | −1 | −3 | −2 |
| 2026 | 0 | +1 | −1 |
| 2027 | 0 | +1 | Pending |

In FY2025 the annual cost of revenue also exceeds the sum of the four original quarters by $1m, with gross profit $1m lower. Revenue reconciles. The original earnings and later cumulative disclosures remain independently inspectable. Public records do not supply complete transaction-level corrections, reserve roll-forwards by product, current agreement versions, all lender assignments, private receipts, validated probabilities or a causal estimate of avoided loss.
