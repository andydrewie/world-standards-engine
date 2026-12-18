# What the other records can rule out

## A conditional supplier calculation

The following is a sensitivity check on **accounting attribution** in USD millions. It cannot measure cash due, legal recourse, payable principal, remaining stock or avoidable loss. It relies on all positive entries to NVIDIA’s current excess inventory purchase obligations being covered by the reported gross charges. Assume the original charge cohort can only be drawn down, the liability population is stable and amounts round to the nearest displayed place. No complete product roll-forward was found. Acquired liabilities, transfers in, charges shown net, omitted gross additions or changes of classification can remove the positive floor.

Let B be the closing liability, O the opening liability ($2,095m), P cumulative all-product charges through the current period and H the Q1 H20 order charge alone. At most O + P − H can come from outside this cohort. A conservative remaining floor is max(0, low(B) − high(O) − high(P) + low(H)). Each additional unreported positive entry reduces that floor dollar for dollar until zero. The first estimate uses only the $2.6bn order line, so low(H) = 2,550. All balances and charges below are company-wide. Rows are cumulative observations, never additive.

| Measurement | Public filing | B | P | Conditional floor |
|---|---|---:|---:|---:|
| 27 Apr 2025 | [28 May, Note 8](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000116/nvda-20250427.htm) | 4,310 | 3,000 | 1,714 |
| 27 Jul 2025 | [27 Aug, Note 8](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000209/nvda-20250727.htm) | 3,154 | 3,100 | 458 |
| 26 Oct 2025 | [19 Nov, Note 8](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000230/nvda-20251026.htm) | 2,770 | 3,100 | 74 |
| 25 Jan 2026 | [25 Feb, Note 9](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm) | 2,739 | ≈3,200 | 0 |

**A precision trap.** In the Q1 HTML, facts f-534 and f-581 for the total print 4.5 with scale 9 and decimals −6. At that tagged precision the implied $4,500m does not reconcile with the [same-day CFO schedule](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000115/q1fy26cfocommentary.htm) at $4,538m. The ordinary prose rounding to a tenth of a billion reconciles. The second replay column assumes identical scope and subtracts the upper $1,950m inventory component from the lower $4,537.5m CFO total, giving $2,587.5m as a conditional order floor. The main table is independent of this reconciliation. No claim of accounting misstatement follows.

## Where a remedy could fail

* [TSMC’s 18 April 2024 20-F](https://www.sec.gov/Archives/edgar/data/1046179/000119312524099840/d592628d20f.htm), Item 4, Advance Payment by Customers and Note 22(c), distinguishes short product-order horizons from reserving capacity. A refund or receivable offset requires agreed conditions and mutual consent. The [17 April 2025 filing](https://www.sec.gov/Archives/edgar/data/1046179/000119312525083423/d896993d20f.htm) comes after the issuer’s notice.
* [Amkor’s 21 February 2025 10-K](https://www.sec.gov/Archives/edgar/data/1047127/000104712725000030/amkr-20241231.htm), pp. 12 and 21, pairs generally nonbinding future service demand with customers’ general responsibility for unused materials bought against commitments. Canceling services can leave the material cost in place.
* [Supermicro’s 25 February 2025 10-K](https://www.sec.gov/Archives/edgar/data/1375365/000137536525000004/smci-20240630.htm), Note 13, reports $6.2bn of noncancelable commitments at **30 June 2024**, primarily within the next 12 months. Its [28 August 2025 10-K](https://www.sec.gov/Archives/edgar/data/1375365/000137536525000027/smci-20250630.htm), Note 13, reports $1.6bn at June 2025. The decline cannot distinguish normal fulfillment, changes to the mix or settlements. None of these three companies’ disclosures identifies an H20 lot or NVIDIA’s rights in it.
* [NVIDIA’s February 10-K](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000023/nvda-20250126.htm) pp. 22, 60 and 71 describes broad insurance exclusions, credit protection in receivable estimates and currency forwards on FX exposures. No H20 inventory-loss policy, payout, strike, collectible amount or matching export-trigger hedge was identified. This cannot establish that coverage was absent.

## Search boundary

Seven selected EDGAR full-text queries are indexed under `discovery`. A broad additional search returned HTTP 500 and is not counted. The query combining H20, GPU and order through 8 April 2025 returned four Zapata filings. All concern a software name. For H20, export and NVIDIA, 22 results included ten outside NVIDIA. I inspected all nine outside HTML documents and the [Alibaba PDF, file page 114](https://www.sec.gov/Archives/edgar/data/1577552/000110465925062815/tm2519164d1_ex99-1.pdf#page=114). The relevant passages at Arm, GDS, Alibaba and VNET discuss restrictions, without matched order economics. See `externalHtml` and `externalPdf` in [sources.json](sources.json). Index matches, repeat filings and risk-factor language do not constitute independent confirmations or a complete search of private contracts.
