# Independent reporting verification

The [reporting lock](reporting-expansion-lock-v1.json) preserves the 67 cases in the earlier expansion. It adds 24 independently adjudicated cases for the financial rule, environmental rule, and their interaction. Expected outcomes, severity, and rule fingerprints were frozen before scoring.

```sh
python tests/benchmark/run.py --lock research/benchmark/reporting-expansion-lock-v1.json
```

## Source basis

The financial cases test the two most recent fiscal year ends and the separate audit requirement under 17 CFR §210.3-01(a). Paragraphs (b) and (c) exclude Form 10-K from the older-pair option. Item 8(b) of Form 10-K supports the narrower rule's non-applicability when an eligible smaller reporting company elects Article 8. The alternative Article 8 statements remain outside this benchmark. The independently acquired March 31, 2026 eCFR page has SHA-256 `66c50f08889535238b54818b139831d9bba3c8d63ec90c6e4cfec8cc430e5a06`. Normalized paragraphs (a), (b), (c), and (g) match the December 8 edition represented in the frozen suite. [March eCFR](https://www.ecfr.gov/on/2026-03-31/title-17/section-210.3-01) · [SEC Form 10-K](https://www.sec.gov/files/form10-k.pdf)

The environmental cases test the conjunction of 30 mmBtu/hr and 25,000 metric tons CO₂e inclusive for the specified stationary-combustion route where neither §98.2(a)(1) nor (2) applies. For this synthetic first-year January 2025 facility, §§98.3(b)(2) and (b)(6) supply the covered period and October 30, 2026 deadline. The relevant signed and dated certification is a distinct report condition. The measured or reviewed emissions, capacity, report contents, and planned submission date represent separate evidentiary predicates. [40 CFR §98.2](https://www.ecfr.gov/on/2025-03-31/title-40/chapter-I/subchapter-C/part-98/subpart-A/section-98.2) · [40 CFR §98.3](https://www.ecfr.gov/on/2026-03-31/title-40/section-98.3)

The raw engine cases isolate the stated translation and aggregation. The normal-path cases separately test how validator results, genuine issued taxonomy facts, and the native inventory affect a decision. The synthetic review-replay fixture pins the adjudication and expected affected set for an in-memory catalog review revision. [Independent review replay fixture](reporting-review-flow-v1.json)

Provision the issued taxonomy profile before scoring the four frozen workflow cases. This command uses the published CLI, compares each unaffected finding with baseline, and repeats each input to check canonical replay. [Workflow lock](reporting-workflow-v1.json) · [Issued taxonomy provisioning](../../adapters/issued_reporting/README.md)

```sh
python -m tests.benchmark.reporting_workflow
```
