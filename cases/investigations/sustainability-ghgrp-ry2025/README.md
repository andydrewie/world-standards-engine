# U.S. greenhouse-gas reporting for a new stationary-combustion facility

## Decision and rule

A fictional manufacturer is deciding on its 2025 financial and facility reporting plans on March 31, 2026. EPA’s reporting boundary is the subject U.S. facility and its owner or operator. The financial filing has its own registrant and reporting group. Approval of the financial filing gives no evidence that the EPA packet is ready or that the facility meets the emissions threshold.

The narrow stationary-combustion route under § 98.2(a)(3) requires both an aggregate maximum rated heat input of **at least 30 million Btu per hour** and combined stationary combustion emissions of **at least 25,000 metric tons CO₂e per year**. The facility must fall outside the alternate routes in § 98.2(a)(1) and (a)(2). The package requires independent classification of those routes and any prior reporting history under § 98.2(i). A below-threshold result only excludes this entry route. [March 31, 2026 Subpart A](https://www.ecfr.gov/on/2026-03-31/title-40/chapter-I/subchapter-C/part-98/subpart-A)

The facility first operated in January 2025, so the first report covers January through December under § 98.3(b)(2). The February 27, 2026 final rule establishes **October 30, 2026** as the deadline for reporting year 2025. The scope also requires independent support for the applicable facility and unit content, the designated representative’s signed certification, and an electronic submission plan. The amendments proposed in September 2025 do not themselves establish a change to these requirements. [Published final rule](https://www.govinfo.gov/content/pkg/FR-2026-02-27/html/2026-03995.htm) [Applicable Subpart C report content](https://www.ecfr.gov/on/2026-03-31/title-40/section-98.36)

## Evidence and expected outcomes

The capacity metric comes from the in-scope equipment registry and manufacturer’s maximum heat input ratings. The emissions metric covers CO₂, CH₄ and N₂O across the facility’s in-scope stationary units using § 98.2(c). It excludes biomass CO₂ and includes biomass CH₄ and N₂O. An unproven vehicle, unit, facility boundary, emissions method or gas conversion cannot establish a threshold. The bridge preserves the supplied exact quantity or uncertainty interval, authoritative unit, scope and method. Independent reviewers establish calculation conformity and applicable unit-level records. Independent review checks the § 98.30 source category and applies the portable-equipment, emergency-equipment, irrigation pump, flare and Subpart D exclusions and any special treatment for hazardous waste and pilot lights. [Subpart A calculation provisions](https://www.ecfr.gov/on/2026-03-31/title-40/chapter-I/subchapter-C/part-98/subpart-A) [Stationary fuel combustion methods](https://www.ecfr.gov/on/2026-03-31/title-40/chapter-I/subchapter-C/part-98/subpart-C/section-98.33)

| Report plan and supplied facts | Scoped outcome and basis |
| --- | --- |
| Both thresholds met exactly, report ready and EPA submission dated October 30 | The plan meets this prerequisite. Both threshold comparisons include equality and the date is the legal deadline. |
| Either threshold established below its cutoff, with no other route or continuation under review | The stationary-only entry rule is inapplicable. Both thresholds must be met. |
| A measurement interval crosses one cutoff or the reviewed source classification is missing | The affected conclusion is unresolved. The evidence cannot establish whether the route applies. |
| Both thresholds met, with a late plan or a report known to lack the applicable signed certification | The prerequisite is unmet. Qualified preparation or a lawful change in the proposed date could address the gap. |
| Source terms are unresolved or a supported earlier snapshot omits the applicable edition | The relevant interpretation or edition gap must remain visible in assessment. |

The rule evaluates a plan. An actual receipt needs separate evidence from the authorized submitting representative. Report calculation, authority to sign, receipt, and unrelated permits or programs remain separately traceable.

## Reproduce and review

Run from the repository root with the pinned dependencies and built Lean runtime.

```sh
python -m adapters.issued_reporting provision
python -m wse formosa-us-annual-reporting
python -m wse formosa-us-annual-reporting --scoped-question
python tests/benchmark/run.py --lock research/benchmark/reporting-expansion-lock-v1.json
```

Use [the source record](sources.json), [the interpretation](interpretations.json), [the rule](rules.json), and [the package index](package.json) to inspect this investigation. The source records preserve URLs, acquired byte counts and SHA-256 digests. The Government Publishing Office explains the public-domain treatment of agency-authored U.S. regulatory text under 17 U.S.C. § 105. The package publishes original paraphrases and provenance rather than acquired website bytes. Practitioner review remains pending. [GovInfo copyright policy](https://www.govinfo.gov/about/policies#copyright)
