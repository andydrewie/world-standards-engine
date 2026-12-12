# Who buys from TSMC, and what does TSMC require of its suppliers?

**TSMC [names Apple, NVIDIA, AMD, Broadcom and Qualcomm as customers](https://pr.tsmc.com/english/news/3210).** It leaves its largest accounts anonymous. Its [2025 Form 20-F](https://www.sec.gov/Archives/edgar/data/1046179/000162828026025362/tsm-20251231.htm) reports approximately **78% of net revenue** from the ten largest customers. Note 38(b)(2) gives **19% for A and 17% for B**. Neither percentage can be assigned to a named buyer from these disclosures.

The [September 2026 financial statements, note 30(d)](https://www.sec.gov/Archives/edgar/data/1046179/000104617926000801/a2026q3consolidatedreport-.htm) put the top ten at **87% of accounts receivable**. That figure measures outstanding balances on one day. It cannot update the annual sales ranking.

## What each buyer confirms

| Buyer | Evidence and limits |
| --- | --- |
| AMD | [2025 Form 10-K, p. 21](https://www.sec.gov/Archives/edgar/data/2488/000000248826000018/amd-20251227.htm) identifies TSMC for all microprocessor and GPU wafers at 7 nm or smaller nodes. |
| Apple | [FY2022 list, pp. 1, 21](https://www.apple.com/supply-chain/pdf/Apple-Supplier-List.pdf#page=21) identifies Apple manufacturing by TSMC in Taiwan, Shanghai and Washington. The 98% coverage describes the whole list’s share of relevant direct spend. Apple’s [August 2025 statement](https://www.apple.com/newsroom/2025/08/apple-increases-us-commitment-to-600-billion-usd-announces-ambitious-program/) calls Apple the first and largest customer **at the Arizona factory**. |
| Broadcom | [2025 Form 10-K, p. 16](https://www.sec.gov/Archives/edgar/data/1730168/000173016825000121/avgo-20251102.htm) says TSMC produced about 95% of wafers made by Broadcom’s contract manufacturers. That share measures Broadcom’s dependence. |
| NVIDIA | [2026 Form 10-K, p. 8](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm) names TSMC and Samsung as wafer foundries. It assigns no share in this passage. |
| Qualcomm | [2026 Form 10-K, p. 9](https://www.sec.gov/Archives/edgar/data/804328/000080432826000128/qcom-20260927.htm) lists TSMC, Samsung and GlobalFoundries among primary foundries for its QCT business. |

## When TSMC is the buyer

TSMC reports that its Taiwan fabs sourced **65.5% of indirect raw materials** and **45.3% of spare parts** locally in 2025 ([p. 71][survey]). Its [2026 supplier awards][awards] identify Jentech for production support, Shiny Chemical for green manufacturing and Pegatron for IT service. The [register](foundry.json) matches six exact [Chinese names](https://pr.tsmc.com/chinese/news/3355) to TWSE companies. Pegatron is a seventh, shorter name match.

**Check the work covered by the order.** Apple also lists Pegatron for manufacturing in mainland China and India ([FY2022, p. 16](https://www.apple.com/supply-chain/pdf/Apple-Supplier-List.pdf#page=16)). Its TSMC IT award supplies no evidence that the IT service supports Apple production. Neither relationship establishes a particular seller, customer allocation or price on a new order.

| Decision | Published position | Evidence to request |
| --- | --- | --- |
| Admit a supplier | TSMC requires new suppliers to sign its [Supplier Code][code] and ethics assurance before engagement. The code draws primarily on the Responsible Business Alliance (RBA). TSMC considers adherence in purchasing and reserves the right to adjust or cancel orders. | Signed editions, audit scope, findings and corrective action records. An RBA reference alone establishes no universal certification requirement. |
| Manage the next tier | [FY2025 p. 73][survey] encourages broader extension. The 6 July 2026 Code §E12 requires suppliers to communicate the code and monitor compliance. [Standards v3 §E4, pp. 97–99][tier] describes terms in contracts or purchase orders, major supplier identification, assessment of high risks and follow-up. | Applicable clauses, communication, verified risk assessments, correction plans and closure evidence. Confirm what reaches each subcontractor. |
| Qualify raw materials | TSMC requires statistical process control and ISO 9001 certification for **major** raw material suppliers. [pp. 55 and 61][quality] report 100% certification for that cohort in Taiwan and specified additional fabs. The [20-F, p. 22][annual] says quarterly quality and delivery reviews affect future quantities. | TSMC’s designation, site and product scope of the certificate, control data and change reviews. Its indicators include spend, sole sourcing and continuing orders for critical processes. |
| Accept equipment | [Annual report p. 172][tool] requires SEMI S8 ergonomics and safety approval for new tools. SEMI S2 is a safety review example. TSMC [reports 136 clearances among 175 new tools evaluated][tools]. | Applicable editions, model and configuration, safety assessments and site sign-off. The report gives no reason for the other 39. |
| Assess cybersecurity | TSMC says its [SEMI E187 program][security] requires certification for equipment suppliers. It separately requires ten security controls for critical suppliers. More than 90% of key suppliers earned A or higher on third-party assessments (p. 225). | Certificate scope, applicable dates, control schedule, remediation and site acceptance. That rating measures a different assessment. These later reports cannot establish a 2018 rule. |

## Can a supplier use the same electricity evidence for Apple?

[TSMC Code §C6][code] requires an absolute corporate emissions reduction goal and public reporting of energy, Scopes 1 and 2 and significant Scope 3 emissions. [Standards §C6.1, pp. 69–70][energy] includes purchased goods and services, annual reporting, boundaries, bills and calculations. It also describes facility-level implementation. Clarify any reliance on a facility-only target with the buyer.

- TSMC gives renewable electricity as one option. [Page 86][green] reports separate GREEN agreements with more than 50 major contributors covering about 90% of raw-material supply-chain emissions. Those agreements include renewable energy targets. Obtain the supplier’s actual target and allocation terms.
- [Page 89, capital goods][facility] calls for ISO 14064 inventories and third-party verification from **facility system suppliers**. The 93% verification result on p. 72 covers a different population of Taiwan suppliers using over 5 GWh annually at one site. [Chinese note 6][zh] specifies electricity.
- A group inventory can support [Apple’s electricity review](../apple/requirements.md). It cannot establish how much eligible electricity matched Apple production. Preserve the buyer-specific allocation, period and proof against double counting. These disclosures establish no price premium.

## How far adoption can be checked

TSMC reports 1,429 questionnaires for the prior year's cohort and 1,451 qualifying suppliers in 2025. Its [English definition][survey] says more than three annual orders and [Chinese note 1](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-c.pdf#page=71) includes three. Both require direct trade above NT$5 million with exclusions. Confirm a three-order case. This survey cutoff cannot exempt a supplier from the code.

[Pages 76–77][survey] report 193 audits of high-risk significant suppliers, including 70 by third parties. TSMC separately describes [five contractor pilot audits](https://esg.tsmc.com/en-US/articles/427) using the RBA Code and ISO 45001 in 2026. Neither count proves a particular supplier passed.

[Source dates, hashes, issuer matches and checks](foundry.json) · Research through 12 December 2026. Practitioner review and private terms remain open. Listed-company data from the Financial Supervisory Commission, Securities and Futures Bureau via TWSE under [Open Government Data License Taiwan 1.0](https://data.gov.tw/license). WSE selected and matched names.

[annual]: https://investor.tsmc.com/sites/ir/sec-filings/2025_20F%20Report.pdf#page=28
[awards]: https://pr.tsmc.com/english/news/3355
[code]: https://esg.tsmc.com/file/public/Supplier_Code_of_Conduct_e.pdf
[tier]: https://esg.tsmc.com/file/public/Supplier_Sustainability_Standards_e.pdf#page=105
[energy]: https://esg.tsmc.com/file/public/Supplier_Sustainability_Standards_e.pdf#page=77
[survey]: https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf#page=71
[quality]: https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf#page=55
[tool]: https://investor.tsmc.com/sites/ir/annual-report/2025/2025%20TSMC%20Annual%20Report.E.pdf#page=88
[tools]: https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf#page=173
[security]: https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf#page=223
[green]: https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf#page=86
[facility]: https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf#page=89
[zh]: https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-c.pdf#page=72
