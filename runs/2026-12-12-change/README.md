# ECO-17 · decision and release evidence

This record concerns [the executable successor](https://github.com/andydrewie/world-standards-engine/tree/67cd9281c2f2d16fec80b74444185b779241e549) to [PR #1](https://github.com/andydrewie/world-standards-engine/pull/1). See [PR #2](https://github.com/andydrewie/world-standards-engine/pull/2) for the final publication revision and hosted checks. [Contract](../../research/enterprise/acceptance.md) · [Source package and execution guide](../../cases/change/README.md) · [Migration](../../docs/MIGRATION.md) · [Inherited expectations](../../docs/research/inherited-review.md)

[Run manifest](manifest.json) · [GitHub rendering before the mobile text refinement](github-readme-preflight.json) · [Push verification](https://github.com/andydrewie/world-standards-engine/actions/runs/48876127403) · [PR verification](https://github.com/andydrewie/world-standards-engine/actions/runs/48876137674)

## Result

A fictional trial proposes R2 for 15 January 2027. Each run has one proposal and three assessed options. Select an issuer profile, inspect the mapped evidence and change what the team knows. Cost ranking applies only to eligible choices. At the starting price, the difference between R2 and R1 is NT$60,000. The lower price never cancels a mandatory constraint.

![Three knowledge snapshots from the UMC simulation](timeline.svg)

[English intake brief](umc-intake.md) · [Traditional Chinese revised brief](tsmc-controller-zh-Hant.md) · [Six assessment envelopes with dependency versions](assessments.jsonl) · [Replay and recovery report](replay.json)

The first change adds the correct safety sheet and written consent. The next changes one controller digest claim. The dependency check selected six changed findings across four transitions, with no missed or extra findings in this fixture. It held eight R1/B1 comparisons unchanged. This is a closed simulation, with no claim of automatic external monitoring. No operational decisions were issued.

## Run it again

Use the [standard setup](../../docs/REPOSITORY_SETUP.md). Run these commands at the repository root using a **new** output directory. The score and journal tools preserve existing destinations.

```sh
out=$(mktemp -d)
python -m tests.benchmark.change --output "$out/score.json"
python -m operations.change_replay --output "$out/replay.json" --journal "$out/assessments.jsonl"
python -m tests.explorer.check_change --screenshots "$out"
```

The journal holds the original record behind each image in the [timeline generator](timeline.py). Compare the request, source pins, selected evidence, evaluator-input hash and result. Full-record equality also requires the same evaluator binary. Browser screenshots depend on fonts, device scale and Chromium.

## Reliability within the frozen population

The critical [decision benchmark](../../research/enterprise/critical-v1.json) was committed at `f3b93e5` before scoring. The [first score](score-3b5153e.json) and [post-repair score](score.json) both retain 61 decisions and 13 invalid requests. Each decision checks proposal status, named findings, eligible and scored sets, and the selected choice or reason for no choice. No inherited case or severity changed. The sample is deliberately constructed. It cannot estimate real-world incident rates.

| Question | Observation |
| --- | ---: |
| Correct decision cases | 61/61 |
| Invalid inputs rejected | 13/13 |
| False clearance among positive R2 results | 0/17 |
| Wrongly admitted options | 0/124 |
| Missed named R2 blockers | 0/11 |
| Definitive answer despite required review | 0/22 |
| Correct cases with a determinate expected answer | 39/39 |
| Identical repeated assessment records | 61/61 |

## Defects found outside the frozen benchmark

**Incomplete package.** On `3b5153e`, removing the last observation or removing the site omissions produced two false clearances in two isolated challenges. The [reproducer](omission-before.json) identifies each affected conclusion and original result. The loader now suspends ECO-17 for an unreviewed package. [Four recovery challenges](../../operations/change_replay.py) cover both historical omissions, a dropped controller rule and a schema-valid weakened expression. All four stop before a conclusion and recover the intact result after restoration. The scope includes dated R2 selections from the replacement date, or all site questions for the omitted coverage list. Other workspaces remain independent.

**Profile switching.** On `97bdd04`, changing profiles discarded hidden overrides. Three initial [browser reproductions](profile-switch-before.json) led to a [nine-case independent review](profile-review.json). Six of six negative round trips falsely switched to ready. Three positive controls were stable. The repair keeps the original inputs until reset. All nine repaired round trips preserve decision IDs. The [live regression](../../tests/explorer/check_change.py) exercises these through the HTTP service. Any historical browser conclusion after switching away and back with a negative acknowledgment, ESH or lab input requires rerunning with the original selection. Direct CLI assessments were unaffected. No private data or external notifications were involved.

These drills use separate denominators. Eligibility proofs require the bridge to supply the correct facts, rules and gaps. Reviewer agreement here is machine review. Practitioner defect rates, operational detection times, deployed notification performance and forecast calibration remain unmeasured.

## Inspect the application

[First review](change-overview-desktop.png) · [After the controller update](change-reassessment-desktop.png) · [Statutory trace](change-source-desktop.png) · [手機版總覽](change-overview-mobile-zh-Hant.png) · [方案比較](change-options-mobile-zh-Hant.png) · [法規與證據](change-source-mobile-zh-Hant.png)

The browser checks exercise 1440 × 1000 desktop, 390 × 844 touch and a 320-pixel whole-site layout. The suite tests keyboard disclosure, scoped changes, stale result suppression, 503 recovery, malformed and stale export requests, bilingual briefs and CLI parity. The downloaded ZIP is rechecked with Arelle. These checks do not constitute an accessibility certification.
