# World Standards Engine

**The buyer is the same. A different company will use the chips. Can we still ship?** In this fictional order, the classification and custody records still apply. The previous review cannot establish whether the license covers the new user.

World Standards Engine (WSE) is a **rules-based decision model** for people and AI agents. It checks a proposal against the requirements and dated evidence you supply. The brief and JSON show what changed, what blocks the decision and who should follow up. People retain authority to commit money or start work.

[**Run a transaction review locally**](docs/COMMERCE.md) · [NVIDIA case study](research/commerce/NVIDIA.md) · [Review the evidence](research/commerce/README.md) · [繁體中文](README.zh-Hant.md)

[▶ Before You Say Yes · 59.4 s](https://andydrewie.github.io/world-standards-engine/before/twin-pinions.html) · [Landscape MP4](https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/landscape-en.mp4) · [Portrait MP4](https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/portrait-en.mp4) · [Film notes](media/sign/README.md)

<a href="https://andydrewie.github.io/world-standards-engine/before/twin-pinions.html">
  <picture>
    <source media="(max-width: 560px) and (orientation: portrait) and (pointer: coarse) and (hover: none)" srcset="media/before/posters/portrait.jpg">
    <img width="100%" src="media/before/posters/landscape.jpg" alt="Play Before You Say Yes. Opens in portrait on upright phones and landscape on desktop.">
  </picture>
</a>

**Can a lower price close a compliance gap?** In the film, the upper cost estimate falls by NT$50 million. The buyer’s approval still covers revision B. The factory plans to use C. The team needs consent for C and evidence of a water-test extension. The final signature approves the budget. Starting work and releasing funds need separate authority.

## Where WSE fits

A person or AI agent proposes an action. Reviewers supply the requirements, dated evidence and the organization’s goals and limits. WSE reports what the evidence supported at the cutoff and what to do now. An authorized person decides whether to proceed. Any approved work takes place outside WSE. When terms or evidence change, submit the proposal for a fresh review.

<picture>
  <source media="(max-width: 720px)" srcset="docs/atlas/architecture-en-small.svg">
  <img width="100%" src="docs/atlas/architecture-en.svg" alt="A person or AI agent submits a proposal. WSE checks requirements, evidence and institutional intent, then returns dated findings and a next step. An authorized person decides. Execution is separate. Changes can reopen review.">
</picture>

[**WSE Visual Atlas**](docs/atlas/README.md) · [Semiconductors and financing](docs/atlas/commerce/README.md) · [Four dimensions of WSE](docs/atlas/README.md#philosophy)

<a name="which-requirements-apply"></a>

## Which standards could change the decision?

A test report answers a technical question. A contract can require separate consent. A law may apply only to a particular market. **Start with the decision, then check which requirements govern it.**

| Decision | Sources to examine |
| --- | --- |
| What [must this decision achieve](docs/standards/tasks.md#task-intent)? | [ISO 37000](docs/standards/corporate-governance.md#wse-iso-37000), ISO 31000, delegated authority |
| Can we [transfer these accelerators](research/commerce/regimes/README.md)? | U.S. EAR, license terms, [controls on each leg](research/commerce/regimes/jurisdictions.md) |
| Who can claim the [same invoice proceeds](research/commerce/record/reconciliation.md)? | [Assignment, priority and bank obligations](research/commerce/finance/instruments.md), payment history |
| Do [two suppliers](docs/standards/tasks.md#task-dependencies) share one point of failure? | [NIST SP 1326](docs/standards/software-hardware-supply-chain.md#wse-nist-sp-1326), ISO/IEC 27036, ISO 22301 |
| Can we [accept this hardware](docs/standards/tasks.md#task-hardware)? | [NIST SP 1800-34](docs/standards/software-hardware-supply-chain.md#wse-nist-sp-1800-34), TCG, IPC-1782, GS1 EPCIS |
| Can we pay an [overseas supplier](docs/standards/tasks.md#task-counterparty) who changed the payee? | FATF ownership guidance, [trade controls](docs/standards/tasks.md#task-trade), [payment permissions](docs/standards/tasks.md#task-payments) |
| Can we [prepay this supplier](docs/standards/tasks.md#task-advance)? | [Credit and recovery](docs/standards/tasks.md#task-credit), [conduct](docs/standards/tasks.md#task-conduct), [key third parties](docs/standards/tasks.md#task-outsourcing) |
| Can we [change a material](docs/standards/tasks.md#task-material)? | [Apple’s materials specification](research/chain/product.md), [ISO 9001](docs/standards/product-safety-quality.md), buyer terms |
| Can we [rely on a certificate](docs/standards/tasks.md#task-certificate)? | [ISO/IEC 27001](docs/standards/cybersecurity-ot.md#wse-digital-iso-iec-27001), [certificate scope](docs/standards/cybersecurity-ot.md#wse-iaf-certsearch-scope), [UKAS](docs/standards/cybersecurity-ot.md#wse-uk-ukas-certcheck) |
| Can an [AI agent access data](docs/standards/tasks.md#task-agent)? | [GDPR](docs/standards/privacy-data.md#wse-eu-gdpr), [EU AI Act](docs/standards/ai-systems.md#wse-eu-ai-act), [NIST AI RMF](docs/standards/ai-systems.md#wse-digital-nist-ai-rmf), [ISO/IEC 42001](docs/standards/ai-systems.md#wse-iso-iec-42001-2023) |
| What do we [report](docs/standards/tasks.md#task-reporting)? | [GRI](docs/standards/corporate-governance.md#wse-gri-2), [IFRS S1](docs/standards/sustainability-environment.md#wse-ifrs-s1) and [S2](docs/standards/sustainability-environment.md#wse-ifrs-s2), [ESRS](docs/standards/sustainability-environment.md#wse-eu-esrs-2), [IASB standards](docs/standards/financial-accounting.md) |
| Can we [ship this software](docs/standards/tasks.md#task-software)? | [NIST CSF 2.0](docs/standards/cybersecurity-ot.md#wse-digital-nist-csf), [SBOM](docs/standards/software-hardware-supply-chain.md#wse-digital-ntia-sbom), [SLSA](docs/standards/software-hardware-supply-chain.md#wse-digital-slsa-provenance) |
| What must [UK bidders](docs/standards/tasks.md#task-tender) check? | [Procurement terms](docs/standards/contracts-ip-competition.md#wse-uk-procurement-73), [tender security](docs/standards/cybersecurity-ot.md#wse-uk-ppn-014) |
| Can we [trace EU imports](docs/standards/tasks.md#task-minerals)? | [Conflict minerals](docs/standards/materials-circularity.md#wse-eu-conflict-minerals), supplier records |
| Can a major customer leave after an [acquisition](docs/standards/tasks.md#task-acquisition)? | [Change-of-control clause, sales ledger, replacement orders](docs/ACQUISITION-DILIGENCE.md) |
| Can a [high-yield issuer](docs/standards/tasks.md#task-high-yield) meet its payments? | [Indenture, debt schedule, committed facilities](docs/HIGH-YIELD.md) |

[**Trace the original twelve checks.**](https://andydrewie.github.io/world-standards-engine/advance/) Changing the payee reopens seven. Increasing the advance also reopens the checks on financial capacity and exposure. [Inspect the policy](docs/standards/advance.md) · [Input](cases/route/advance.json) → [Result](runs/route/advance.json)

**Does the evidence cover this decision?** Try three fictional reviews. Change the date to see how a refusal, a correction or a withdrawal changes the next step.

- **Quality** · [Does the certificate cover the lot we will install?](https://andydrewie.github.io/world-standards-engine/match/?case=lot)
- **Data use** · [Can a support vendor train a model on customer tickets?](https://andydrewie.github.io/world-standards-engine/match/?case=purpose)
- **Treasury** · [Can the subsidiary draw NT$8 million by 21 December?](https://andydrewie.github.io/world-standards-engine/match/?case=pool)

[Review the policy and records](docs/MATCH.md) · [Two suppliers, one foundry](docs/standards/intent.md) · [Cross-border payment checks](docs/standards/cross-border.md)

[20 hypothetical cases](docs/standards/sectors.md) · [Fab tools](docs/standards/tasks.md#task-factory) · [Process safety](docs/standards/tasks.md#task-process) · [Shipping](docs/standards/tasks.md#task-maritime) · [Aviation](docs/standards/tasks.md#task-aviation) · [Telecom](docs/standards/tasks.md#task-telecom) · [Banking](docs/standards/tasks.md#task-banking) · [Food safety](docs/standards/tasks.md#task-food)

<!-- atlas-count -->
**957 entries** across standards, laws, buyer terms, guidance and 21 WSE templates. **344** have **744 evidence questions**. The other **613** are for source lookup. The [decision rule registry](COVERAGE.md) is counted separately.
<!-- /atlas-count -->

[**Browse all 17 domains**](docs/standards/README.md) · [Search sources](https://andydrewie.github.io/world-standards-engine/standards/) · [Build a review](docs/standards/usage.md) · [Source records](catalog/atlas/) · [Research limits](research/atlas/README.md)

<details>
<summary>Explore 12 decisions across finance, supply chains, UK and EU rules, cybersecurity and more</summary>

**A valid certificate can cover the wrong factory.** Check the named entity, location and service before relying on the certificate. A software build needs its own evidence. [Run the supplier review](docs/standards/supplier.md) or [compare a withdrawn approval across reporting, privacy and production](docs/standards/usage.md).

| Decision | Sources to examine |
| --- | --- |
| What belongs in this report? | [GRI](docs/standards/corporate-governance.md#wse-gri-2), [ISSB IFRS S1](docs/standards/sustainability-environment.md#wse-ifrs-s1) and [S2](docs/standards/sustainability-environment.md#wse-ifrs-s2), [CSRD](docs/standards/sustainability-environment.md#wse-eu-csrd), [ESRS](docs/standards/sustainability-environment.md#wse-eu-esrs-2), [GHG Protocol](docs/standards/sustainability-environment.md#wse-ghg-corporate) |
| Can we recognize the asset or revenue? | IASB [IAS 16](docs/standards/financial-accounting.md#wse-ias-16) for equipment and [IFRS 15](docs/standards/financial-accounting.md#wse-ifrs-15) for revenue, [ISA, PCAOB and IESBA](docs/standards/assurance-ethics.md), [tax and XBRL reporting](docs/standards/tax-regulatory-reporting.md) |
| What must a listed company disclose? | [US GAAP](docs/standards/financial-accounting.md#wse-us-asc-606), [SEC Regulation S-K](docs/standards/cybersecurity-ot.md#wse-sec-sk-106), [SOX §404](docs/standards/assurance-ethics.md#wse-sox-404), [TWSE](docs/standards/sustainability-environment.md#wse-market-twse) and [local adoption](COVERAGE.md#verification-and-open-boundaries) |
| Who can approve the investment? | [Governance, COSO and anti-bribery controls](docs/standards/corporate-governance.md), [Basel, FATF and payments](docs/standards/payments-financial-crime.md) |
| What did the security auditor actually cover? | [ISO/IEC 27001](docs/standards/cybersecurity-ot.md#wse-digital-iso-iec-27001), [certificate scope](docs/standards/cybersecurity-ot.md#wse-iaf-certsearch-scope), [UKAS CertCheck](docs/standards/cybersecurity-ot.md#wse-uk-ukas-certcheck), [Cyber Essentials Plus](docs/standards/cybersecurity-ot.md#wse-uk-cyber-essentials-plus) and [SOC 2 reports](docs/standards/assurance-ethics.md#wse-soc-2-examination) |
| Is this the build we reviewed? | [NIST SP 800-53](docs/standards/cybersecurity-ot.md#wse-digital-nist-800-53), [CSF 2.0](docs/standards/cybersecurity-ot.md#wse-digital-nist-csf), [SBOM](docs/standards/software-hardware-supply-chain.md#wse-digital-ntia-sbom) and [SLSA provenance](docs/standards/software-hardware-supply-chain.md#wse-digital-slsa-provenance) |
| Can we share data with this provider? | [GDPR](docs/standards/privacy-data.md#wse-eu-gdpr), [UK transfer rules](docs/standards/privacy-data.md#wse-uk-gdpr-44a), [EU AI Act](docs/standards/ai-systems.md#wse-eu-ai-act) and [NIST AI RMF](docs/standards/ai-systems.md#wse-digital-nist-ai-rmf) |
| Which EU duties reach our suppliers? | [NIS2](docs/standards/cybersecurity-ot.md#wse-eu-nis2), [DORA](docs/standards/cybersecurity-ot.md#wse-eu-dora), [CSDDD](docs/standards/labor-human-rights.md#wse-eu-csddd), [deforestation](docs/standards/trade-export-sanctions.md#wse-eu-eudr) and [conflict minerals](docs/standards/materials-circularity.md#wse-eu-conflict-minerals) |
| What should a UK procurement team verify? | [Tender security](docs/standards/cybersecurity-ot.md#wse-uk-ppn-014), [subcontract payments](docs/standards/contracts-ip-competition.md#wse-uk-procurement-73), [modern slavery statements](docs/standards/labor-human-rights.md#wse-uk-modern-slavery), [bribery prevention](docs/standards/corporate-governance.md#wse-uk-bribery-act) and [directors’ duties](docs/standards/corporate-governance.md#wse-uk-ca-172) |
| Can this supplier or build change? | [Apple and materials restrictions](docs/standards/materials-circularity.md), [TSMC, software provenance and CRA](docs/standards/software-hardware-supply-chain.md), [ISO 9001 and automotive quality](docs/standards/product-safety-quality.md) |
| Can this line start and ship? | [SEMI and facility conditions](docs/standards/facilities-local-operations.md), [RBA and labor rights](docs/standards/labor-human-rights.md), [customs, export controls and CBAM](docs/standards/trade-export-sanctions.md), [container mass](docs/standards/trade-export-sanctions.md#wse-imo-solas-vgm) |
| What survives a change of plan? | [Contracts, IP and competition](docs/standards/contracts-ip-competition.md), [operational resilience](docs/standards/continuity-commercial-viability.md), [internal policies and business priorities](docs/standards/templates.md) |

Reviewers decide which editions and terms apply. WSE checks their dated records for scope, conflicts and withdrawals. A preference for a lower price cannot supply missing buyer consent. A reference-only entry leaves an open question.

</details>

<details>
<summary>See existing workflows with their own decision rules</summary>

Reviewers select the policy and confirm which edition, jurisdiction and terms apply. [Lean 4](engine/README.md) evaluates the modeled rules. [XBRL](adapters/company_ixbrl/README.md) keeps reported facts tied to the right entity, period and unit. [Coverage](COVERAGE.md) lists the checks and limits of each workflow.

| Source and edition | What WSE checks |
| --- | --- |
| NIST [SP 800-53 Rev. 5 and CSF 2.0](cases/decision/policy.json) | Match isolation tests and integrity evidence to the proposed equipment and software build. [Compare the source controls](wse/standards.py). |
| Apple [Regulated Substances Specification 069-0135-N](research/chain/product.md) | Check whether qualification and buyer consent cover the proposed material change under the [order policy](cases/chain/policy.json). |
| Apple [Supplier Code and Standards v5, GHG §6](research/decision/apple/requirements.md) | Compare eligible renewable electricity with global manufacturing demand for Apple products over the same period. [Buyer policy](cases/decision/buyer.json). |
| [ISO 14064-1:2018 and 14064-3:2019](docs/SCOPE.md#exactly-what-is-assessed) | Compare each verification opinion with the Scope 1 claim, including entity, period, sites, amount, inventory criteria and procedure. [Technical fit and reliance](research/scope/interface.md) are separate findings. |
| Taiwan FSC [asset acquisition rules, 24 July 2025](cases/investigations/corporate-governance-tw-related-party/README.md) | Identify appraisal, approval and disclosure prerequisites for selected related-party purchases of real estate or equipment by a Taiwanese public company. |

</details>

## What could an exporter have known in time?

[An analyst raised H20 risk in December 2024](research/commerce/precursor/README.md). On 30 January 2025 two U.S. House members [published a request](research/commerce/nv-controls/README.md) to consider controls on H20. NVIDIA later reported receiving a licensing notice on 9 April. That gave reviewers a **69-day window to ask which orders were still reversible**. A [later proxy](research/commerce/option-falsification/README.md) shows NVIDIA had already planned for additional H20 controls in March, in its compensation policy. We found no matched procurement remedy or defensible estimate of avoidable loss.

<picture>
  <source media="(max-width: 760px)" srcset="docs/atlas/commerce/ecosystem-en-small.svg">
  <img width="100%" src="docs/atlas/commerce/ecosystem-en.svg" alt="Public records identify suppliers, system makers, distributors, compute providers and financing roles. Each connection to one lot, user or loan still needs evidence.">
</picture>

[Inspect the sources behind the map](docs/atlas/commerce/README.md#ecosystem) · [Reconstruct the timeline](research/commerce/replay/README.md) · [Full investigation](research/commerce/NVIDIA.md) · [Read the case against WSE](research/commerce/nv-critique/AFTER.md) · [Who appears in the original lists?](research/commerce/mentions/mentions.md)

**Try the end-user change.** The fictional order for 800 accelerators is separate from the historical study. [Build the commerce evaluator](docs/COMMERCE.md#set-up-the-local-evaluator), then run these commands.

~~~sh
python -m wse.commerce pair changed-user --brief en
python -m wse.commerce pair changed-user > change.json
~~~

The comparison retains 17 supported findings and rechecks 19. Of those, 18 still need evidence. Follow `end-user` to the reviewer and examine the license scope. The handoff changes from `human-review` to `seek-evidence`. Neither permits shipment.

[Original input](cases/commerce/export.json) → [Revised input](cases/commerce/evidence/changed-user.request.json) · [Before and after JSON](cases/commerce/evidence/change.json) · [Exchange format](docs/COMMERCE-PROTOCOL.md) · [Independent JSON reader](research/commerce/consumer/README.md) · [Two missed referrals](research/commerce/challenge-current/README.md)

**Why compare two files?** A [second request for $35,000](research/commerce/extensions/README.md) fits the cash limit. Its genuine invoice predates a payment. Yesterday’s ledger leaves **$34,999.99**. Each request reaches human review alone. `python -m wse.commerce pair older-invoice --brief en` stops the revised proposal and identifies the difference.

**What does a correct total hide?** The two teams’ schedules agree on $10,000. One movement is $1 high and the other $1 low. Compare `python -m wse.commerce values offset --brief en` with `values matched`. The [independent assessment](research/commerce/basis-test/assessment.md) separates shipment evidence, a $10,420 invoice and a $10,250 port value. A source-aware worksheet also caught the error.

### When two correct reviews disagree

| Question | What the second check reveals |
| --- | --- |
| Can we accept both orders? | `queue shared` compares two arrival orders. Each request fits on its own. Together they exceed the available quantity by one unit. An [ordered worksheet](research/commerce/desk-race/) did just as well. |
| Can we borrow the maximum? | `borrowing partial` supports up to $900,000 on cost. The [ordinary minimum](research/commerce/minimum-test/) is $1 million. The agent declined the smaller request. No ordinary amount fits. |
| Do we still have time? | `wire minute-after --at 12:01` leaves 59 minutes to a deadline. The [13:10 update](docs/atlas/commerce/README.md#wiretime) reveals the assumed wire went out at noon. |

Add `python -m wse.commerce` before a command and `--brief en` after it. Each exercise uses a separate fictional record. [Findings and limits](research/commerce/ASSESSMENT.md) · [Reproduce the checks](research/commerce/VERIFY.md)

## Can the buyer advance the money?

**The supplier wants us to pay its affiliate. How much of yesterday’s review can we reuse?** The records still support five of twelve checks in this fictional order. The earlier call confirmed the supplier’s account. Treasury needs to verify the affiliate’s account.

**Hold the USD 50,000 advance.** With USD 60,000 outstanding, the fictional buyer would exceed its limit by USD 10,000. Reducing the advance to USD 40,000 brings the total back to the limit. Counsel still needs to establish whether paying the affiliate would settle the debt.

[Compare three alternatives](https://andydrewie.github.io/world-standards-engine/treasury/) or see what happens when the account confirmation is withdrawn. Each scenario shows who follows up and why. The public site uses saved records only. Download the request and result as separate JSON files.

<picture>
  <source media="(max-width: 720px)" srcset="docs/media/treasury-flow/review-en-small-print.svg">
  <img width="100%" src="docs/media/treasury-flow/review-en-print.svg" alt="WSE checks the proposed payment against requirements, buyer limits and dated evidence. The brief separates past findings from the current handoff. Reassess a stale file. Hold an over-limit advance. Only authorized people decide.">
</picture>

[Read the flow](docs/TREASURY-FLOW.md#english) · [Try the local review](docs/TREASURY.md) · [Inspect coverage](docs/TREASURY-AUDIT.md) · [Mermaid source](docs/media/treasury-flow/review-en.mmd)

<details>
<summary>General decision flow and Mermaid source</summary>

<picture>
  <source media="(max-width: 720px)" srcset="docs/media/decision-flow/review-en-small-print.svg">
  <img width="100%" src="docs/media/decision-flow/review-en-print.svg" alt="People or AI agents propose an action. Reviewers supply the rules and evidence. WSE returns findings and gaps in a brief and JSON. An authorized person decides. Another system acts only with authorization. New facts can reopen review.">
</picture>

[Mermaid source](docs/media/decision-flow/review-en.mmd)

</details>

People decide which requirements apply and who may act. A new record can prompt a fresh review. In the [worked example](docs/DECISION-RECORD.md), changing the buyer’s reply changes the next step while the fiber calculation still holds.

[Inspect the full input](runs/chain/change.json) → [Read the JSON brief](runs/chain/brief.json) · [Set a mandate](docs/standards/intent.md) · [Local decision routing](docs/ROUTE.md) · [Authority and future controls](docs/DECISION-ROUTING.md)

## Why the buyer has a say

In this **fictional order**, the factory buys from one company and supplies another. It wants to replace packaging adhesive A1 with A2. The new adhesive passed testing. The order also requires the buyer’s written consent.

<picture>
  <source media="(max-width: 720px)" srcset="docs/media/decision-path/flow-en-small-print.svg">
  <img width="100%" src="docs/media/decision-path/flow-en-print.svg" alt="Goods and records travel from mine to refiner, factory, carrier and buyer. Buyer requirements can flow upstream by contract. Does the original consent cover A2?">
</picture>

## From proposal to decision brief

**15 of 16 checks pass in two cases. The next step is different.** An approval for A1 leaves a question open. An explicit refusal of A2 stops the switch.

[Change the buyer’s reply](https://andydrewie.github.io/world-standards-engine/?example=refused#executive) · [Order and evidence](runs/chain/change.json) → [Structured result](runs/chain/brief.json)

<picture>
  <source media="(max-width: 720px)" srcset="docs/media/decision-io/flow-en-small-print.svg">
  <img width="100%" src="docs/media/decision-io/flow-en-print.svg" alt="A1 approval only leaves A2 open. Seek evidence. A refusal means no. Hold the change. Written consent means yes to human review. None of these answers authorizes execution.">
</picture>

**On a phone?** [Copy a dated handoff or a blank checklist](https://andydrewie.github.io/world-standards-engine/?example=refused#executive). Find the original buyer reply in the approved order file first. Only ask again if the record is missing or cannot be verified.

**Is the work worth it?** [Rehearse a buyer refusal](https://andydrewie.github.io/world-standards-engine/trial/) with purchasing. Compare the time to enter, check and correct one fictional order against your current checklist. [How to interpret the comparison](docs/TRIAL.md)

**One [decision brief](docs/EXECUTIVE.md#read-one-decision-at-four-levels), four ways to use it**

- **Executive** · Hold the switch to A2. Use A1 only within its approved scope. A revised proposal needs fresh consent.
- **Finance** · The [cost comparison](runs/chain/brief.json) covers transport only. It cannot establish the margin on the order.
- **Audit** · The [packaging calculation](research/chain/product.md) excludes adhesive weight. The buyer’s change clause can still cover the adhesive. Check §6.1 and the signed order.
- **AI agent** · Read `changes.revised` and route `consent` to the account lead. The [brief](runs/chain/brief.json) grants no permission to execute or publish.

<details>
<summary>See the agent response for a refusal · selected JSON fields</summary>

<!-- brief-excerpt -->
~~~json
{
  "answer": "no",
  "handoff": "hold-proposal",
  "primary": "consent",
  "owner": ["Account lead", "客戶主管"],
  "permissions": {
    "execute": false,
    "publish": false
  },
  "changes": {
    "revised": ["consent"]
  }
}
~~~
<!-- /brief-excerpt -->

</details>

**Use your own order.** [Run locally](#run-the-engine) with `./scripts/review --decision`. In the [order workspace](http://127.0.0.1:8765/chain.html), choose **Order details → New review**. Enter the parties, site, current and proposed materials, and applicable terms. Record each dated finding with its source. The public examples use prepared results.

## What happens beyond the factory?

Follow one phone from extraction to recovery. A batch certificate identifies a material lot. It cannot tell you whether a buyer approved a process change, or which carrier delivered the goods. Each handoff needs its own evidence.

<picture>
  <source media="(max-width: 720px)" srcset="docs/media/chain/route-en-small-print.svg">
  <img width="100%" src="docs/media/chain/route-en-print.svg" alt="Illustrative cycle from materials through refining, components, assembly, freight, retail, use and recovery. Recovered material can return as input.">
</picture>

[Explore the stages](research/chain/README.md) · [Download the interactive map](runs/chain/phone.html?raw=true) · [Review the evidence](research/chain/product.md)

### One report, three different questions

**Proposed evidence exchange.** A supplier could give each recipient access to the relevant parts of one test report. Each recipient would check it against a different claim.

<picture>
  <source media="(max-width: 720px)" srcset="docs/media/decision-flow/report-en-small-print.svg">
  <img width="100%" src="docs/media/decision-flow/report-en-print.svg" alt="Proposed exchange. A supplier shares permitted fields of a test report. The factory checks the lot, the buyer checks the revision and the auditor checks the period.">
</picture>

[Mermaid source](docs/media/decision-flow/report-en.mmd)

If the supplier corrects the lot number, the factory needs to check the match again. The correction alone says nothing about buyer consent. WSE already supports a [local review of certificate scope](docs/standards/supplier.md). Cross-company sharing is a design proposal.

## What people decide

**Could a lower price make this a better deal?** Yes, among plans that meet the conditions. A discount cannot replace the buyer’s signature.

An agent can prepare the alternatives for a board vote. Directors decide which trade-offs to accept and whether to commit capital. In the film, [the signature approves a budget](media/sign/README.md#five-reviews). Starting work needs separate approval.

**[Pay the deposit or run a pilot?](https://andydrewie.github.io/world-standards-engine/capacity/)** A signed order still leaves the factory NT$4m short of its cash reserve. Compare three alternatives across four dates. Change the priority given to capacity and see which choices remain open under the [board’s policy](docs/CAPACITY.md).

**Due diligence before a purchase.** Can the biggest customer walk away after a takeover? Has the bank confirmed the bond issuer’s credit line? Change the review date to see which assumption needs another look.

[**Eight capital decisions**](docs/CAPITAL.md) · [Try an acquisition](https://andydrewie.github.io/world-standards-engine/diligence/?case=acquisition) · [Review a high-yield bond](https://andydrewie.github.io/world-standards-engine/diligence/?case=bond) · [Diligence CLI and JSON](docs/DILIGENCE.md)

<details>
<summary>Two other decisions · a late correction and a community grant</summary>

- The supplier issued a correction at 09:42. It reached the secretary at 10:07. [Which records existed before the 10:00 meeting?](https://andydrewie.github.io/world-standards-engine/receipt/) Compare the [two time windows](docs/RECEIPT.md).
- A book cart aims to serve 40 families. The venue has yet to be confirmed in the file. [Can it go on the shortlist?](https://andydrewie.github.io/world-standards-engine/community/) See how a [sponsor’s conditions](docs/COMMUNITY.md) govern review. The panel shortlists and the board awards the grant.

Both examples are fictional. They run separately from the eight decision API workflows.

</details>

## Run the engine

For the chip order, follow the [commerce setup](docs/COMMERCE.md#set-up-the-local-evaluator). The commands below start the original decision tools. Both use the same repository. The [research assessment](research/commerce/ACCEPTANCE.md) explains why four cases still fail the original criteria.

Install Git, Bash, Python 3.12 and [Elan](https://lean-lang.org/install/). This downloads the history of `main` for replay and skips the separate website branch. The first run installs pinned dependencies in a virtual environment, builds the Lean executables and prints the interface as JSON.

~~~sh
git clone --single-branch --branch main --no-tags \
  https://github.com/andydrewie/world-standards-engine.git
cd world-standards-engine
./scripts/review --brief --describe
~~~

**Start the local workspace** with `./scripts/review --decision`. Save before leaving. Files are unencrypted.

- [Edit the supplier advance](http://127.0.0.1:8765/treasury/) using fictional data only. Change the amount or payee and rerun the checks. [Recheck the saved result](http://127.0.0.1:8765/treasury/receive.html) against a separate dated register statement.
- [Choose another decision](http://127.0.0.1:8765/reviews/) to enter a proposal, record dated findings with source references and compare revisions.

**Check the current NIST release** against the [pinned controls](research/decision/control-pins.json). This downloads public catalogs. Review packets stay local. A later release can yield a different result.

~~~sh
.venv/bin/python -m wse.standards --latest
~~~

The catalog command exits with code 1 when a changed or unavailable catalog requires review. Inspect `reviewChecks` in the JSON.

## CLI and JSON

[Commerce commands and protocol](docs/COMMERCE.md) · [Two linked loans and an independent bank deadline](research/commerce/record/facility.md) · [Reproduce the tests](research/commerce/VERIFY.md)

### Supplier advance with buyer controls

The separate `--treasury` command adds [five counterparty checks](docs/TREASURY-PARTY.md) and [seven capital checks](docs/TREASURY-CAPITAL.md) to the original advance review. Replay the [fictional request](cases/treasury/limit.json) and verify the saved result on the same build.

~~~sh
out=$(mktemp -d)
./scripts/review --treasury cases/treasury/limit.json > "$out/result.json"
./scripts/review --treasury cases/treasury/limit.json --verify "$out/result.json"
~~~

In the [full result](runs/treasury/limit.json), `status` records the finding at the cutoff. The top-level `handoff` gives the current instruction. Here it is `hold-proposal` because of `gross-limit`. A successful replay confirms reproducibility. It cannot establish that the file is current or authorize payment.

[JSON Schema](docs/treasury-v1.json) · [Recheck the file on two dates](runs/treasury/README.md) · [Tests and limits](research/treasury/README.md)

**What did the experiment find?** Keeping the payment facts fixed, stricter board limits changed the next step in four of six cases. They added reasons to hold in all six. [Compare the two mandates](docs/atlas/README.md#mandates) · [Reproduce the findings and first failures](research/treasury/publication.md)

### Decision API

**One [local interface](docs/ROUTE.md) accepts eight workflows.** Replay the [original supplier advance review](cases/route/advance.json) without the additional buyer checks. The CLI and same-origin loopback endpoint return the same [dated result](runs/route/advance.json).

~~~sh
./scripts/review --route cases/route/advance.json > result.json
~~~

Read the outer `handoff` first. Here it says `hold-proposal` because of `gross-limit`. Replaying 14 December with newer records gives `reassess`, even though the original instruction was ready for human review. No result authorizes a payment. [Field definitions and errors](docs/decision-route-v1.json) · [Test a retry, stale input and a late response](docs/REPLAY-CONTRACT.md)

Inspect the [JSON field guide](docs/decision-brief-v1.json) before installing. It mirrors `--brief --describe`. Replay the [supply order test fixture](runs/chain/change.json) or substitute a saved order.

~~~sh
./scripts/review --brief supply - < runs/chain/change.json > brief.json
~~~

The [integration contract](docs/EXECUTIVE.md#integration-contract) covers supply orders, buyer claims, equipment, design inputs and trial extensions. The default output is one bilingual `decision-brief/1` object. **Exit code 0 means the evaluation ran successfully.** Read `handoff` before routing work.

- `seek-evidence` identifies unresolved questions. `hold-proposal` indicates an adverse finding.
- `reassess` means the packet contains later records outside the cutoff. `human-review` means the proposal is ready for a person to review. The CLI takes no external action.
- `tasks` lists owners and evidence requests. `changes` distinguishes newly supported checks from those removed from scope. [Keep the native packet](docs/DECISION_HISTORY.md) for replay.

### When a source changes

NIST’s OSCAL releases [v1.5.0](research/decision/prior-catalog.json) and [v1.6.0](research/decision/catalog-check.json) contain identical wording for all three statements WSE tracks. The surrounding record for `ID.RA-09` changed. Compare `textSha256` and `controlSha256` in the two files.

Both catalog files changed, so WSE flags **isolation testing** and **build integrity** for [source review](docs/DECISION.md#has-the-equipment-standard-changed). Recovery testing comes from a separate WSE policy and stays outside this source review. A reviewer decides whether to revise the policy. Keep the original packet and matching source revision to reproduce an assessment.

## Evaluation and verification

- **XBRL.** [Arelle](adapters/company_ixbrl/README.md) processes selected Form 20-F filings with entity, period, unit, dimensions and accuracy. The [Scope 1 import](adapters/scope_xbrl/README.md) accepts a separate WSE xBRL-JSON profile. [CycloneDX 1.6](adapters/native/README.md) and reviewed documents retain their native evidence references.
- **Lean 4.** The [evaluator](engine/Wse/Semantics.lean) runs modeled rules. In the [evidence resolver](engine/Wse/BoardEvidence.lean), a [checked theorem](engine/Wse/BoardProofs.lean#L106-L115) shows that adding records first recorded after the cutoff preserves the earlier assessment. Run `python3 engine/check_board.py` after setup to audit the proof targets.
- **Python and human review.** [Python adapters](ARCHITECTURE.md) bind inputs, calculate costs and prepare the brief. People judge applicability, evidence quality and authority to act. Proofs cover the stated properties of the model. They cannot authenticate a document or authorize a commitment.

[Setup and verification](docs/REPOSITORY_SETUP.md) · [Source rights](docs/SOURCES.md) · [Status](STATUS.md) · [Charter](CHARTER.md) · [Contribute](AGENTS.md) · [Lean U.S. Law reference](docs/media/landing/README.md#the-anchor-is-lean-us-law)

Research software. No project-wide license has been selected.
