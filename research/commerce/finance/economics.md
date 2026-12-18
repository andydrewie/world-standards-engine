# Financing choices under stress

These are **fictional, closed examples** in USD unless marked. Each section has its own balance sheet. The examples illustrate mechanics and failure modes. [Independent workings](workings.py) run with [the historical replay](verify.py). They are separate from the commerce evaluator. The standalone cases specify their own day counts. The [commerce runtime](../../../wse/commerce/economics.py) uses different explicit conventions for its own packet, including 365 days for its rate sensitivity. Match conventions before comparing results. None of the assumed rates, loss parameters or control thresholds describes a real business. See [sources](sources.json) for professional context and [accounting](accounting.md) before interpreting a financial statement.

## Reserve and recovery

Use the buyer’s [fictional balanced mandate](../../../docs/TREASURY-CAPITAL.md), [gross limit](../../../docs/standards/advance.md) and [baseline replay](../record/baseline.md). The starting amount is **USD 40,000**. The existing buyer has 150,000 unrestricted cash, 40,000 due within 30 days, a separate 25,000 ordinary emergency spending estimate and a 30,000 protected reserve. Additional operating stress of 20,000 increases the spending estimate to 45,000. Count no receipts, contingent support or speculative savings.

The stressed advance ceiling is **150,000 − 40,000 − 25,000 − 20,000 − 30,000 = 35,000**. Before the additional stress the reserve alone allowed 55,000. The gross limit is 100,000 with 60,000 already exposed. The reserve can therefore become binding even when gross exposure still fits.

| Proposal | Immediate cash | Stressed cash | Gross exposure | Recovery less 8 days of stock | Independent consequence |
| --- | ---: | ---: | ---: | ---: | --- |
| 40,000.00 with original spending | 110,000.00 | 45,000.00 | 100,000.00 | 10 − 8 = 2 days | Both financial limits reached or met. |
| 40,000.00 after extra stress | 110,000.00 | 25,000.00 | 100,000.00 | 2 days | Reserve short 5,000. |
| 35,000.01 after extra stress | 114,999.99 | 29,999.99 | 95,000.01 | 2 days | Reserve short one cent. |
| 35,000.00 after extra stress | 115,000.00 | 30,000.00 | 95,000.00 | 2 days | Inclusive reserve and uncovered-time limits met. |
| 35,000.00 with one extra recovery day | 115,000.00 | 30,000.00 | 95,000.00 | 11 − 8 = 3 days | Two-day tolerance exceeded independently. |

All reserve arithmetic uses integer cents. The first row is the original funding condition. The remaining rows apply the extra 20,000 once. A smaller payment cannot cure the tested recovery delay without new operating evidence. Request a qualified alternative with a demonstrated recovery time, or demonstrate additional usable stock and rerun concentration, shelf life, hold status, inventory funding and lead time.

**What remains after the dollar test?** Verify exact terms and purpose, gross limit, two distinct operators, reviewer ceiling, supplier share, independently tested alternate and available stock. Then check ownership and authority, changed beneficiary, lawful route, documentary conditions and release controls. If the beneficiary changes after approval, do not reuse the old account check. Repricing the order can change quantities, qualification deadlines and supplier viability. A proposed smaller advance is useful only if the supplier accepts it and the milestone remains financeable.

## Which early payment?

A buyer has approved one 100,000 invoice with 45 days left. Assume no FX, tax or dispute in this comparison, a linear ACT/360 discount, immediate funding and a nonrefundable fee.

* **Financier.** Discount = 100,000 × 6% × 45 / 360 = 750. Fee = 150. Seller receives 99,100. Total early cost = 900. Simple annualized cost on proceeds = 900 / 99,100 × 360 / 45 = **7.27%** rounded. The headline 6% omits the fee and uses face. The buyer still owes the scheduled amount under the assumed terms.
* **Buyer’s own cash.** A 1% discount sends 99,000 now, 100 less to the seller. The buyer gives up 99,000 × 5% × 45 / 360 = 618.75 in alternative return, leaving 381.25 of simple benefit before administration, funding constraints or risk. Test the cash trough first. A discount can be attractive over 45 days while causing a payroll shortfall tomorrow.
* **Unchanged terms.** Funding at maturity costs neither early discount in this example. Check seller liquidity, potential disruption and financing access. Compare the same service level, same payment right and same horizon. None of the alternatives establishes buyer discharge, seller derecognition or authority. See GSC-APF, GSC-CPU, GSC-DD21 and [receivables](instruments.md#receivables).

## Gross exposure and eligible finance

Maintain a cash-flow register by debtor, owner group, instrument and horizon. Distinguish funded amounts, accrued claims, contingent calls, available yet undrawn commitments and nonfinancial replacement costs. For a stress that assumes full draw, show the increment explicitly. A guarantee given may create a new outflow. A guarantee held shifts some risk to the guarantor only where enforceable, collectible, timely and within the covered event, amount and expiry.

Never add the same approved payable, purchased receivable and collection to exposure as though they were independent debts of the same actor. Keep gross legal claims visible even when calculating a separate net loss scenario. Deduct only supported, nonoverlapping recoveries capped at exposure. Respect currency, timing, closeout conditions, correlated guarantor failure, subrogation and costs. An accounting offset, a policy gross cap, an internal net-risk estimate and cash available today can all differ.

**Borrowing base.** As a separate stress of a 100,000 receivable, suppose unresolved credits and disputes each cover 10,000, with 4,000 referring to the same lines. Exclude the union of 16,000 once. At a fictional 80% advance rate on 84,000, less a 2,500 monetary reserve and 50,000 already funded, indicative headroom is **14,700**. Test the facility cap, concentrations, aging, collection path, title, assignments and release requirements separately. If a rival claim places all collateral in doubt, withhold fresh availability under this assumption. Preserve the outstanding loan. A deficiency under the contract requires its own response. OCC-ABL pp. 15–26.

## Credit loss and priority

This sensitivity is **unvalidated**. No issuer PD exists here. A useful credit request specifies default definition, horizon, risk grade and migration history, customer segment, past defaults and cures, downturn recoveries, time to enforce, lien hierarchy, appraisals, valuation expenses, guarantees and contractual draw behavior. Where evidence cannot support probabilities, show exposure and stress endpoints without a point loss estimate.

For a separate fictional facility with 50,000 drawn and 40,000 unused, assume default can occur at year one and proceeds arrive at year two. Both states concern the same asset pool. The assumed senior claims are amounts against that pool before this facility, after the stated disposal costs. The “base” and “stress” rows are mutually exclusive conditions with probabilities chosen solely to test arithmetic.

| State | Weight | PD conditional on state | Unused line drawn if default | EAD | Sale less costs and prior claims | Recovery | LGD before discount |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| Base | 75% | 2% | 25% | 60,000 | 65,000 − 3,000 − 12,000 | 50,000 | 16.67% |
| Stress | 25% | 8% | 75% | 80,000 | 48,000 − 8,000 − 25,000 | 15,000 | 81.25% |

For each state, EAD equals drawn plus conditional future utilization. Recovery is floored at zero and capped at EAD. LGD equals the remaining fraction of EAD lost on default. Displayed LGDs are rounded. Calculate from the cash flows.

* Weighted undiscounted loss is 0.75 × 0.02 × 10,000 + 0.25 × 0.08 × 65,000 = **1,450**.
* Multiplying unconditional averages of PD, EAD and LGD gives **746.48** and misses the dependence between drawing, default and collateral weakness. This is a deliberate failed shortcut.
* With an assumed 5% annual discount rate, sum weight × PD × (EAD / 1.05 − recovery / 1.05²) across states. The illustrative present shortfall is **1,428.57**. The whole balance is assumed due in year one, performing borrowers pay in full and there are no other cash flows. In actual reporting apply the instrument’s prescribed discount and timing rules.
* With no recovery credit the undiscounted sensitivity rises to **2,500**. It is a stress, not a conclusion that collateral is worthless. If priority, title or legal sale remain unresolved, retain gross exposure, disclose the range and obtain independent evidence. A collateral haircut cannot repair missing rights.

For multiple periods use marginal first-default probabilities, for example survival to the period start times the conditional period default probability. Apply conditional exposure and timed recovery once per state and period. Never sum cumulative PDs. Maintain separate commercial, regulatory and accounting horizons. See BCBS-ECL, AU-9 and [expected credit losses](accounting.md#expected-credit-losses).

## A single regulatory shock

Assume a **fictional** new restriction prohibits shipment of a specific lot to one destination from a known effective date. No permission covers the shipment. The scenario does not assume a matching ban on bank settlement. Obtain the rule version, item identity, route, end use, parties, relevant event and date, savings provisions, exclusions and authorizations. Test receipt of a later correction against both the original record and the revised assessment.

1. **Inventory.** Quarantine the affected lot and keep unaffected lots distinct. Recheck lawful alternatives, rework, expiry, salvage, storage and insurance. Revisit net realizable value separately from borrowing-base eligibility. Exclude the restricted disposition route.
2. **Demand.** Cancel unsupported demand in the operating forecast. Distinguish a lost order from a delayed order or a binding take-or-pay clause. Check credits, deposits, mitigation, refund terms, customer qualification and alternative sales evidence.
3. **Financing.** Recalculate eligible collateral, headroom, lender reporting and cash calls. Obtain lender consent before substitution if required. Do not convert a future export invoice into current security without enforceable rights. Existing draw repayment, indemnity, recurring financing charges and covenant dates remain on the calendar.
4. **Contracts.** Obtain counsel’s assessment of change-in-law, excuse, termination, notice, damages and cure. Examine every credit, guarantee, standby, assignment and reimbursement separately. A shipment prohibition alone cannot determine the bank’s duty on a compliant presentation. If the same measure also expressly covers the particular payment, stop that act and obtain lawful handling instructions while preserving the obligation history.
5. **Alternatives.** Test only lawful, documented alternatives. Compare delay, local rework and sale, or negotiated cancellation on the same date and cash basis. A destination change reopens end-use, parties, route, permissions, documentary compliance, pricing, FX, insurance and collateral. A new label alone proves nothing.

**Order economics.** A 120,000 order has 20,000 already spent and 75,000 still to spend. Original contribution was 25,000. If lawful salvage yields 8,000 at 2,000 incremental cost, cancellation leaves a 14,000 all-in loss and 6,000 incremental cash from today. The 39,000 deterioration already includes the margin impact. Do not add that margin again. A contractual refund, outstanding PO loan or cancellation penalty would require additional, separately evidenced flows. Under the assumed restriction, original shipment is unavailable regardless of margin.

### Balance-sheet effects

Average balance examples use a 360-day convention, consistent per-period denominators, credit sales for collection days and credit purchases for supplier days. Dollar inputs below are in thousands.

| Assumption | Inventory / cost of sales | Receivables / sales | Payables / purchases | Cash conversion cycle | Selected operating working capital |
| --- | --- | --- | --- | ---: | ---: |
| Regular | 180 / 1,080 = 60 days | 200 / 1,800 = 40 days | 120 / 1,440 = 30 days | 70 days | 260 |
| Constrained | 225 / 900 = 90 days | 196 / 1,260 = 56 days | 90 / 1,080 = 30 days | 116 days | 331 |

Cycle = inventory days + collection days − payable days. Working capital here = inventory + trade receivables − trade payables. The scenario increases the cycle by 46 days and the selected balance by 71,000. Falling sales can lengthen the cycle even with lower receivables. Changes in averages are diagnostic. Do not book an additional 71,000 outflow on top of the actual cash schedule. Check seasonality, noncash write-downs, unusual prepayments, factoring, buyer program classification and comparable underlying terms. Zero or sign-inconsistent denominators require investigation. OCC-ABL, borrower analysis and Appendix A.

### Market signals and operating costs

Keep a timestamped input record with source, observed instrument, quote side, currency and units, observation and release dates, permissible use, tenor and refresh conditions. Reconcile hedges, quantities, benchmark conventions, basis risk and settlement dates. The following independent shocks are synthetic.

| Sensitivity | Reproducible effect |
| --- | --- |
| 1 million floating debt for 90 days, ACT/360. Benchmark 5.25% plus 175 bp, moving up 100 bp plus another 200 bp of margin | From 7% to 10% all-in, incremental cost 7,500. Check actual resets, floors, line fees and margins. |
| EUR 200,000 payable at 1.10 then 1.18 USD per EUR | Incremental USD cost 16,000 before hedging. Reverse the formula for an inverse quote. |
| 5,000 kg input at 40 then 46 per kg | Incremental cost 30,000. Check grade, yield, purchase commitments and pass-through. |
| 400,000 kWh at 8 then 11 US cents per kWh | Incremental cost 12,000. Model peak demand and fixed tariffs separately. |
| 20% volume loss on 400,000 sales at 30% contribution | Lost contribution 24,000 before mitigation. This isolated sensitivity is separate from the order and cycle calculations above. |

Do not add fixed-volume power and material shocks to a reduced-output case without recomputing quantities. A combined scenario needs a single demand, production, inventory and cash path. Deduct unavoidable idle loads only once. For interruption, estimate unmet qualified units after usable stock and tested replacements. Add lost contribution on unrecovered units, incremental premium and expedited freight on replaced units, restart and qualification costs, less evidenced recoveries. Shifting a sale in time calls for delay economics. Avoid charging both full lost sales and a premium on the same replaced unit.

**Credit spreads.** For a plain comparable bond begin with executable yield less an appropriate matched benchmark, same currency and curve date, reviewing maturity, cash-flow profile, side, seniority, collateral, options, taxes, liquidity and quote age. Callable or convertible securities require option-aware valuation. Loan margin, coupon and accounting effective rate are different measures. A widening can signal funding pressure without identifying an issuer’s physical PD. FED-SPREAD distinguishes a modeled default component from a residual premium. In the FED-GZ vintage retrieved 17 December 2026, both the aggregate spread and its residual were lower in September 2025 than in June. The monthly labels give no publication timestamp. That retrospective market direction says little about this particular debtor’s restructuring and supplies no input to the historical replay. The recession probability column cannot serve as issuer PD.

**Other reference checks.** NYFED-SOFR describes overnight secured Treasury repo funding and publication timing. Obtain the actual reset and compounding terms before forecasting loan cash. FED-FX for 14 December 2026 quotes Japanese yen per USD, with exceptions marked for other currencies. Do not translate earlier Renesas statements at that later rate. EIA-POWER Table 5.6.A for September 2026 shows a preliminary US industrial average of 9.52 cents/kWh against 8.90 final a year earlier. These aggregate observations are context. Require plant invoices, load data and actual commodity price schedules before using site costs. No live market quote or independently validated commodity curve enters the examples.

## Buy or reserve

A separate buyer can acquire a bottleneck supplier or pay a non-refundable reservation fee. Assume both alternatives are legally available solely for comparison. Treat all figures as incremental to a common baseline, in USD, with four equal end-of-year net cash benefits, no additional terminal proceeds or working-capital release, and an invented 10% opportunity cost.

| Alternative | Up-front funding | Annual incremental net cash | Four-year NPV |
| --- | ---: | ---: | ---: |
| Acquire and integrate | 1,850,000 | 500,000 | −265,067.28 |
| Capacity reservation | 600,000 | 240,000 | 160,767.71 |

Price bridge for a share purchase is 1,500,000 enterprise value − 450,000 debt + 100,000 acquired cash = 1,150,000 equity cheque. Assume debt must be refinanced, acquired cash remains trapped for the horizon, operating funding of 150,000 and integration outlay of 100,000 are required at close. Funding need = 1,150,000 + 450,000 + 150,000 + 100,000. Model remaining asset value, cash release and disposal separately before a real recommendation. Excluding terminal values can change the ranking. At the assumed 10%, an additional **623,465** of net acquisition proceeds relative to reservation at the end of year four would bring the two NPVs to parity. This threshold follows from the unrounded difference compounded forward four years. Check what could be sold, at what cost and whether trapped cash deserves full value in the price.

NPV = sum of year-end net cash divided by 1.10 to the applicable year power, less up-front funding. Check realistic synergy ramp, downside qualification, cannibalization, consents, financing, tax and stranded costs, with no duplicated funding charge inside discounted project benefits. Require a dated financing plan and reserve check even for the higher NPV. A refundable financing arrangement would require a different repayment and credit model.

**Concentration.** For unit shares 40%, 35% and 25%, a sum of squared percentage shares gives 3,450 points. If the first two suppliers share a parent, the same measure by owner becomes 75² + 25² = 6,250. This is a sourcing concentration sensitivity. It supplies no antitrust market definition. Model common power, upstream material, facility, logistics and export dependency separately. Acquiring a supplier can change ownership risk without reducing an outage at that factory. See [integration review](instruments.md#acquisition-and-integration).

[Finance review](README.md) · [繁體中文](zh-Hant.md)
