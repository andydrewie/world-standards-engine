# Can a second reviewer pick up a changed payment?

**[Public findings · 公開研究](publication.md)** · [Saved cases](examples/) · [Reproduce failures](replication/) · [Two mandates](mandates/) · [Check the measurements](field/)

The local evaluator can preserve a dated decision, identify the changed instruction, explain a mandatory restriction, test three alternatives and recheck an exported result. It has **no payment or approval authority**. Real effort, institutional reliance and adoption remain unmeasured.

[Run the case](../../docs/TREASURY.md) · [Replay and inspect JSON](../../runs/treasury/README.md) · [Acceptance](acceptance.md) · [Additional safeguards](hardening.md) · [History](queue.md) · [Architecture decisions](decisions.md) · [Long-term research](../../docs/JUDGMENT.md)

## Acceptance evidence

[Five deliverables and integration results](validation.md) · [Sensitivity to the board mandate](validation.md#what-a-change-in-intent-actually-changes)

| Work | Inspect | Boundary |
|---|---|---|
| Inventory | [17 domains, eight routes, ten families and ten supplier layers](../../docs/TREASURY-AUDIT.md) | 957 directory entries. 344 have 744 prompts. The other 613 are lookup entries. The rule inventory counts 59 distinct declarations across 113 memberships. |
| Buyer checks | [P1–P5](../../docs/TREASURY-PARTY.md) and [C1–C7](../../docs/TREASURY-CAPITAL.md) | Twelve additional tests of structured records. They confer no new legal coverage. |
| Evidence and history | [Independent challenge](challenge/README.md) · [Buyer cases](crosscheck/README.md) · [Receiver](receiver/README.md) | Tests with supplied data cannot authenticate a physical counterparty, screen a live transaction or establish contractual enforceability. |
| Handoff | [Lean targets and recheck](guard.md) · [Decision exchange](../../docs/treasury-v1.json) · [Browser review](usability.md) | The four proofs concern the instruction produced from three correctly supplied flags. Python handles the buyer facts. |
| Reuse | [Six requests, two other decisions](../../docs/TRANSFER-REVIEW.md) | A capacity reservation and lot installation reuse dated results. The buyer policy applies only to the treasury case. |
| Professional pilot materials | [Bilingual practice cards and scoring checks](field/) accompany the public observations. Original pilot workbooks remain separate. | The guide and templates are for separately authorized use. No field data, contact or payment. |

## Keep first failures visible

| Synthetic suite | Initial observation | Recheck |
|---|---|---|
| 79 original cases | 73/79 detailed matches, 79/79 correct handoffs or rejections. Six differences concerned time, bounds or conservative rechecking. | Keep the original 73. An explicit later reading explains all six. No missed specified restrictions among 23. |
| 14 replacement histories | Nine out of 13 ineligible histories incorrectly reached referral because replacement removed prior facts. | 14/14 exact. All nine malformed histories rejected. No improper referral among 13. |
| 66 buyer challenges | Eight improper referrals among 47. One of 29 required reasons missing. | 66/66 exact. No improper referrals, missed reasons or replay drift in this set. |
| 40 transfers | One placeholder custodian passed. One malformed file was treated as missing. | 40/40 exact. No improper referrals among 34. All 14 invalid cases rejected. |
| Independent workbook review | 35/40. Late handoffs qualified and stopped groups lost their measured effort. | 56/56 on an expanded set. None of 43 negative inputs reached discussion. |

Counts represent directed synthetic tests with overlapping records. Do not add these denominators together or interpret them as field accuracy. Preserve every disagreement, including those attributed to earlier expectations.

## The next test

A separately authorized team would take five consecutive eligible redacted changes under local custody. Seal the ordinary answers and independent reference for all five before exposure. Score the precise reason, the current handoff, missed and unnecessary holds, avoidable repeated requests and all staff time including preparation. Keep ordinary controls in force. Preserve stopped cases. A missing opportunity to test a hold or false hold leaves the respective rate unmeasured.

A workbook indication of NEXT permits discussion only. Require complete measurements, correct assisted actions and reasons, matching replays, at least one required hold, no missed restrictions in either group, no false WSE holds and no unresolved disputes or stops. Record ordinary false holds separately. Require less total assisted staff time, no increase in total repeat rounds and a willing owner. A later proposal would require each of three independent sites to pass a ten-case closed replay and then ten separate shadow reviews. Workbooks and sites must stay separate. No site or team has agreed to this proposal.

## Reproduce locally

Use the [candidate setup](../../docs/TREASURY.md) and repository [validation prerequisites](../../docs/REPOSITORY_SETUP.md). The full suite also requires the retained reporting taxonomies, Playwright 1.62.0 and Chromium. Use the pinned Lean version. Check the [original conditions](acceptance.md) before comparing revisions.

~~~sh
sha256sum -c research/treasury/acceptance.sha256
python -m research.treasury.schema --check
python engine/check_treasury.py
python -m unittest discover -s tests/atlas -p 'test_treasury*.py' -v
python -m unittest tests.atlas.test_transfer_review -v
scripts/verify
~~~

The private handoff contains the complete run logs, independent first and subsequent measurements, screenshots, blank kit and source archive. Earlier measurement artifacts are retained for diagnosis only.
