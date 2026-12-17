# When would verification change the economics?

[Decision](README.md) · [Financial history](positions.md) · [Contract terms](contracts.md) · [Methods](methods.md)

**The counterfactual requires two feasible actions with different net outcomes.** A better estimate of an expense might change planning without changing cash. A correct alert after the last binding deadline may improve the record but have no economic effect on that order. An unnecessary check can destroy a right that the ordinary process would have used on time.

The [model](model.py) evaluates **100 conditional rows**. Each family is released only after its named public inputs are available in [events](events.json). Some families use public terms numerically, others take only the type of decision from the record. All unobserved prices, shares, calendars, rates, costs, shocks and behavior are [illustrative](assumptions.json). The ranges are stress cases, with no estimated distribution or confidence interval. The [complete outputs](results.json) include adverse results and zero differences.

| Public input available by | Question | Rows | What is drawn from the record |
|---|---|---:|---|
| 26 Feb 2025 | Could a right be exercised in time? | 24 | $30.8bn enterprise supply pool as a scale reference and a mix of flexible and firm terms |
| 28 May 2025 | Could a lawful alternative sale beat reuse? | 9 | Management’s statement about reuse, with no reported price of that reuse |
| 25 Sep 2025 | Could unused capacity still require payment? | 4 | Residual commitment and service agreement structure |
| 25 Feb 2026 | Would inspected imports still beat the alternative? | 18 | Issuer-reported 25% tariff and uncertain admission |
| 31 Mar, 10 Aug and 14 Dec 2026 | How sensitive is a draw to rates? | 9 | Three separate facility margins and two disclosed undrawn fees |
| 26 Aug 2026 | What if tariff costs cannot be passed through? | 6 | The earlier rate plus the issuer’s statement about pricing |
| 26 Aug 2026 | How expensive are extended terms? | 9 | Disclosed 90-day to one-year range and one earlier note yield as a numerical reference |
| 26 Aug 2026 | What happens after a valid support trigger? | 9 | Support, remedy and reimbursement structure |
| 12 Nov 2026 | What if collateral takes longer to realize? | 12 | One borrower’s September principal and two collateral categories |

Amounts are in **USD millions**, nominal, before tax. Unless specified, cash at day `t` is multiplied by `D(t) = 1 / (1 + 0.08 × t / 365)`. The assumed 8% simple rate converts each flow to the same decision date. It is neither an observed funding curve nor an allowance for default. Prices and outcomes displayed below are rounded after calculation. The rows are alternatives or different decisions, often against the same underlying resources. Do not sum them.

## 1. Buy flexibility or improve the response?

The [26 February annual report](sources.md#nv-fy2025) describes arrangements that could still be changed and other orders that could not. At that date an analyst could have asked an ex ante question about flexibility without naming H20, predicting a license change or knowing the later provision.

Take 1, 10 or 100 basis points of the disclosed $30,800m pool **only to set the scale**. These are hypothetical test books of $3.08m, $30.8m and $308m. No actual mix, product allocation, exposure bound or timing is inferred. Start a new fictional calendar from the decision to commit. An adverse event makes the goods unusable for the intended purpose. On a flexible fraction of face value `F`, assume the buyer can cancel through day 120 inclusive, pay a 10% fee that day and forgo any subsequent material recovery. Otherwise it pays full cost on day 365 and recovers 35% of cost on day 540. This is a deliberately simplified right. A real order may require multiple notices, receipt within business hours, proof of authority and an accepted release.

The gain on valid exercise is the avoided payment less both foregone recovery and the fee.

```text
G = F × [D(365) − 0.35 × D(540) − 0.10 × D(120)]
exercise = right exists AND valid response by day 120 AND G > 0
S = (candidate exercise − ordinary exercise) × max(G, 0) − C
N = −C − 0.025
net(p) = p × S + (1 − p) × N
```

Use 1 for exercise and 0 otherwise. The candidate incurs an additional $40,000 review in every state. In the no-event state it also incurs $25,000 for an unnecessary hold. Both costs are present values at the commitment decision. In the ‘buy’ case alone, `C` includes an additional premium of 1% of **the whole test book**, paid up front. In the other cases both parties have the same rights or neither does. Any common premium cancels. The assumed response times mean valid execution is possible at that time. An alert issued then with legal review still pending would be insufficient.

For negative no-event net `N` and nonnegative event net `S`, the break-even event weight is `−N / (S − N)`. If both are negative no event weight in the unit interval can break even. The weights describe how often this **whole opportunity** would have to arise under these exact terms and execution assumptions. They say nothing about the probability of a legal change, noncompliance or default.

### Compare the same $30.8m test book

| Rights and action | Ordinary day | Candidate day | Event net | No-event net | Minimum event weight | Net at 5% | Net at 20% |
|---|---:|---:|---:|---:|---:|---:|---:|
| Both can change 25% | 130 | 110 | 3.930 | −0.065 | 1.63% | 0.135 | 0.734 |
| Candidate buys right on 25% | 130 | 110 | 3.622 | −0.373 | 9.34% | −0.173 | 0.426 |
| Both in time | 110 | 110 | −0.040 | −0.065 | None | −0.064 | −0.060 |
| Neither has a right | 130 | 110 | −0.040 | −0.065 | None | −0.064 | −0.060 |
| Candidate on last day | 130 | 120 | 3.930 | −0.065 | 1.63% | 0.135 | 0.734 |
| Both too late | 130 | 121 | −0.040 | −0.065 | None | −0.064 | −0.060 |
| Added review loses right | 110 | 121 | −4.010 | −0.065 | None | −0.262 | −0.854 |
| Both can change 100% | 130 | 110 | 15.838 | −0.065 | 0.41% | 0.730 | 3.116 |

For the first row, `F = 7.7` and `G = 3.969576`. Paying $308,000 to obtain an otherwise absent right changes the decision at a 5% weight. Crediting the whole gain to software would misattribute the value of the contract. With equal 25% rights, reducing the book from 10 to 1 basis point increases the break-even weight to 15.40%. Increasing it to 100 basis points lowers the threshold to 0.164% **only under fixed processing costs**. Scaling this result to an issuer ignores variation in costs, deadlines, substitute demand and joint exposure.

Condition A can already exercise with a timely ordinary review. B, using the same public record, cannot fill in the order or valid notice. C might move a response from day 130 to 110 by authenticating a new supplier confirmation. Test this separately against A given the same confirmation. D might help if a conflicting release from a lender is the last obstacle. It might also be slower or more expensive. The 20-day improvement, if it occurs, matters only because it crosses the deadline. Even a 9-day advantage in the expired case earns nothing on the option.

## 2. Test the best available alternative

The [May 2025 results](sources.md#cfo-fy2026q1) identify actual material reuse. The [August results](sources.md#cfo-fy2026q2) subsequently identify an unrestricted sale outside China. The model does not assume the latter buyer or sale existed in May. It challenges a proposed alternative against a reuse baseline already credible by then.

Consider an eligible lot with $60m still payable immediately under **both** choices. Net reuse yields $45m on day 60. A fully authorized alternative buyer could instead pay a fraction of a hypothetical $100m invoice. Adaptation costs $10m and displaces $15m of other contribution today. Ignore any already sunk costs. Define the discount from the hypothetical invoice as `d`.

```text
reuse = 45 × D(60) − 60
sale = 100 × (1 − d) × D(receipt) − 10 − 15 − 60
maximum d = 1 − [45 × D(60) + 25] / [100 × D(receipt)]
```

| Receipt | Increment at 5% discount | At 25% | At 50% | Break-even discount |
|---|---:|---:|---:|---:|
| Day 45 | 24.656 | 4.852 | −19.904 | 29.899% |
| Day 180 | 21.978 | 2.738 | −21.314 | 27.846% |
| Day 365 | 18.547 | 0.029 | −23.120 | 25.031% |

At day 180 and 25%, the sale leaves **−$12.847m**, compared with **−$15.584m** on reuse. It reduces the loss on the assumed remaining cash flows. It does not create a profitable original project. At day 365 the roughly $28,544 advantage disappears with even the illustrative $40,000 review cost from the previous test. A responsible reviewer must verify end use, technical conversion, applicable permissions, buyer acceptance, collectibility, logistics, title and displaced orders. Compare against all lawful uses already available and include the costs of delay. There is no basis here to multiply the issuer’s $4,538m charge by a salvage percentage.

## 3. A license can leave negative incremental contribution

The [February 2026 report](sources.md#nv-fy2026) identified a 25% tariff under the H200 inspection program. It left Chinese admission unresolved. At that point the model keeps 0%, 50% and 100% pass-through branches. The [August report](sources.md#nv-fy2027q2) said the company had been unable to pass through the tariff. The separate later run fixes that input to zero as an interpretation of the statement. The earlier sensitivity remains intact. No one is assumed to know in February which result would be reported.

Assume the transaction is independently authorized, inspected, admitted and accepted. A hypothetical $100m base invoice costs $68m to produce plus $4m handling. The alternative would earn $12m today. Duty is `T = 25% × customs value`, with assumed bases of $40m, $60m or $80m. The model pays costs and duty today and assumes collection in full at day `t`. Passing fraction `a` of duty into the price would yield the following amounts.

```text
contribution = (100 + a × T) × D(t) − 72 − T
increment = contribution − 12
required all-in invoice = (84 + T) / D(t)
required pass-through = (required all-in invoice − 100) / T
```

| Customs value | Duty | Increment at zero pass-through, day 90 | Day 365 | Minimum invoice, day 90 | Day 365 |
|---|---:|---:|---:|---:|---:|
| 40 | 10 | 4.066 | −1.407 | 95.854 | 101.520 |
| 60 | 15 | −0.934 | −6.407 | 100.953 | 106.920 |
| 80 | 20 | −5.934 | −11.407 | 106.052 | 112.320 |

At a $60m customs base and day 90, even positive contribution of $11.066m trails the alternative. Break-even requires recovering 6.35% of the duty in price, rising to 46.13% by day 365. A negative signed requirement in the $40m, day 90 case means the price already exceeds the threshold. Neither customs value nor the identity of the party bearing the duty can be inferred from revenue. Verify valuation, classification, route, importer, date, applicable law and price allocation separately. If admission fails, the fulfilled-sale model ceases to apply. Return, storage, replacement and binding supply payments then require a different cash schedule.

## 4. Timing of credit and bank funding

### NVIDIA as a trade creditor

The [August filing](sources.md#nv-fy2027q2) disclosed extended payment terms in some cases. On a hypothetical $100m invoice, compare payment at 90, 180 or 365 days to day 30, assuming full collection and the same delivery. The 4.273% two-year yield from the [June pricing](sources.md#nv-price) supplies a scale reference. Using it as a simple short-term rate, then adding 300 and 600 bp, is a sensitivity assumption. The issuer’s original offering is evidence of neither a later discount curve nor the customer’s cost of funds.

At rate `r`, let `V(t) = 100 / (1 + r × t / 365)`. The time cost is `V(30) − V(t)`. The minimum percentage uplift on the later invoice is `100 × [V(30) / V(t) − 1]`.

| Rate | Day 90 cost | Day 180 cost | Day 365 cost | Day 365 uplift |
|---|---:|---:|---:|---:|
| 4.273% | 0.693 | 1.714 | 3.748 | 3.91% |
| 7.273% | 1.168 | 2.868 | 6.186 | 6.64% |
| 10.273% | 1.633 | 3.985 | 8.479 | 9.35% |

The most important missing facts are agreed price and any financing component, obligor and guarantor, actual collection days, recourse, recoveries, advance payments, insurance exclusions and the incremental demand obtained. A perfectly performing receivable can still be costly. It would be misleading to apply the one-year result to the entire receivables balance.

### CoreWeave borrowers

The [agreements](contracts.md) identify different borrowers, collateral and recourse. Take an illustrative $100m eligible floating draw for 30 days on a 360-day basis. Use flat synthetic base rates of 0%, 3% and 5%, applying the stated margin to each. This approximates a period-equivalent base, without reconstructing daily compounding, business-day observation rules, term resets, floors above the assumed rate, fee holidays, taxes, hedges or other charges. The hypothetical principal is small enough for the disclosed facilities. It does not demonstrate draw eligibility or availability on a particular day.

| Facility | Margin | Gross carry at 0% | At 3% | At 5% | Avoided undrawn fee for same amount | Added cost at 3% |
|---|---:|---:|---:|---:|---:|---:|
| [4.0](sources.md#cw-ddtl40) | 225 bp | 0.188 | 0.438 | 0.604 | 0.042 | 0.396 |
| [5.5](sources.md#cw-ddtl55) | 550 bp | 0.458 | 0.708 | 0.875 | 0.042 | 0.667 |
| [4.5](sources.md#cw-ddtl45) | 300 bp | 0.250 | 0.500 | 0.667 | Unassigned | Unresolved |

Where applied, the 50 bp undrawn fee assumes the same amount would otherwise remain subject to it for the entire period. Verify the start, cessation, exclusions and current economics. A delayed draw may postpone carry but lose a delivery slot or violate a deadline. The [4.5 agreement, §2.10](sources.md#cw-ddtl45a) refers to fee letters. This study leaves the undrawn fee unknown. Facility 4.5 enters only after its December filing. The September balance and hedge covenant cannot be used to infer a draw, executed hedge or customer-specific spread for it.

## 5. Credit support in a common demand shock

### Security can decline before the claim is paid

At 30 September, the [12 November filing](sources.md#cw-26q3) identified $4,583m of DDTL 4.0 principal before discount and costs and roughly $5,200m noncurrent and $233m current assets subject to the described security. Test a hypothetical forced sale. Collect 70% of current assets, lose a fraction `h` of noncurrent amounts and deduct $100m for assumed prior claims and sale expenses, all at realization. Assume no additional benefit from parent recourse or the separate equity pledge. This avoids counting the underlying assets twice.

```text
net value = max(0, [5,200 × (1 − h) + 233 × 0.70 − 100] × D(t))
shortfall = max(0, 4,583 − net value)
conditional severity = shortfall / 4,583
```

| Realization | Shortfall at 0% haircut | At 10% | At 25% | At 50% | Break-even haircut |
|---|---:|---:|---:|---:|---:|
| Immediate | 0 | 0 | 619.9 | 1,919.9 | 13.08% |
| 365 days | 0 | 191.2 | 913.5 | 2,117.2 | 6.03% |
| 730 days | 45.8 | 494.1 | 1,166.5 | 2,287.2 | −1.02% |

At a 25% haircut, conditional shortfall rises from 13.53% to 19.93% to 25.45% of principal. A negative break-even haircut at day 730 requires proceeds above the assumed noncurrent carrying amount. No occurrence of distress, appraisal, actual priority outcome or issuer-specific loss given default is asserted. A buyer might face the same demand shock, technology obsolescence, restrictions or power constraint as the borrower. A pledge over an asset unable to generate compliant service can lose value exactly when needed. Revalidate title, senior interests, eligible cash, run-off, amortization, hedge close-out and the sale market together.

### Idle capacity and support calls differ

The [CoreWeave order](sources.md#cw-order) and [master terms](sources.md#cw-msa) motivate a **fictional** one-period $100m residual commitment with linear pricing. Assume every contractual condition for that period is met. At third-party usage of 0%, 60%, 95% and 100%, assumed cash payable falls from $100m to $40m to $5m to zero. If the buyer can productively use 30% of each residual dollar, its economic burden before financing is $70m, $28m, $3.5m or zero. Use value does not settle the invoice. No linear fee schedule or allocation to the $6.3bn initial order or later $32bn maximum is asserted.

The [SB Energy summary](sources.md#nv-ports) and [redacted form](sources.md#nv-gform) motivate a different calculation. Assume a valid claim, all required notices, a chosen realization remedy and a fully effective **hypothetical** $100m slice of value support. Ignore deferral and any guarantee fees. Replacing that value with net proceeds of $20m, $50m or $100m produces immediate assumed calls of $80m, $50m or zero. A later reimbursement of fraction `b` of the call leaves present cost `call × [1 − b × D(365)]`. At a $50m call the costs are $50m without reimbursement, $38.426m at 25% and $3.704m even with full nominal reimbursement a year later. A contractual claim and immediate liquid funds are different resources. Treat refusal, cure, assumption, disputed trigger, deferral and pre-service termination as separate legal and cash-flow branches.

The same deterioration can reduce external utilization, collateral proceeds, replacement rent and reimbursement collectibility. A single obligor may appear in several capacities. To aggregate, build a joint set of operating states, reconcile which contracts refer to the same cash flows and assets, trace enforceable waterfalls, and discount each unique flow once. A probability-weighted portfolio estimate would also need relevant default frequencies, exposure paths, recoveries conditional on timing and state, correlation and validation. The record does not provide those inputs. No probability of default, expected credit loss or fair value is estimated here.

## 6. Evidence needed before claiming financial benefit

1. **Freeze the alternatives before scoring.** Record the decision date and actual exercise deadline, restrictions then in force, existing controls, orders, supplier release and evidence available to each reviewer. Use the first time an authorized actor could both decide and execute. Keep expired and rejected actions in the denominator.
2. **Hold opportunity constant.** Compare the same lots, cash dates, demand, right, staff, cost of capital and lawful actions. First compare conventional and WSE processing with identical evidence. Then give the ordinary process the additional evidence as a separate arm. This isolates the benefit of obtaining data from the benefit of using them differently.
3. **Trace implementation to cash.** Match signed notices, accepted amendments, credits, invoices, fees, payments, returns, replacement sales and reuse. Deduct displaced contribution, concessions, service disruption, forgone recovery and incremental time, privacy and verification costs. Do not add accounting provisions or their reversals to the underlying cash loss.
4. **Include the quiet cases.** Track duplicated requests, refusals, false holds, extra financing days, misses and adverse corrections for every eligible transaction. Validate outcomes independently of alert status. Report missing follow-up and bounds, along with cost per verified action and cost per eligible decision. Preserve the outcome where an extra review worsens timing.
5. **Keep three conclusions separate.** Faster internal risk recognition can improve planning. Better identification of suspicious activity requires transaction evidence and competent review. A positive incremental cash benefit requires an available, legal, commercially better action that would otherwise have been missed. This study finds public support for testing the first two and no identified historical dollar saving.
