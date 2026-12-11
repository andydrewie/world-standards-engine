# World Standards Engine charter

## Mission

A proposal is a shared record that stays useful through deliberation, a human decision, follow-through and later change. Boards, investment committees, executives and advisers need an explanation of what they could do differently before committing. Agents can investigate, prepare alternatives, challenge assumptions and monitor evidence. People retain responsibility for choosing, authorizing, resolving disagreement and following up. This is a working hypothesis about collaboration.

For every capability we promote, name the decision it improves, the evidence supporting that claim, the action a user can take and the check that demonstrated it. Continue to look for stronger applications and deeper reuse within the agreed release, even when an initial demonstration works.

**North star: make consequential business decisions traceable, testable, and continuously revisable across the requirements and evidence that affect them.**

World Standards Engine is being developed to evaluate proposed business decisions against versioned requirements, organizational evidence, and explicit objectives.

XBRL is a central foundation for structured business assertions and reporting. Domain-specific evidence retains its native representation and connects through explicit, validated mappings.

Every assessment must identify its scope, sources, assumptions, interpretations, evidence, and unresolved questions. Rule evaluation must be reproducible. Formal proofs establish specified consequences within declared models. Forecasts retain their uncertainty.

The intended engine identifies prerequisites, restrictions, potential consequences, costs, and alternative plans across business domains and jurisdictions. It maintains those assessments as requirements and evidence change.

These statements define the intended system. [COVERAGE.md](COVERAGE.md) records implemented capability separately.

## Primary users and decisions

The system should support boards, finance teams, engineers, procurement teams, reporting teams, assurance practitioners, researchers, and regulators.

Representative decisions include product launches, component or supplier substitutions, facility investment, acquisitions, business restructuring, data processing, AI deployment, reporting choices, and proposed changes to standards or regulation.

The primary entry point is a proposed decision with concrete alternatives, entities, activities, markets, relevant dates, evidence, constraints, and objectives.

## Scope

The [domain catalog](catalog/domains.json) records the full enterprise research scope. Financial accounting, sustainability, assurance, cybersecurity, hardware and software supply chains, product requirements, and local adoption are connected parts of that scope. Sector profiles should specialize the common model without redefining its basic meanings.

A standard, law, contract, internal policy, implementation guide, and aspirational goal have different roles. Each requirement must identify the basis on which it applies to the specified organization and action.

## Core commitments

1. **Structured information.** Identify concepts, entities, periods, units, dimensions, evidence, sources, and versions explicitly.
2. **Deterministic evaluation.** Freeze inputs and accepted interpretations so the same assessment can be reproduced.
3. **Visible uncertainty.** Preserve missing facts, conflicting evidence, interpretation alternatives, and forecasting uncertainty.
4. **Source fidelity.** Distinguish source wording, extracted propositions, interpretation, and derived conclusions.
5. **Formal scope.** State exactly what each proof establishes and which premises remain supplied or reviewed inputs.
6. **Interoperability.** Reuse existing taxonomies, schemas, identities, and evidence formats through explicit mappings.
7. **Broad ambition with measurable depth.** Track sources, rules, scenarios, proofs, and independent review separately.
8. **Useful decisions.** Identify actionable prerequisites and compare concrete eligible alternatives under declared objectives.
9. **Continuous revision.** Preserve both relevant effective time and the time information became known.
10. **Accountability.** Preserve review and authorization records without inventing approval or professional endorsement.

## Intended institutional outcome

Standard setters and jurisdictions could publish stable identifiers, executable examples, applicability models, conformance cases, and selected checked properties alongside authoritative documents. Organizations and software providers could inspect and reuse those artifacts while preserving differences in authority, purpose, and jurisdiction.

A consequence of the system should be less repeated reconstruction of evidence and more reproducible investigation of how requirements interact.

The intended trajectory is a reproducible investigation workbench; a shared enterprise decision workspace; continuous reassessment; executable publication infrastructure; and a federated ecosystem of appropriately authorized evidence and independently reproducible assessments. Each stage requires demonstrated capability.

The corpus should let other humans and their agents reproduce a result, challenge an interpretation, reuse accepted artifacts under their terms, and extend the work without depending on private explanations from its authors. Preserve informative failed hypotheses, corrections, review status, and unresolved questions.

## Measures of progress

Measure accepted source interpretations, executable requirements, reusable mappings, resolved interactions, reproduced findings, correctly propagated changes, and expert review effort. Record false findings and rejected interpretations.

Execute with 1,000x ambition through an event-driven work system. Accepted outcomes unlock dependent work; available capacity follows the current bottleneck. Elapsed time and resource use are observations, not a human-hour pacing mechanism. [EXECUTION.md](EXECUTION.md) defines the implementation mission, reliability measures, and release gates.

Do not use document counts, theorem counts, agent counts, or the number of registered domains as substitutes for demonstrated capability. The ambition is to expand the useful questions that can be investigated while preserving the meaning of the results.
