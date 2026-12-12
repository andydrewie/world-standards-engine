# ECO-17 · Accept a changed process chemical?

[Reproduce the decision](../../docs/REPOSITORY_SETUP.md#run-a-reviewed-checkout) · [Frozen scope](../../research/enterprise/acceptance.md) · [Adjudication](../../research/enterprise/critical-v1.json) · [Run and incident record](../../runs/2026-12-12-change/README.md)

Procurement has ten days of qualified stock. Can a fictional fab introduce a revised cleaner at a Taiwan pilot on **15 January 2027**? R2 is cheaper at the initial quote. R1 preserves the existing formulation. Reserve B1 costs more and arrives in three days. Each plan has a distinct lot, evidence record, lead time and remediation estimate. **The numbers are synthetic.** The profiles reuse the identity and report sources of [TSMC](../taiwan/companies/tsmc/company.json) and [UMC](../taiwan/companies/umc/company.json). Neither issuer supplied this transaction or approved this analysis.

## Follow the obligations

| Decision question | Basis and applicability | Inputs and consequence |
| --- | --- | --- |
| Can the supplier cover the delivered mixture? | [Taiwan rules](../../research/enterprise/safety.json), Articles 12–14. Assume a covered industrial mixture supplied by a domestic wholesaler to an employing fab. | The supplier must provide the correct Chinese-primary sheet before supply. The model assumes no supplementary language need. The Article 14 route requires **all six** shared-sheet predicates in [the rule](rules.json). An incomplete match leaves a condition or review. |
| Can workers obtain the sheet? | Employer duty in Articles 12 and 17(1)(3). | Check workplace provision, language and access separately. The ability to fetch a sheet does not determine whether it covers the new formulation. |
| What does the buyer expect for a newly introduced material? | [TSMC and UMC FY2025 disclosures](../../research/enterprise/buyers.json), simulated procurement screens for R2. | TSMC’s example requires corporate and fab environmental, safety and health review, a laboratory report and the stated supplier confirmation. Shorter PFAS require disclosure. UMC’s supplier returns an acknowledgment after receiving the change document. Its new-material C5-inclusive screen can independently block introduction. |
| Did the customer agree? | The [fictional customer term C1](terms.json) applies to the newly introduced formulation. | The customer’s written consent is distinct from a supplier acknowledgment or a supplier approval assertion. |
| Do the lot and dosing controller match? | Internal Q1 and OT1 for every option. | Match [xBRL-JSON](evidence/README.md) by entity and revision, then require the simulated lot release. Compare the CycloneDX 1.6 record with an independent hardware, version and digest reference. Conflicting hashes require review. A known mismatch blocks only the affected plan. |
| Can the line keep running? | Internal BC1. The fictional policy has zero buffer. | The bridge compares whole stock days with each lead time. Equality suffices. Lean uses this predicate to exclude interruptions before comparing eligible costs. |

The [safety investigation](../../docs/research/chemical-safety.md) checks the 26 August 2026 amendment and the deferred form. The [buyer investigation](../../docs/research/customer-change.md) identifies original pages, competing readings, permitted use and missing internal evidence. The classification examples supply **two independent inputs**. The long-chain challenge stipulates five fluorinated carbons for TSMC and C5 for UMC. The short example separately stipulates four and below C5, with other named restrictions assumed absent. No molecular inference, universal conversion, ppm cutoff, private mandate or statutory PFAS prohibition follows from this comparison. Actual chemistry needs expert classification. The lab scenario supplies its review as a premise without distributing ISO text or checking accreditation.

## Reassess and challenge

The [scenario](pilot.json) and [mappings](../../wse/change.py) freeze the proposal and observations available at each knowledge date. R2 starts with an old safety sheet and pending consent. An exact sheet and consent arrive on 15 December 2026. On 18 December a newly recorded replacement inventory for R2 alone disagrees with the qualified reference. Inventory creation, recording, selected knowledge date and planned use are separate. R1 and B1 use their own original scoped records. Manual challenges replace selected evidence until reset. A simultaneous conflict stays different from a later superseding record.

```sh
python -m wse.change --request '{"company":"tsmc","knowledge":"2026-12-15","sheet":"shared","composition":"short"}'
python -m wse.change --request '{"company":"umc","knowledge":"2026-12-15","days":3}'
python -m wse.change --request '{"company":"tsmc","knowledge":"2026-12-18"}' --language zh-Hant --brief /tmp/eco17-tsmc.md
python -m tests.benchmark.change
python -m operations.change_replay
```

The first request leaves short-chain disclosure pending. The second makes B1 the only eligible plan. The third blocks the R2 proposal. Choose a knowledge cutoff from 12 December 2026 through 15 January 2027 inclusive. The site question always carries material gaps. An established block still appears when there are gaps. Scope is independent of eligibility.

**Costs** use a one-month remediation estimate from 15 January to 15 February exclusive, plus the assumed R2 premium. Whole nominal TWD become hundredths for the evaluator. An additional NT$60,000 ties R2 and R1 if both are eligible. The evaluator returns a tie without selecting a winner. Missing costs halt this fixed package. These figures omit interruption, yield, operating costs, market access and externalities. The ranking is conditional on the stated objective and assumes no changes to availability or cost.

## Reproduce the derivation

1. Open the [original text and source metadata](../../research/enterprise/safety.json), separately authored interpretations and [dated rule expressions](rules.json). External report text stays with its issuer. Read the exact page identified in the source package under applicable rights.
2. Inspect `options.switch` in the [assessment](../../schemas/change-assessment-v1.json). It contains resolved facts, selected evidence, dated history, reporting entity, lot, submitted-file hashes, raw inventory and Arelle receipts. Challenges and assumptions are part of the assessment. `provenance` binds rules, interpretations, versions and proof names. The [contract test](../../tests/integration/test_change_contract.py) reconstructs the exact evaluator input from serialized output, including the ordered rules, and invokes the binary again.
3. [Lean](../../engine/Wse/Wire.lean) evaluates applicability and requirements, aggregates findings, filters by eligibility and compares costs. The [new properties](../../engine/Wse/ChangeTargets.lean) cover declared gaps, active uncertainty and entry to ranking. They say nothing about omitted requirements, authentication, chemical classification, parser correctness or commercial model calibration. Tests exercise those software boundaries separately.
4. Run [the replay](../../operations/change_replay.py) for both profiles. It selects dependencies through fact references, checks the observed changes and retains each assessment in a hash-linked journal. This is triggered reassessment from dated evidence. It does not poll publishers, send alerts or detect unrecorded changes.

## Review before extending

The [pins](pins.json) distinguish canonical JSON hashes from raw byte digests. The bridge checks the pin manifest itself, issuer fingerprints, article texts, selected evidence and the local taxonomy. These checks detect drift relative to the reviewed checkout. They do not authenticate a maliciously replaced repository. Preserve this version and its old scores. For a new edition, obtain permitted materials, record applicability and knowledge dates, review changed propositions, add separately justified outcomes, then version the package, pins and mapping together. Repeat impact, recovery, schema, processor, proof and live browser checks. Never regenerate an expected outcome from the candidate.

For operational use obtain the supplier’s actual formulation and signed classification, sheet and delivery records, workplace access and language evidence, the effective restricted list and customer terms, independent lot and installed-build evidence, real stock and quotes, and qualified Taiwan professional review. Recheck intervening law, applicable permits, process risk, training and other site obligations. No result here grants authority to operate.
