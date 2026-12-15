# Can another reviewer recover the reason for a hold?

A reviewer may correctly pause a supplier advance and still miss a restriction. A reviewer may also recover the right decision after the deadline. The proposed comparison scores **the explanation, timing and staff effort separately**.

**All observations here come from fictional software tests.** No practitioner participated. No trial, outreach, use of customer data, payment or other commitment is authorized. These tests establish no savings, adoption or field accuracy.

[Blank training cards · 空白練習表](cards.md) · [Try the supplier example](../../../docs/TREASURY.md) · [Original acceptance](../acceptance.md) · [Other challenges](../README.md)

## Reproduce the independent comparison

With Python 3.12, run this command from the repository root. It uses the standard library and reads only the two adjacent CSV files.

~~~sh
python3 research/treasury/field/score.py
~~~

[The scorer](score.py) compares each [observed decision](observations.csv) and every [selected measurement](measures.csv) to the corresponding target. It reports each failed probe once and identifies failed measurements separately. It exits unsuccessfully if the known pattern of failures or the denominators change.

| Independent synthetic probes | First revision | Revised |
|---|---:|---:|
| Probes matching all expectations | 35/40 | 56/56 |
| Positive controls reaching discussion | 8/8 | 11/11 |
| Explicit stops observed when required | 12/12 | 15/15 |
| Other negative probes kept out of discussion | 15/18 | 28/28 |
| All negative probes reaching discussion in error | 3/30 | 0/43 |
| Rate-only observations matching the target | 2/2 | 2/2 |
| Individual measurements matching the target | 22/32 | 45/45 |

These rows overlap. The revised suite retains the first 40 questions and their expectations, adds information about commitments to the shadow examples, and adds 16 probes. The first 40 matched on the revised run. A probe tests a group of five or ten constructed reviews. Never count those reviews as independent professional observations.

**What is reproducible here?** The CSVs are a reduced transcription of the two independent machine runs on 15 December 2026. They contain newly written question summaries, normalized decisions, targets and all the scored descriptive measurements. The public score recomputes the comparison from those observations. The original workbooks, raw inputs, logs and private forms are outside this package. Recalculating the original spreadsheet formulas requires the separate materials.

- The target `discussion` requires the result that permits discussion only. The target `stop` requires an explicit stop. The target `exclude` accepts any recognized outcome except discussion. For `measure` the reviewer made no prediction about progression.
- In the observations, `discuss` represents NEXT, `decline` represents NO GO and `invalid` represents CHECK INPUT. The other results retain their ordinary meanings. A blank initial reading denotes a probe added later. An `unavailable` measurement records an empty output. A fraction such as `0/0` has no defined rate.
- In the measures, minutes mean person-minutes. The difference is ordinary minus assisted. The combined total includes shared study work once. Fraction numerators are the events named by the measure. Denominators are assigned pairs, scored reviews, required holds, non-hold references or commitments as appropriate. The two counts in `overrides-and-withdrawals` are separate.

### What broke and how to challenge it again

1. **Timing, probes 6–8.** Three shadow reviews initially qualified. One action day had already passed. In another, the evidence cutoff came after the day the judgments were sealed. A third handoff crossed midnight. All three stopped after the repair. Compare a historical replay in probe 4 with a current handoff in probe 5. Probe 19 accepts delivery at the deadline. Probes 41–43 require the handoff to precede commitment strictly. A tie leaves the order unknown.
2. **Effort after stopping, probes 9–10.** Both groups correctly stopped yet reported zero completed pairs out of five and lost four time measurements each. The revised run retained all five pairs, 39.5 ordinary minutes, 32.1 assisted minutes, a 7.4 minute difference and 89.6 minutes including 18 shared minutes. Probe 10 still recorded one omitted restriction in five assisted reviews. Probe 35 distinguishes unknown time from zero. Keep partial work separately when totals are unavailable.
3. **Missing opportunities, probes 25–28 and 53.** No required hold leaves the missed-hold test unanswered. An all-hold group has no denominator for false holds. One unnecessary ordinary hold among four non-hold references remains visible. The same assisted error prevents progression. No commitments leave timeliness untested.

### Related checks on the private materials

A separate maintainer run used LibreOffice Calc to recalculate 204 synthetic variants with 508 expected cell values. Of these, 29 variants with 177 expectations ran again as individual protected copies. The grouped method isolated cases by qualifying sheet references in small batches. That method tests calculations while the separate files exercise layout, protection and validation settings. Neither count adds independent cases to the table above.

The first completed maintainer check matched all 176 decision codes but only 416 of 418 cell expectations. Two expectations incorrectly dropped a still-valid required hold after another response became invalid. Preserving that denominator gave zero misses among one scored hold. The input error still prevented progression. After correcting those two expectations, 418/418 matched on the same inputs.

Page counts alone missed a warning on both ten-case print proofs. Comparing every fixed string to its printed page recovered 1,092/1,092 entries across 38 pages in four revised proofs. A separate guide revision clarified packet release time and which result to score. The workbook calculations were unchanged and the earlier scores were retained. Text extraction cannot verify legibility. Excel, assistive devices and real working conditions remain untested.

## Replay nine fictional handoffs

After [building the local evaluator](../../../docs/REPOSITORY_SETUP.md#run-a-reviewed-checkout), run the following command from the repository root.

~~~sh
.venv/bin/python -B -m research.treasury.field.training
~~~

[The exercise](training.py) evaluates and replays nine examples using the existing treasury evaluator. It compares the first full result's top-level `cutoff`, `actionDate`, `status`, `handoff`, `historicalOnly`, `excludedLater` and reasons against fixed expectations. It also checks that approval, execution and publication permissions stay false.

The fourth and fifth examples both keep the dated referral and require reassessment. In the fourth, two later records appear in the file. In the fifth, the supplied register indicates a newer version even though the file contains zero later records. The receiver then checks the separate [limit example](../../../cases/treasury/limit.json) using the [same statement](../../../cases/treasury/register.json) on two dates. A hold on 16 December becomes a request to reassess on 17 December. Both comparisons preserve the original hold and its reasons. None authenticates the register.

## How the proposed comparison would work

Before seeing outcomes, fix the starting point, eligibility, policy version, time zone, review interval, follow-up period and exclusion rules. A separately authorized study would take five consecutive eligible changes, one first changed revision per proposal. Retain the ordinal list including exclusions with reasons, withdrawals, failed runs and missed reviews. Keep each later site and each stage separate. A ten-case closed replay would precede any proposed ten-case shadow comparison. Ordinary controls continue throughout.

- Give the ordinary reviewer and a separate reference reviewer identical frozen evidence. Preserve the first ordinary answer and independent reference without exposing either to the assisted reviewer. Seal the whole batch before assisted release for replay. For shadow comparison, seal each case before its own assisted release.
- Give both groups equal review windows starting at their respective packet releases. Delayed access does not reset the deadline. Measure the first complete staff handoff. Track idle waits separately. Establish event order and authority independently. The spreadsheet cannot detect a premature release followed by a delayed opening.
- Remove identifying method labels, randomize presentation order and compare both responses with the sealed reference before unmasking. Require the dated basis, every restriction, retained support, changed evidence, next role and authority boundary. Preserve disagreements and corrections separately. Rerun the same input on the same build.
- Count each person's preparation, review, corrections and follow-up once. Include setup and training for each method. Track shared scoring work separately. Count repeat draft requests after the first round. Send nothing.
- Stop for broken blinding, untrusted records, lost permission, disclosure, stale work treated as current or a missed mandatory restriction in either method. Keep all incurred effort and the initial record. A complete, safe comparison with correct assisted reasons, matched reruns, a tested hold, no false assisted holds, fewer assisted minutes, no additional repeat rounds and a willing owner permits discussion only. Unresolved disputes prevent progression. Willingness and voluntary return with a different proposal are separate observations.
