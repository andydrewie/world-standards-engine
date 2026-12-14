# Supplier advance corrections · 14 December 2026

**Keep the earlier determination. Reassess the current payment terms.** These checks use [fictional records](advance-reviewed.json) and the [illustrative buyer policy](advance-receipts.json). The dates after 14 December are simulated. No live payment, adoption or practitioner review is established.

## Later payment terms

At `8960b64c3555fcf9d41c240b8850bb5d73c53a10`, the 14 December review of the complete history returned `human-review` and `excludedLater = 0`. That count covered assertions only. A recipient relying on it for freshness could overlook a new beneficiary and an increase above the buyer’s limit.

The [reader](../../wse/atlas.py) now reports the number of later transaction snapshots separately. Retain the earlier report for history. Reassess from the latest available packet before a current referral if either count is positive or a legacy report lacks the snapshot count.

| Cutoff in December | Later assertions | Later snapshots | As-of finding | Visible packet SHA-256 prefix |
| --- | ---: | ---: | --- | --- |
| 14 | 0 | 2 | Human review, 12 supported | `7d50ce2aaac6` |
| 15 | 0 | 1 | Investigate, seven reopened | `23696c7549a9` |
| 16 | 0 | 0 | Hold, USD 10,000 above the limit | `762fe73747f1` |

For all three cutoffs, removing only the new count reproduced the original canonical result on the same binaries, including the visible packet, evidence, Lean inputs and disposition. The [archived examples with full digests](advance-example.json) replayed byte for byte. A separate regression adds a later adverse assertion and checks both counts at the previous and latest cutoffs.

## Expiry and account changes

In a separate A10 test, a confirmation valid through 17 December falls short of the 18 December payment. At the baseline, a changed account with a newly confirmed scope or a same-day withdrawal still prompted renewal of the expired evidence. Both findings remained unresolved. Discard that renewal advice for mismatched or withdrawn records. The corrected prompt asks the reviewer to check account ownership and confirm the exact instruction through an independent contact. A matching record whose only gap is expiry still prompts renewal.

## Reproduce

After [setup](../../docs/REPOSITORY_SETUP.md#run-a-reviewed-checkout), use the [CLI walkthrough](../../docs/standards/advance.md) and run the [regressions](../../tests/atlas/test_advance.py) from the repository root.

~~~sh
python -m unittest tests.atlas.test_advance
python -m wse.atlas_advance | cmp - research/atlas/advance-example.json
~~~

Local checks used Python 3.12.14 and the existing Lean executables. Their SHA-256 values identify this build. A different build can change a binary receipt.

| Binary | SHA-256 |
| --- | --- |
| `wse-evidence` | `c0d874abc7b0b35ca66fd6c8e0d13e2609b8ffc17adc5b9910885e4870e84a6e` |
| `wse-eval` | `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e` |
