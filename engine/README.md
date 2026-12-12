# Lean decision evaluator

Build with `lake build` from the repository root. The repository pins Lean 4.24.0. The CLI and explorer service both call the executable built from [Main.lean](Main.lean). The default mode reads a versioned evaluation request from a file or standard input.

```sh
.lake/build/bin/wse-eval request.json
python3 engine/check_proofs.py
python3 engine/check_wire.py
python3 engine/check_cap.py
```

## Decision semantics

The evaluator uses four-valued facts, explicit guards, Boolean combinations, implications encoded as a guard and requirement, and action date and knowledge date gates. A decisive operand can resolve an expression when the other operand is unknown or conflicting. Rule findings preserve applicability, applicability evidence, obligation evidence, interpretation review, and requirement evaluation. An unmet future prerequisite is represented by the configured conditional or blocking effect.

The board status priority is blocked, review required, conditional, then ready within assessed scope. The caller identifies the material omissions for the question in `coverageGaps`. The explorer's scenario service governs which scope and profiles can be requested. The raw Lean command operates on the supplied modeled scope. It trusts the caller to have linked and validated the facts and rules before invoking the executable.

The scenario service checks whether the question has local rules available at its knowledge cutoff and emits a coverage gap when none are available. A scenario can declare `coverageRuleIds` to check a specific set. Its evidence records list the contributors to each resolved fact. Opposing definite claims or an explicit conflict produce a conflicting fact. An unavailable claim leaves corroborated facts available. Entity, subject, configuration, facility, effective date, and knowledge-date checks control which scenario assertions can contribute.

Catalog reviews may designate the `applicability`, `exemption`, or `requirement` scope. A rule can declare `applicabilityReviewBasis` as an independently established necessary predicate. Lean evaluates this basis with the ordinary applicability expression. An unresolved applicability or exemption review suspends the finding unless the independent predicate, jurisdiction, or action window establishes that the rule is outside scope. Earlier determinations relying on a settled exemption retain that review version as a replay dependency. [Existing independent predicates](../catalog/applicability-review-bases.json) · [Frozen repair cases](../research/benchmark/taiwan-core-v1.json)

Optional compatibility checks exhaustively search a bounded Boolean vocabulary of at most eight declared fact keys. The command rejects a vocabulary that omits a key from any visible, in-scope rule. The result describes a finite model at the selected dates and profile. The case in `check_wire.py` demonstrates a satisfiable constraint and an injected contradiction.

## Proof and execution checks

The trusted hashes in [proof-targets.sha256](proof-targets.sha256) were recorded on 2026-12-11 at 16:44:28 UTC, before proof generation. The cap definitions and propositions were fixed separately in [cap-proof-targets.sha256](cap-proof-targets.sha256) at 16:46:55 UTC. The executable imports the same core definitions named by those propositions.

The audit checks that each compiled proof has exactly its declared target type and audits transitive axioms. Lean 4.24.0's kernel replays the submitted declaration data against the hashed trusted definitions. The two negative controls check rejection of an altered statement and a proof with an indirectly unfinished dependency. The 15 accepted declarations use at most `propext` and `Quot.sound`. Their names and actual dependencies are printed by `engine/check_proofs.py`.

The pins and auditor must come from a trusted checkout. The checking path uses Lean's own kernel and does not implement an independent kernel. The pinned installation did not bundle the Lake comparator. Only the repository's authored proof source and closed synthetic negative controls are elaborated by the script. Arbitrary external proof source requires its own isolated elaboration environment. Source interpretation, truth of evidence, JSON boundary, XBRL adapters, cost translation, and presentation rely on separate checks. Bounded searches that activate an applicability review basis publish their finite runtime result without a compatibility theorem identifier.

### Which changes can enter the cost comparison?

[Commit f74e686](https://github.com/andydrewie/world-standards-engine/commit/f74e68611a265afb2f3efe04b1bb4abeb667de0a) fixed [three additional propositions](Wse/ChangeTargets.lean) and [hashes](change-proof-targets.sha256) for the executed [Wire](Wse/Wire.lean) and [Semantics](Wse/Semantics.lean) definitions before proof generation. The [proofs](Wse/ChangeProofs.lean) use both branches of `Wire.assessScopedAlternative`, including the applicability review path.

| Declaration under `Wse.ChangeProofs` | Guarantee |
| --- | --- |
| `eligibleRequiresCompleteAssessment` | Membership in the eligible list implies an empty **declared** gap list and only satisfied or inapplicable findings. This cannot detect a gap that nobody declared. |
| `unsettledRequirementExcludesOption` | For a rule in the input, visible at the cutoff and within profile and action dates, assume the guard is true and no corresponding independent applicability basis is false. A missing or conflicted requirement expression yields an unresolved finding and excludes that option from eligibility. A separate blocking finding can still determine the overall status. |
| `rankingRequiresReadyId` | Every candidate admitted by the exact filter expression in `Wire.writeRecommendation` has a matching ready assessment ID. The proposition is independent of prices. |

These are general properties. No individual pilot run carries its own proof of the business conclusion. [Wire checks](check_wire.py) exercise the executable with a cheaper conflicted candidate, an independent exclusion, duplicate alternative IDs and a coverage gap. The checks cover the link to the serialized ranking. The proof of ID admission stops before cost arithmetic, selection and serialization.

## Conditional GDPR Article 83(5) ceiling

Use `.lake/build/bin/wse-eval --gdpr-cap request.json` for the scoped calculation from Regulation (EU) 2016/679 Article 83(5). The request pins the interpretation and supplies four separate evidence states for the qualifying infringement, legally relevant undertaking, preceding financial year, and how aggregation was resolved. The turnover must already be normalized to EUR. The calculation yields an exact rational amount in EUR cents. When provided evidence fails to establish a necessary basis, the result gives named unresolved reasons and preserves the formula.

This mode covers a conditional single-cap calculation for an ordinary undertaking. The source requires separate judgment on qualifying provisions, the entity boundary, linked operations, public-authority rules, and national procedure. The output cannot predict or establish an imposed fine. See the [source and interpretation package](../cases/investigations/eu-gdpr-cap/README.md) and the [locked benchmark](cap-benchmark.json) for worked requests and independently derived expectations.

## What can the decision room rely on?

The released [five statements](Wse/BoardTargets.lean) and [executed definitions](Wse/BoardEvidence.lean) were [frozen together](board-proof-targets.sha256) before [proof generation](Wse/BoardProofs.lean). Run `python engine/check_board.py` after the build to verify the lock, replay the kernel checks and exercise the binary boundary.

1. Positive evidence is equivalent to a nonempty latest visible batch where every claim is positive and matches the required entity, site, period and scope.
2. A current withdrawal removes support even alongside a favorable record. An older approval cannot be revived.
3. Opposite claims in a matching current batch without a withdrawal are conflicting.
4. Adding only future-dated observations leaves the earlier classification unchanged.
5. A conditional vote cannot grant permission. In this simulator even an approved vote lacks an authenticated external grant.

The application runs these definitions in `wse-evidence`. It then runs `wse-eval` for the rule expressions and eligibility. Dates are validated ISO strings. Grouping, assignment of stream keys, scope digests, legal interpretation, numerical conversions, pricing, assessment history and UI are tested engineering boundaries outside these propositions. The statements cannot prove the authenticity, completeness or wisdom of inputs or make hidden conduct observable.
