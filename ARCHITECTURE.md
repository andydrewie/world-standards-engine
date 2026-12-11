# Architecture

**Status:** design baseline for implementation. No runtime described below is implemented by this foundation commit.

## One authoritative path from evidence to a decision

Native evidence is validated, linked to typed business assertions, evaluated against versioned interpretations and applicable rules, and returned as a structured decision record. The CLI, user interface, coverage report, and explanation must consume the same result representation.

The preferred implementation places the deterministic rule semantics and evaluator in Lean 4 and executes that evaluator in the running application. Adapters, persistence, and presentation may use other languages. A separate unchecked rule engine must not inherit claims made about a disconnected Lean demonstration.

## Data and trust boundaries

| Record | Required meaning |
| --- | --- |
| Source and instrument version | Publisher, source type, edition, paragraph identifiers, URL, acquisition time, hash when acquired, authority, and use permissions. |
| Interpretation | Source references, proposition, scope, conditions, exceptions, alternatives, review provenance, and unresolved questions. |
| Entity and object | Legal entity, reporting group, facility, product revision, physical unit, software artifact, or other explicitly typed subject. |
| Business assertion | Concept, value, entity, time, unit, dimensions, assertion kind, and linked evidence. |
| Evidence | Origin, subject, relevant time, recorded time, method, scope, verification status, uncertainty, and conflicts. |
| Rule | Interpretation reference, typed inputs, applicability, duty/permission/prohibition, timing, exceptions, and implementation version. |
| Proof or check | Exact claim, premises, artifact, theorem/checker identifier, method, result, and trusted dependencies. |
| Decision | Proposal, alternatives, assessed scope, applicability, evaluation, conditions, blockers, objectives, policy, and authorization history. |
| Cost or forecast | Category, basis, inputs, currency, price date, model, scenario, horizon, uncertainty, and calibration status. |

A single verified flag cannot express all these dimensions. Source interpretation, evidence authenticity, schema validity, test success, kernel checking, and practitioner review must remain distinguishable.

## XBRL

Use an explicitly documented XBRL OIM profile for supported reporting assertions. Implement real taxonomy-backed xBRL-JSON ingestion and output, with an established XBRL processor as a validation gate. Additional representations, including xBRL-CSV and Inline XBRL, must state their actual support status.

The OIM represents XBRL reports; it is not a complete model of laws, organizations, dependency graphs, or raw events. Preserve native OSCAL, BOM, ERP, contract, and event records. Link them to reportable assertions through typed, versioned transformations.

Do not invent official taxonomy concepts. Govern any WSE-specific taxonomy separately and identify its namespace and limitations. Preserve unit, period, dimension, entity, duplicate, and rounding semantics. Forecast uncertainty is distinct from reported numeric accuracy.

## Determinism and time

The same proposal, evidence snapshot, accepted interpretations, rule package, decision policy, numerical configuration, and scenario assumptions must produce the same substantive result. Run identifiers and evaluation timestamps belong outside that semantic comparison.

Preserve effective/applicability time separately from recorded/knowledge time. Keep prior assessments when facts or interpretations are revised. A planned future action must be evaluated against the rule versions applicable to its date, with known future changes identified.

Exploratory LLM work may propose interpretations, formalizations, hypotheses, and explanations. Released evaluation uses accepted, versioned artifacts. Generated prose cannot add a conclusion absent from the structured result.

## Result semantics

Applicability, evidence sufficiency, evaluation, interpretation review, proof status, forecast status, and decision recommendation are separate fields.

The proposed decision statuses are ready within assessed scope, conditional, blocked under the assessed rules, and review required. The implementation must define their aggregation precisely. Missing information, an unsupported domain, a proof timeout, and a satisfied requirement must never be conflated.

Future unmet prerequisites are distinct from past conduct indicating noncompliance and from an infringement established by an authority. Statutory limits, actual penalties, enforcement forecasts, remediation, and commercial losses are separate categories.

Mandatory legal constraints determine eligible alternatives before business objectives rank those alternatives. Cost and benefit assumptions must be visible.

## Formal verification

Freeze the proposition and declared premises before an attempted proof. Preserve alternative consistent interpretations as separate model contexts. Publish meaningful properties of the actual evaluator and identify the trusted parser, source interpretation, validator, and execution boundaries.

Prove useful properties such as missing required inputs preventing satisfaction, applicability respecting scope and dates, and reported counterexamples violating the specified property. Inspect the dependencies of released theorems. An injected conflict is a synthetic test, not a discovery about a standard.

## Intended implementation locations

Create these locations when they contain real implementations or data; the foundation does not create empty placeholders.

| Location | Responsibility |
| --- | --- |
| schemas/ | Shared records, schemas, identifiers, and validation contracts. |
| engine/ | Authoritative Lean decision semantics, evaluator, executable interface, and relevant proofs. |
| adapters/ | XBRL and selected native evidence adapters, preserving original records and transformation provenance. |
| catalog/ | Domains, sources, versions, rule packages, and capability metadata. |
| cases/ | Source-linked scenario packs, interpretation notes, input fixtures, and independently justified expected results. |
| apps/explorer/ | Decision exploration, option comparison, source inspection, and coverage views. |
| tests/ | Meaningful integration, boundary, invalid-input, and semantic-regression checks. |
| research/ | Benchmarks, rejected hypotheses, unresolved investigations, and later specialist-model experiments. |
| docs/ | Development instructions, architecture decisions, and reviewer guidance. |

## Source rights and project licensing

Use permitted references and metadata where full-text access or redistribution is restricted. Record rights at source-package level. Preserve any existing project license; if none exists, record that fact and leave license selection as a maintainer decision. Do not imply that an engine license covers third-party standards.
