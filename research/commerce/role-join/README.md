# Who actually processes the order?

[繁體中文](README.zh-Hant.md) · [Decision rule](../record/role-reconciliation.md) · [Frozen plan](plan.md) · [Scores and disagreements](scores.json)

**Private synthetic machine trial, 17 December 2026.** In case `direct-F`, one organization holds 1% of the end user and appears in the supplied blocked-owner set. The owner also processes the equipment. The end user stays below the modeled ownership threshold. The processor's participation still requires a separate internal hold. Both the original role review and the wider review sent the file to a person without that hold. The correction pauses both and identifies the processor record for sanctions counsel. Neither build authorizes any action.

## Results

Among 108 valid packets, the original build missed 39 required role holds. In 21 of those cases it referred the file for human review, in 17 it asked for evidence, and in one it required reassessment after the fact. The last two responses also delayed the file, but failed to preserve a mandatory stop. A separate principal objection in `covered-and-hit` caught one of the 39. The two layers overlap and their errors cannot be added.

| Measure | Required | Original `993c717` | Revised `fee4df6` |
| --- | ---: | ---: | ---: |
| Role files held | 57 | 18 | 57 |
| Wider principal files held | 58 | 20 | 58 |
| Individual roles held | 59 | 9 | 59 |
| Correct record and alias shown at each desk | 57 | 0 | 57 |
| Eligible role files sent for human review | 24 | 24 | 24 |
| Eligible principal files sent for human review | 22 | 22 | 22 |
| Malformed packets rejected at each entry point | 9 | 9 | 9 |

The revised classifications agree with all 108 valid judgments at both levels and all 1,080 individual role judgments. No defined control received an inappropriate stop. All 24 slot inquiries were retained, including ten alongside holds. Both versions kept the nine intentionally omitted verification records open. Each version returned 324 sets of four false permissions across order, role and principal reports.

The original 50 missed role positions spanned 43 packets. It marked 42 positions supported and left eight open. Of 47 packets requiring an explicit match, eight were already held at the role-file level for some other reason. This is why whole-file counts understate omissions. The 57 required **record matches** are distinct from the 57 required **role-file holds**. Records include repeated observations and multiple roles per packet. There were 38 matches to reported IDs and 8, 4 and 7 matches respectively in the first three derived tiers.

## Comparison

The complete conventional register, implemented independently in [worksheet.py](worksheet.py), agreed with the hand judgments before testing. It adds each newly covered shareholder's immediate interests once, checks each active record against the exact organization digest and order scope, and compares the IDs. Removing only this last role comparison reproduced the original handoffs and individual role classifications exactly. The demonstrated benefit is doing this reconciliation. A competent existing register can do it with the same information. No evidence here establishes comparative speed, cost or professional reliability.

The cases exercise four additional positions, mapped order positions, exact and just-below thresholds, multiple tiers and cycles, controls with similar names, an authorization limited to the target, negative nexus, missing proofs, contradictory instructions, expiry and withheld or later opinions. A target repeated in another role retains its own assessment. A stale identity or proposal digest warrants inquiry. A separately bound active adverse instruction can still hold the internal file. These choices implement the fixed rule. They decide no legal status.

Review cutoffs were 14 December 2026 for action on 15 December, reversed for two retrospective packets. All eight timing or access comparisons preserved the visible decision content and identical principal results. Six changed the private role receipt and whole-response hashes. **Keep these hashes internal.** The wider internal result now includes the alias and record ID. A recipient seeing only an order result, a technical status, or a partial extract may miss a role hold. Default withholding is a declaration. The test covers no recipient-specific disclosure, access enforcement, delivery or withdrawal. A secret change absent from all submitted records cannot be discovered here.

In seven original findings an affirmative license sentence preceded a warning about an open premise. Their states were already open. The revision removes those sentences, identifies all three corroborated assertions of *no* matching license, and qualifies the narrower screens in the order and principal reports. A supported assertion can still coexist with expiry, refusal or a separate role hold. The caveat belongs with the result when read. Wording checks are diagnostic observations, separate from numerical decision errors.

## Reproduce privately

From the project root use the project Python environment, local Git history and the locally built `wse-commerce` kernel. Run the following commands in the included study directory layout. The first verifies saved records and regenerates the keys. The second also reruns both historical versions without changing the checkout.

```sh
python -B research/commerce/role-join/verify.py --records --case direct-F
python -B research/commerce/role-join/verify.py --check
```

[lock.json](lock.json) freezes 117 unique canonical packets by hash, judgments, timing pairs and the comparison without the join. Its SHA-256 is `96b07ca5124b6495301fbe4bb583005de5bf7967899d974beef788962618d79d`. The [generator](cases.py) reuses the unmodified fixture builder from the original build. [Original](first.json.gz) and [revised](revised.json.gz) compressed JSON retain the principal outputs, raw slot decisions and reasons, selected order findings, exceptions and full response digests. [Capture](capture.py) and [grading](grade.py) separate observation from scoring. In [scores.json](scores.json), `H>R` means a required hold went to human review. `Q` requests evidence, `T` requires reassessment and `X` rejects invalid input. Columns A through J follow the form in [cases.py](cases.py).

The evaluator had worked on earlier machine trials and the research paper. It knew the reported failure mechanism and original code. The revision identifier was known before the lock. The evaluator saw neither its implementation nor the discovering team's cases before sealing the supplemental key and preserving the first run. The full register and key have the same author. This is a targeted, correlated set of machine checks under the bounded US exercise. The comparator assumes the prepared documents and only covers these variations. The study cannot estimate field incidence, identify omitted parties, verify a sanctions list or establish validity of an actual license. The hashes record consistency and do not prove a trusted time of creation.
