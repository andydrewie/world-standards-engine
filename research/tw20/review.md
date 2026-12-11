# Independent decision review

The reviewer is a separate Codex agent working from the sponsor's assignment, the [release contract](contract.md), primary evidence and the declared research scenarios. This is machine review. It supplies neither a practitioner opinion nor authority for a company to proceed.

## Prior research publication

On 12 December 2026 in Taiwan I checked the following open, mergeable draft heads on GitHub, before integration. I recomputed each manifest digest directly on the Git objects at the listed head, inspected the correction records and checked the hosted workflow conclusions. The histories must remain available at those commits. New documentation and data can change the working-tree digests.

| Prior release | Base at inspection | Successful checks | Matched SHA-256 digests |
| --- | --- | --- | --- |
| [PR #1 at ca07e50](https://github.com/andydrewie/world-standards-engine/tree/ca07e50cc08ae5bdad0f674e2845e5b61b7ff027) | 569c2b9 | [push](https://github.com/andydrewie/world-standards-engine/actions/runs/48863640942) and [PR](https://github.com/andydrewie/world-standards-engine/actions/runs/48863648814) | [10 inputs and 10 artifacts](../../runs/2026-12-11-taiwan-enterprise-closure/manifest.json) |
| [PR #2 at 65d8a00](https://github.com/andydrewie/world-standards-engine/tree/65d8a00ea676871856def2456d00abb135829ca7) | ca07e50 | [push](https://github.com/andydrewie/world-standards-engine/actions/runs/48877266577) and [PR](https://github.com/andydrewie/world-standards-engine/actions/runs/48877276981) | [33 inputs and 19 artifacts](../../runs/2026-12-12-change/manifest.json) |

Both were suitable for publication as scoped research. Integrate the earlier implementation first and verify that the destination includes it before retargeting the successor. These prior checks cannot stand in for CI on the resulting default branch.

- The UMC assurance correction retains both the former unavailable-opinion finding and the later mismatch. Reasonable assurance and a matching reported number cannot resolve the difference between GHG Protocol inventory criteria and the requested ISO 14064-1:2018 basis. T4 still requires official date-matched designation. See the [closure record](../../runs/2026-12-11-taiwan-enterprise-closure/README.md).
- ECO-17 preserves the failed package and profile controls outside its frozen benchmark. Its eligibility theorems depend on declaring the actual gaps and supplying the intended facts. Toggling a profile must never manufacture consent, restore withdrawn evidence or silently remove a relevant control. See the [incident record](../../runs/2026-12-12-change/README.md).

## Independent test design

The unit under review is a proposed action for a specified organization on a specified date. Two actions using the same issuer must resolve materially different questions. A sector label, matching company name or freely substitutable amount cannot by itself establish a material connection. For each action, identify which disclosed item supports the comparison, whose boundary it covers, what the hypothetical decision requires, how changing evidence alters a finding and which conclusion must remain stable.

The critical cases include both useful positive outcomes and withheld conclusions. A conditional answer requires a known unmet, remediable prerequisite. Withdrawing evidence removes its support at the specified knowledge date. Withdrawal alone neither proves noncompliance nor repairs an earlier result. A competing assertion that remains in force is a conflict. A record for a different entity, period or scope cannot corroborate the requested assertion. Before a record becomes available its value is unknown, even if a later assessment has already used it.

Preserve each frozen case and severity on every replay. Record the failing inputs and the affected decisions before any repair. Compare eligible sets and affected findings, not just the headline. A business exclusion independently established by another rule can stand while a separate finding remains unresolved. Keep supported determinations and false clearances on their own denominators. UI and exports must preserve the same proposition, subject and result as the CLI. Hosted or source-review checks are independent of numerical benchmark agreement.

## Inputs behind the judgments

The [critical design](benchmark-design-v1.json) was fixed in commit `aee8743`. Cross each package with all 20 controls, plus six invalid requests. The three dated records are the opening observation, the replacement and the withdrawal. The remaining cases test neighboring dates, changes of action date and deliberate alterations to private or public evidence. Initial and revised control states in the package are stipulated observations. They are not expected decision statuses. To derive a judgment, compare the disclosed value multiplied by its declared scale with the scenario threshold in the same units. Distinguish a requirement from a condition activating another check. Then apply the proposed rule's consequence to the matching observation. All challenges use invented evidence.

I checked the seven TWSE JSON response digests and matched 117 distinct issuer rows to the corresponding array positions and issuer codes in the retained responses. All 1,643 fields in the selected projections matched. I checked all 392 mapped numbers directly against those fields, including the ROC year conversion, dates, emissions boundaries and the distinction between percentage points and fractions. Two missing disclosures remain unavailable. The sales and balance sheet API field labels alone do not establish their monetary multiplier. The records preserve distinct native units. Recheck the [source register](../../cases/tw20/public/sources.json) against authorized copies of the dated responses. A refreshed endpoint is a different snapshot.

I also read the FY2025 Inline XBRL facts directly from the retained SEC filing bytes. Each comparison below uses `ifrs-full:Revenue`, the calendar 2025 duration, TWD, no explicit or typed dimension, and the stated decimal precision. The reported values are rounded. The comparison uses the declared amounts, with neither threshold close enough to reverse within the indicated rounding intervals. Independent reading complements the processor checks.

| Issuer and locator | Reported figure and scale | Planning scenario |
| --- | --- | --- |
| [ASE Technology Holding, CIK 1122411](https://www.sec.gov/Archives/edgar/data/1122411/000119312526135585/d50802d20f.htm), `ixv-116053` | 645,387,710 × 1,000, decimals −3 | 0.01% gives NT$64,538,771. The NT$60 million planning request fits. |
| [Chunghwa Telecom, CIK 1132924](https://www.sec.gov/Archives/edgar/data/1132924/000119312526155848/cht-20251231.htm), `F_dcfa3210-27a1-45ad-ad5a-97b2387fe0ac` | 236,114 × 1,000,000, decimals −6 | 0.01% gives NT$23,611,400. The NT$20 million test request fits. |

The reported figures belong to the issuers. Both decision ceilings are hypothetical. A successful comparison cannot establish the issuer's approval, available budget, a site's capacity or a product's performance.

## How to challenge a judgment

Take [Quanta](../../cases/tw20/issuers/2382.json). Page 70 of its 2025 report presents the extended mineral survey as 87.8% in prose and 87.89% in the table. Subtracting the completed count from the stated population leaves 159 cases for the simulated 160 places. This comparison needs neither percentage. The follow-up roster still needs separate reconciliation. In the second decision, the 58.43% share on electricity cannot clear the same 58% criterion on total energy. A matching site list leaves the 56.11% total-energy figure unchanged.

[China Steel](../../cases/tw20/issuers/2002.json) illustrates two different uses of scale. For inspection range the exercise doubles the published yard length to obtain a minimum straight round trip. For authorization it takes a fraction of a board-approved combined project plan. Neither operation establishes actual inspection performance or finance approval.

The [Cathay](../../cases/tw20/issuers/2882.json) opinion dated 2 July 2026 gives limited assurance over selected indicators. Read Appendix 1 items 4 and 7 together with the conclusion on PDF page 3. Item 4 measures loans across the bank and overseas branches. Item 7 measures annual domestic approved capacity in megawatts. Do not replace capacity with the number of stations simply because the reported numbers coincide.

For each case use the dated issuer record and the original source locator to challenge the input or its interpretation. Preserve this version if a better source appears. A new source judgment requires a new observation and replay of the affected conclusions. The [reviewed benchmark](benchmark-v1.json) is a separate artifact from the authoring records. Its manually reviewed comparisons, stated assumptions, expected findings and affected subjects must be examined independently of any candidate score.

## Full population before scoring

The review checked 60 additional fact records against 30 distinct original documents by file digest, and examined the underlying passages or selected XBRL contexts for each comparison. The 40 actions use 67 public screens. They span nine equipment assessments, eight supplier cases, seven reporting decisions, six operations cases, five investment questions and five cyber or outsourcing decisions. The five reserved companies account for ten of those actions. I transcribed the expected signs and effects before scoring, checked the decimal arithmetic against the declared comparisons, and retained an individual justification in each benchmark row. No candidate result, interface or candidate implementation was used to determine the expectations.

The 800 expected assessments include 105 eligible proposals, 49 conditional proposals, 43 blocked proposals and 603 requiring review. Another 240 malformed or unsupported requests must be rejected. These counts describe a deliberately adverse fixture population. They convey no observed pass rate or likelihood of real business clearance.

Two transfer cases illustrate the importance of reading the stated boundary.

- [EVA Airways](../../cases/tw20/issuers/2618.json) reports 71.46% as an airline cargo average on page 12. Page 102 discusses cargo transport using passenger aircraft. The reviewer relies only on the airline-wide figure to activate the simulated matching policy. The report supplies no breakdown of that 71.46% by aircraft class or individual mission. Neither payload on a specific freighter nor the extent of passenger-aircraft contribution follows from the percentage.
- [TCC](../../cases/tw20/issuers/1101.json) identifies the commissioning year as 2026 on page 112 of its 2025 report. Suao's simulated energy allowance is below the proposed six MWh even after the control record changes. A two-plant sum would hide that shortfall.
