# A new production proposal through the decision room

**A roster withdrawal changed the recommended plan while the recorded choice survived.** On 12 December 2026 an independent machine evaluator followed [the published guide](../../../docs/BOARD.md) in fresh local checkouts of [e6245de](trial-e6245de.json) and [49a191f](trial-49a191f.json). Both runs passed. This exercise uses the live local application. The public reader contains precomputed examples.

The evaluator entered `WISTRON-FLOW-9` from a blank form, selected Wistron and identified the [Hukou facility](BASIS.md). The tooling commitment, prices, roles and nine initial evidence records are synthetic. For ordinary Taiwan manufacturing shifts the exercise uses the 46-hour monthly limit and assumes no union, documented labor-management conference consent and workplace announcement. The scope excludes actual spend authority and company participation.

| Evidence cutoff | Material information | Result |
| --- | --- | --- |
| 8 Feb 2027 | Weekend conversion needs 2,762 monthly overtime minutes. Two other plans fit. | Two minutes over the limit blocks the proposal. Speed favors parallel teams at 24 days and TWD 129–147m over phased conversion at 43 days and TWD 118–126m. |
| 9 Feb | A factual objection asks whether required travel was counted. A conflicting log follows. | Only the parallel roster loses support. The phased plan becomes preferred. |
| 10 Feb | A reconciled schedule includes travel. Finance records dissent over the extra commitment. | The parallel plan regains support. The simulated chair chooses it conditionally, assigning two owners and due dates. |
| 11 Feb | A new browser session reopens the saved JSON, regenerates the brief, completes the prerequisite and withdraws the roster after another discrepancy. | The phased plan is preferred again. The prior conditional vote, dissent, completed check and open follow-up survive. No execution permission follows. |

All three revisions changed one finding and preserved 26. Inspection covered the English decision log at 1480 × 980 and Traditional Chinese reassessment at 390 × 844. The latter is a Chromium viewport, without a physical handset. Entered English text remains English. Browser and CLI produced equal structured histories, byte-identical bilingual briefs and identical XBRL archives at both the decision and withdrawal. Arelle loaded 20 mapped facts per export with no diagnostics. The CLI also rebuilt the entire four-version history from the submitted proposal and seven subsequent events. Build receipts can differ across machines.

## Repeat with a new output directory

Start the local server from the revision under test using the guide above. In another shell in that same checkout, run the following with Python 3.12, the application dependencies, Playwright 1.62.0 and a local Chromium installation. The script accepts `--chromium PATH` and `--python PATH` for a separate browser or application environment. For an older checkout, pass the path to this script from the release containing it.

```sh
python research/board/challenge/trial.py --port 3000 --out /tmp/wse-trial-new
```

The output contains screenshots, proposal, events, regenerated briefs, exports and a checksum receipt. The two attached receipts used Lean 4.24.0, Python 3.12.14 and Chromium 156.0.8078.79. The tests used separate checkouts of the published Git objects and ports 3401 and 3402. The initial dependency install lacked network access and succeeded through the authorized path. A prepublication CLI attempt had failed while the brief module was absent. During script preparation, a locator selected a hidden field from the prior form. The reproducer selects visible controls. Both published trials completed without these errors. The form assigns stable plan IDs automatically. This is a reproducibility test separate from the [46 fixed observations](lock.json) and practitioner review.
