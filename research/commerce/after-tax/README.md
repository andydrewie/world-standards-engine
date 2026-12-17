# Why the same H20 adjustment changes net income by $3,553 million

**Private source check · 17 December 2026 · [繁體中文](#稅後差額怎麼算)**

NVIDIA's [27 August 2025 CFO reconciliation](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000207/q2fy26cfocommentary.htm) shows two presentations of first-half FY2026 non-GAAP net income. Excluding H20 charges and releases, net of their related tax effect, raises the first figure by **$3,553 million**. The difference measures an adjustment in an unaudited earnings table. It cannot establish cash taxes, economic loss without the restriction or savings available to WSE.

## Read across one column before comparing periods

Use the reconciliation of GAAP to non-GAAP financial measures, from the GAAP net income row to the last H20-adjusted net income row. The [results release](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000207/q2fy26pr.htm) repeats the amounts in the same Form 8-K. All amounts below are US$ millions. The first two columns here are in chronological order. In the original, Q2 precedes Q1 and the H1 figure is in the **fourth** data column.

| Net income and adjustments | Q1 to 27 April 2025 | Q2 to 27 July 2025 | H1 to 27 July 2025 |
| --- | ---: | ---: | ---: |
| GAAP net income | 18,775 | 26,422 | 45,197 |
| Ordinary pretax adjustments | +1,813 | −521 | +1,291 |
| Tax effect of those adjustments | −694 | −166 | −859 |
| Separate OBBBA tax adjustment | — | +48 | +48 |
| **Non-GAAP net income including H20** | **19,894** | **25,783** | **45,677** |
| Further H20 pretax adjustment | +4,538 | −180 | +4,358 |
| H20 income tax adjustment | −797 | −8 | −805 |
| **Non-GAAP net income excluding H20 effects** | **23,635** | **25,595** | **49,230** |
| **Difference between the two non-GAAP figures** | **+3,741** | **−188** | **+3,553** |

The issuer prints the second-quarter H20 tax line in parentheses. Preserve **−8** even though the inventory release has the opposite sign from the original expense. The separate $48 million adjustment for the One Big Beautiful Bill Act already enters both presentations. No inference about why the H20 tax line has that sign follows here. Rounding may affect individual rows. The two quarterly pretax adjustments above the first subtotal add to 1,292 and their tax effects add to −860. The two $1 million differences cancel at that subtotal.

The [28 May 2025 Q1 commentary](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000115/q1fy26cfocommentary.htm) lets a reviewer derive Q1 earlier. Compare the principal reconciliation with the separate H20 schedule immediately before the outlook reconciliation. The combined pretax adjustment less the ordinary one is 6,351 − 1,813 = 4,538. The tax difference is −1,491 − (−694) = −797. The result agrees with the later Q1 column. The Q2 inventory release and half-year total were then unknown in this record.

## A $1,822 million error from mixing editions

The [November 2025](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000228/q3fy26cfocommentary.htm) and [February 2026](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000019/q4fy26cfocommentary.htm) CFO tables include the H20 effects in starred non-GAAP totals. Their double-asterisk notes describe the Q3 effect and then both Q3 and Q4 effects as insignificant. They supply no exact zero. The February outlook also announced a change in the treatment of stock-based compensation.

The [August 2026 commentary](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000073/q2fy27cfocommentary.htm) says historical non-GAAP information now includes stock-based compensation expense. Its FY2026 six-month comparative shows GAAP net income of 45,197 again. The revised non-GAAP figure including H20 is **43,855**. The change from 45,677 is a 3,099 reduction in pretax adjustments partly offset by a 1,277 increase in the signed tax adjustment. At printed precision the pretax change matches the earlier stock-compensation adjustments of 123 in gross profit and 2,976 in operating expenses.

Subtracting 43,855 from the earlier H20-excluded 49,230 would give **5,375**. That mixes definitions and overstates the 2025 within-table difference by **1,822**. These exhibits supply no new exact H20-excluded half-year amount on the revised basis.

## A smaller residual worth preserving

Reconstruct the same FY2026 half from later comparative columns, all on the updated basis. The [May 2026 Q1](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000051/q1fy27cfocommentary.htm) and August Q2 figures add to 19,094 + 24,763 = **43,857**. In [November 2026](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000088/q3fy27cfocommentary.htm) the nine-month figure less Q3 gives 74,836 − 30,979 = **43,857**. Both exceed the printed half by **2**. GAAP net income and the tax rows agree across these calculations. The difference is in two pretax components. The November table’s single-asterisk note also gives an H20 pretax amount of $4.3 billion for the comparable nine months and calls the quarter’s impact insignificant. This note supplies no exact Q3 amount or updated H20 tax figure.

| Signed non-GAAP adjustment | Q1 plus Q2 | Printed H1 | Nine months less Q3 |
| --- | ---: | ---: | ---: |
| Operating income | 163 + 101 = 264 | 263 | 351 − 87 = 264 |
| Equity securities | 175 − 2,247 = −2,072 | −2,073 | −3,426 + 1,354 = −2,072 |

If the three final numbers Q1, Q2 and H1 were each rounded once to the nearest million from additive underlying amounts, the absolute discrepancy could not exceed 3 × 0.5 = 1.5. Since the displayed values are integers, the largest possible discrepancy would be 1. **Rounding components before adding can produce 2.** For illustration, let the quarterly operating adjustments be 162.6, 100.6, 87.4 and the equity adjustments be 174.6, −2,247.4, −1,353.6. Rounding each quarterly, half-year and nine-month component separately reproduces every displayed component in the last table. This constructed explanation leaves the issuer's actual calculation method open.

The original nine-month pretax total also falls 1 below its displayed components. The original FY2026 non-GAAP annual net income exceeds the printed nine months plus Q4 by 1. These residuals do not identify a misstatement, an H20 transaction or an extra tax adjustment. Preserve the reported columns. Ask for the underlying reconciliation if finer precision matters.

## Reproduction

Run `python3 -B check.py` in this directory. The [offline calculation](check.py) uses [selected values and source fingerprints](facts.json). Columns are named for the exhibit edition, then the FY2026 period being measured. M9 means nine months. All dates of acceptance are SEC timestamps from the corresponding source register records. They cannot establish actual receipt. The source check on 17 December matched seven CFO commentaries and four accompanying earnings releases against the recorded response digests. The earnings releases repeat one issuer's figures and carry no independent evidentiary weight.

With authorized original EDGAR HTML files under their published filenames, run `python3 -B check.py --raw DIRECTORY`. This optional check requires lxml, tested with 6.1.1. It verifies file digests, period headings, selected rows, signed values and selected basis and footnote language. No source document is bundled. The initial exact component test failed on the original nine-month pretax residual. The replay preserves that difference explicitly. This is machine research without practitioner review.

## 稅後差額怎麼算？

輝達在 2025 年 8 月 27 日公布的調節表中，2026 會計年度上半年非一般公認會計原則（non-GAAP）淨利為 456.77 億美元。再排除 H20 淨費用及相關所得稅影響後，為 492.30 億美元。兩者相差 **35.53 億美元**。換成百萬美元，稅前調整為 4,358，相關所得稅調整為 −805。第一季差額為 3,741，第二季為 −188。第二季的回轉為 −180，另有 −8 的所得稅調整，兩項均須保留原表的負號。這是同一期兩種非 GAAP 淨利的差額，無法據此推算實際繳稅、可避免損失或 WSE 的節省金額。

自 2027 會計年度起，輝達把股份基礎給付費用納入非 GAAP 指標，也更新歷史比較數。2026 年 8 月公布的上年同期非 GAAP 淨利為 43,855 百萬美元，含 H20 影響。用舊版的 49,230 減去新版的 43,855，會高估原表差額 **1,822 百萬美元**。

新版首兩季相加，或以新版前九個月減第三季，均為 43,857 百萬美元，比直接列報的上半年金額多 2 百萬美元。差額分別來自營業利益調整與權益證券調整，各相差 1 百萬美元。若先把各分項四捨五入再加總，可以重現差額。尚未查明公司實際算法，不能據此認定錯報，亦不能把差額算成 H20 費用。應保留原始版本與完整期間。
