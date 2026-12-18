# Reproduction and unresolved evidence

17 December 2026 · private review · [finance index](README.md)

## What was checked

| Check | Result | What it does not establish |
| --- | --- | --- |
| [Source register](sources.json) | 150 distinct records. Includes 45 New York sections, 14 US Bankruptcy Code sections, two Japanese legal sources dated to 2024, 13 Australian standards and 47 historical records. Three standards also have companion PDFs. | Completeness of any jurisdiction, licensed access to ICC rules or legal interpretation. |
| [Chronology](timeline.json) | 43 observations across Wolfspeed (32), Renesas (10) and Home Depot (1). Explicit event date or inclusive bounds and a separate conservative document date. | First availability elsewhere or what a participant actually knew. |
| [Initial receipt comparison](receipts.json) | 15 of 16 selected second downloads matched byte for byte. AU-9 HTML had the same length and a different SHA-256. | A pass on the sixteenth file. This failure remains recorded. |
| AASB follow-up | Original and two further HTML bodies had distinct raw hashes. The three normalized text hashes matched. The first two AU-9 PDF bodies matched. | Cause of the HTML variation. The separate mismatching download between the three extracted reads was checked for bytes only. No assumption about its extracted text. |
| [Historical passages](anchors.json) | Later independent downloads of all 47 historical bodies matched. 140 indexed passages matched across 37 HTML records and 10 PDFs. Three additional accounting PDF bodies also matched, making 50 of 50 body checks in this separate round. | Independent source authorship or entailment. This is the same researcher's fresh retrieval and mechanical comparison. The 47 include agreements, court materials, financial statements, issuer pages and a separate buyer example. |
| Offline arithmetic and challenges | Python 3.12.14 default replay passed. All 19 finance tests passed, including an attempted relabeling of the first mismatch. | Runtime approval, formal proof, forecasts or a production evidence verifier. |

The first comparison and the passage round intentionally overlap. Do not combine their denominators into a success rate. Retrieval timestamps, original body hashes, byte lengths, exit statuses and subsequent comparisons are in the two registers. The standard offline replay checks recorded consistency. It does not silently download originals, re-create external evidence or certify origin. The package includes no third-party document body.

### Knowledge-cutoff checks

The following row counts were observed in the whole finance chronology, including the separate buyer example when dated. Use the commands in [the README](README.md#reproduce-locally).

| Cutoff | Rows | Last included record | What remains outside |
| --- | ---: | --- | --- |
| 2023-07-05 | 1 | sign | Actual first receipt |
| 2025-06-30 | 18 | rsa | The next day’s petition filing evidence |
| 2025-07-01 | 20 | petition | Court confirmation, exchange and later valuations |
| 2025-09-08 | 22 | fy25 | Selected order exhibit filed on 10 September |
| 2025-09-10 | 24 | petitionClaim | Plan effectiveness and successor debt terms |
| 2026-11-05 | 43 | q127 | Cash realization and unobserved later developments |

The selected order’s parent 8-K was accepted on 9 September UTC and carries a 10 September SEC filing date. This review conservatively uses the latter. The body and date fields have separate evidentiary roles. Earlier court availability outside this set is possible. The chronology is reconstructed retrospectively. A separate decision record would require the actor’s actual access, notices and authoritative law at that time.

## How to challenge the sources

Use a locally held, lawfully accessible original. The optional receipt check reads up to the registered body length plus one byte. Supply the HTTP body after content decoding, with no response headers, browser save-page rewriting or extracted text. A mismatch rejects the comparison before any document extractor runs. Keep both versions, their timestamps and the authority context. Investigate redirects, version changes, content negotiation, dynamic markup and processor differences before a new review.

**Example invocation with a local file.** Substitute the path to the unmodified issuer exhibit for `plan.htm`.

```sh
python3 -B research/commerce/finance/verify.py --spans W-PLAN plan.htm
```

The successful external-source replay used `-` to provide the same original bytes over standard input. Historical HTML extraction used lxml 6.1.1 with network access disabled. It omits scripts, styles, noscript and hidden inline XBRL header nodes, adds separators to selected block and cell elements, and collapses whitespace on nonempty lines. This projection has no XBRL validation role. PDF extraction used Poppler pdftotext 25.03.0 with layout preservation and whitespace normalization per nonempty page. Indexed boundaries are one-based and inclusive. A span hashes the selected units joined by a single line feed with no trailing separator. The CLI checks the whole body and every registered span for that document.

The span hashes locate selected passages while respecting source rights. They do not claim complete semantic coverage of a document. Use the section and page locators in the source register to inspect context and exceptions. Event checksums cover each normalized row as UTF-8 JSON with sorted keys and compact separators. Neither a local checksum nor a mutable repository signs a statement. Trust in the pinned project version, host, retrieval process and reviewer remains necessary.

## First failures, corrections and limits

* The initial restricted-environment SEC request produced no HTTP response. Authorized read-only public retrieval succeeded subsequently. The [retrieval log](receipts.json) retains 31 unsuccessful requests from the document collection pass, comprising one transport failure, 16 HTTP 404, nine 403, three 202 and two 400 responses. These include provisional URLs, not findings that documents do not exist. The list is not an inventory of every request or redirect.
* Earlier ICC catalogue links failed. Publisher catalogue and contents pages recovered the edition references. ICC library access was unavailable. Full normative UCP, ISBP, URDG and ISP text was not used. GSCFF’s linked BPU download and its separate rules link failed. The forum’s technique page and overview differ in publication status. Use only the limited taxonomy and check the actual undertaking.
* Direct UNCITRAL access failed. The UN resolution annex and depositary status were accessible. A provisional House Code URL failed and the static GovInfo edition succeeded. Initial Japanese single-article requests failed. Dated e-Gov legislative data supplied the actual 2024 revisions. The current edition alone would not establish the historical holiday rule.
* Some IFRS pages led to premium access, EUR-Lex returned 202 responses, and standalone Australian amendment URLs failed. Official operative Australian compilations and the IFRS agenda decision support the limited accounting discussion. Direct FASB supplier-finance downloads returned 403 or non-substantive page shells. HD24 establishes the issuer’s own adoption and numbers. No claim is made to have verified the full current ASC 405-50. The separate historical ASU 2016-13 credit-loss update was accessible.
* A provisional BIS market-spread URL and an FTC procedural page failed. The Federal Reserve research series and the DOJ-hosted joint competition guidelines support separate, limited points. No live credit rating, issuer PD, bond spread, loan quote, commodity price or merger clearance is inferred.
* The initial timeline draft placed a carrying amount from a later comparison into the June 2024 record. Source review deferred that amount to the 7 November 2024 quarter filing. The February 2026 quarterly report supplied an earlier verified comparative than the August 2026 annual report for the June 2025 fair value. The month of first receipt is a separate retrospective record. Do not add another transfer. Per the executed order, the executory-contract reference was corrected to plan **Article VIII** and order ¶21.
* The first arithmetic run stopped at the predecessor balance because the diagnostic requested `compromise_usd` while the upstream figure was explicitly in `compromise_usd_m`. That run produced no valid result. The reader now compares the plan amount rounded to tenths of USD millions with the documented unit. The calendar sensitivity was added after checking Tokyo’s bank-holiday rule. Two candidate dates remain in the exercise. Neither is promoted to an observed interest ledger.
* The first negative suite passed 15 checks after the unit repair. One test then preserved the failed raw HTML receipt and three further checks covered an altered review record, invalid span boundary and unauthenticated input before document parsing. The current result is 19 of 19. Passing these selected tests supplies no estimate of performance on new cases.

**Still needed for an actual decision.** Obtain signed wafer terms and schedules, deposit bank records, the governing business-day convention, contemporary security and guarantor searches, plan supplements and docket status, actual clearance terms and notices, the note certificate and agent calendar, holder-level cash and valuation records, and licensed governing rules where relevant. Reconcile the differing reported dates and foreign-currency bridge. No participant has been contacted. Retain the uncertainty where evidence is unavailable.
