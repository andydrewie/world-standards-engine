# Who financed whom, and on what conditions?

[Main decision](README.md) · [Positions](positions.md) · [Economic tests](economics.md) · [Sources](sources.md)

A transaction map should carry the **legal person, instrument, direction, measurement date, trigger and remaining conditions** on each edge. Several relationships can point in opposite directions between the same firms. An investor may provide funding and also buy services. A lender may hold a security interest in the buyer’s infrastructure without financing NVIDIA directly. A guarantee can substitute for some credit support while leaving the original debtor responsible.

## The short answer

| Source of support | Recipient or obligor | Instrument and public evidence | Boundary of the claim |
|---|---|---|---|
| NVIDIA customers | NVIDIA | Cash advances in the deferred revenue note and purchase payments. [October filing](sources.md#nv-fy2027q3) | No public customer-level linkage to specific restricted goods. |
| NVIDIA | Suppliers | Prepayments, orders and capacity commitments. [Annual report](sources.md#nv-fy2025) · [October filing](sources.md#nv-fy2027q3) | No supplier split, unconditional return right or common cancellation date. |
| NVIDIA | Some investment-grade buyers | Longer terms for large builds, including 90 days to one year. [July filing](sources.md#nv-fy2027q2) | Trade credit inside commercial arrangements. No customer identity or funded bank participation follows. |
| Public debt investors through securities underwriters | NVIDIA | $25bn of senior unsecured notes issued in June 2026. [Closing](sources.md#nv-close) | General corporate purposes. No allocation to H20, a plant, a distributor or a given receivable. |
| NVIDIA | CoreWeave, Inc. | Completed January 2026 cash placement, about $2bn. [Issuer of shares](sources.md#cw-equity) · [Investor](sources.md#nv-cw) | Direct equity funding, with no trace to a specified subsequent equipment payment. |
| NVIDIA | CoreWeave, Inc. | Purchase of eligible residual capacity under an order. [Order disclosure](sources.md#cw-order) · [MSA](sources.md#cw-msa) | An executory obligation subject to terms. Initial order value is insufficient to establish current fees. |
| Banks and private funds | Named CoreWeave entities | Revolver, delayed draw term loans and collateral described below. | Identifiable borrowers and lender roles. No basis to attribute all principal to an NVIDIA purchase. |
| NVIDIA | OpenAI | Stated investment intent, then a recipient-announced $30bn component of a round. [Intent](sources.md#nv-oai) · [Recipient](sources.md#oa-round) | No demonstrated schedule of NVIDIA cash receipt by OpenAI in those announcements. |
| Bank syndicate | OpenAI | $4bn revolver, subsequently expanded to about $4.7bn. [2024](sources.md#oa-rev24) · [2026](sources.md#oa-close) | Both announcements said undrawn at close. No continuous balance through the cutoff is established. |
| NVIDIA | SB Energy group as lessor for an OpenAI affiliate | Initial cumulative $105bn cap on support. [August agreement summary](sources.md#nv-ports) · [Form](sources.md#nv-gform) | Conditional credit support. The cap is not a funded loan or a forecast of payments. |
| Six platform partners and prospective third-party capital | Potential infrastructure borrowers | August 2026 plans to mobilize over $500bn over time. [Announcement](sources.md#nv-platforms) · [Filing](sources.md#nv-fy2027q2) | Subject to definitive agreements and independent underwriting. No institution-specific financing amount. |

## NVIDIA’s own liquidity and borrowing

At 25 October 2026, cash and equivalents were $29,089m and marketable debt securities were $24,423m, totaling **$53,512m**. Adding separately presented marketable equity of $44,219m gives $97,731m. Liquidity, valuation volatility and sale restrictions differ. Note 5 identified $21bn of investments subject to short-term sale restrictions across marked categories and $4,669m of longer-term public equity in Other assets with lockups through December 2027. Do not haircut all instruments identically or subtract every restricted sum from the cash line. [Results, 17 November](sources.md#er-fy2027q3) · [10-Q, Notes 5–7 and MD&A, 9 December](sources.md#nv-fy2027q3)

A useful reconciliation is $44,219m marketable equity + $4,669m longer-term public equity + $65,528m non-marketable securities = $114,416m. That agrees in scale with management’s rounded $114bn of equity investments. Of the non-marketable line, the private securities movement table closes at $61,650m. The residual $3,878m is consistent with approximately $3.9bn of equity method investments in infrastructure financiers. For the subset deemed variable interest entities the issuer disclosed maximum loss exposure of $4.7bn **including** carrying value and future commitments. A separate $4.8bn warrant figure is a derivative **notional**. These numbers should not be stacked as incremental funding.

The $20bn investment commitment appears within the $518bn schedule below. The filing also reports $11bn of investments purchased or committed **after** quarter close through 7 December. Without a roll-forward, dates and contingencies, that later update does not permit a revised October closing balance.

### Financing sources and the June note issue

In January 2026 the company enlarged its commercial paper program from $575m to $25bn. Year-end and the October 2026 10-Q show no paper outstanding at those dates. Program capacity is permission to issue subject to market access. No committed bank backstop, discount, outstanding loan or specific invoice financing can be inferred from the program’s size. [Annual report](sources.md#nv-fy2026) · [October debt note](sources.md#nv-fy2027q3)

There is a different $25bn figure. On **15 June 2026** the [pricing term sheet](sources.md#nv-price) identified these senior note series. The [prospectus supplement](sources.md#nv-offer) was dated 15 June and filed 17 June. The [closing report](sources.md#nv-close) on 18 June confirmed completion. All principal below is USD millions. Prices are per $100 of principal and spreads are basis points.

| Maturity, 15 June | Principal | Coupon % | Public price | Treasury yield % | Reoffer yield % | Spread |
|---|---:|---:|---:|---:|---:|---:|
| 2028 | 3,500 | 4.250 | 99.957 | 4.073 | 4.273 | 20 |
| 2029 | 3,500 | 4.350 | 99.953 | 4.117 | 4.367 | 25 |
| 2031 | 4,000 | 4.500 | 99.810 | 4.193 | 4.543 | 35 |
| 2033 | 3,500 | 4.750 | 99.847 | 4.326 | 4.776 | 45 |
| 2036 | 4,000 | 4.950 | 99.821 | 4.473 | 4.973 | 50 |
| 2046 | 3,000 | 5.550 | 99.630 | 4.981 | 5.581 | 60 |
| 2056 | 3,500 | 5.625 | 99.957 | 4.978 | 5.628 | 65 |

The annual coupon run rate while all seven series remain outstanding is $1,208.625m, or a principal-weighted 4.8345%. It is not the first calendar year’s expense or the effective yield. The 20 to 65 bp spreads reflect that issue, those maturities, benchmarks and offering conditions. Maturity premium, credit, liquidity, supply, tax, options and market conditions complicate inference. There is no defensible conversion to an individual customer’s default probability.

The [signed underwriting agreement, §§2, 8 and Schedule I](sources.md#nv-uw) gives several purchase commitments and conditions. Face amounts across series reconcile to **$7,250m Goldman Sachs & Co. LLC, $7,000m J.P. Morgan Securities LLC, $7,000m Morgan Stanley & Co. LLC, $1,875m Citigroup Global Markets Inc. and $1,875m HSBC Securities (USA) Inc.** The first three were representatives. Computershare Trust Company, N.A. acted as trustee succeeding Wells Fargo Bank, National Association. Trustee, underwriter, bank affiliate and ultimate noteholder are different roles.

1. Multiplying public prices by principal gives $24,964.130m. That is $35.870m below face.
2. Section 2 purchase percentages give $24,916.780m to the issuer before other expenses. The $47.350m difference is underwriting discount. The prospectus estimated $44.7m of other expenses and explicitly mentioned expense reimbursement. It expected approximately $24.9bn net for general corporate purposes including possible repayment and refinancing.
3. The first-half cash-flow statement subsequently reports $24,896m net debt proceeds. The $20.780m difference from the pre-expense figure is an approximate **bridge**, with whole-million cash-flow precision. No unsupported invoice, total final expense or exact reimbursement is assigned. [July 10-Q](sources.md#nv-fy2027q2)
4. Total notes principal reached $33.5bn in July. A $1bn repayment was already public on [17 November](sources.md#cfo-fy2027q3), implying $32.5bn if there were no other principal changes. The December filing confirms that total. October unamortized discount and issuance costs of $129m reconcile to $32,371m carrying value. The issuer estimated fair value at $29.4bn. Fair value, carrying value, principal, interest expense and original proceeds answer different questions. [October 10-Q, Note 9](sources.md#nv-fy2027q3)

### Customer cash and customer credit

In FY2025 NVIDIA described ongoing credit evaluations and a loss allowance combining identified customers with broader estimated exposure. Insurance and letters of credit were excluded from the broader estimate to the extent of coverage. The FY2026 policy similarly distinguished general and specific exposure. This is evidence of conventional processes. The disclosures do not identify the issuing bank, covered buyer, documentary conditions, country limit, policy exclusion, beneficiary or current recoverable amount for any case here. [FY2025 Note 1](sources.md#nv-fy2025) · [FY2026 Note 1](sources.md#nv-fy2026)

Chronology is decisive. In the **25 February 2026** risk factor on customer buildouts, NVIDIA described commercial arrangements including purchase commitments and guarantees, said it had been asked to offer financing and said it had entered **no financing arrangements in that context**. That language cannot erase an earlier commercial payment extension. The **26 August** quarterly report explicitly referred to financing arrangements including extended terms on large multi-quarter agreements with certain investment-grade customers. Note 7 gives a 90-day to one-year range in some cases. The **9 December** filing explicitly states that NVIDIA entered financing arrangements to assist select customers. The evolution of the issuer’s terminology is itself a reason to retrieve the agreement. [February](sources.md#nv-fy2026) · [August](sources.md#nv-fy2027q2) · [December](sources.md#nv-fy2027q3)

Money can also flow earlier in the reverse direction. For the first nine months of FY2027, additions to deferred revenue were $32,251m and recognized revenue from this movement table was $29,911m, leaving $4,912m including the opening balance. Advances accounted for approximately $28.5bn of additions and $28.4bn of recognitions. The **current** advance balance rose from $160m to $264m. The $104m change is consistent in scale with the rounded flows. Advances received throughout a period cannot all be treated as cash available on the final day. Remaining performance obligations for contracts longer than a year, $3.9bn, have yet another scope. [October filing, Note 7](sources.md#nv-fy2027q3)

## CoreWeave as supplier, customer, borrower and equity issuer

The distinction between a finance link and a purchase link is testable here. CoreWeave expressly identified NVIDIA as its GPU supplier and shareholder in the [September 2025 order disclosure](sources.md#cw-order). It does not identify a specific loan draw as payment for a particular GPU. Its own operating performance, collateral and counterparties therefore belong on separate records.

### Which banks and funds actually appear?

The earlier agreements below are used from their **3 March 2025** public S-1 record. No earlier public availability is assumed merely because an agreement bears an earlier execution date.

* In July 2023 CoreWeave Compute Acquisition Co. II, LLC arranged DDTL 1.0. The [credit agreement](sources.md#cw-c1) includes BlackRock Strategic Income Opportunities Portfolio of BlackRock Funds V as a lender. The [S-1](sources.md#cw-ipo) describes $2.3bn fully drawn and about $2.0bn still outstanding at December 2024.
* In May 2024 CoreWeave Compute Acquisition Co. IV, LLC arranged DDTL 2.0. The [credit agreement](sources.md#cw-c2) includes Blackstone Holdings Finance Co. L.L.C. as a lender. The S-1 reports a $7.6bn facility with $3.8bn drawn and $3.8bn remaining at December 2024. A fund and the wider asset manager cannot be used interchangeably.
* The parent’s revolving credit agreement began in June 2024. Its [7 October amendment](sources.md#cw-rev) includes JPMorgan Chase Bank, N.A. as administrative agent and lender, Goldman Sachs Lending Partners LLC as lender and Morgan Stanley Senior Funding as lender and issuing bank. The S-1 describes a $650m revolver, initially split between secured and unsecured portions after amendment, fully secured after a December amendment, with a **$175m letter-of-credit subfacility inside the total** and no draw at December 2024. An uncommitted accordion requires further lender agreement.

A delayed draw term loan (DDTL) sets conditions under which the borrower can obtain future advances. Agent appointments, signature as a lender, commitments, actual draws and balances after repayment are different evidence.

| Public records and borrower | Terms at signing | What subsequent evidence establishes |
|---|---|---|
| [31 March 2026](sources.md#cw-ddtl40), [agreement](sources.md#cw-ddtl40a) · CoreWeave Compute Acquisition Co. VIII, LLC | 30 March DDTL 4.0, $8.5bn, through June 2027 for draws, maturity March 2032. Daily compounded SOFR +225 bp on the SOFR leg, blended Treasury +200 bp on fixed draws. 50 bp annual undrawn fee. | At 30 September, $4,583m in the non-recourse category, roughly $2.2bn floating and $2.4bn fixed. Subject to limited exceptions. |
| [10 August](sources.md#cw-ddtl55), [agreement](sources.md#cw-ddtl55a) · CoreWeave Financing DDTL V-V, LLC | 7 August DDTL 5.5, $2.6bn, draw window to December 2026, maturity September 2031. Term SOFR +550 bp, 50 bp undrawn fee. | At 30 September, $1,555m in recourse debt. The parent unconditionally guarantees the facility. |
| [14 December](sources.md#cw-ddtl45), [agreement](sources.md#cw-ddtl45a) · CoreWeave Financing DDTL IV-V, LLC | 11 December DDTL 4.5, $4.347bn, draw window to September 2027, maturity December 2032. Daily compounded SOFR +300 bp on its SOFR leg. Limited parent recourse. | No draw amount is assigned in this study. The 30 September table predates the agreement despite the lower facility number. |

The balance source is [CoreWeave’s 12 November 10-Q, Note 10](sources.md#cw-26q3), before unamortized discount and costs. The named SOFR legs have floors and base-rate alternatives. The summary pricing is not the all-in effective interest cost. Risk comparisons require draw dates, borrower, security, hedges, covenants, fees, currency and expected amortization.

The DDTL 4.0 signature pages identify **MUFG Bank, Ltd., Morgan Stanley Bank, NA, Goldman Sachs Bank USA, JPMorgan Chase Funding, Inc., JPMorgan Chase Bank, N.A., Sumitomo Mitsui Banking Corporation, Wells Fargo Bank, Banco Bilbao Vizcaya Argentaria, S.A., Citibank, N.A., Crédit Agricole Corporate and Investment Bank and PNC Bank National Association** as lenders. MUFG also served as administrative agent. U.S. Bank Trust Company, National Association as collateral agent and U.S. Bank National Association as depositary performed different functions. The agreement does not establish today’s allocation after any transfers. DDTL 5.5 includes JPMorgan Chase Bank, N.A. as lender and agent. DDTL 4.5 shows Morgan Stanley Bank, N.A. as lender and Morgan Stanley Senior Funding, Inc. as administrative agent.

For DDTL 4.0, the borrower reported first-priority pledges of its parent’s equity interest in it and substantially all its own assets. At September these included about $5.2bn of noncurrent assets and $233m of current assets. Recourse to the parent was limited to specified exceptions. Separate subsidiary obligations and collateral remain relevant. Borrowing conditions depend on eligible assets, depreciable cost, projected coverage and project conditions. The note also describes restricted cash for debt service, swaps and operations. The actual agreement adds a distinct hedge trigger for certain top-up draws.

The potential intervention is before an advance or permitted disposition. Ask the borrower and collateral agent for current title, serial or asset identifiers where lawful, liens, releases, eligibility, insurance, permitted reconfiguration, transferable software rights, use permissions, sale expenses and cash waterfall. A server’s accounting value does not ensure executable resale. A contract may require prepayment on sale even when management prefers reuse. This is [modeled separately](economics.md).

### Why the borrower and the agreement version matter

[CoreWeave’s September 2026 report, Note 10, pp. 30–34](sources.md#cw-26q3) puts the direct funding in perspective. Published on **12 November**, it gives these balances before discounts and issuance costs.

| Component | USDm | Reconciliation |
|---|---:|---|
| Recourse DDTLs | 13,056 | 1.0, 2.0, 2.1, 3.0, 5.0 and 5.5 respectively at 1,139 + 2,796 + 2,494 + 2,323 + 2,749 + 1,555 |
| Non-recourse category DDTL 4.0 | 4,583 | With the preceding row, 17,639, consistent with the $17.6bn in MD&A |
| Secured revolving borrowings | 1,200 | A further 546 of outstanding letters of credit, primarily supporting leases, reduced availability to 754. The three figures sum to 2,500 on this later facility. |
| OEM and software financing | 7,661 | 6,891 recourse and 770 in the non-recourse category. The same note separately describes approximately $7.4bn of OEM financing and $278m of software financing. |
| Other principal | 21,005 | Conventional notes including the euro issue at its reported dollar amount, 10,022. Convertible notes, 10,788. Magnetar, 195. |
| **Total** | **47,505** | 552 + 80 of discounts and issuance costs bring carrying amounts to 41,600 + 5,273. |

The revolver’s lease letters of credit still support the leases. They do not extinguish the underlying liability, add a second cash borrowing, or identify the bank paying an equipment invoice. The OEM row is particularly important. CoreWeave’s **Risk Factors**, under limited suppliers, said that all GPUs then used in its infrastructure were NVIDIA GPUs and that three suppliers represented 23%, 20% and 17% of **total** 2025 purchases. The chain can involve integrators and different legal sellers. Neither the GPU statement nor the purchase shares identify an OEM financier or justify assigning any one percentage or $7.4bn to NVIDIA.

A contractual maturity can differ from an expected last instalment. The [August 8-K](sources.md#cw-ddtl55) and [DDTL 5.5 agreement, §§1.01 and 2.08](sources.md#cw-ddtl55a) specify 1 September 2031 as the maturity and a backstop payment of remaining amounts. The September debt table likewise shows September 2031. The same quarterly note expects the last monthly principal payment in July 2031. Preserve the expected schedule and the legal outside date separately. The note also describes a monthly excess-cash sweep after the commitment termination date until principal falls to $1.3bn and prepayments on specified customer-contract events.

### What a lender verification could change

The [DDTL 4.0](sources.md#cw-ddtl40a) and [5.5](sources.md#cw-ddtl55a) agreements have similar section numbers. Importing a threshold from one into the other can reverse a decision. These are selected readings of the filed versions. Check separately for waivers, actual account balances, notices, certificates and executed hedge schedules.

* **Permitted action.** Under §§3.11 and 6.10–6.11, trace permitted use of proceeds, eligible infrastructure, restrictions on dispositions and material project changes, required consents, sanctions and anti-corruption obligations separately. DDTL 5.5 §6.10(a) contains a five-business-day deemed-consent mechanism for specified suspension, cancellation and termination requests with a material adverse effect test. Other objection periods are redacted. Do not transfer five days into those clauses. The definitions of project service agreements redact counterparties. There is no demonstrated join to the separate NVIDIA order below.
* **Coverage.** In §6.12(a) the debt service coverage floors are **1.15** for 4.0 and **1.35** for 5.5. They start on the first defined monthly date after the first full calendar month following commitment termination, subject to §7.03. The definitions use the prior three full fiscal months with a shorter initial period. Use defined cash deposits, eligible costs, scheduled debt service and specified hedge flows, including the contractual exclusions. Consolidated EBITDA divided by debt cannot answer this question. At hypothetical defined income of 120 and defined service of 100 after the measurement period has fully run, 1.20 clears the first arithmetic floor and misses the second. Neither result establishes a covenant conclusion for a real borrower.
* **Liquidity.** In §1.01 and §6.12(b), qualifying cash in the liquidity account plus the undrawn amount of a qualifying standby can form the reserve. Under 4.0, check forward three-month amounts and later the **sum of separate maxima** for interest, principal, specified swap settlements and operating expenses. Their maxima may fall in different periods. A separate power reserve has redacted inputs. Under 5.5 the initial amount is $112.5m. Later it is the greater of $112.5m or 10% of then-current principal until the special final-year rule referring to the next two months of scheduled debt service. If principal were still $1,555m in that middle period the test would require $155.5m. September is too early to apply that result. Resolve which payment date governs at the six-month boundary, where the words “through” and “on and after” overlap.
* **Cure and standby.** Read the 15-business-day liquidity cure, written notice, equity contribution and deposit requirements in §6.12(b)(ii) before inferring remedies. Separate the §7.03 coverage cure. Lapse, issuer downgrade without timely replacement, an uncured shortfall and a continuing event of default can matter under the standby provisions. Actual issuance, draw rights, deadlines and the bank’s payment obligation require the specific undertaking. There is no evidence here that the reported lease letters of credit serve as these reserves.
* **Hedging.** Under §5.23 of 4.0 the 95% minimum applies to specified anticipated floating principal within 45 days after commitment termination, with another 30-day requirement for applicable stabilized floating loans after a top-up draw, without duplication. The 5.5 text has its own 45-day provision. Prepayment may require hedge reduction and settlement. Evidence of a covenant is insufficient to establish actual hedge coverage or net carry.

The borrower stated it complied with all loan covenants at 30 September. These examples identify information to verify before a **later** change or draw. No breach, default, operational right to withhold payment, or identity of a redacted customer follows.

### The service obligation and equity investment

On **15 September 2025**, CoreWeave reported a 9 September order under its 10 April 2023 master services agreement with NVIDIA. It stated a $6.3bn initial value and an obligation for NVIDIA to buy residual unsold capacity through 13 April 2032, subject to termination and satisfaction of delivery and availability requirements. The summary describes a 30-day breach notice and a 90-day insolvency-proceeding dismissal period. **On 25 September**, the master agreement appeared as Exhibit 10.31 to an S-4/A. The later 10-Q incorporated it by reference. It is unsafe to backdate the public text to April 2023. [Order](sources.md#cw-order) · [MSA](sources.md#cw-msa)

Read the actual operative set before acting.

1. Section 13(e) puts the applicable order first, then exhibits, schedules or addenda, the agreement body and documentation. Section 13(b) specifies New York law. Obtain the exact order, amendments, parties, dates, performance tests and dispute notices.
2. The OFAC compliance provision addresses trade and sanctions duties. Section 10 includes a material-breach and cure mechanism. It deals separately with an end-user breach where the remainder are compliant and the customer remedies or terminates the offending access, subject to further provisions. Scope an intervention to actual facts and applicable law.
3. Under the published body, valid termination can release charges for future services. It addresses refund of certain prepaid amounts after customer termination and preserves liability for earlier delivered services when CoreWeave terminates. Section 11 routes reserved-service charges to order terms, provides for invoice disputes, restricts withholding or offset against amounts due to the customer and addresses payment processors. Critical numbers in the public text are redacted. Reconcile the summary with the operative versions. Never substitute a guessed cure or invoice deadline.
4. Keep the **goods dispute**, service utilization, legally prohibited action and legally due payment separate. Refuse unauthorized activities and escalate any conflict to competent legal and payment reviewers. Neither a commercial alert nor a supplier claim automatically extinguishes fees. No independent documentary credit is inferred here. If one exists, separately examine the undertaking, presentation, bank deadlines and mandatory law using the [instrument analysis](../finance/instruments.md).

On **23 January 2026**, as reported on the 26th, CoreWeave completed the sale of 22,935,780 Class A shares at $87.20 to NVIDIA. Multiplication gives $2,000,000,016, consistent with the disclosed approximately $2bn cash price. This arithmetic does not justify a claim of a $16 discrepancy in settlement. The proposed expansion of capacity is a separate forward-looking commercial objective. [CoreWeave 8-K](sources.md#cw-equity) · [NVIDIA announcement](sources.md#nv-cw)

The observed equity cash, service commitment, supplier relationship and externally secured project debt create potential common sensitivities to end demand. Establishing how much investment ultimately financed purchases requires disbursement records, customer contract and invoice joins, pricing comparisons, side letters, settlement and evidence of economic substance. No circular transaction is established by the presence of reciprocal relationships.

## OpenAI and independent platforms

On 3 October 2024 [OpenAI](sources.md#oa-rev24) reported a $4bn undrawn revolving facility with JPMorgan Chase, Citi, Goldman Sachs, Morgan Stanley, Santander, Wells Fargo, SMBC, UBS and HSBC. The 31 March 2026 [update](sources.md#oa-close) reported expansion to about $4.7bn, still undrawn at close, naming these institutions and Mizuho and Royal Bank of Canada. Those are the organization labels used by the issuer. Neither legal branch identity nor exact commitment per bank is supplied.

Several investment numbers circulate on different bases.

* On [22 September 2025](sources.md#nv-oai), a letter of intent envisaged at least 10 GW and NVIDIA investment of up to $100bn progressively with deployment. NVIDIA’s [25 February 2026 filing](sources.md#nv-fy2026) still described finalization with no assurance.
* On [27 February](sources.md#oa-round), OpenAI described $110bn of new investment, including $30bn from NVIDIA. On [31 March](sources.md#oa-close), it described closing its funding round with $122bn of committed capital at an $852bn post-money valuation. It named NVIDIA, Amazon and SoftBank as strategic anchors. The funding update and earlier announcement overlap. Neither establishes the calendar of actual NVIDIA remittances or whether the earlier intent was replaced line by line.
* On [10 August](sources.md#nv-platforms), NVIDIA named Apollo, BlackRock, Blackstone, Brookfield, Goldman Sachs and KKR in memoranda aiming to mobilize **over $500bn of third-party capital over time**. The [August 10-Q](sources.md#nv-fy2027q2) and [December 10-Q](sources.md#nv-fy2027q3) discuss possible independent underwriting and optional limited project-level residual-value support. The goal cannot be booked as a funded platform, a loan to NVIDIA or a new issuer commitment. The shared brand Goldman Sachs alone cannot identify the entity underwriting a particular project.

## Physical buildouts and contingent support

### Commitment bridge

The following table uses USD billions as presented in the [26 August CFO commentary](sources.md#cfo-fy2027q2) and the [17 November commentary](sources.md#cfo-fy2027q3). The fiscal schedule is the October snapshot. Each year column is a fiscal year, not a rolling twelve-month period.

| Class | July total | Oct total | FY27 left | FY28 | FY29 | FY30 | FY31 | FY32 onward |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Supply and capacity | 279 | 390 | 69 | 203 | 92 | 10 | 8 | 8 |
| Cloud service | 29 | 28 | 2 | 7 | 7 | 6 | 4 | 2 |
| Leases yet to commence in headline | 25 | 74 | 0 | 1 | 2 | 4 | 4 | 63 |
| Equity | 25 | 20 | 5 | 11 | 2 | 2 | 0 | 0 |
| Capital expenditure | 8 | 6 | 6 | 0 | 0 | 0 | 0 | 0 |
| **Published total** | **366** | **518** | **82** | **222** | **103** | **22** | **16** | **73** |
| Separately disclosed AI cloud, later neocloud maximum | 36 | 32 | 0 | 6 | 7 | 6 | 5 | 8 |

The July release also had $20bn of leases intended for reassignment to third parties **outside** its headline. November explicitly compares $102bn cloud plus leases against $74bn last quarter. That prior amount is reproducible as $29bn + $25bn + $20bn. Thus $518bn − $366bn yields a $152bn change in published totals, while $518bn − ($366bn + $20bn) yields **$132bn** after broadening July to that comparison basis. This calculation does not establish that all the same leases remained outstanding or that the change represents new orders or cash spent.

Supply rose $111bn, primarily related to multi-year memory procurement per management. $272bn, or approximately 69.74% of October’s $390bn, was scheduled through FY2028. The December 10-Q describes some arrangements as changeable before firm orders with possible additional cost. The $8bn in supplier prepaid assets is separately disclosed. No measured cancellation fraction follows. Separately, commenced operating lease payments of $8,433m less $2,091m imputed interest give a $6,342m present value, split $565m short and $5,777m long. The $74bn schedule is for leases **yet to commence**. Scope and discounting must be aligned before comparing resources. [October filing, Notes 10 and 14](sources.md#nv-fy2027q3)

Under the new neocloud arrangements described in that filing, partners buy infrastructure and may redirect capacity to third parties at better rates. Financing, deployment, operation and NVIDIA acceptance matter. Most commitments had not taken effect. Amounts decrease as capacity is used. Conditional revenue sharing is possible. A $32bn maximum cannot establish undrawn bank commitments, ordinary cloud usage, incremental revenue, credit exposure net of fees, or the portion belonging to the CoreWeave order.

### The $118bn maximum gross exposure

| As reported | Neocloud leases | SB Energy | Power and systems | Total |
|---|---:|---:|---:|---:|
| July package including **August** agreement | 3.5 | 105 | — | 108.5 |
| 25 October | 3.5 | 105 | 9.5 | 118.0 |

The July package includes the August 17 agreement after quarter-end. The October disclosure says no guarantee payments had been made to date. $712m in escrow mitigates a subset of the neocloud exposure and was excluded from the gross table. Legal access, timing and attribution must be verified before netting. The power guarantee increases in specified steps starting in 2032 through 2037 before decreasing. A flat declining exposure assumption across all guarantees is untenable. [July Note 10](sources.md#nv-fy2027q2) · [October Notes 8 and 10](sources.md#nv-fy2027q3)

The issuer classified the guarantees as credit derivatives. Its valuation uses significant unobservable inputs including default probabilities, loss given default, term, remedies and obligation size. At 25 October the credit derivative **asset** balance was $450m. It described the liability as not significant. Certain arrangements include fees, with initial fair value associated with a commercial agreement and subsequent remeasurement in other income. Neither gross exposure nor the asset balance is an expected-loss estimate.

### SB Energy and the OpenAI affiliate

The [17 August 8-K](sources.md#nv-ports) describes agreements relating to approximately 4.25 GW at Portsmouth, with another approximately 3.8 GW optional. The initial support has a cumulative cap of $105bn. NVIDIA reports indemnification and reimbursement from the tenant. The [26 August redacted form](sources.md#nv-gform) exposes important qualifications to a simple default model.

* Sections 1–2 link covered loss to guaranteed minimum value and satisfaction of readiness conditions. The form also refers to pre-readiness termination payments, redacted provisions and project costs. A rule setting **all** pre-commencement economic consequences to zero would exceed this record.
* Section 12(a) refers to an insolvency or monetary default, landlord’s right and actual intent to terminate, prompt notice, a verification period and written election. Actual lease termination need not already have occurred. Verification time and amounts payable during that period are partly redacted.
* Options include assumption, reletting, sale, permitting termination and deferral of up to a year after the verification period at a cost. Assumption or deferral changes the form of potential payments. Section 5 addresses postponed subrogation. The separate reimbursement claim may be least collectible when needed.
* The December filing describes nine construction phases, originally scheduling the first for FY2029, reductions through respective 20-year lease terms and defined termination events including a satisfactory credit rating. This is consistent in timing with the initial reference to expected readiness starting in calendar 2028, given the fiscal calendar. Neither establishes commissioning.

A decision record would therefore require executed schedules, notices, actual default facts, applicable phase, value floor, cure, projected replacement proceeds, remedy costs, lender rights and enforceability of reimbursement. An alert about export restrictions or an unrelated commercial dispute cannot by itself answer whether any of those payments is owed.
