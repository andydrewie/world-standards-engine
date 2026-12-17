# WSE Visual Atlas · Reviewing a semiconductor transaction

[繁體中文](README.zh-Hant.md) · [Private project](../../../README.md) · [Edit and verify the drawings](EDITING.md)

**What would make you pause?** Start with the people named on the order. Follow the goods, the financial claims and the evidence separately. Then change one fact and see which conclusion needs another look.

The transaction cases are fictional. Some reuse a lot or invoice to compare separate proposals. The dates in the export example refer to specific editions of real U.S. rules. No drawing grants permission to ship, pay or share data.

* **Implemented** means a local check runs on specified inputs. An authorized person still decides. [Decision architecture](../README.md#architecture)
* **Experimental** means a constructed test probes what can be inferred under explicit assumptions. Its usefulness in practice remains unmeasured.
* **Historical** and **Technical** drawings cite public records and identify questions those records leave open.
* **Research hypotheses** include learning across [four dimensions](../README.md#philosophy) and preserving [institutional memory](../README.md#memory). These earlier drawings explain the aims.

## Choose a decision

**Parties and rights** · [Who will use the hardware?](#roles) · [What does a receipt prove?](#flows) · [Who can collect the advance?](#counterparty)

**Rules and evidence** · [Which rules apply on 19 Nov?](#regulation) · [Does a second record help?](#evidence) · [Which route fits 220 kg CO₂e?](#carbon)

**Disclosure, capital and corrections** · [Can two replies reveal inventory?](#disclosure) · [Can we advance $40,000?](#exposure) · [Could this line make 800 units?](#reconsider)

**NVIDIA and a separate timing test** · [H20 before and after the notice](#h20) · [Who benefits from this GPU?](#compute) · [When do three days matter?](#receipt)

**Named roles and filing dates** · [Who does what around NVIDIA?](#ecosystem) · [When did EDGAR show both?](#edgar) · [Did lower goals raise payouts?](#proxy)

**Limits, loan records and value** · [Can one balance cover both?](#balance) · [Which record needs follow-up?](#postdraw) · [Is a second check worth it?](#overlap)

**Funding and service rights** · [Can any loan amount fit?](#minimum) · [Could the lender stop the wire?](#wiretime) · [Does use prove exclusive rights?](#userights)

<a name="roles"></a>

## 01 · Who will use the hardware?

**Implemented** · The proposal names East Pier as buyer, payer and consignee. Relay would operate the hardware for Horizon Compute. Verify the end user and access terms separately.

<picture>
  <source media="(max-width: 760px)" srcset="roles-en-small.svg">
  <img width="100%" src="roles-en.svg" alt="The proposal names East Pier as buyer, payer and consignee. Relay would operate the hardware for Horizon Compute. Verify the end user and access terms separately.">
</picture>

The file assigns three roles to East Pier. A separate access record names the operator and end user. Horizon Holdings controls the end user. Orchard Devices owns the goods. The recorded movements end at the U.S. depot.

[Mermaid](roles-en.mmd) · [Mobile SVG](roles-en-small.svg) · [Wide SVG](roles-en.svg)

**Basis** · [export.json](../../../cases/commerce/export.json) · [profile.py](../../../wse/commerce/profile.py)

<a name="flows"></a>

## 02 · What does a receipt prove?

**Implemented** · Harbor Storage received LOT-08. Estuary Finance proposes to lend against it. Internal custody records alone cannot settle whose claim comes first.

<picture>
  <source media="(max-width: 760px)" srcset="flows-en-small.svg">
  <img width="100%" src="flows-en.svg" alt="Harbor Storage received LOT-08. Estuary Finance proposes to lend against it. Internal custody records alone cannot settle whose claim comes first.">
</picture>

In the separate inventory financing example, the arrows show movement, a proposed claim and internal record access. Reconcile the lot, serials 30101–30900 and seal SEAL-8. Ask who else has a claim on the same collateral.

[Mermaid](flows-en.mmd) · [Mobile SVG](flows-en-small.svg) · [Wide SVG](flows-en.svg)

**Basis** · [examples.py](../../../wse/commerce/examples.py) · [evidence.py](../../../wse/commerce/evidence.py) · [obligations.py](../../../wse/commerce/obligations.py)

<a name="counterparty"></a>

## 03 · Who can collect the advance?

**Implemented** · The invoice still matches. Naming Orchard Collections as payee reopens the checks tied to the recipient. Legal must establish collection rights and Treasury must confirm the account through a known contact.

<picture>
  <source media="(max-width: 760px)" srcset="counterparty-en-small.svg">
  <img width="100%" src="counterparty-en.svg" alt="The invoice still matches. Naming Orchard Collections as payee reopens the checks tied to the recipient. Legal must establish collection rights and Treasury must confirm the account through a known contact.">
</picture>

Change only the beneficiary of the supplier advance. The payee affects the mandate, ownership review, screening, collection, account, identity and exposure records. The direct payment terms also leave the affiliate’s entitlement unresolved. Request a valid collection mandate or assignment and check whether payment discharges this debt.

[Mermaid](counterparty-en.mmd) · [Mobile SVG](counterparty-en-small.svg) · [Wide SVG](counterparty-en.svg)

**Basis** · [advance.json](../../../cases/commerce/advance.json) · [profile.py](../../../wse/commerce/profile.py) · [obligations.py](../../../wse/commerce/obligations.py)

<a name="regulation"></a>

## 04 · Which rules apply on 19 Nov?

**Implemented** · For this U.S. export to Singapore without a matching license, the selected EAR review is open on 18 November 2026. The 19 November edition produces a hold. An earlier cutoff leaves that change unresolved.

<picture>
  <source media="(max-width: 760px)" srcset="regulation-en-small.svg">
  <img width="100%" src="regulation-en.svg" alt="For this U.S. export to Singapore without a matching license, the selected EAR review is open on 18 November 2026. The 19 November edition produces a hold. An earlier cutoff leaves that change unresolved.">
</picture>

This limited U.S. Export Administration Regulations (EAR) comparison assumes reviewed classification, Singapore headquarters for the consignee, user and their parents, and use outside a data center. There is no matching license, claimed exception, transition relief or reporting plan. The earlier text and the Bureau of Industry and Security’s non-enforcement instruction need legal review. Check all other controls separately.

[Mermaid](regulation-en.mmd) · [Mobile SVG](regulation-en-small.svg) · [Wide SVG](regulation-en.svg)

**Basis** · [sources.json](../../../research/commerce/regimes/sources.json) · [regulation.py](../../../wse/commerce/regulation.py)

<a name="evidence"></a>

## 05 · Does a second record help?

**Implemented** · For the same invoice, a copied confirmation leaves the check open. Independent agreement supports the invoice match. A conflicting verification stops the proposal until the records are reconciled.

<picture>
  <source media="(max-width: 760px)" srcset="evidence-en-small.svg">
  <img width="100%" src="evidence-en.svg" alt="For the same invoice, a copied confirmation leaves the check open. Independent agreement supports the invoice match. A conflicting verification stops the proposal until the records are reconciled.">
</picture>

Keep the invoice claim fixed. Vary the origin or conclusion of the second record. These examples assume the method, date, access and scope are valid. A reviewer must authenticate the records.

[Mermaid](evidence-en.mmd) · [Mobile SVG](evidence-en-small.svg) · [Wide SVG](evidence-en.svg)

**Basis** · [advance.json](../../../cases/commerce/advance.json) · [evidence.py](../../../wse/commerce/evidence.py) · [Commerce.lean](../../../engine/Wse/Commerce.lean)

<a name="carbon"></a>

## 06 · Which route fits 220 kg CO₂e?

**Experimental** · For one tonne, two different routes each yield 220 kg CO₂e. Freight emissions alone cannot identify the journey. Ask for carrier records and handoffs.

<picture>
  <source media="(max-width: 760px)" srcset="carbon-en-small.svg">
  <img width="100%" src="carbon-en.svg" alt="For one tonne, two different routes each yield 220 kg CO₂e. Freight emissions alone cannot identify the journey. Ask for carrier records and handoffs.">
</picture>

For one tonne, multiply kilometres by the assumed grams of CO₂e per tonne-kilometre and divide by 1,000. The mixed route adds 15, 200 and 5 kg. The road route yields 220 kg. The two hypothetical routes may have different endpoints. Distances are schematic.

[Mermaid](carbon-en.mmd) · [Mobile SVG](carbon-en-small.svg) · [Wide SVG](carbon-en.svg)

**Basis** · [README.md](../../../research/commerce/operations/README.md) · [freight.py](../../../wse/freight.py)

<a name="disclosure"></a>

## 07 · Can two replies reveal inventory?

**Experimental** · If the buyer hears “at least 14 units” and the lender hears “fewer than 15”, sharing the answers reveals exactly 14. Withhold the second answer for all four remaining quantities.

<picture>
  <source media="(max-width: 760px)" srcset="disclosure-en-small.svg">
  <img width="100%" src="disclosure-en.svg" alt="If the buyer hears “at least 14 units” and the lender hears “fewer than 15”, sharing the answers reveals exactly 14. Withhold the second answer for all four remaining quantities.">
</picture>

The drawing shows the disclosure a guard is designed to prevent. Assume permission, complete shared history and initial quantities 10–17. Test all possible answers before replying. After the first reply, a question about 16 would leave two possible quantities either way. Unmodeled recipient knowledge can defeat the guard.

[Mermaid](disclosure-en.mmd) · [Mobile SVG](disclosure-en-small.svg) · [Wide SVG](disclosure-en.svg)

**Basis** · [README.md](../../../research/commerce/privacy/README.md) · [privacy.py](../../../wse/commerce/privacy.py)

<a name="exposure"></a>

## 08 · Can we advance $40,000?

**Implemented** · The $40,000 request fits the gross limit but leaves cash $5,000 below the reserve. At $35,000, recovery must take ten days or less. One extra cent breaches the reserve. An eleventh day breaks the supply limit.

<picture>
  <source media="(max-width: 760px)" srcset="exposure-en-small.svg">
  <img width="100%" src="exposure-en.svg" alt="The $40,000 request fits the gross limit but leaves cash $5,000 below the reserve. At $35,000, recovery must take ten days or less. One extra cent breaches the reserve. An eleventh day breaks the supply limit.">
</picture>

Start with the $35,000 advance and raise the request to $40,000. All figures are USD. The $45,000 stress allowance includes $20,000 beyond the ordinary scenario. The buyer protects a $30,000 reserve. Keep the other terms fixed and review the recovery plan. The alternatives compare capital conditions only.

[Mermaid](exposure-en.mmd) · [Mobile SVG](exposure-en-small.svg) · [Wide SVG](exposure-en.svg)

**Basis** · [advance.json](../../../cases/commerce/advance.json) · [economics.py](../../../wse/commerce/economics.py) · [baseline.md](../../../research/commerce/record/baseline.md)

<a name="reconsider"></a>

## 09 · Could this line make 800 units?

**Experimental** · For the same 15 December decision, the 13 December file allows at most 799 accepted units. A meter correction on 14 December raises the ceiling to 800. Keep both assessments and verify actual output.

<picture>
  <source media="(max-width: 760px)" srcset="reconsider-en-small.svg">
  <img width="100%" src="reconsider-en.svg" alt="For the same 15 December decision, the 13 December file allows at most 799 accepted units. A meter correction on 14 December raises the ceiling to 800. Keep both assessments and verify actual output.">
</picture>

The 14 December correction replaces a withdrawn reading and includes a fresh review opinion. At least 12 kWh per start and an 80% yield cap are hypothetical. The October claim excludes outside work, old stock and work in progress carried in. Round each ceiling down to whole units. The corrected electricity range puts the upper bound between 1,001 and 1,006 starts. Materials and capacity cap that at 1,000.

[Mermaid](reconsider-en.mmd) · [Mobile SVG](reconsider-en-small.svg) · [Wide SVG](reconsider-en.svg)

**Basis** · [operations.py](../../../wse/commerce/operations.py) · [README.md](../../../research/commerce/operations/README.md)

<a name="h20"></a>

## 10 · H20 before and after the notice

**Historical** · A CSIS analyst discussed a possible ban on H20 exports to China in December 2024. The 69 days run from the 30 January 2025 publication of a House request to the 9 April notice NVIDIA reported on 15 April. The early estimate was up to about $5.5 billion. On 28 May NVIDIA reported a $4,538 million Q1 charge. Any savings remain unknown.

<picture>
  <source media="(max-width: 760px)" srcset="h20-en-small.svg">
  <img width="100%" src="h20-en.svg" alt="A CSIS analyst discussed a possible ban on H20 exports to China in December 2024. The 69 days run from the 30 January 2025 publication of a House request to the 9 April notice NVIDIA reported on 15 April. The early estimate was up to about $5.5 billion. On 28 May NVIDIA reported a $4,538 million Q1 charge. Any savings remain unknown.">
</picture>

The 12 December 2024 CSIS report (FD-011) documents an earlier debate. Its date identifies the PDF edition. First public access and actual readership are uncertain. On 30 January 2025 a House committee published its leaders’ 29 January letter asking the National Security Advisor to consider H20 controls (CT-037). The request changed no law. The 15 April filing dates NVIDIA’s notice to 9 April and the indefinite-duration update to 14 April (B25). The requirement covered specified items and destinations, including a headquarters or ultimate-parent test. The Q1 reconciliation gives the later charge (C126). Dollars are U.S. dollars. The 69 days measure the interval from House publication to company notice. Contract deadlines, usable alternatives and any benefit from earlier review remain unknown.

[Mermaid](h20-en.mmd) · [Mobile SVG](h20-en-small.svg) · [Wide SVG](h20-en.svg)

**Basis** · [Earlier discussion](../../../research/commerce/precursor/README.md) · [Analyst record](../../../research/commerce/nv-findings/ecosystem.json) · [Dated controls evidence](../../../research/commerce/nv-controls/ecosystem.json) · [Amounts and dates](../../../research/commerce/nvidia/timeline.json) · [Financial chronology](../../../research/commerce/nvidia/README.md)

<a name="compute"></a>

## 11 · Who benefits from this GPU?

**Technical** · Check the device and site, then the contracts, then user access and the project beneficiary. NVIDIA’s August 2026 article lists three GPU families for Fleet Intelligence and two for its attestation feature. Device evidence alone cannot identify the beneficiary.

<picture>
  <source media="(max-width: 760px)" srcset="compute-en-small.svg">
  <img width="100%" src="compute-en.svg" alt="Check the device and site, then the contracts, then user access and the project beneficiary. NVIDIA’s August 2026 article lists three GPU families for Fleet Intelligence and two for its attestation feature. Device evidence alone cannot identify the beneficiary.">
</picture>

The table describes NVIDIA’s 14 August revision (CT-015). An unlisted feature in that article says nothing about another service or a later release. A signed inventory report can establish the report’s origin and integrity. Verify physical custody, tenant access, permitted use and the economic beneficiary separately. In the fictional tenant test a matching serial coexists with a disputed user. That test does not simulate NVIDIA’s service.

[Mermaid](compute-en.mmd) · [Mobile SVG](compute-en-small.svg) · [Wide SVG](compute-en.svg)

**Basis** · [Dated controls evidence](../../../research/commerce/nv-controls/ecosystem.json) · [Technical sources](../../../research/commerce/nv-environment/SOURCES.md) · [Experiment](../../../research/commerce/experiments/README.md)

<a name="receipt"></a>

## 12 · When do three days matter?

**Experimental** · In a fictional June 2025 order, C and D receive the record on 4 June. D can use it that day and C on 7 June. With the same response time, both can ask by 8 June at 0–1 days, only D at 2–4 days and neither at 5 days. A change requires consent. WSE and the worksheet agree on identical inputs.

<picture>
  <source media="(max-width: 760px)" srcset="receipt-en-small.svg">
  <img width="100%" src="receipt-en.svg" alt="In a fictional June 2025 order, C and D receive the record on 4 June. D can use it that day and C on 7 June. With the same response time, both can ask by 8 June at 0–1 days, only D at 2–4 days and neither at 5 days. A change requires consent. WSE and the worksheet agree on identical inputs.">
</picture>

The exporter receives the disputed record on 4 June in both C and D. The bilateral grant in C takes effect on 7 June. D adds network permission from 4 June. Add the same number of calendar days to each permitted date to find who can request an amendment through 8 June inclusive. At 0–1 days both can ask, at 2–4 only D can and at 5 neither can. An amendment still requires consent. If the local file A is also usable on 4 June, the lead disappears. With a common admission filter, the worksheet and WSE agreed on all 4,152 matched views across the wider experiment.

[Mermaid](receipt-en.mmd) · [Mobile SVG](receipt-en-small.svg) · [Wide SVG](receipt-en.svg)

**Basis** · [Response times](../../../research/commerce/option/README.md) · [Experiment](../../../research/commerce/experiments/README.md) · [Daily decisions](../../../research/commerce/experiments/observations.json) · [scenarios.py](../../../wse/commerce/scenarios.py) · [option.py](../../../wse/commerce/option.py)

<a name="ecosystem"></a>

## 13 · Who does what around NVIDIA?

**Historical** · NVIDIA names TSMC and SK hynix as suppliers. System, distribution and cloud records identify separate roles. A different filing names MUFG Bank as agent and a lender to a CoreWeave subsidiary. These records trace no shipment.

<picture>
  <source media="(max-width: 760px)" srcset="ecosystem-en-small.svg">
  <img width="100%" src="ecosystem-en.svg" alt="NVIDIA names TSMC and SK hynix as suppliers. System, distribution and cloud records identify separate roles. A different filing names MUFG Bank as agent and a lender to a CoreWeave subsidiary. These records trace no shipment.">
</picture>

Read each branch separately. A role belongs to the named entity. It does not extend to its group. The lower panel concerns one delayed draw term loan agreement dated 30 March 2026. Its three entries below describe the same financing. Verify any draw, security grant and access to serials independently. Dates identify the public versions used here.

[Mermaid](ecosystem-en.mmd) · [Mobile SVG](ecosystem-en-small.svg) · [Wide SVG](ecosystem-en.svg)

**Basis** · [Supplier records](../../../research/commerce/nv-upstream/ecosystem.json) · [Systems, distribution and cloud](../../../research/commerce/nv-downstream/ecosystem.json) · [Financing records](../../../research/commerce/nv-finance/ecosystem.json) · [Dated index](../../../wse/commerce/ecosystem.py)

| Public version | Row · source | What the record supports |
| --- | --- | --- |
| 2026-02-25 | `UP-085` · `nv26` | NVIDIA names TSMC as a foundry. The filing identifies no specific fab or lot. |
| 2026-02-25 | `UP-082` · `nv26` | The same filing names SK hynix for memory without specifying models or quantities. |
| 2025-04-14 | `UP-068` · `nv-az` | NVIDIA names SPIL in an Arizona packaging and test plan. The start of operations is unverified. |
| 2025-11-17 | `DN-034` · `DN-QCT25` | Quanta Cloud Technology (QCT) described its AI POD for SC25 without identifying a deployment. |
| 2026-07-30 | `DN-036` · `DN-WIS26` | NVIDIA reported GB300 production at Wistron D1 in Fort Worth without specifying output. |
| 2026-10-30 | `DN-038` · `DN-DSX` | Hon Hai described a DSX POD demonstration. Site acceptance requires separate proof. |
| 2026-03-03 | `DN-055` · `DN-ING25` | Ingram Micro named NVIDIA as a vendor. Check the terms for each order. |
| 2025-09-23 | `DN-053` · `DN-NET25` | NVIDIA recognized TD SYNNEX for distribution. No particular delivery is identified. |
| 2026-11-12 | `DN-080` · `DN-CW26Q3` | CoreWeave reported using NVIDIA GPUs. Individual devices remain unverified. |
| 2023-08-14 | `DN-062` · `DN-P5` | The August version of the July AWS announcement describes H100 EC2 P5 availability without naming a tenant. |
| 2026-03-31 | `FN-036` · `CW-DDTL40` | CoreWeave reported a facility for its subsidiary. The parent guarantee covers specified bad acts. |
| 2026-03-31 | `DN-103` · `DN-CW40` | MUFG Bank, Ltd. is the administrative agent. On receipt of the specified GPU list, the borrower owes commercially reasonable efforts to send copies. |
| 2026-03-31 | `FN-030` · `CW-DDTL40A` | MUFG also signed as one lender. Its individual balance and any link to a chip remain unknown. |

<a name="edgar"></a>

## 14 · When did EDGAR show both?

**Historical** · On 22 July 2025 SEC staff asked about other buyers or uses for H20. For the quarter ended 27 July NVIDIA reported about US$650m in H20 revenue from one unrestricted customer outside China and a US$180m inventory reserve release. On 31 July it told staff there was no H20 market outside China and minimal alternative use. The quarterly results appeared on EDGAR on 27 August. The letters appeared on 13 January 2026, 166 days after the reply and 139 days after the results. Lasting demand remains uncertain.

<picture>
  <source media="(max-width: 760px)" srcset="edgar-en-small.svg">
  <img width="100%" src="edgar-en.svg" alt="On 22 July 2025 SEC staff asked about other buyers or uses for H20. For the quarter ended 27 July NVIDIA reported about US$650m in H20 revenue from one unrestricted customer outside China and a US$180m inventory reserve release. On 31 July it told staff there was no H20 market outside China and minimal alternative use. The quarterly results appeared on EDGAR on 27 August. The letters appeared on 13 January 2026, 166 days after the reply and 139 days after the results. Lasting demand remains uncertain.">
</picture>

SEC staff asked about other buyers and uses while reviewing NVIDIA’s supplemental presentation of a first-quarter charge. The reply described the market for H20 and customers’ preference for newer Blackwell products. The quarterly report describes one customer. The number of sales, their dates and the underlying orders remain unknown. The reserve release reduced expense. Do not add it to revenue.

EDGAR records July filing and acceptance dates for this exchange. Its 13 January dissemination index lists these letters and a separate 10 September review completion letter. On 27 August an EDGAR reader could see the quarterly results. The correspondence became available through this channel in January. Sales to one customer could coexist with weak recurring demand. How NVIDIA defined “market” and who knew what about those sales at the time remain open questions. The records provide no basis to infer misconduct or quantify preventable loss.

[Mermaid](edgar-en.mmd) · [Mobile SVG](edgar-en-small.svg) · [Wide SVG](edgar-en.svg)

**Basis** · [Reconstruct the dates](../../../research/commerce/edgar-clock/README.md) · [Event and publication dates](../../../research/commerce/edgar-clock/clock.json) · [Filing records](../../../research/commerce/edgar-clock/sources.json) · [Amounts and dates](../../../research/commerce/nvidia/timeline.json)

**SEC records** · [Staff letter p. 1, comment 1](https://www.sec.gov/Archives/edgar/data/1045810/000000000025007684/filename1.pdf) · [NVIDIA response 1, outside-China paragraph](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000192/filename1.htm) · [Q2 10-Q, Item 2 pp. 24–25](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000209/nvda-20250727.htm) · [8-K Exhibit 99.2, H20 reconciliation](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000207/q2fy26cfocommentary.htm) · [13 January dissemination index, lines 72–74](https://www.sec.gov/Archives/edgar/daily-index/2026/QTR1/master.20260113.idx)

<a name="proxy"></a>

## 15 · Did lower goals raise payouts?

**Historical** · NVIDIA’s March 2025 plan automatically lowered two FY2026 stretch goals if new H20 restrictions applied in the first half. The 9 April license notice met that condition. The 12 May 2026 proxy reports US$215.9bn revenue versus goals of US$190bn and US$160bn, and US$137.3bn non-GAAP operating income versus US$120bn and US$96bn. Either set of goals gives the same capped payout rates at those results.

<picture>
  <source media="(max-width: 760px)" srcset="proxy-en-small.svg">
  <img width="100%" src="proxy-en.svg" alt="NVIDIA’s March 2025 plan automatically lowered two FY2026 stretch goals if new H20 restrictions applied in the first half. The 9 April license notice met that condition. The 12 May 2026 proxy reports US$215.9bn revenue versus goals of US$190bn and US$160bn, and US$137.3bn non-GAAP operating income versus US$120bn and US$96bn. Either set of goals gives the same capped payout rates at those results.">
</picture>

The proxy dates the compensation committee’s decision to March 2025. By the time EDGAR accepted the proxy on 12 May 2026 in New York, it was already 13 May in Taipei. The committee provided for an automatic reduction if additional H20 export controls arose in the first half of FY2026. NVIDIA reported the 9 April notice on 15 April. Neither the precise March day nor the committee’s knowledge of a specific future notice is established.

Hold the FY2026 results fixed and compare each to its original and adjusted stretch goal. At either set the cash plan reaches 200% of target and the single-year performance stock units reach 150% for the CEO and 200% for the other named executive officers. These are maximum payout and eligibility rates. Vesting, realized compensation and any effect on behavior are separate questions. Both bars start at zero and use the same scale.

[Mermaid](proxy-en.mmd) · [Mobile SVG](proxy-en-small.svg) · [Wide SVG](proxy-en.svg)

**Basis** · [Test the alternatives](../../../research/commerce/option-falsification/README.md) · [Formula and source records](../../../research/commerce/option-falsification/index.json) · [Amounts and dates](../../../research/commerce/nvidia/timeline.json)

**SEC records** · [8-K, Item 8.01, notice and filing dates](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000082/nvda-20250409.htm) · [DEF 14A pp. 44–48, goals, caps and reconciliation](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000036/nvda-20260512.htm) · [12 May dissemination index, line 113](https://www.sec.gov/Archives/edgar/daily-index/2026/QTR2/master.20260512.idx)

<a name="balance"></a>

## 16 · Can one balance cover both?

**Experimental** · A fictional AC-8 export line has strict internal limits of 1,200 units and US$6,000,000. Shipping 400 units worth US$2,000,000 leaves 800 units and US$4,000,000. A requests that entire balance. B requests one unit worth US$5,000. Either fits alone. Counting both and the earlier shipment gives 1,201 units and US$6,005,000. Pause the batch. Neither request has priority or shipping approval.

<picture>
  <source media="(max-width: 760px)" srcset="balance-en-small.svg">
  <img width="100%" src="balance-en.svg" alt="A fictional AC-8 export line has strict internal limits of 1,200 units and US$6,000,000. Shipping 400 units worth US$2,000,000 leaves 800 units and US$4,000,000. A requests that entire balance. B requests one unit worth US$5,000. Either fits alone. Counting both and the earlier shipment gives 1,201 units and US$6,005,000. Pause the batch. Neither request has priority or shipping approval.">
</picture>

On 15 December 2026 both teams see the same balance. Request A (PO-800) would use it all. Request B (PO-801) alone would leave 799 units and US$3,995,000. Count the 2 December shipment once and check both proposals together. The batch exceeds both limits.

These internal limits allow no overage in this exercise. The example sets no legal rule or tolerance. Reconcile the shared register before seeking human authorization. This check reserves nothing and gives neither team priority.

[Mermaid](balance-en.mmd) · [Mobile SVG](balance-en-small.svg) · [Wide SVG](balance-en.svg)

**Basis** · [Test design](../../../research/commerce/record/balance.md) · [export.json](../../../cases/commerce/export.json) · [Shared example](../../../wse/commerce/allocations.py) · [Balance calculation](../../../wse/commerce/balance.py)

<a name="postdraw"></a>

## 17 · Which record needs follow-up?

**Experimental** · Assume a 4 June 2026 draw under the GPU cluster acceptance route, with the agent’s agreement to this smaller amount. As of 7 July, delivery of the data hall report due 6 July remains unverified. The separate delivery and power certificate arrived on 2 July. Rack serial numbers are due on 3 August. Check the report before drawing conclusions about default.

<picture>
  <source media="(max-width: 760px)" srcset="postdraw-en-small.svg">
  <img width="100%" src="postdraw-en.svg" alt="Assume a 4 June 2026 draw under the GPU cluster acceptance route, with the agent’s agreement to this smaller amount. As of 7 July, delivery of the data hall report due 6 July remains unverified. The separate delivery and power certificate arrived on 2 July. Rack serial numbers are due on 3 August. Check the report before drawing conclusions about default.">
</picture>

The reference is CoreWeave’s 30 March 2026 credit agreement, filed 31 March (DN-CW40). The loan and records are fictional. Separately assume the agent agreed to a smaller amount under §2.03(b) and the borrower drew it on 4 June. Under the final paragraph of “DC Funding Conditions” the acceptance and testing documents stand in for clauses (b)–(d) within the covered scope. Title and separate insurance and installation requirements still need review. Some terms are redacted.

Assume no extension. Under §1.05 and the example’s bank calendar, Saturday 4 July moves to Monday 6 July. The later officer certificate covers delivery, power supply and power contracts. It differs from the testing certificate. In a second version, delivery of the report on 6 July becomes known on 8 July. Both files look the same on 7 July. The 60-day list covers racks purchased with the loan. Individual GPU serials have a separate provision in §5.22(b).

[Mermaid](postdraw-en.mmd) · [Mobile SVG](postdraw-en-small.svg) · [Wide SVG](postdraw-en.svg)

**Basis** · [Loan exercise](../../../research/commerce/record/borrowing.md) · [Filed source ledger](../../../research/commerce/nv-downstream/sources.json) · [Document check](../../../wse/commerce/draw.py) · [Fictional loans](../../../wse/commerce/draw_examples.py) · [Commitment examples](../../../wse/commerce/borrowing_examples.py)

**SEC records** · [Exhibit 10.1 §§1.01, 1.05, 2.03(b), 5.22 and 5.29](https://www.sec.gov/Archives/edgar/data/1769628/000176962826000129/ex1011.htm)

<a name="overlap"></a>

## 18 · Is a second check worth it?

**Experimental** · Assume 100,000 requests and 1,000 adverse cases. The current team protects 250. A second check could protect 400. If 250 overlap, only 150 are new and the net loss is US$111.68 per request. If none overlap, all 400 are new and the net gain is US$138.32. At a cost of US$261.68 per request, 262 additional successes are needed for a gain. These are fictional alternatives.

<picture>
  <source media="(max-width: 760px)" srcset="overlap-en-small.svg">
  <img width="100%" src="overlap-en.svg" alt="Assume 100,000 requests and 1,000 adverse cases. The current team protects 250. A second check could protect 400. If 250 overlap, only 150 are new and the net loss is US$111.68 per request. If none overlap, all 400 are new and the net gain is US$138.32. At a cost of US$261.68 per request, 262 additional successes are needed for a gain. These are fictional alternatives.">
</picture>

Keep every existing remedy. Of 1,000 adverse cases, 800 receive timely replies and 400 could benefit from an additional check. Only this check can still prompt a new intervention in time. Its fee displaces no other expense. The bars divide those same 400 cases two ways. Match the cases to the 250 the team already protects. The drawing uses the first row of the study, with no further limit on the pool.

Each newly protected case is worth $100,000 after remedy costs. Divide by all 100,000 requests, including unanswered ones. Among 79,200 timely replies on legitimate files, assume 1% trigger a false alarm. Those 792 delays cost two days at $2,000 per day, or $31.68 per request. Add the $230 fee. A gain requires overlap of at most 138 cases. These are possible endpoints under the stated assumptions. No commercial return was measured.

[Mermaid](overlap-en.mmd) · [Mobile SVG](overlap-en-small.svg) · [Wide SVG](overlap-en.svg)

**Basis** · [Cost study](../../../research/commerce/net-benefit/README.md) · [Exact outcomes](../../../research/commerce/net-benefit/results.json) · [Reproduce the bounds](../../../research/commerce/net-benefit/study.py)

<a name="minimum"></a>

## 19 · Can any loan amount fit?

**Experimental** · In this fictional GPU loan, only the US$1 million cluster has written acceptance. With no extra costs, 90% of its price caps the draw at US$900,000. The ordinary minimum is US$1 million. Commitments of US$2 million remain and the agent has not agreed to this US$900,000 request. The US$100,000 gap leaves no amount within both ordinary limits. These two tests cannot establish loan availability.

<picture>
  <source media="(max-width: 760px)" srcset="minimum-en-small.svg">
  <img width="100%" src="minimum-en.svg" alt="In this fictional GPU loan, only the US$1 million cluster has written acceptance. With no extra costs, 90% of its price caps the draw at US$900,000. The ordinary minimum is US$1 million. Commitments of US$2 million remain and the agent has not agreed to this US$900,000 request. The US$100,000 gap leaves no amount within both ordinary limits. These two tests cannot establish loan availability.">
</picture>

This separate fictional request uses the same filed agreement as plate 17. Here the agent has not agreed to this $900,000 request. Assume a non-initial borrowing outside the top-up provision, $2 million in remaining commitments, no extra fees, premiums or expenses and no other counted costs. All amounts are USD. Cluster A alone has written acceptance. Apply the 90% purchase component only to A.

The highest amount under that calculation falls $100,000 short of the ordinary request minimum. Any change to the amount needs its own timely request and evidence. A separate $900,000 remainder would fit exactly. Leave even one cent of a $900,000.01 remainder undrawn and that exception disappears. The graphic is schematic. These terms alone cannot establish actual availability or authority to borrow.

[Mermaid](minimum-en.mmd) · [Mobile SVG](minimum-en-small.svg) · [Wide SVG](minimum-en.svg)

**Basis** · [Request minimum](../../../research/commerce/record/minimum.md) · [Filed source ledger](../../../research/commerce/nv-downstream/sources.json) · [Combined check](../../../wse/commerce/borrowing.py) · [Commitment examples](../../../wse/commerce/borrowing_examples.py) · [Document check](../../../wse/commerce/draw.py)

**SEC records** · [Exhibit 10.1 §§1.01, 2.03(b) and 4.02(j)](https://www.sec.gov/Archives/edgar/data/1769628/000176962826000129/ex1011.htm)

<a name="wiretime"></a>

## 20 · Could the lender stop the wire?

**Experimental** · On 4 June 2026 in New York, the reviewer receives an insurance objection at 12:01. The lender has 59 minutes until the conditional 13:00 wire deadline. The reviewer cannot tell whether funds have been sent. At 13:10 a report reveals a 12:00 wire, assumed irreversible. The objection came one minute too late. Escalate the unresolved coverage issue. Effective notice to the agent and any right to suspend are unverified.

<picture>
  <source media="(max-width: 760px)" srcset="wiretime-en-small.svg">
  <img width="100%" src="wiretime-en.svg" alt="On 4 June 2026 in New York, the reviewer receives an insurance objection at 12:01. The lender has 59 minutes until the conditional 13:00 wire deadline. The reviewer cannot tell whether funds have been sent. At 13:10 a report reveals a 12:00 wire, assumed irreversible. The objection came one minute too late. Escalate the unresolved coverage issue. Effective notice to the agent and any right to suspend are unverified.">
</picture>

Read the first dial at 12:01 and the second one in hindsight. Both show one hour. The 13:10 report concerns the lender’s noon wire. Receipt by the Administrative Agent and credit to the borrower need separate evidence. The insurance objection triggers internal review. Verify the funding conditions, the authority to act and effective delivery of any written notice under the applicable terms. The lender, times and records are fictional. The clauses come from the same March 2026 CoreWeave agreement as plates 17 and 19 (DN-CW40).

In a separate timing test, assume the wire is the first irreversible step. Among six precisely timed alerts, two reach the reviewer a minute before the wire. With zero whole minutes from review to effective receipt at the agent, both could arrive early. With one minute, both tie the wire and neither is strictly early. The exercise establishes no legal cutoff, successful intervention or savings.

[Mermaid](wiretime-en.mmd) · [Mobile SVG](wiretime-en-small.svg) · [Wide SVG](wiretime-en.svg)

**Basis** · [Minute-by-minute study](../../../research/commerce/wire-test/README.md) · [Notice and authority](../../../research/commerce/wire-test/notice.md) · [Clause references](../../../research/commerce/wire-test/passages.json) · [Delay test](../../../research/commerce/wire-test/lag.json) · [Lender review](../../../wse/commerce/lender.py) · [Timing examples](../../../wse/commerce/lender_examples.py)

**SEC records** · [Exhibit 10.1 §§2.04, 4.02, 8.04 and 9.01](https://www.sec.gov/Archives/edgar/data/1769628/000176962826000129/ex1011.htm)

<a name="userights"></a>

## 21 · Does use prove exclusive rights?

**Experimental** · Before a repeat order, review an earlier compute allocation for 1–8 December 2026. One customer was promised exclusive rights. Both files indicate that nobody else received service. In A, the rights records support exclusivity on all eight days. Refer for human review. In B, a reviewer reports that someone else held an unused right at some point from 2 to 5 December. The precise day is unknown. Pause the order. Neither file establishes diversion or authorizes shipment.

<picture>
  <source media="(max-width: 760px)" srcset="userights-en-small.svg">
  <img width="100%" src="userights-en.svg" alt="Before a repeat order, review an earlier compute allocation for 1–8 December 2026. One customer was promised exclusive rights. Both files indicate that nobody else received service. In A, the rights records support exclusivity on all eight days. Refer for human review. In B, a reviewer reports that someone else held an unused right at some point from 2 to 5 December. The precise day is unknown. Pause the order. Neither file establishes diversion or authorizes shipment.">
</picture>

The 14 December review concerns a repeat order planned for 15 December. The earlier allocation is one slice of a shared pool. No observation concerns the equipment awaiting shipment. An operator and a reviewer report no outside service across the eight days. This allows idle time. The daily checks cover the reports, without requiring individual job logs.

The same service evidence leaves three possible decisions. Without rights evidence, ask for the entitlement history. In A, operator and reviewer reports with separate declared sources support one customer’s exclusive rights throughout. In B, a reviewer reports an exception somewhere in the bracketed period. That challenges the promise even though the other right went unused. The bracket identifies neither a particular day nor a four-day duration. The contract owner must resolve the exception. No decision authorizes shipment.

The separate device study uses a different two-day example. Even perfect identification of active users can miss an earlier unused right. An authorized custodian must verify the scope, sources and completeness of the history. The test does not measure any advantage over a reviewer with the same information.

[Mermaid](userights-en.mmd) · [Mobile SVG](userights-en-small.svg) · [Wide SVG](userights-en.svg)

**Basis** · [Review conditions](../../../research/commerce/record/service.md) · [Service and rights checks](../../../wse/commerce/service.py) · [Fictional cases](../../../wse/commerce/service_examples.py) · [Limits of device evidence](../../../research/commerce/device-bounds/README.md)
