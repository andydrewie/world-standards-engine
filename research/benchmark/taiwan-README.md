# Taiwan release verification

The frozen fixtures were independently adjudicated against the cited original-language provisions and public issuer records before scoring the assessments. The expected outcomes cover public evidence and explicitly hypothetical controls.

| Check | Fixed cases | Scope |
| --- | ---: | --- |
| Core service repairs | 6 | Conflicting claims and their contributors, a historical visibility gap, a disputed exemption and replay dependency, a historical settled exemption, and an independently out-of-scope actor. |
| Taiwan issuer rules and retained suites | 107 | The 91 established cases and 16 Taiwan cases. The added cases include ordinary and exceptional approval routes, local filing and comparative requirements, the assurance phase transition, and the limited scope of the Taiwan Stock Exchange exemption. |
| Japan installation provisions | 8 | A dedicated fixture covers notice, the waiting period and shortening, and alternative statutory routes. |
| Company workflows | 22 | Both issuers, three workflows, public and hypothetical inputs, changed reporting boundary or method, separate Taiwan and Japan contexts, and exact repeat evaluation. |
| Dated company workflows | 6 | Both issuers at a cutoff preceding the modeled Taiwan rules, between Form 20-F publications, and preparing the FY2026 requirements in 2027. |
| Reporting currency role | 2 | Both issuers’ real USD convenience translations remain visible alongside the TWD presentation currency. The original financial assertion still requires TWD. |
| Explorer | 2 viewports | English desktop and Traditional Chinese mobile exercise the actual HTTP service in Chromium, including company and scope changes, downloaded decision briefs, and recovery from an evaluator outage. |

Run from the repository root with the built Lean evaluator available.

```sh
python -m tests.benchmark.taiwan_core
python -m tests.benchmark.run --lock research/benchmark/taiwan-expansion-lock-v1.json
python -m tests.benchmark.run --lock cases/taiwan/network/japan-benchmark-lock-v1.json
python -m tests.benchmark.taiwan_workflows --interface
python -m tests.benchmark.taiwan_workflows --dates
python -m tests.benchmark.taiwan_workflows --scope
python -m tests.explorer.check_taiwan
```

The first workflow score recorded two unsupported financial-only selectors and two Article 9 applicability discrepancies. The separately pinned interface overlay identifies the financial-only alternative selected by the final UI. The original lock, original score, severity classifications, all 22 cases, and substantive expected results are preserved. Run the workflow benchmark without `--interface` to compare against the original option IDs. [Original workflow score](../../runs/2026-12-11-taiwan/workflows-benchmark-first-score.json)

The reporting assertions independently verify the FY2025 consolidated asset values from both public Form 20-F filings with their precise facts, CIKs, TWD units, periods, and filing digests. OIM represents the original 31 December 2025 reporting instant at midnight on 1 January 2026. UMC’s 2025 Sustainability Report, printed p. 214, identifies the broader denominator boundary. TSMC’s 2025 Sustainability Report, printed p. 97, identifies the AR6 method transition. A like-for-like series requires a supported bridge. Both scope gaps remain visible alongside the disclosed values. [Pinned source assertions](taiwan-workflows-v1.json)

Practitioner review of the modeled requirements remains pending. Processor outcomes, Lean proof scope, company source quality, and review status are separate gates.
