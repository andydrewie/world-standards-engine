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

**NVIDIA and a separate timing test** · [When could H20 risk be tested?](#h20) · [Who benefits from this GPU?](#compute) · [What did three extra days buy?](#receipt) · [Who does what around NVIDIA?](#ecosystem)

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

## 10 · When could H20 risk be tested?

**Historical** · In 2025, a public request for H20 controls preceded NVIDIA’s reported licensing notice by 69 days. On 15 April NVIDIA estimated up to about $5.5 billion of charges. On 28 May it reported a $4,538 million Q1 charge. Any savings from earlier review remain unknown.

<picture>
  <source media="(max-width: 760px)" srcset="h20-en-small.svg">
  <img width="100%" src="h20-en.svg" alt="In 2025, a public request for H20 controls preceded NVIDIA’s reported licensing notice by 69 days. On 15 April NVIDIA estimated up to about $5.5 billion of charges. On 28 May it reported a $4,538 million Q1 charge. Any savings from earlier review remain unknown.">
</picture>

On 30 January a House committee published a letter from two of its leaders asking the National Security Advisor to consider H20 controls (CT-037). The request changed no law. The 15 April filing dates NVIDIA’s notice to 9 April and the indefinite-duration update to 14 April (B25). The requirement covered specified items and destinations, including a headquarters or ultimate-parent test. The Q1 reconciliation gives the later charge (C126). Dollars are U.S. dollars. The 69 days measure time between events. Contract deadlines, usable alternatives and any benefit from earlier review remain unknown.

[Mermaid](h20-en.mmd) · [Mobile SVG](h20-en-small.svg) · [Wide SVG](h20-en.svg)

**Basis** · [Dated controls evidence](../../../research/commerce/nv-controls/ecosystem.json) · [Amounts and dates](../../../research/commerce/nvidia/timeline.json) · [Financial chronology](../../../research/commerce/nvidia/README.md)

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

## 12 · What did three extra days buy?

**Experimental** · In a fictional June 2025 order, the network reveals a recipient conflict on 4 June and bilateral access on 7 June. Both precede the 8 June deadline to request an amendment. The local file arrives on 9 June. The worksheet and WSE agree on identical inputs.

<picture>
  <source media="(max-width: 760px)" srcset="receipt-en-small.svg">
  <img width="100%" src="receipt-en.svg" alt="In a fictional June 2025 order, the network reveals a recipient conflict on 4 June and bilateral access on 7 June. Both precede the 8 June deadline to request an amendment. The local file arrives on 9 June. The worksheet and WSE agree on identical inputs.">
</picture>

In the receipt test, each of three private channels makes the same disputed record available to the exporter on a different date. Earlier access advances the recommendation. If the local file also arrives on 4 June, the timing difference disappears. Across the wider experiment, the worksheet and WSE agreed on all 4,152 matched views using the same admission filter. A recommendation cannot amend the contract.

[Mermaid](receipt-en.mmd) · [Mobile SVG](receipt-en-small.svg) · [Wide SVG](receipt-en.svg)

**Basis** · [Experiment](../../../research/commerce/experiments/README.md) · [Daily decisions](../../../research/commerce/experiments/observations.json) · [scenarios.py](../../../wse/commerce/scenarios.py)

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
