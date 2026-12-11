# Which change should a fab accept?

**Start with a supplier’s proposed change to a process chemical at a Taiwan fab.** Imagine procurement has found an available substitute just as the current supply is running low. Quality has approved the supplier. Can operations introduce this formulation on this line for this customer? What could the team keep running while it waits?

The answer can change even when the supplier stays the same. A new formulation can call for a different safety data sheet or another production trial. A trial on a modified tool can introduce a firmware question. A customer can accept one revision and decline another. Procurement still needs to know how long the qualified stock will last. These are **hypothetical** events. Neither reference company is alleged to have proposed this change.

## Why this decision

We compared the three entry points on recurring demand, consequences, evidence available to challenge a decision, and reuse across organizations. The judgment is about what to build first. Public data do not establish willingness to pay, losses avoided, or a return on investment.

| Entry point | Evidence of demand and consequences | What the decision settles and what it leaves open |
| --- | --- | --- |
| Qualify a supplier | TSMC reports 166 multi-source supply programs in its 2025 results. UMC describes concentrating purchases among qualified vendors and holding stock against customer forecasts. | An approved source can improve resilience. The approval may cover only a plant, product family or prior formulation. The purchase order and approved scope matter. |
| Accept equipment | TSMC reports 175 new tools evaluated and 136 cleared. It also describes an equipment cybersecurity certification program. UMC describes safety checks before equipment acceptance and use. | The operator needs commissioning records for the unit and installed build. An inventory can identify components. It cannot establish installed state, safe commissioning or certification on its own. |
| Introduce a material or process change | TSMC reports 212 chemicals evaluated and 141 cleared. UMC reports a substitution program with electrical, yield and reliability verification, and an 83.4% reduction in NMP use across its group’s eight-inch fabs in 2025 versus 2022. | This decision joins the source, the qualified process, the exact chemical and the customer’s permitted use. It also exposes when equipment acceptance must be revisited. Keeping the current process is a commercially different option with its own stock constraint. |

The third choice has the strongest combination of demonstrated repetition, an actual substitution program and dependencies shared with the other two decisions. TSMC separately reports 4,900 changes managed. The disclosure does not classify all of those as chemical changes, or identify each outstanding review as a rejection. UMC’s reduction concerns use of N-methyl-2-pyrrolidone (NMP) in a specified population. It supplies no rate of success or expected savings for a hypothetical alternative.

### Evidence for the comparison

* [TSMC FY2025 Form 20-F](https://www.sec.gov/Archives/edgar/data/1046179/000162828026025362/tsm-20251231.htm), Items 3 and 4, risk factors and *Raw Materials*. TSMC describes dependence on some sole sources, potential difficulty obtaining backup supplies, and selection for quality and reliable delivery.
* [UMC FY2025 Form 20-F](https://www.sec.gov/Archives/edgar/data/1033767/000119312526193757/d91630d20f.htm), Items 3.D and 4.B, manufacturing risks and *Raw Materials*. UMC connects off-specification materials to possible declines in output or yield, and describes sourcing and inventory policy.
* [TSMC 2025 sustainability report](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-c.pdf#page=173), pages 71, 173 and 223. See multi-source programs, change, chemical and tool reviews, and the SEMI E187 certification initiative. A description of the initiative supplies context. The adopted edition, applicable terms and scoped certificate would need separate evidence.
* [UMC 2025 sustainability report](https://www.umc.com/upload/media/07_Sustainability/72_Reports_and_Results/1_Corporate_Sustainability_Reports/CSR_Reports/CS_Reort_chinese_pdf/2025_CSR_report_chi/UMC-2025-CH-elink.pdf#page=95), printed pages 94 and 168 (PDF pages 95 and 169), for the NMP substitution program and the procurement and change controls.

We checked the filing and report hashes against the inherited [TSMC](../../cases/taiwan/companies/tsmc/company.json) and [UMC](../../cases/taiwan/companies/umc/company.json) records, and compared the cited passages in the Traditional Chinese and English reports. To repeat the check, use the [authorized acquisition procedure](../../cases/taiwan/companies/README.md#reproduce-the-acquisition) and inspect those pages in the matching files. The verifier checks publisher bytes and selected Inline XBRL assertions. The narrative comparison is a separate reading. These are issuer disclosures, with rights recorded per source. Actual contracts, site sign-offs and professional judgments remain separate inputs.

## What changes when one fact changes?

| New evidence | Reopen | Preserve unless independently affected |
| --- | --- | --- |
| The same supplier identifies a different formulation. | Match its declaration, safety data, trial and customer disposition to the new revision. | The supplier's legal identity and historical results for the previous formulation. |
| The installed controller differs from the one used for the trial. | Verify the installed build and ask quality whether the trial still covers it. | Chemical composition when material identity is unchanged. |
| A customer objects after a trial passed. | Check the contract, scope, date, written response and any binding exception for that customer's orders. | The technical result of the trial and unrelated customers’ records. |
| A confirmed delivery moves beyond stock exhaustion. | Recalculate the ability to continue, supply gap and scenario cost. | Mandatory safety, quality and customer findings. |

These are review questions. [Executable coverage](../../COVERAGE.md) identifies which determinations the software makes. A credible commercial comparison needs stock by qualified lot, consumption, replenishment dates, the cost of delay and the decision horizon. Consolidated annual sales from an issuer filing cannot price one day of downtime on a specific line.

## Where to look across the enterprise

Each row names a fact that can widen the decision. The [domain catalog](../../catalog/domains.json) identifies candidate authorities and formats. A candidate becomes a requirement only through an applicable instrument, contract or policy.

| Decision owner and domain | Trigger and evidence to request |
| --- | --- |
| Board · governance | Related supplier or exceptional spend. Check delegated authority, conflicts and the approval record. |
| Controller · financial accounting | Stock may be stranded. Obtain carrying value, recoverability evidence and the relevant reporting boundary. |
| Environment · sustainability | Changed waste, water or emissions. Compare like units, methods, production volumes and sites before claiming improvement. |
| Assurance · professional ethics | A buyer asks to rely on a reported reduction. Check opinion, criteria, population, independence and permitted reliance. |
| Tax · regulatory reporting | New invoicing party or import route. Establish entity, transaction character, tax jurisdiction and filing event. |
| Treasury · payments and financial crime | Vendor bank details changed. Authenticate the payee separately and review applicable screening obligations. |
| Engineering · cybersecurity and OT | A controller or remote service changes. Match the [native inventory](../../adapters/native/README.md) and assessment to the installed revision. |
| Privacy · data governance | Trial logs leave the site. Identify personal data, purposes, recipients, retention and transfer basis. |
| Operations · AI systems | A model starts approving inspection results. Identify its version, validation population, errors and human authority. |
| Procurement · hardware, software and suppliers | A subcontractor or plant changes. Obtain provenance, dependencies and the scope of supplier qualification. |
| Quality · product safety and market access | The approved process changes. Match the trial, specification and disposition to the intended use and destination. |
| Materials · chemicals and circularity | A formulation or reclaimed input changes. Obtain a revision-specific declaration, applicable substance list and exceptions. |
| Workplace safety · labor and human rights | New handling or exposure. Check hazard classification, communication, training and contractor coverage. |
| Logistics · trade, customs and sanctions | Origin, destination or end use changes. Recheck item classification, parties, restrictions and authorizations. |
| Counsel · contracts, IP and competition | A specification or source changes. Read the signed notice, approval, confidentiality and licensing terms. |
| Site management · facilities | A new unit changes site operations. Check location, permitted use, discharge route and local conditions. |
| Planning · continuity, insurance and viability | The original material may run out. Confirm stock, replacement lead time, insured events and recovery plan. |

## How far the reference network travels

The [network annex](../../cases/taiwan/network/network-v1.json) records each entity link, date and source. Reuse identity and evidence only where they match. Determine authority again for the receiving entity, activity and site.

| Context | Supported connection and boundary |
| --- | --- |
| Taiwan | Home issuers and entry market. Identify the actual employer, site and transaction separately. [T4](../../cases/taiwan/law/edition-verification-requirements.json) remains partial for reporting editions. |
| Japan | JASM and USJC manufacturing links. The [installation rules](../../cases/taiwan/network/README.md#japan-installation-package) address a scoped new installation. A formulation change alone does not establish that trigger. |
| South Korea | Sales and support links. A reporting policy plan leaves operative local duties open. |
| China | Manufacturing links. Establish local entity, plant and procedure before reusing evidence. |
| Vietnam | Treaty references in issuer filings. Site presence and treaty eligibility remain unverified. |
| Australia | Treaty references and an accounting comparison. Local operations and applicable reporting route remain open. |
| Singapore | UMC identifies Fab 12i. A separate local assessment would need site evidence and applicable rules. |
| United States | Both SEC filings supply evidence. Product, trade and domestic operational questions have separate triggers. |
| European Union | The Dresden project connects TSMC to Germany. Check national implementation, entity scope and product destination before applying a rule. |

To challenge this priority, compare real review volumes, elapsed time awaiting evidence, avoidable repeat tests, delivery impacts and incidents across the three decisions at the same sites and over the same period. A shortage of qualified equipment or an onboarding backlog could change the choice. Neither measure is established by the public sample.
