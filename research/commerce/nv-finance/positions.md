# Inventory, working capital and where revenue appears

[Main decision](README.md) · [Contracts](contracts.md) · [Economics](economics.md) · [Sources](sources.md)

Amounts are **nominal USD millions** except for the column marked billions. Fiscal dates follow NVIDIA. The 2025 H20 event occurred in **FY2026**. The October 2026 balance sheet is **FY2027 Q3**.

## Twenty quarter ends, three disclosure layers

Each row links to the earnings release (ER), CFO commentary (CFO) and formal annual or interim filing (K/Q). The release date is for ER and CFO. The filing date controls the more detailed facts, even when the measurement date is identical. The first-quarter through third-quarter filings cover interim periods. Fourth-quarter flows below come directly from the results releases. Full-year flows in [statements.json](statements.json) remain full-year figures.

| End | Results public | Filing public | Inventory | Net A/R | Quarterly operating cash | DSO | DSI | Supply, $bn |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 2022-01-30 | 2022-02-16 [ER](sources.md#er-fy2022) [CFO](sources.md#cfo-fy2022) | 2022-03-18 [K](sources.md#nv-fy2022) | 2,605 | 4,650 | 3,033 | 55 | 90 | 9.00 |
| 2022-05-01 | 2022-05-25 [ER](sources.md#er-fy2023q1) [CFO](sources.md#cfo-fy2023q1) | 2022-05-27 [Q](sources.md#nv-fy2023q1) | 3,163 | 5,438 | 1,731 | 60 | 101 | 9.59 |
| 2022-07-31 | 2022-08-24 [ER](sources.md#er-fy2023q2) [CFO](sources.md#cfo-fy2023q2) | 2022-08-31 [Q](sources.md#nv-fy2023q2) | 3,889 | 5,317 | 1,270 | 72 | 93 | 9.22 |
| 2022-10-30 | 2022-11-16 [ER](sources.md#er-fy2023q3) [CFO](sources.md#cfo-fy2023q3) | 2022-11-18 [Q](sources.md#nv-fy2023q3) | 4,454 | 4,908 | 392 | 75 | 147 | 7.02 |
| 2023-01-29 | 2023-02-22 [ER](sources.md#er-fy2023) [CFO](sources.md#cfo-fy2023) | 2023-02-24 [K](sources.md#nv-fy2023) | 5,159 | 3,827 | 2,249 | 58 | 212 | 4.92 |
| 2023-04-30 | 2023-05-24 [ER](sources.md#er-fy2024q1) [CFO](sources.md#cfo-fy2024q1) | 2023-05-26 [Q](sources.md#nv-fy2024q1) | 4,611 | 4,080 | 2,911 | 52 | 165 | 7.27 |
| 2023-07-30 | 2023-08-23 [ER](sources.md#er-fy2024q2) [CFO](sources.md#cfo-fy2024q2) | 2023-08-28 [Q](sources.md#nv-fy2024q2) | 4,319 | 7,066 | 6,348 | 48 | 97 | 11.15 |
| 2023-10-29 | 2023-11-21 [ER](sources.md#er-fy2024q3) [CFO](sources.md#cfo-fy2024q3) | 2023-11-21 [Q](sources.md#nv-fy2024q3) | 4,779 | 8,309 | 7,333 | 42 | 92 | 17.11 |
| 2024-01-28 | 2024-02-21 [ER](sources.md#er-fy2024) [CFO](sources.md#cfo-fy2024) | 2024-02-21 [K](sources.md#nv-fy2024) | 5,282 | 9,999 | 11,499 | 41 | 90 | 16.1 |
| 2024-04-28 | 2024-05-22 [ER](sources.md#er-fy2025q1) [CFO](sources.md#cfo-fy2025q1) | 2024-05-29 [Q](sources.md#nv-fy2025q1) | 5,864 | 12,365 | 15,345 | 43 | 95 | 18.8 |
| 2024-07-28 | 2024-08-28 [ER](sources.md#er-fy2025q2) [CFO](sources.md#cfo-fy2025q2) | 2024-08-28 [Q](sources.md#nv-fy2025q2) | 6,675 | 14,132 | 14,489 | 43 | 81 | 27.8 |
| 2024-10-27 | 2024-11-20 [ER](sources.md#er-fy2025q3) [CFO](sources.md#cfo-fy2025q3) | 2024-11-20 [Q](sources.md#nv-fy2025q3) | 7,654 | 17,693 | 17,629 | 46 | 78 | 28.9 |
| 2025-01-26 | 2025-02-26 [ER](sources.md#er-fy2025) [CFO](sources.md#cfo-fy2025) | 2025-02-26 [K](sources.md#nv-fy2025) | 10,080 | 23,065 | 16,628 | 53 | 86 | 30.8 |
| 2025-04-27 | 2025-05-28 [ER](sources.md#er-fy2026q1) [CFO](sources.md#cfo-fy2026q1) | 2025-05-28 [Q](sources.md#nv-fy2026q1) | 11,333 | 22,132 | 27,414 | 46 | 59 | 29.8 |
| 2025-07-27 | 2025-08-27 [ER](sources.md#er-fy2026q2) [CFO](sources.md#cfo-fy2026q2) | 2025-08-27 [Q](sources.md#nv-fy2026q2) | 14,962 | 27,808 | 15,365 | 54 | — | — |
| 2025-10-26 | 2025-11-19 [ER](sources.md#er-fy2026q3) [CFO](sources.md#cfo-fy2026q3) | 2025-11-19 [Q](sources.md#nv-fy2026q3) | 19,784 | 33,391 | 23,750 | 53 | — | 50.3 |
| 2026-01-25 | 2026-02-25 [ER](sources.md#er-fy2026) [CFO](sources.md#cfo-fy2026) | 2026-02-25 [K](sources.md#nv-fy2026) | 21,403 | 38,466 | 36,190 | 51 | — | 95.2 |
| 2026-04-26 | 2026-05-20 [ER](sources.md#er-fy2027q1) [CFO](sources.md#cfo-fy2027q1) | 2026-05-20 [Q](sources.md#nv-fy2027q1) | 25,797 | 40,710 | 50,344 | 45 | — | 119.0 |
| 2026-07-26 | 2026-08-26 [ER](sources.md#er-fy2027q2) [CFO](sources.md#cfo-fy2027q2) | 2026-08-26 [Q](sources.md#nv-fy2027q2) | 31,575 | 63,059 | 24,077 | 60 | — | 279 |
| 2026-10-25 | 2026-11-17 [ER](sources.md#er-fy2027q3) [CFO](sources.md#cfo-fy2027q3) | 2026-12-09 [Q](sources.md#nv-fy2027q3) | 39,724 | 81,033 | 48,253 | 64 | — | 390 |

DSO and DSI are reported days sales outstanding and days sales of inventory. A dash denotes a missing comparable figure in the chosen CFO series. The July 2025 release reports **$45.8bn combined purchase commitments**. It includes items outside inventory and manufacturing capacity. No comparable supply-only point is filled in. Beginning with October 2025, management used broader supply-related language and later a supply-and-capacity line. The change in labels, ordering horizon, architecture and product mix limits any growth inference.

In nine periods the results preceded the formal filing. The gaps ranged from two to thirty calendar days. For example, on 17 November 2026 the release already gave an exact $39,724m inventory balance. On 9 December the filing split it into $15,802m raw material, $17,767m work in process and $6,155m finished goods. This study conservatively dates that split to the filing. An unverified earlier disclosure cannot be used to assert the issuer withheld it. [Methods and timing limits](methods.md)

## The danger of a falling inventory-days signal

| Quarter end | Raw | Work in process | Finished | Total | Excess purchase accrual | Payables |
|---|---:|---:|---:|---:|---:|---:|
| 26 Jan 2025 | 3,408 | 3,399 | 3,273 | 10,080 | 2,095 | 6,310 |
| 27 Apr 2025 | 2,525 | 5,339 | 3,469 | 11,333 | 4,310 | 7,331 |
| 27 Jul 2025 | 1,843 | 4,411 | 8,708 | 14,962 | 3,154 | 9,064 |
| 25 Jan 2026 | 3,807 | 8,822 | 8,774 | 21,403 | 2,739 | 9,812 |
| 26 Jul 2026 | 11,341 | 13,377 | 6,857 | 31,575 | 2,138 | 15,059 |
| 25 Oct 2026 | 15,802 | 17,767 | 6,155 | 39,724 | 2,200 | 21,074 |

Source for each row is the K/Q link in the first table, inventory and accrued-liabilities notes and balance sheet. The carrying amounts already reflect applicable provisions. The excess purchase accrual sits in current liabilities. Supplier prepayments, liabilities, commitments and inventory capture different stages. A deposit may be applied against the remaining invoice. Subtracting every deposit from every gross commitment assumes a contractual linkage and a net presentation which the aggregate table cannot establish.

In FY2026 Q1, **inventory rose $1,253m while DSI fell from 86 to 59**. The denominator changed. A simple cross-check using quarter-end stock and 91 days gives 91 × 11,333 ÷ 17,394 = 59.29 days. Removing just the $4,538m H20 charge from cost of revenue while holding closing stock fixed gives 80.22 days. This artificial calculation isolates a denominator effect. Reconstructing a world without the restriction would also change stock valuation, sales, mix and likely production. The 80.22-day figure is neither management guidance nor a reconstruction of that world.

In FY2027 Q3, stock grew $8,149m sequentially. Raw material rose $4,461m, work in process rose $4,390m and finished goods **declined** $702m. Management linked the inventory increase to the Rubin ramp. A gross inventory alert should send the analyst to the production schedule, technical substitutability and customer acceptance. It cannot locate finished China-bound units. [CFO-FY2027Q3](sources.md#cfo-fy2027q3) · [NV-FY2027Q3, Note 7](sources.md#nv-fy2027q3)

### A working-capital check

[Results](results.json) uses one consistent 91-day proxy across quarters. For the 20 DSO and 14 DSI observations in the chosen CFO series, rounding the respective quarter-end ratios reproduces the published integer. This is an arithmetic cross-check, without claiming the issuer’s exact methodology.

* **Receivable days** equal 91 × net receivables ÷ quarterly revenue.
* **Inventory and payable days** use inventory and accounts payable, respectively, divided by quarterly cost of revenue and multiplied by 91. Purchases would be preferable for payable days. Cost includes provisions and other items. Supplier purchasing, accrual and payment data are needed for a cash forecast.
* **Cycle proxy** adds the first two days measures and subtracts payable days. **Trade balances** equal net A/R plus stock less payables. They omit advances, deposits and other working capital. Current assets less all current liabilities provide a broader balance sheet surplus.

At 25 October 2026, the three proxies were 63.65, 123.93 and 65.75 days, giving 121.84 cycle days. The comparable July proxy was 122.06 days. Yet trade balances increased from $79,575m to $99,683m. A nearly constant ratio can coexist with a $20,108m rise in funds tied up on this narrow definition. Current assets of $221,994m less $54,361m current liabilities leave $167,633m of accounting surplus. The [liquidity discussion](contracts.md) explains why there is no implied right to spend it.

A single day of Q3 sales averaged about $1,273m. Multiplying a DSO change by this average is a scale diagnostic only. Sales growth, billing mix, receipts before due dates, credit terms and shipment timing move the denominator and numerator together. Management attributed the July rise partly to extended terms on large investment-grade customer agreements and the subsequent October increase also to Rubin shipment timing. [CFO-FY2027Q2](sources.md#cfo-fy2027q2) · [CFO-FY2027Q3](sources.md#cfo-fy2027q3)

## Several different quantities can have the same product name

### A pre-existing demand error in 2022

On 8 August estimated charges of about $1,320m related primarily to inventory and related reserves. The 24 August CFO release reported approximately $1,340m, including $1,220m for inventory and $122m for warranty reserves. Within inventory, about $570m was goods on hand and $650m was excess purchase obligations. The $2m difference in adding the displayed figures is within their presentation precision. Demand revisions already affected the business. The 26 August license notice came later. [NV-PRELIM](sources.md#nv-prelim) · [CFO-FY2023Q2](sources.md#cfo-fy2023q2)

The 31 August 10-Q separately reported $287m of Data Center revenue for orders brought forward mainly from Q3 into Q2 with extended payment terms, alongside deliveries delayed in the opposite direction. On the same publication date a separate 8-K identified approximately $400m in potential sales to China included in management’s prior Q3 outlook. There is no order key joining these amounts. After the quarter, management linked much of a $702m inventory charge to weaker Data Center demand in China, including approximately $354m on hand and $348m of excess orders. The subsequent full-year inventory charge of $2.17bn covers the quarters. Neither the $400m forecast exposure nor the $702m expense isolates the incremental cost of a regulation. [NV-FY2023Q2](sources.md#nv-fy2023q2) · [NV-NOTICE22](sources.md#nv-notice22) · [Q3](sources.md#cfo-fy2023q3) · [FY2023](sources.md#cfo-fy2023)

### H20 in 2025

| When public | Amount | Financial reading |
|---|---:|---|
| 15 April | Up to about 5,500 | Expected Q1 charge for the affected products, based on the information then available. |
| 28 May | About 1,900 + 2,600 | H20 on-hand provision and excess-order charge. Displayed components are rounded. |
| 28 May | **4,538** | Exact H20 adjustment in the CFO reconciliation. The $38m difference against rounded components has no disclosed allocation. |
| 28 May | About 5,300 | All Q1 inventory and excess purchase provisions across products, including H20. |
| 27 August | (180) | Release on previously reserved H20 inventory. Included in $501m of all Q2 releases. |
| 27 August | **4,358** | First-half net adjustment. The first half also had $937m of all releases, already including Q2. |
| 19 November 2025 and 25 February 2026 | Insignificant | Q3, then both Q3 and Q4 adjustments characterized qualitatively. An exact zero cannot be inferred. |
| 17 November 2026 | 4.3bn | Later comparative CFO footnote for nine months of FY2026, presented at lower precision. It cannot establish an exact Q3 change from the $4,358m first-half amount. |

Sources are [April notice](sources.md#nv-h20), [Q1 filing and footnotes](sources.md#nv-fy2026q1), [Q1 bridge](sources.md#cfo-fy2026q1), [Q2 filing](sources.md#nv-fy2026q2), [Q2 bridge](sources.md#cfo-fy2026q2), [Q3 commentary](sources.md#cfo-fy2026q3), [Q4 commentary](sources.md#cfo-fy2026) and [subsequent comparative](sources.md#cfo-fy2027q3).

The [December 2026 quarterly report, MD&A, Gross Margin](sources.md#nv-fy2027q3) still refers to a $4.5bn first-quarter H20 **charge** in its prior-period comparison. The November CFO footnote calls $4.3bn a nine-month **net** amount. Both can be true. As a precision check only, rounding the same continuing net series to the nearest $0.1bn would put $4.3bn roughly between $4,250m and $4,350m. Compared with $4,358m at midyear, that assumption would suggest a modest net release in the third quarter, with possible movement roughly $8m to $108m before further rounding. The issuer gives no such range or exact quarter amount. This arithmetic is conditional on an unchanged definition, ordinary nearest rounding and no revisions. It stays outside the dated fact series.

Three separate reconciliation tests matter.

1. **Provision versus balance.** Across products, management reported approximately $2,300m of Q1 inventory provisions plus $3,000m for excess purchase obligations and $436m of provision releases. The current excess purchase accrual increased by $2,215m in Q1. It is a closing stock across products. The approximately $2,600m H20 excess-order charge is an expense during the quarter. Settlements, utilization, other products and rounding make the two different. The public balance cannot determine remaining H20 payments.
2. **Gross margin versus cash.** Reported Q1 gross profit was $26,668m on revenue of $44,062m. The issuer’s other adjustments of $190m and the $4,538m H20 adjustment reconcile to $31,396m of further adjusted gross profit. The mechanical H20 effect at fixed sales is 10.30 percentage points. No cash saving follows from adding back an expense.
3. **Forecast versus alternatives.** The issuer said it could reuse some materials. The gap of $962m from an approximate upper estimate to a final charge does not measure reuse value. Management reported $4.6bn sold before the requirement, another $2.5bn it could not ship in Q1 and an estimated $8bn reduction already embedded in its Q2 outlook of $45bn ±2%. Group Q2 revenue of $46,743m exceeded the outlook’s high end by $843m. The separate approximately $650m H20 sale outside China and the related release do not establish a collectible amount, total margin or a full recovery. The issuer reported no H20 sales to China-based customers in Q2.

Track a separate series for revenue under August licenses to certain China-based customers. On [27 August](sources.md#nv-fy2026q2) the issuer reported no shipments or revenue under those licenses to date, on [19 November](sources.md#nv-fy2026q3) about $50m of revenue to date, and on [25 February 2026](sources.md#nv-fy2026) about $60m. The last two disclosures overlap. Adding them or assigning the difference exactly to Q4 would misstate the evidence. The August filing describes an official expectation of 15% of licensed H20 sales revenue. November says 15% or more for licensed sales. The issuer distinguished those expectations from a published rule. Even a mechanical 15% × $60m = $9m cannot establish cash paid, an accrued liability or an applicable rate. The separate [licensing chronology](../nvidia/timeline.json) dates this series.

Counting a released provision as extra cash on top of the associated sale counts economics twice. Assuming the entire blocked order became a permanent loss disregards deferral, substitution, capacity and costs. Valuing a new verification system requires additional lawful sales, reuse or avoided payments beyond what the existing team achieved.

### H200 in 2026

The 25 February report states that a limited license was granted in February after the fiscal year ended, US inspection applied, a 25% tariff would arise on US import under the program and admission to China remained uncertain. On 20 May the issuer still reported no program revenue. On 26 August it reported a $0.4bn first-half charge for excess inventory and purchase orders, a fraction of allowed shipments and inability to pass through the tariff. On 9 December it again reported $0.4bn for the first **nine** months, and said it had announced in November that H200 shipments into China had stopped. Repeating the rounded cumulative amount does not create an $0.8bn expense or prove exactly zero incremental expense.

The November CFO commentary and December filing reported $2.4bn for the broader Data Center **Hopper** family to China in the quarter. Neither that figure nor the $11,050m for all sales to direct customers headquartered in China including Hong Kong is a customs valuation, a particular H200 invoice or lost margin. [FY2026](sources.md#nv-fy2026) · [Q1](sources.md#nv-fy2027q1) · [Q2](sources.md#nv-fy2027q2) · [Q3 CFO](sources.md#cfo-fy2027q3) · [Q3 filing](sources.md#nv-fy2027q3)

## Geography, concentration and the limits of attribution

Through the July 2025 quarter NVIDIA reported geographical revenue on a billing basis. The November 2025 filing switched to headquarters and recast comparatives. One can bound the extent of reassignment without guessing actual buyers. For the same FY2026 first half, sum the originally disclosed quarters, then subtract Q3 from nine months in the November filing. Combine Singapore with the residual category to keep bins comparable.

| USDm | Original billing | Implied headquarters | Change in classification |
|---|---:|---:|---:|
| US | 44,209 | 58,582 | +14,373 |
| Taiwan | 15,687 | 16,550 | +863 |
| China including Hong Kong | 8,291 | 13,644 | +5,353 |
| Remaining locations | 22,618 | 2,029 | −20,589 |
| Total | **90,805** | **90,805** | **0** |

Sources are the revenue geography notes in [Q1](sources.md#nv-fy2026q1), [Q2](sources.md#nv-fy2026q2) and [Q3](sources.md#nv-fy2026q3). The positive differences add to $20,589m. This is the minimum amount that must change bins under a common transaction population and these four classifications. Offsetting moves can make the gross amount larger. It gives no origin-to-destination routes. In Q1 the company’s statement about over 99% concerned the **controlled Data Center compute portion** billed to Singapore. Multiplying all Singapore revenue by that share changes the denominator.

Several traps remain even after aligning periods.

* In FY2024 Q2 management reported about 17% for a distributor and estimated about 22% for a cloud service provider buying mostly indirectly. The same demand could run through both. [Q2 FY2024](sources.md#nv-fy2024q2)
* In the original FY2024 K, one 13% customer appears as Customer A. In the FY2025 K’s FY2024 comparative, the 13% entry appears under Direct Customer B. Even when comparison is tempting, anonymous row letters cannot serve as entity identifiers across reports. [FY2024](sources.md#nv-fy2024) · [FY2025](sources.md#nv-fy2025)
* At 26 July 2026 five customers represented 22%, 14%, 13%, 11% and 10% of A/R, a reported sum of 70%. One direct customer accounted for 16% of quarterly sales. At 25 October, two accounted for 18% and 17% of A/R. Three accounted for 14%, 11% and 11% of quarterly sales. These are thresholded disclosures using different denominators. A missing percentage is not zero and the rows cannot be matched. [July](sources.md#nv-fy2027q2) · [October](sources.md#nv-fy2027q3)
* Within Q3 FY2027 **regional** revenue, the top five accounted for 76% of the US row, 91% of Taiwan and 77% of China including Hong Kong. The US row included a customer outside its top five with a restricted parent. The filing did not name it in that note. The separate review of deliveries involving one customer in Taiwan cannot be joined to a regional percentage. Even the row called Other requires care. The footnote names companies based in five countries as included. The whole $1,600m row is about 1.38% of $115,844m, so the footnote’s below-1% wording cannot safely be assigned to the entire row. [October geography footnotes and contingencies](sources.md#nv-fy2027q3)

On the supplier side, NVIDIA describes a concentration in Asia-Pacific and names foundries and memory manufacturers. It mentions long capacity lead times and constraints affecting wafers, substrates and advanced packaging. No supplier-spend shares in these selected statements permit a credible purchase concentration index by product. Counting named suppliers would ignore whether two packages share a foundry, memory source, substrate line, power feed or qualification bottleneck. Ask for allocation by part, site, substitutability and time to qualify, then test loss of shared capacity. A financing analyst should condition collateral recovery on that same demand and replacement state. [FY2025, Business](sources.md#nv-fy2025) · [FY2027 Q3, MD&A and Risk Factors](sources.md#nv-fy2027q3)
