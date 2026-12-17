# Architecture

## Before committing to a shipment

[Request and response](docs/COMMERCE-PROTOCOL.md) · [Decision architecture](docs/atlas/commerce/README.md) · [What can be reused across decisions](research/commerce/JUDGMENT.md)

Choose a question before choosing an evaluator. The service file contains the principal file. That contains the role file, which contains one order. Each layer can introduce a new reason to pause. A favorable inner finding cannot settle the outer question. Separate files cover competing orders, changing claims, advisory ceilings and independent instruments. The host institution must decide which apply and ensure they are all present. No single command covers an institution.

The [private commerce application](docs/COMMERCE.md) separates transaction evidence, interpretation, advisory routing and the authority to act. [Terminal](wse/commerce/__main__.py) and [loopback browser](wse/commerce/server.py) pass structured input to the [same interface](wse/commerce/interface.py). The [offline edition](apps/commerce/archive.py) stores a fixed selection of the resulting records. Its menus cannot change evidence or confer access.

The [resolver](wse/commerce/evidence.py) binds claims to the requested action and the effective and knowledge dates. The [merchant evaluator](wse/commerce/engine.py) combines those results with selected regulatory and financial conditions. [Lean](research/commerce/formal/README.md) checks a limited decision model. The [linked funding review](wse/commerce/facility.py) rechecks shared evidence, proceeds and authority limits across four files. The bank's separate clock survives. A [recipient protocol](research/commerce/receiver/README.md) tests narrowly scoped receipts outside the internal report.

The [historical reconstruction](wse/commerce/history.py) never supplies transaction evidence. It uses [dated claims](wse/commerce/ecosystem.py) with source and role limits. The [counterfactual trials](research/commerce/experiments/README.md) compare access under fictional grants. The [decision log](research/commerce/record/decisions.md) records corrections, including proposed controls that failed their first tests.

## From a dated result to the next reviewer

The [operational diagram](docs/TREASURY-FLOW.md) follows a fictional supplier payment. A separate [research diagram](docs/JUDGMENT.md#four-ambitions) describes the long-term hypotheses. Keep those two kinds of claim separate.

The [local editor](apps/treasury/lab.py) passes complete records through the [buyer review](wse/treasury.py). The existing [router](wse/route.py) and native evidence history supply the original findings. [Party](wse/treasury_party.py) and [capital](wse/treasury_capital.py) tests add the buyer's conditions. A [Lean guard](engine/Wse/Treasury.lean) picks a handoff from three flags. The [receiver](wse/treasury_recheck.py) reproduces the saved result before comparing a separate dated statement. Both paths return denied permissions. See the [exchange and limits](runs/treasury/README.md) and [decisions](research/treasury/decisions.md).

## From an assessment to a brief

[The headless interface](docs/EXECUTIVE.md) replays native input, then builds a read-only view in [Python](wse/brief.py). Adapters for [orders](wse/chain.py) and [four decision profiles](wse/decision_view.py) preserve the existing assessment digests. An adverse finding, unresolved record and scoped support have distinct next actions. A historical result with later excluded evidence calls for reassessment. Counts never decide the result. No new Lean proposition is claimed.

The browser uses the same view for the summary, tasks, evidence trail and download. The [prepared site builder](operations/decision_site.py) binds the new reader and the retained public routes to a manifest. The prepared site accepts no new inputs. The loopback editor and CLI perform fresh evaluation.

[Decision histories](docs/DECISION_HISTORY.md) use a separate revision digest over the previous link and native assessment identity. This lets an unchanged final business finding coexist with distinct prior quotes. The reader still accepts explicitly marked legacy files. Keep an external trusted copy to detect complete replacement. The [task index](apps/scope/chooser.py) renders the same questions with different launch paths for Pages and loopback.

## Scoped supply review

[The order contract](docs/CHAIN.md) separates a research map, a reviewed comparison policy, a user-owned order and its revision ledger. [Python](wse/chain.py) selects checks, binds records to inputs and projects source dependencies. The existing Lean evidence resolver and rule evaluator execute the selected conjunctions. Mandatory-only and expanded results use separate alternatives in one evaluation. A mode change can extend review without substituting a new legal determination. No endorsement or statutory applicability follows from the graph.

The local editor and [prepared document](runs/chain/phone.html?raw=true) share their presentation. Only loopback can submit an intake. [The build](research/chain/publish.py) replays the examples and binds the issued artifact to the observed binaries. [Original MP filing validation](research/chain/upstream.md) has a separate provisioned path. Neither the map nor a financial liability supplies evidence of physical delivery.

## Scope 1 evidence review

[User guide](docs/SCOPE.md) · [Record contract](research/scope/interface.md) · [Source review](research/scope/extraction.md) · [Adverse cases](tests/scope/test_review.py)

1. [The source adapter](wse/scope_source.py) retains input and text digests, page text and proposed readings with line positions. A person records acceptance, correction, rejection or uncertainty. Identity, population and restricted use require scoped mappings. Source references stay inert.
2. The [XBRL adapter](wse/scope_xbrl.py) validates an optional assertion in a closed profile with Arelle. The request retains submitted bytes, context and decimals. [Projections](adapters/scope_xbrl/README.md) carry technical fit and reliance separately.
3. [Python](wse/scope.py) checks dates, mappings, units, conflicts, withdrawal and the pinned WSE-027 expressions. Each candidate supplies its own alternative. [Lean](engine/Wse/Semantics.lean) evaluates those seven rules through [the same executable](wse/service.py) used by the earlier investigation. The [frozen targets](engine/Wse/Targets.lean) include the implication from satisfaction to a positive required expression and exclusion of satisfaction for an unknown expression. They assume the input facts and rule translation. There is no new theorem about parsing, provenance, completeness, dates, arithmetic or jurisdictional eligibility.
4. The application translates Lean findings, reports reliance separately and records the evaluator input, build digest and prior version hash. Reopening evaluates every version against its own retained evidence and compares substantive results while preserving the original binary receipt. The Python history and diff checks carry this guarantee here. The board resolver's proofs concern a different model. A trusted copy or separately kept digest is needed against wholesale replacement.
5. [The local workspace](apps/scope/server.py) accepts fresh reviews only on loopback. [The public build](operations/review_site.py) carries checked snapshots, a versioned inventory and compatibility routes. The offline reader carries the same three public snapshots. Neither public form includes the editor.

## Joint proposal and follow-through

[LINE-07](docs/PREPARE.md) unifies the existing rule trees in one Lean request per assessment. The [mapper](wse/commitment.py) binds reviewer streams to field-level dependencies. The [event history](wse/followthrough.py) compares a revision to the exact conditional resolution and attaches outcome deviations without rewriting the proposal. [Verification and assumptions](runs/commitment/README.md) distinguish issuer facts, hypothetical premises and operational evidence. Existing single-family histories still use their original reader.

The research implementation evaluates a proposed action against versioned rules and scoped evidence. The Taiwan company workspace brings together issuer, reporting, operations, and acquisition questions for TSMC and UMC. Coverage, verification, and practitioner review each have their own records. [Coverage](COVERAGE.md) · [Status and verification](STATUS.md)

## Proposal, evidence and action

[Decision room guide](docs/BOARD.md) · [Versioned intake](research/board/interface.md) · [Verification and limitations](runs/board/README.md)

1. A research lane establishes a current primary instrument, its binding route and an activity boundary. Historical orders have a separate [register](research/board/incidents/). The evaluator never imports a penalty as evidence of a proposed action.
2. [Intake](wse/board.py) checks the action, actor, plan, dates, typed measurements, currency and pinned source projections. The native log retains references and scoped reviewer assertions. It cannot authenticate the underlying company document. [Mappings](wse/board_rules.py) declare the fields that invalidate each stream.
3. [Evidence selection](engine/Wse/BoardEvidence.lean) uses the latest batch at the evidence cutoff and checks four dimensions, including the scope digest. Python checks dates, computes numeric predicates and assembles source-linked expression trees. The existing [Lean evaluator](engine/Wse/Semantics.lean) determines applicability, satisfaction, status and eligibility. Only eligible plans reach [preference comparison](wse/board_money.py).
4. [History](wse/board_history.py) retains every event and earlier assessment. A revision rebuilds all options, compares by stable option and rule ID, and lists changes in input, support or result. Targeted reassessment refers to these identified impacts. There is no autonomous background execution or selective caching guarantee. A conditional vote and a completed task have different effects. Neither authenticates a corporate grant.
5. One [loopback service and static compiler](apps/board/server.py) supplies the same views. The reader checks each file against library hashes to detect mixed deployments. Its trust root is the publishing origin. The local service reruns incoming JSON through the evaluator. [Report mapping](adapters/board_xbrl/README.md) preserves native references while projecting comparable numbers to separate WSE reports.

**Scope and trust.** A projection of law from 12 December 2026 is bounded to the end of 2027. Do not rely on unchanged law without checking notices and amendments. A digest proves equality of bytes to a reference. Hold the trusted head separately to detect replacement of an entire history. Host-specific Lean build receipts remain attached to the historical record. Every other field must replay. If an accepted interpretation or implementation changes, preserve the checkout and original record. Open a separate assessment with reviewed evidence and compare the new result. An old packet is never silently relabeled.

## Taiwan 20

The [portfolio](cases/tw20/README.md) adds one shared [intake](wse/portfolio.py) for 20 issuer configurations. The original company workbench, ECO-17 and generic scenarios remain available. The [typed inputs](research/tw20/format.md) describe proposals and observed data. The dated rule expressions go to the unchanged Lean executable. The browser selects a versioned, precomputed result and checks the packet digest. No policy code is duplicated in JavaScript. The CLI also accepts new local control histories. A separate validated WSE xBRL-JSON report carries the resulting status and number of evaluated rules.

[Transfer boundary](research/tw20/interface.sha256) · [Evidence to assessment](cases/tw20/README.md#reconstruct-a-case) · [Hosted compiler](operations/portfolio_site.py) · [Migration](docs/MIGRATION.md)

## Pilot change review

[ECO-17](cases/change/README.md) crosses safety, substance restrictions, buyer practices, contracts, quality, equipment and continuity. The [decision bridge](wse/change.py) takes a fixed pilot question or a broader site question, resolves the observation cutoff for each plan and applies [validated mappings](wse/change_inputs.py). It verifies the pinned package before invoking the same evaluator used by earlier decisions. [Replay](operations/change_replay.py) compares fact dependencies with finding changes and persists the dated records in the existing journal.

The wire expressions are authoritative for applicability, alternatives within a rule, consequences, aggregation and price ranking. Classification, revision matching, evidence selection, numeric input construction and the declaration of scope gaps are trusted bridge inputs. [Contract tests](tests/integration/test_change_contract.py) reconstruct the wire request from the exported record. [Frozen properties](engine/Wse/ChangeTargets.lean) cover both paths through the actual scoped assessment. [Migration and tradeoffs](docs/MIGRATION.md)

## One authoritative path from evidence to a decision

The Python bridge validates records and maps evidence to typed facts. It selects rule packages for the requested workflow and retains source, interpretation, and review references. The compiled Lean 4 evaluator applies the selected rules and returns structured findings. The CLI and HTTP service call this path and expose the same findings. The browser and Markdown brief render those records. [Scenario bridge](wse/service.py) · [Taiwan workbench](wse/taiwan.py) · [Lean entry point](engine/Main.lean) · [HTTP service](apps/explorer/server.py)

The workbench registry binds workflow IDs, navigation groups, alternative IDs and source packages. The package declarations identify executable rules and their owning sources and interpretations. Workflow presets supply examples for those rules, with explicit source and evidence constraints. Jurisdictions can also appear in the workbench as reference context. Coverage reports each category separately. [Workbench registry](catalog/workbench-packages.json) · [Generated coverage](COVERAGE.md) · [Domain catalog](catalog/domains.json)

The related workflow links connect acquisition and cross-border operations to the facility use investigation, and reporting fact reuse to assurance evidence fit. Each run retains the selected question's scope, dates and alternative-specific claims. The facility example uses hypothetical premises and permit records. The assurance example labels public observations, simulated evidence and unavailable opinions. [Taiwan scoped reruns](docs/RUNTIME.md#taiwan-scoped-reruns)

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
| Decision | Actual business question, alternatives, assessed scope, material omissions, unresolved domains, applicability, evaluation, conditions, blockers, objectives, policy, and authorization history. |
| Cost or forecast | Category, basis, inputs, currency, price date, model, scenario, horizon, uncertainty, and calibration status. |

The runtime tracks source interpretation, evidence authenticity, schema validity, test success, kernel checking, and practitioner review as distinct checks.

## XBRL

The WSE taxonomy profile processes xBRL-JSON input and exports decision status and assessed rule count. The separate U.S. issued-taxonomy adapter validates synthetic xBRL-JSON fixtures against the pinned 2025 SEC and FASB schemas. Both use Arelle in offline mode. [WSE taxonomy](adapters/xbrl/README.md) · [U.S. issued-taxonomy adapter](adapters/issued_reporting/README.md)

For issuer fact reuse, the Taiwan workbench verifies and replays selected SEC Form 20-F Inline XBRL observations from recorded full Arelle processor runs for TSMC and UMC. The company adapter can separately revalidate the original filings and their exact taxonomy graphs offline from an authorized local cache. [Company Inline XBRL profile](adapters/company_ixbrl/README.md)

The XBRL Open Information Model describes reports. Legal requirements, dependencies, organizations, and source events have dedicated records linked to reporting assertions. The CycloneDX 1.6 adapter contributes scoped product and firmware facts while retaining the native record and its digest. The adapters preserve reported entity, period, unit, dimension, duplicates, and accuracy at their supported boundaries. The WSE taxonomy has its own namespace. [Native evidence adapter](adapters/native/README.md) · [Supported and unavailable formats](docs/RUNTIME.md#reporting-evidence)

## Determinism and time

The same proposal, evidence snapshot, accepted interpretations, rule package, decision policy, numerical configuration, and scenario assumptions must produce the same substantive result. Run identifiers and evaluation timestamps belong outside that semantic comparison.

Preserve effective/applicability time separately from recorded/knowledge time. Keep prior assessments when facts or interpretations are revised. A planned future action must be evaluated against the rule versions applicable to its date, with known future changes identified.

Exploratory LLM work may propose interpretations, formalizations, hypotheses, and explanations. Released evaluation uses accepted, versioned artifacts. Generated prose cannot add a conclusion absent from the structured result.

## Result semantics

Maintain question coverage separately from evaluated rule results. Passing all implemented rules cannot establish overall readiness if an omitted area could materially change the answer. A demonstrated non-applicability result is distinct from an unimplemented requirement.

Applicability, evidence sufficiency, evaluation, interpretation review, proof status, forecast status, and decision recommendation are separate fields.

Lean checks for an established block, then for an unresolved requirement or material coverage gap, and then for an unmet condition. When these checks clear, the proposed action is ready within assessed scope. The result records which evidence and review state produced each finding. [Runtime contract](docs/RUNTIME.md#evaluation-and-evidence)

Future unmet prerequisites are distinct from past conduct indicating noncompliance and from an infringement established by an authority. Statutory limits, actual penalties, enforcement forecasts, remediation, and commercial losses are separate categories.

Mandatory legal constraints determine eligible alternatives before business objectives rank those alternatives. Cost and benefit assumptions must be visible.

## Formal verification

Freeze the proposition and declared premises before an attempted proof. Preserve alternative consistent interpretations as separate model contexts. Publish meaningful properties of the actual evaluator and identify the trusted parser, source interpretation, validator, and execution boundaries. Record the relevant declarations and executable build identity. Distinguish executions supported by general theorems from individual decisions accompanied by separately checked proofs.

Lock intended statements and definitions before untrusted proof generation. Check submissions against the target, inspect dependencies, and use controlled builds and supported rechecking/independent-checker paths appropriate to the risk. Identify deliberate challenge placeholders separately from accepted proof artifacts.

The current audit checks properties of the frozen Lean evaluator, including missing required evidence, dated applicability, eligibility, and a bounded compatibility witness. Separate declarations cover the conditional statutory-cap computation. Source interpretations, evidence authenticity, Python mapping, parser behavior, and UI rendering have their own validation or review records. The proof audit records each declaration and its transitive axiom dependencies. [Proof scope and commands](engine/README.md#proof-and-execution-checks) · [Frozen evaluator targets](engine/proof-targets.sha256) · [Frozen cap targets](engine/cap-proof-targets.sha256)

## Operational reliability and execution

The [execution mission](EXECUTION.md) defines an event-driven dependency queue. Ready work follows dependencies and available authorized capacity. Artifacts trigger checks on arrival, and accepted outputs unlock dependent work. The run manifests record time and resources.

Every material failure needs a reproducer, affected-dependency analysis, containment action, correction history, repair, and replay. Suspend only the necessary scope unless a shared-core defect requires wider containment. Preserve historical assessments and prevent software rollback from restoring obsolete applicability for current decisions.

Use a populated task queue, schema-valid run manifests, and a readable status index to preserve work across agents and restarts. Accepted investigations package sources, interpretations, fixtures, executable rules, independently justified outcomes, proof/check records, reproduction instructions, and limitations. Keep public research artifacts separate from restricted source text and private enterprise evidence.

Reliability measures must include false clearance, missed blockers, false certainty, useful determination, interpretation defects, replay agreement, change-impact accuracy, and recovery performance with explicit benchmark scope and denominators. Distinguish research publication from suitability for operational reliance.

<a name="intended-implementation-locations"></a>

## Repository locations

These locations contain the executable research corpus and its reproduction records.

| Location | Responsibility |
| --- | --- |
| schemas/ | Shared records, schemas, identifiers, and validation contracts. |
| engine/ | Authoritative Lean decision semantics, evaluator, executable interface, and relevant proofs. |
| wse/ | CLI, Python bridge, evidence mappings, rule-package loading, coverage generation, and decision briefs. |
| adapters/ | XBRL and selected native evidence adapters, preserving original records and transformation provenance. |
| catalog/ | Domains, sources, versions, rule packages, and capability metadata. |
| cases/ | Source-linked scenario packs, interpretation notes, input fixtures, and independently justified expected results. |
| apps/explorer/ | Decision exploration, option comparison, source inspection, and coverage views. |
| operations/ | Assessment journals, dependency analysis, corrected replay, and release controls. |
| tests/ | Meaningful integration, boundary, invalid-input, and semantic-regression checks. |
| research/ | Populated task queue, benchmarks, rejected hypotheses, unresolved investigations, and later specialist-model experiments. |
| runs/ | Actual run manifests and permissible verification evidence, with version and build references. |
| docs/ | Development instructions, architecture decisions, and reviewer guidance. |

## Source rights and project licensing

Each source package records its acquisition and usage bounds. Restricted materials remain with the publisher or in an authorized local cache. Project-wide license selection remains a maintainer decision. Vendored and third-party artifacts retain their own terms. [Source rights](docs/SOURCES.md) · [Repository and license status](docs/REPOSITORY_SETUP.md)
