# How much revenue must change its geographic label?

NVIDIA changed its reporting basis in the quarter ended 26 October 2025. The filing on 19 November used the headquarters location of its customers and recast comparative columns [DN-009]. Earlier filings attributed revenue by customer billing location [DN-005]. On 25 February 2026, the FY2026 annual report supplied the first full FY2025 comparison in this series [DN-010].

**Conditional finding.** On a common FY2025 population with unchanged dollar weights, the printed geographic totals require at least **$27.192 billion** to change category on a four-way classification. That is **20.837%** of $130.497 billion. The two annual tables alone are compatible with *zero* overlap between Singapore billing and headquarters in China including Hong Kong. Even with the additional subperiod comparisons, zero survives. This is a reason to retain separate fields in a decision record. A geographic anomaly rule cannot turn this result into a finding about any transaction.

## Which date makes the comparison possible?

All amounts are USD millions. Years refer to NVIDIA fiscal years. Q2 is a standalone quarter, H1 the first two quarters and M9 the first three. The numbers below use the original billing columns and the earliest corresponding headquarters calculation in [the selected filings](tables.json). A directly printed comparison is a separate check on a prior subtraction. The public date is the latest filing date needed for that row, subject to the [clock convention](methods.md).

| First available | Period | Worldwide | China incl. Hong Kong, billing → HQ | Minimum changing category | Share | Sensitivity of minimum |
|---|---|---:|---:|---:|---:|---:|
| 19 Nov 2025 | FY2025 H1 | 56,084 | 6,158 → 9,088 | 11,728 | 20.911% | 11,726–11,730 |
| 19 Nov 2025 | FY2025 Q3 | 35,082 | 5,416 → 8,142 | 8,581 | 24.460% | 8,579.5–8,582.5 |
| 19 Nov 2025 | FY2025 M9 | 91,166 | 11,574 → 17,230 | 20,309 | 22.277% | 20,307.5–20,310.5 |
| 19 Nov 2025 | FY2026 H1 | 90,805 | 8,291 → 13,644 | 20,589 | 22.674% | 20,587–20,591 |
| 25 Feb 2026 | FY2024 | 60,922 | 10,306 → 12,330 | 8,098 | 13.292% | 8,097–8,099 |
| 25 Feb 2026 | FY2025 | 130,497 | 17,108 → 25,048 | 27,192 | 20.837% | 27,190.5–27,193.5 |
| 25 Feb 2026 | FY2025 Q4 | 39,331 | 5,534 → 7,818 | 6,883 | 17.500% | 6,880–6,886 |
| 20 May 2026 | FY2026 Q1 | 44,062 | 5,522 → 9,659 | 9,573 | 21.726% | 9,571.5–9,574.5 |
| 20 May 2026 | FY2026 Q2 | 46,743 | 2,769 → 3,985 | 11,016 | 23.567% | 11,013.5–11,018.5 |
| 26 Aug 2026 | FY2026 Q2 direct | 46,743 | 2,769 → 3,985 | 11,016 | 23.567% | 11,014.5–11,017.5 |
| 26 Aug 2026 | FY2026 H1 direct | 90,805 | 8,291 → 13,644 | 20,589 | 22.674% | 20,587.5–20,590.5 |

These windows overlap. Adding the rows would count revenue repeatedly. The annual comparisons use FY2024 [DN-003], FY2025 [DN-005] and FY2026 [DN-010]. The interim operands come from the FY2025 [DN-101] [DN-102], FY2026 [DN-007] [DN-008] [DN-009] and FY2027 [DN-014] [DN-015] filings. Each identifier links to a source filing. See its Geographic Revenue table for the comparative columns.

The FY2026 H1 sequence illustrates an important distinction.

1. On **27 August 2025** the billing vector for the half ended 27 July was (44,209, 15,687, 8,291, 22,618). The residual consists of Singapore 19,173 and other 3,445. The headquarters vector was still unavailable in this series.
2. On **19 November 2025** subtract Q3 from M9 within the new presentation. Worldwide revenue is 147,811 − 57,006 = 90,805. The headquarters vector is (58,582, 16,550, 13,644, 2,029). The China incl. Hong Kong difference is 16,617 − 2,973 − 8,291 = **5,353**. A reviewer could now compute the half, but its split between Q1 and Q2 remained underdetermined. Even the standalone worldwide totals allow the entire 13,644 to fit in either quarter.
3. On **20 May 2026** the next year's Q1 filing supplied the earlier Q1 headquarters comparison, 9,659 versus 5,522, a change of **4,137**. This also identifies Q2 by subtraction, 13,644 − 9,659 = 3,985 versus 2,769, a change of **1,216**.
4. On **26 August 2026** the direct Q2 and H1 comparisons confirmed all four coordinates of each derived vector. They reduce the number of rounded inputs. They do not establish that the split was known to the public in November.

The calendar refers to this corpus. An earlier lawful private ledger might support the same arithmetic. Its existence and availability to any particular analyst were not observed.

## What does the minimum mean?

Hold fixed the same underlying recognized revenue, fiscal interval, currency and measurement, including any treatment of deductions and returns. Require a common nonnegative weight per unit. Suppose only its geographic attribution changes. Equal reported totals are a necessary check. They cannot establish this premise, which could fail with revisions, offsetting changes in the population or signed line items that cannot be grouped consistently.

Use the finest common partition here, in order, US, Taiwan, China including Hong Kong, and residual. Combine Singapore with Other when billing separates it. The following is the entire nominal FY2025 calculation.

| Label | Billing | Headquarters | Change |
|---|---:|---:|---:|
| US | 61,257 | 77,482 | +16,225 |
| Taiwan | 20,573 | 23,600 | +3,027 |
| China incl. Hong Kong | 17,108 | 25,048 | +7,940 |
| Residual | 31,559 | 4,367 | −27,192 |
| Worldwide | 130,497 | 130,497 | 0 |

Let b and h be two vectors summing to W. Place a weight in cell (i,j) if it had billing label i and headquarters label j. Row and column totals must match b and h. The greatest possible unchanged diagonal is the sum of min(bᵢ,hᵢ). Fill each such diagonal first. The remaining positive row and column amounts occupy disjoint sets of indices. Pair them successively until exhausted. This attains the bound for divisible weights and gives

~~~text
minimum change = W − Σ min(bᵢ,hᵢ)
               = ½ Σ |hᵢ − bᵢ|
               = Σ max(0,hᵢ − bᵢ).
~~~

Equivalently this is total variation distance between the normalized distributions multiplied by W. An indivisible transaction list or finer geographic partition may require a larger change. The calculation gives a floor. The arrangement that attains it has no evidential preference over any other feasible arrangement.

**Sensitivity.** Assume each printed amount was rounded to the nearest USD million. Assign ±0.5 to each input and sum absolute half-widths in each linear expression, including Singapore plus Other and subtractions. For each subset of labels, sum the net changes on its inside. Their true sum is minus the sum outside, so use the smaller of the two summed error allowances. The largest such subset change equals the objective above. Maximize the lower endpoints and the upper endpoints separately over all 16 subsets. The resulting interval encloses the minimum under a common true total. It need not be sharp. It supplies neither a probability statement nor an upper bound on actual changed revenue. FY2025 residual uncertainty is 1.5 from three rounded cells. For the derived FY2026 half it is 2.0. Percentages divide nominal values. [The audit](verified.json) records the possible worldwide total error separately.

## A false positive manufactured by an optimization assumption

Now retain the Singapore row of the original billing table. Let x be the dollar overlap between that billing label and customer headquarters in China including Hong Kong. This is a question about a pair of labels on recognized revenue. Neither label represents physical motion.

For annual data alone, row total S and column total D imply the Fréchet bounds

~~~text
max(0,S + D − W) ≤ x ≤ min(S,D).
~~~

The row and column can be disjoint up to the available total. One can be contained in the other up to the smaller size. With S = 23,684 and D = 25,048 these limits are **0 and 23,684**. Under the *extra assumption* that the four-category minimum is attained, all three explicitly named billing categories must remain on their diagonal. The extra 7,940 under China headquarters must come from the residual. The non-Singapore residual only contributes up to 7,875. This imposes a strictly positive 65 floor purely by assumption. Just 65 of extra relabeling over the minimum suffices to restore zero.

Check the same argument with the separate half and quarters for which both classifications are available.

| FY2025 interval | Singapore billing | China incl. HK HQ | Permitted x | If change exactly minimal | Least change when x = 0 |
|---|---:|---:|---:|---:|---:|
| Full year only | 23,684 | 25,048 | 0–23,684 | 65–7,940 | 27,257 |
| H1 | 9,659 | 9,088 | 0–9,088 | 0–2,930 | 11,728 |
| Q3 | 7,697 | 8,142 | 0–7,697 | 710–2,726 | 9,291 |
| Q4 | 6,328 | 7,818 | 0–6,328 | 61–2,284 | 6,944 |
| H1, Q3 and Q4 jointly | 23,684 | 25,048 | **0–23,113** | **771–7,940** | **27,963** |

Quarter consistency trims the upper limit by 571. It preserves zero. In this instance the three separate lower bounds on relabeling sum exactly to the annual lower bound because each region's net change has the same sign throughout. Thus an assignment attaining the annual minimum must attain every subperiod minimum. That assumption creates a larger spurious floor of 771. The table uses nominal amounts. Error in the 771 calculation from independent rounding alone is at most 4.5, from three printed Q3 cells and six inputs to Q4 annual differences. A larger signal relative to rounding does nothing to validate the assumption.

**Verification.** For these particular marginals write Δ for the increase in China incl. Hong Kong attribution, O for non-Singapore residual billing, and M for the ordinary minimum. Holding x fixed requires at least

~~~text
M + max(0, Δ − O − x, x − Δ)
~~~

to change category. In the first positive case, some initial US or Taiwan billing must leave its diagonal to supply that column. In the second, some initial China billing has to leave its diagonal. [overlap.py](overlap.py) constructs a nonnegative matrix that attains this inequality for each integer x in each feasible interval, verifies the original five billing rows and four headquarters columns, and checks the common four-category objective. The 46,801 checks cover annual and subperiod examples. Convex combinations between adjacent witnesses give the corresponding divisible-weight solutions. For the combined row the possible integer totals are the sum of three integer intervals. No client-level, product-level, jurisdictional or shipment constraints enter. The matrices are mathematical counterexamples and have no customer identities.

A competent analyst can do this with a spreadsheet. A useful system would preserve the initial classification, its replacement, the operations and dates needed to derive each comparison, and the distinction between *a required minimum* and *one optimizer's assignment*. A warning produced only by selecting the latter deserves rejection. An actual compliance inquiry requires the [different records described in the downstream study](README.md).

[DN-003]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581024000029/nvda-20240128.htm>
[DN-005]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581025000023/nvda-20250126.htm>
[DN-007]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581025000116/nvda-20250427.htm>
[DN-008]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581025000209/nvda-20250727.htm>
[DN-009]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581025000230/nvda-20251026.htm>
[DN-010]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm>
[DN-014]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581026000052/nvda-20260426.htm>
[DN-015]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581026000075/nvda-20260726.htm>
[DN-101]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581024000264/nvda-20240728.htm>
[DN-102]: <https://www.sec.gov/Archives/edgar/data/1045810/000104581024000316/nvda-20241027.htm>
