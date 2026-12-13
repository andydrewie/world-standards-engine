# Can we win the work and stand behind the claim?

**A customer asks whether renewable electricity covers all manufacturing for its products.** A growth plan raises demand. Test whether the supplier can document the increase, meet the customer's terms and earn a return. The example uses [Apple’s published requirements](requirements.md) and a fictional order. It makes no assumption that a named supplier has an order, a shortfall or a right to advertise the relationship.

[Review your own offer](../../../docs/DECISION.md#prepare-a-customer-response) · [Download all six revisions](../../../runs/decision/offer-v2.json?raw=true) · [Revision history](../../../docs/DECISION_HISTORY.md) · [Inspect the evaluated results](../../../runs/decision/offer-results.json) · [Trace public supplier evidence](supplier.md)

## Start with a real purchase

In December 2019 [ELYSIS announced a sale to Apple](https://elysis.com/en/apple-purchases-from-elysis-a-first-carbon-free-commercial-aluminium-batch). In 2022 Apple described using the metal in the 16-inch MacBook Pro and procuring more for iPhone SE. Its [2026 environmental report, p. 32](https://www.apple.com/environment/pdf/Apple_Environmental_Progress_Report_2026.pdf#page=32) confirms 2022 shipments. This is a documented route from a change in production technology to a purchase and a shipped product. The reported carbon benefit concerns the smelting process. Neither party disclosed a comparable price, batch size or premium in the reviewed sources.

[Apple’s procurement record](procurement.md) also shows supplier screening and corrective action. The company reported excluding 11% of prospective suppliers since 2020 in its 2024 report across its entire Code and Standards. [Its CDP response](requirements.md#what-is-at-stake-for-the-buyer) separately describes retaining and engaging suppliers on climate issues. The first number cannot estimate the probability of losing a bid over electricity.

## Test the promise

The example asks whether the team can substantiate a **full match for the declared period**. Apple’s supplier standards v5, effective 11 November 2025, address power used in global Apple manufacturing. Apple describes a before-2030 renewable electricity objective for direct manufacturing. The date set for covered carbon neutrality has its own rule. A present gap defeats a claim of full coverage today. It cannot establish that a future deadline was missed.

| Revision | What the team learns | Consequence |
| --- | --- | --- |
| 1 | Manufacturing uses 1,200,000 kWh. The reviewed schedule covers 900,000. | Hold the full claim. Identify eligible supply for the remaining 300,000 kWh. |
| 2 | Procurement revises its figure to 1,200,000 kWh. | The arithmetic matches. The previous evidence still covers 900,000. Reopen that finding. |
| 3 | A reviewer checks the replacement schedule for the revised amount. | The selected checks support handoff to an authorized reviewer. |
| 4–5 | Finance tests a different award probability and then a different price. | Commercial results change. The evidence does not. |
| 6 | The supplier withdraws its replacement schedule. | Reopen the power finding. The figures still add up. Review any responses already sent. |

All six reviews retain **1,200,000 kWh of demand**. Additional qualifying power closes the quantity gap. Check instruments against the applicable Apple Specification for Clean Energy before counting them. The public Code names that separate specification. We could not verify a complete authorized edition in the public package. A report, logo, certificate or offset alone cannot establish acceptance. WSE uses the preparer's reviewed findings and does not independently authenticate the underlying instruments.

**A message the preparer can defend at revision 1** is “We have documented 900,000 of the 1,200,000 kWh in scope. We are reconciling the remaining 300,000 kWh with procurement.” At revision 6, check whether the earlier records remain independently usable. Withdrawal of the replacement does not automatically revive the prior finding.

## Test the economics without pricing goodwill

A fictional 10,000-unit order at US$100 with variable cost US$80 yields US$200,000 of contribution if won. Assume an ordinary bid has a 40% chance of winning. The proposed offer costs another US$2 per unit and US$10,000 up front whether it wins or loses. The comparison assumes both offers are permissible for the same order. If the customer would exclude the baseline offer, model a separately justified alternative. Never quote an unsupported claim.

| Offer | Assumed chance of winning | Change in expected contribution after investment |
| --- | ---: | ---: |
| Same price | 40% | −US$18,000 |
| Same price | 50% | US$0 |
| US$5 premium | 40% | +US$2,000 |
| US$4 premium | 37.5% | −US$7,500 |

At unchanged odds the extra cost requires **US$4.50 per unit** to break even. At the original price the award probability would need to rise from **40% to 50%**. Neither increase is evidenced. If the new bid loses, US$10,000 has still been spent. That cash outflow differs from the expected difference versus the original offer.

**Calculation.** For each offer multiply the order quantity by price less variable cost, then multiply by that offer's award probability. Subtract the incremental upfront cost from the proposed offer and compare the two expected contributions. The parity calculation removes the premium while holding proposed odds constant. Break-even price and probability thresholds round upward. The comparison holds unit volume, delivery period and currency fixed. It excludes renewals, financing, taxes and unmeasured reputation effects. A change in price can change the probability of award. Test the two together. [Independent numerical controls](pricing-checks.json) · [Arithmetic](../../../wse/buyer.py)

## What would make trust observable?

A relationship can strengthen even when the customer never pays a higher unit price. Keep separate records for each question.

| Question | Evidence to retain |
| --- | --- |
| Did we earn access to more work? | Buyer qualification, shortlist or renewal decision with date, scope and reason. Compare invitations and awards for equivalent programs. |
| Did we earn a premium? | Matched quotes and accepted orders with equivalent volume, quality, delivery, credit and warranty terms. Separate exchange rates and market changes. |
| Did we keep our promise? | Agreed milestone, named owner, measured delivery, buyer acceptance and unresolved corrective actions. |
| Can we say so publicly? | Exact wording, approved use, confidentiality and customer consent, measurement period, scope, supporting records and correction owner. Revisit every use if evidence changes. |

The current tool preserves the evidence and revisions for the claim. An authorized customer process must supply award, acceptance, correction and renewal records. The output explicitly leaves acceptance, reputation value and verified premium unknown. It grants no publication rights.

### 中文摘要

此案例用 Apple 公開的供應商規範搭配虛構訂單，檢查能否向客戶說明再生電力已全額匹配。用電維持 120 萬度，起初只有 90 萬度有佐證。採購更新數字後，仍須核對新佐證。撤回文件時，只重啟相關審查。公開宣稱前另須確認揭露權限與更正責任。

假設訂單一萬件，每件成本增加 2 美元，前期另投入 1 萬美元。接單機率維持 40% 時，每件須加價 4.50 美元才達損益平衡。不加價時，接單機率須升至 50%。這是條件試算。實際議價能力、商譽與續單效果須由可比報價、訂單與客戶紀錄驗證。
