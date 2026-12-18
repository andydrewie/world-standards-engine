# Who owns the customer, who acts for it and whose property is involved?

[Decision contract](README.md) · [US export controls](us-controls.md) · [Bank instrument analysis](../finance/instruments.md#financial-crime-review) · [Authority register](sources.json)

An unlisted buyer may be covered through ownership. A customer below that threshold can still have a blocked representative, a problematic end use, an unexplained payment or a separate sectoral restriction. A discrepancy in a shipment can warrant investigation without proving a sanctions breach or money laundering. Resolve these questions separately.

## Identify the applicable instrument first

Use the [OFAC Sanctions List Service](https://ofac.treasury.gov/sanctions-list-service) (`ofacsl`) for current official records. Distinguish SDN blocking designations from non-SDN and other program-specific restrictions. The [OFAC match procedure](https://ofac.treasury.gov/faqs/5) (`ofac5`, updated 9 September 2026) supports documented adjudication of a potential match. Identify which list produced it, compare the kind of person and full identifiers, resolve inconsistencies, establish the actual restriction, document the evidence and follow applicable disposition and reporting rules. A name-only similarity, especially across transliterations, cannot establish identity.

The executable example uses a reviewed US property nexus modeled on [31 CFR part 594](https://www.ecfr.gov/on/2026-12-15/title-31/part-594), §§594.201(a), .315 and .412 (`ofac594`). Determine whose property or interest is involved, whether it is in or comes within the US or comes into the possession or control of US persons, and whether an applicable legal authorization exists. The program definition of a US person includes US citizens and permanent residents, entities organized under US law including foreign branches and persons in the US. Apply other definitions and exceptions where the program requires them. A payment's currency alone does not supply the transaction chain.

For this model a true direct trigger or covered ownership interest with the required nexus and a reviewed absence of authorization is adverse. An unverified authorization is open. A supported authorization is an independently verified permission for this exact transaction under **all applicable** blocking bases, including timing, conditions, parties and property. The code cannot read a general or specific license. It does not address sectoral directives, territorial prohibitions, services, blocking based on special program definitions, or secondary sanctions exposure. A negative nexus finding concerns this one modeled basis.

## How the ownership calculation works

Read the revised guidance (`ofacRG`, 13 August 2014) with [FAQ 399](https://ofac.treasury.gov/faqs/399) and [FAQ 401](https://ofac.treasury.gov/faqs/401). Aggregate interests of blocked persons, including across sanctions programs. An intermediary that is itself covered contributes **its own full interest** in its subsidiary. Multiplying percentages down a chain can miss covered entities. Adding every path can count the same equity twice.

The case structure is `ownership = {target, complete, blocked, stakes}`. Use local lowercase aliases only. The target must be `customer` and must not be its own blocked owner. A direct designation belongs in `ofacDirect`. Each stake records one distinct owner, one entity and an exact number of basis points (`bps`) from 1 through 10,000. A qualified reviewer must consolidate multiple holdings of the same interest, prove the denominator, resolve nominee and beneficial interests and reconcile dates. A complete file requires reviewed terminal owners, including those affirmatively outside the relevant blocking categories. Conflicting, overlapping or inadequately identified interests cannot support the negative case.

1. Start with the independently established blocked owners in `blocked`.
2. For each entity, total nonoverlapping immediate interests of the covered owners. Add entities meeting or exceeding 5,000 basis points. Repeat until no additional entity qualifies. Each round can only add entities. A finite valid graph therefore terminates.
3. A demonstrated lower bound of at least 5,000 suffices even if the remainder is unresolved. A negative result requires a reviewed complete, acyclic graph with every represented tier reconciled to 10,000. An unsupported cycle never establishes absence. Nonconforming stakes, duplicates and disconnected records are rejected. Wrong target or missing structure leaves the ownership question open.

The exercise is bounded at 512 interests and 512 independently blocked owner aliases. An unexplained cross-holding, a trust structure, disputed options, ambiguous classes or fractional basis points require substantive review outside the model. The program cannot establish legal or beneficial ownership from corporate forms and cannot infer independence of ostensibly separate owners.

| Test case, with other owners verified outside the modeled rule | Immediate covered interest at customer | Result of this ownership test |
|---|---:|---|
| Two independent blocked owners have 25% each | 50% | Covered |
| A blocked person has 50% of A, which has 50% of the customer | 50% | Covered |
| Two 50%-covered intermediaries each own 25% | 50% | Covered |
| A blocked person directly owns 10% and its 50%-covered intermediary owns 40% | 50% | Covered |
| One 50%-covered and one 25%-held intermediary each own 25% | 25% | Below threshold |
| A blocked person has 25% of each of two intermediaries, which each own half | 0% counted through covered intermediaries | Below threshold |
| Two blocked persons each own 50% of the same intermediary, which owns 40% | 40% counted once | Below threshold |
| Known 49.99% blocked, remainder unverified | At least 49.99% | Open |
| Known 50% blocked, remainder unverified | At least 50% | Covered |

The first six rows correspond to FAQ 399 and the five FAQ 401 examples. Tests supply explicit residual owners to distinguish a genuine negative from silence. Each result still requires a property, nexus and authorization decision.

**Control and representation are different questions.** [FAQ 398](https://ofac.treasury.gov/faqs/398) addresses control apart from ownership. Control alone does not automatically meet this general threshold. [FAQ 400](https://ofac.treasury.gov/faqs/400) illustrates how a blocked individual acting for a different entity can raise its own prohibition. Investigate who negotiates, signs, receives and benefits. A program may impose further definitions. WSE's control finding opens that investigation. It cannot determine a signatory's legality.

**Existing property has its own history.** [FAQ 402](https://ofac.treasury.gov/faqs/402) distinguishes a genuine qualifying later divestment affecting future dealings from property already properly blocked. A revised org chart is insufficient to release previously blocked property. Preserve the time of blocking, transaction history, competing interests, authorization and competent authority's direction. Never use a later below-threshold result to release a previous hold.

Under the reviewed 31 CFR §§501.601, .603 and .604 (`ofac501601`, `ofac501603`, `ofac501604`), initial blocking reports generally fall due within ten business days of blocking. Annual reports address property held on 30 June and are due 30 September. A reportable rejected transaction has its own ten-business-day deadline. Identify the required reporter, exceptions, subsequent transfer or unblocking duties and submission channel. The distinction between blocking and rejecting turns on the instrument and property, not the software's internal `block` label. The reviewed records rule generally requires at least ten years after the transaction and, for blocked property, throughout the blocking period and at least ten years after unblocking. Check effective dates and preservation orders for the actual records.

## Compare four meanings of ownership

| Question | Authority and decision maker | Evidence and failure mode |
|---|---|---|
| Is property automatically covered by the modeled US blocking rule? | Applicable sanctions program and OFAC guidance, assessed by sanctions counsel | Exact equity interests and independently established blocked persons. A missing listed name can coexist with covered ownership. |
| Is a listed person's affiliate subject to the BIS extension? | Specific EAR amendments and stays, assessed by export counsel | Historical dates, covered list or program, entry and item. The extension is stayed throughout this study. A direct restriction can still apply. |
| Is an item destined for a specified entity or data-center client? | §§744.23–.24, assessed by export and technical specialists | Relevant beneficiary, effective HQ, ultimate parent, control, linked facilities and actual access. No universal ownership percentage settles these questions. |
| Who ultimately owns or controls the customer for AML purposes? | Locally implemented AML law, informed by FATF Recommendations 24–25 | Natural persons, control by other means, nominee and trust arrangements, company and independent records. Applying a generic percentage risks losing effective control. |

The [FATF Recommendations](https://www.fatf-gafi.org/en/publications/Fatfrecommendations/Fatf-recommendations.html) page identifies the June 2026 amended edition (`fatfRec`). [Guidance on legal persons](https://www.fatf-gafi.org/en/publications/Fatfrecommendations/Guidance-Beneficial-Ownership-Legal-Persons.html) (`fatf24`, 10 March 2023) supports combining company information with registry or equivalent and other sources. [Guidance on legal arrangements](https://www.fatf-gafi.org/en/publications/Fatfrecommendations/Guidance-Beneficial-Ownership-Transparency-Legal-Arrangements.html) (`fatf25`, 11 March 2024) separately addresses express trusts and similar arrangements. For a trust, investigate the trust instrument, settlor, trustees, any protector, beneficiary or class and other effective control with competent review. Reconcile changes and stale records. These are research questions. Domestic law determines who must identify whom, whether thresholds apply and what records may be obtained or shared.

## Connect goods, obligations and payment without presuming crime

The [FATF/Egmont study](https://www.fatf-gafi.org/en/publications/Methodsandtrends/Trade-based-money-laundering-trends-and-developments.html) (`fatfTrade`, 9 December 2020) and [risk indicators](https://www.fatf-gafi.org/en/publications/Methodsandtrends/Trade-based-money-laundering-indicators.html) (`fatfRisk`, 11 March 2021) address movement of value through trade. The publisher identifies four indicator families. The examples below are original case questions, without automated criminal classification.

| Evidence family | Illustrative discrepancy | Plausible explanation and verification |
|---|---|---|
| Business structure | A new distributor requests capacity far beyond its demonstrated business | Authorized group procurement. Verify mandate, beneficial owners, budget and real destination with independent sources. |
| Trade activity | Price or quantity is inconsistent with comparable orders | Warranty replacement, bundled services or a different revision. Reconcile unit, delivery term, currency, timing, specifications and related-party conditions. |
| Documents and goods | Packing, freight and invoicing disagree | Split lots, packing weight or a unit error. Reconcile original issue, amendments, shipment IDs, serials, independent carrier evidence and physical receipt. |
| Account and transactions | A payment beneficiary changes just before settlement | Approved assignment or agency collection. Independently authenticate instructions, authority, bank details, underlying obligation, competing assignments and sanctions status before proceeding. |

US institutions should distinguish the geographic scope of [FIN-2023-Alert004](https://www.fincen.gov/system/files/shared/FinCEN%20and%20BIS%20Joint%20Alert%20_FINAL_508C.pdf) from [FIN-2023-NTC2](https://www.fincen.gov/system/files/shared/FinCEN_Joint_Notice_US_Export_Controls_FINAL508.pdf), the 6 November 2023 global FinCEN/BIS notice. The latter treats missing details and changed routing as potential concerns in context. A single anomaly does not establish illicit conduct. A competent institution must determine its actual current reporting obligations, confidentiality, permitted information sharing and further handling. An independent GP10 question can still arise. A routine internal review, a sanctions disposition and a confidential suspicious-activity process have different purposes and audiences.

For sanctions screening controls consult The Wolfsberg Group's 2019 guidance (`wolfSanctions`, linked from its [negative-news FAQ](https://wolfsberg-group.org/resources/general/118)). For the [2019 Trade Finance Principles](https://wolfsberg-group.org/resources/correspondent-banking/54), © 2019 Wolfsberg Group, International Chamber of Commerce and BAFT, use [WBG-19](../finance/sources.json) and the [companion finance review](../finance/instruments.md#financial-crime-review). These are professional guidance. A bank can have a conforming documentary presentation and an unresolved financial crime inquiry. A financier buying a receivable needs distinct evidence about the claim and prior assignments. Internal policies, negotiated contractual rights and duties imposed by law must remain separately identifiable.

No case here determines suspicious activity, transmits a report, searches personal records or changes a payment instruction. Sensitive files, reporting details and underlying identity documents belong in a lawfully authorized, access-controlled process with a separate disclosure decision.
