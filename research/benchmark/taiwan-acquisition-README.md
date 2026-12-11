# Taiwan acquisition benchmark

The independent adjudication covers provisions of Taiwan's Regulations Governing the Acquisition and Disposal of Assets by Public Companies. It uses the Chinese compilation dated 24 July 2025 and the issuer-accounting cross-reference. The benchmark cases specify whether a trigger applies and what the evidence establishes for each provision. They address hypothetical transactions only. [FSC operative text](https://law.fsc.gov.tw/LawContent.aspx?id=FL021987)

## Fixed case populations

| Population | Cases | What is exercised |
| --- | ---: | --- |
| [Independent adjudications](tw-related-party-acquisition-adjudication-v1.json) | 32 | Source-based cases for threshold selection, transaction classification, approval route and order, valuation, aggregate exclusion, and edition scope. These are portable reference cases. |
| [Workbench interface lock](taiwan-acquisition-interface-v2.json) | 18 | The fixed TSMC and UMC hypothetical transaction presets through the existing assessment interface, including dated uncertainty and a workflow replay for each case. |
| [Amount comparison lock](taiwan-acquisition-numbers-v1.json) | 14 | Thresholds and precision, limits, and category-specific aggregation using independently scoped normalized input amounts. |
| [Deferral lock](taiwan-acquisition-deferral-v1.json) | 4 | The alternative's eligibility and surviving Article 31 findings when prior events are absent, established with timely or late disclosure, or uncertain. |

The 32 source adjudications remain unchanged. The executable populations use different input forms and report their own denominators. Their references to the source cases identify the reasoning exercised. Several source cases, such as nonstandard share par, exact historical boundary rules, and raw typed records for completed prior transactions, remain available for further implementations.

The [first pre-score interface candidate](taiwan-acquisition-interface-v1.json) used the NT$56 billion baseline amount for the five-year cost-review exemption case. Before any score, integration specified a separate NT$200 million property purchase for that case and clarified that the documented exemption and unrelated-property paths can meet the scoped question. The v2 lock retains every case and severity. The earlier candidate is preserved with a hash and rationale.

## Reproduce

From the repository root with the pinned Lean executable built:

```sh
python -m tests.benchmark.taiwan_acquisition --check-lock
python -m tests.benchmark.taiwan_acquisition --numbers
python -m tests.benchmark.taiwan_acquisition
python -m tests.benchmark.taiwan_acquisition --deferral
```

The scoring commands support `--output <new-path>`. The workflow scorer reads structured assessments and compares predetermined findings. It counts false clearance and useful determinations only where the board outcome was independently specified. It checks each frozen finding, including for cases where only particular provisions were adjudicated. The normalized threshold scorer is separate from the Lean evaluator. It cannot establish that a raw prior transaction met the legal category, identity, or preceding-year admission conditions used to supply its input.

The [first observed workflow score](../../runs/2026-12-11-taiwan-acquisition/workflow-first-score-v1.json) passed all 18 cases with executable SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`. It observed false clearance 0/7, missed blockers 0/1, false certainty 0/8, useful determination 8/8 and repeat agreement 18/18. The [independent amount comparison score](../../runs/2026-12-11-taiwan-acquisition/numbers-score-v1.json) passed all 14 cases. These are observations within the locked test populations.

## Deferral correction

The four deferral expectations were frozen before the repair. The [baseline at fc8c1de](../../runs/2026-12-11-taiwan-acquisition/deferral-baseline-fc8c1de-score.json) passed 1/4 and observed two false clearances among four positive determinations. It erased applicable findings in the documented case and cleared two alternatives with a late filing or uncertainty about an existing event. After the repair, the [same deferral lock](../../runs/2026-12-11-taiwan-acquisition/deferral-score-v1.json) passed 4/4, with zero false clearances among two positive determinations and replay agreement 4/4.

The original 18 workflow cases and 14 amount comparison cases also passed after the repair. [Workflow score](../../runs/2026-12-11-taiwan-acquisition/workflow-score-v1.json) · [Amount comparison score](../../runs/2026-12-11-taiwan-acquisition/numbers-score-v1.json)
