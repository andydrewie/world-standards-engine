# Did the outside H20 sale cover its original cost?

**The public figures leave both signs possible.** NVIDIA reported an H20 sale from previously reserved inventory through its existing process. The associated $180 million accounting benefit cannot establish original-cost profitability, a second recovery or the value a faster desk could have added. The filings also do not date the underlying decision to redirect a particular lot.

## What was already in place?

* **26 February 2025.** Before the April notice, the [FY2025 10-K](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000023/nvda-20250126.htm) said a write-down establishes a new inventory cost basis that is not subsequently written up. It discussed excess purchase commitments separately. See Note 1, p. 60. At p. 51 PwC described tests of controls and assumptions about demand and market conditions, underlying data and external comparisons.
* **28 May and 27 August.** The [Q1 10-Q, Note 1, p. 8](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000116/nvda-20250427.htm) and [Q2 10-Q, Note 1, p. 9](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000209/nvda-20250727.htm) reported no material changes to significant accounting policies. Changes in demand forecasts and individual estimates remain possible.
* **25 February 2026.** The [FY2026 10-K](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm) kept that cost-basis policy. Note 1, p. 59 and PwC’s inventory discussion at p. 50 now explicitly include regulatory export restrictions in demand assumptions. The following two PwC paragraphs on judgment and procedures match FY2025 after whitespace normalization. The changed description cannot date the introduction of a control. The repeated text cannot prove identical procedures in practice. Neither report certifies order-level mitigation.

## Two allocations that match the same reported totals

The [27 August 2025 10-Q](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000209/nvda-20250727.htm), pp. 24–25 and 28, ties the release to the outside-China sale in the quarter ended 27 July. The $180 million is inside the $501 million in quarterly releases across products and settlements. It supplies no evidence of a write-up of unsold stock or separate renegotiation with a supplier. Page 3 reports consolidated revenue of 46,743, cost of revenue of 12,890 and gross profit of 33,853, all in US$ millions.

For illustration, use 650 as the sale amount at stated precision. Assign the whole 180 to a prior write-down on those goods. Assume no other costs for the lot. The sale-period cost is the original cost less 180. The cumulative gross result also includes the earlier expense. The other costs are the residual required to preserve consolidated cost of revenue.

| Hypothetical original cost | Cost at sale | Gross profit at sale | Cumulative gross result | Other Q2 costs of revenue |
| ---: | ---: | ---: | ---: | ---: |
| 500 | 320 | 330 | +150 | 12,570 |
| 800 | 620 | 30 | −150 | 12,270 |

Both allocations reproduce consolidated Q2 gross profit. They test these figures alone. They neither reconstruct company entries nor price cash collection, the value of an alternative use or the gain over doing nothing. A sale below original cost could still beat scrapping. Ask for dated offers, usable quantities, original and remaining cost by lot, collection terms and the best alternative available before release. Count the inventory benefit once.

Run `python3 -B check.py` here to reproduce the arithmetic and compare the saved paragraph digests in [facts.json](facts.json). With the four named EDGAR HTML files locally available, `python3 -B check.py --raw DIRECTORY` also verifies the full filing digests and the cited words and figures using lxml. The public filings matched on 17 December 2026. This private study is a financial sensitivity exercise with no practitioner review.

## 這筆銷售足以回收原始成本嗎？

公開數字無法判定。輝達在 2025 年 2 月已說明，存貨減記後會形成新的成本基礎，日後不再調高。8 月季報將 1.8 億美元的準備回轉連結到中國以外的 H20 銷售，不能另計一筆現金回收。假設售價為 6.5 億美元，先前減記全部歸於該批貨，且沒有其他相關成本。若原始成本分別為 5 億與 8 億美元，兩例皆能重現當季合併毛利，但計入先前減記後，該批貨一例賺 1.5 億，另一例虧 1.5 億。即使未收回原始成本，出售也可能優於報廢。要估計提早查核能增加多少價值，仍須查明當時可行的替代方案與期限。
