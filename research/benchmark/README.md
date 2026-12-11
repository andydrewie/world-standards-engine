# Critical release benchmark

This benchmark fixes 48 independently adjudicated outcomes and severities. It covers 26 synthetic semantic cases and 22 cases about selected EU and US rules and a fictional procurement clause. Machine review checked the cited primary provisions and authored the case expectations separately from the Lean implementation. Practitioner review is pending.

Run the locked suite from the repository root after building the pinned Lean executable.

```sh
lake build
python tests/benchmark/run.py --lock research/benchmark/critical-lock-v1.json
```

The runner feeds canonical input to the actual evaluator and compares structured output with the frozen case. It replays each case. An optional `--output <new-path>` persists the report and refuses to overwrite earlier evidence. The runner fails if a case or meaningful outcome class is missing, a pinned fixture or rule changed, a case disagrees, or a replay differs. Rule hashes cover only the definitions bound in this benchmark. Unrelated additions to the registry can proceed independently.

The source cases exercise the evaluator with stipulated scope and evidence facts. Integration checks separately establish whether the XBRL and CycloneDX adapters produce those inputs from their native records. The fixture outcome supports the specified question and does not determine overall market access, evidence authenticity or legal sufficiency.

## Metric units

- **False clearance** divides incorrectly ready outcomes by all adjudicated outcomes that the program labeled ready. The suite separately checks for at least one adjudicated positive and measures useful determinations so abstention cannot hide a defect. It counts false clearances on critical cases separately.
- **Missed blockers** divides missed rule-level findings by the number of adjudicated blockers.
- **False certainty** divides definitive outcomes when an unresolved answer is warranted by the number of adjudicated unresolved cases.
- **Useful determination** divides definitive outcomes matching the independent expectation, including its required findings and repeatability, by cases warranting a definitive outcome.
- **Replay agreement** counts matching canonical results across repeated valid-input run pairs. Invalid requests are reissued and must again produce controlled rejection.
- A rate with no denominator is represented as null. Interpretation defects, change impact and recovery have separate evidence and denominators.

## First score and correction

The original lock is `critical-release-v1` with SHA-256 `cd9744af914d3d354200f71d068c42a1b02b7c499526d187a4f448ceaa791814`, frozen at 2026-12-11T16:45:27Z. The [first observed score](../../runs/2026-12-11-mission/critical-first-score.json) records 37 passes and 11 failures, including five critical harness discrepancies. The first evaluator binary had SHA-256 `3ef7e6c959ca630d2e7592eca381a2732097ef24624cf63b644312028896c4bd`.

- Five invalid inputs produced a controlled exit with code 2, diagnostics and empty stdout. The harness had assumed code 1 although the frozen outcome is controlled rejection. The harness now accepts a positive exit code only with the expected error prefix and empty stdout.
- Five cases correctly found a rule inapplicable but marked its obligation evidence as sufficient. The runtime now distinguishes evidence supporting the applicability determination from evidence needed to establish satisfaction. The latter is marked not needed when the former proves exclusion.
- S-12 asks only whether a specified rule from one profile applies under another declared profile. It was scored as review required from a synthesized scope gap even though the rule's profile mismatch answered the specified question. The raw evaluator now preserves the caller's declared scope. A broad business question still needs an explicit coverage assessment in the application. An unknown jurisdiction or an unassessed statutory area may not receive clearance through this scoped result.

The [second observed score](../../runs/2026-12-11-mission/critical-second-score.json) retained all inputs, expected labels and severities. All 48 cases passed. Scoring began at 2026-12-11T16:46:11Z against evaluator SHA-256 `c13d43f96ceb0e10c10899787741081a1e1bc693514d0ab2ab003d9cb8a5d239`. These rates describe this finite benchmark and this evaluator build.

Append new or corrected suite versions with independent rationale when expectations change. Preserve the old lock and observed results. A repaired release candidate runs the full applicable lock with no dropped cases.

## Expansion benchmark

The additive lock `critical-expansion-v1` SHA-256 `d248d402bc3b6e77022225e54410128646785d3534eeb0b80c296ebe52d610af` was frozen at 2026-12-11T16:48:52Z. It retains all 48 original cases and adds 12 EU GPSR Article 19 cases and seven Taiwan PDPA Article 8 cases. Run it using `--lock research/benchmark/critical-expansion-lock-v1.json`. The [first expansion score](../../runs/2026-12-11-mission/critical-expansion-first-score.json) passed 67/67 with executable SHA-256 `d95b2aace574c05f47f8d0e17a7ca71aa732175378fc85a1d71b70e3481ef741`. It observed false clearance 0/25, missed blockers 0/6, false certainty 0/20, useful determination 42/42 and replay agreement 62/62.

The expanded suite scopes Taiwan's rule to the Article 8 direct-collection duty as in force from 15 March 2016. Unknown waivers, Article 9 indirect collection, and pre-effective historical coverage remain distinct test cases. The EU GPSR suite targets ordinary online offers by economic operators with consumer and sector applicability established by the caller. It checks required listing fields, legal warning-language requirements, Art 4 targeting, modern application time and Article 51 uncertainty separately.
