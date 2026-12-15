# Can the next reviewer use this result?

[Inspect the first and corrected captures and repeat the comparison](../replication/)

A saved answer can be accurate for the day it was made and unsafe to reuse today. A second machine reviewer fixed [40 expected transfers](expected.json) using [14 synthetic requests](requests.json.gz) before comparing the receiver. The [regression test](../../../tests/atlas/test_treasury_handoff.py) checks both hashes, regenerates the receipts locally and replays the transfers.

| Check | [First receiver](first.json) · `ec0cc1c` | [Revised](revised.json) · `d56614b` |
|---|---:|---:|
| Exact outcome and reasons | 38/40 | 40/40 |
| Referral despite ineligibility | 1/34 | 0/34 |
| Invalid documents accepted | 2/14 | 0/14 |
| Missed reassessments | 0/17 | 0/17 |
| Missed hold | 0/1 | 0/1 |
| Incorrect hold | 0/25 | 0/25 |
| Any authorization | 0/40 | 0/40 |
| Differences across repeats or API and CLI | 0/40 | 0/40 |

**r34** supplied a statement file containing `null`. The receiver initially treated it like an absent file and issued a reassessment. A supplied file must be an object. An omitted statement still requires reassessment. **r35** used `na` for the custodian on a referral-eligible review. The revised parser rejects this missing identifier.

The corrected distribution is 17 reassessments, 14 rejected submissions, six referrals, two evidence requests and one hold. The comparison used the application entry points, eight additional fresh command processes and 39 typed comparisons. A typed missing value alone cannot distinguish an omitted file from a file containing `null`. Independent checks on the same build also matched 234 fields across 26 dated payment descriptions. All 14 earlier-build receipts failed exact replay on the replacement build. These are additional checks on overlapping examples.

**r37–39** expose what remains outside the model. A custodian may be the transaction maker or the stated name and reference may have been substituted. The receiver compares the declared name with the review authors. It cannot verify a person's appointment, the authenticity of the channel, the actual date or whether the file includes everything. Require independent custody and separation of duties before any field use.

Run `python -m unittest tests.atlas.test_treasury_handoff tests.atlas.test_treasury_receiver -v` with [local setup](../../../docs/TREASURY.md). Use the private verification package for the independent scorer, both raw runs, payment checks and the prior-build comparison.
