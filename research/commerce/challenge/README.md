# Would a careful reviewer have caught the same problems?

**Yes, on the selected cases.** The conventional worksheet and WSE each matched all 60 initial requests. A separate AI reader matched 24 shorter evidence cards and eight financing cards. A further diagnostic review then found **five errors in twelve new requests** in the first WSE build. One missed a mandatory hold. Another incorrectly referred a proposal after a backup supplier's country changed. Repeating those twelve checks with fresh records under the revised policy resolved the five errors. A later build introduced two false alarms. The [access comparison](#when-does-a-private-record-change-the-answer) preserves the regression and its repair.

[What failed](#what-failed-after-the-initial-comparison) · [Initial score](first-summary.json) · [Revised score](second-summary.json) · [Evidence judgments](observations.tsv) · [Funding arithmetic](funding.md) · [Run the checks](#reproduce-the-study)

The cases concern a fictional US transfer of 800 AC-8 units to a Singapore distributor and a separate USD 35,000 advance to a US supplier. The decision date is 15 December 2026. A referral asks a person to review the proposal. Every returned decision denied approval, authorization, execution and publication.

## First comparison

The [first lock](concepts.json) covers the [design](design.md), [earlier studies](prior.md) and [20 conceptual pairs](scenarios.tsv). The assessor then recorded [assumptions](assumptions.md) before receiving the final interface. The 20 pairs were hypotheses. The final comparison tested scoped evidence on two actions and three financial questions. It did not test every hypothesis. In particular, carbon consistency, cryptographic grants and issuer identity have separate evidence elsewhere in the project.

A separate machine assessor received the public baseline, the proposed policy and the two raw fictional examples. The assessor wrote the [evidence judgments](observations.tsv) and [money key](funding-reference.csv) before reading the candidate implementation or its decisions. The integration owner received the [executable lock](lock.json) on 17 December 2026 at 10:47:58 UTC. Its SHA-256 is `b5175ad14d8b05cb619ef7eb8eeb0b7be952e6a2bb279e4f2fa4fe984bbf3666`. The earliest candidate evaluation started at 11:05:02 UTC. File hashes establish identity against retained copies. The separate reviewers shared a workspace. No independent time service, practitioner or customer witnessed this process.

| Primary measure | Capable checklist | WSE first | WSE revised |
| --- | ---: | ---: | ---: |
| Correct instruction or controlled rejection | 60/60 | 60/60 | 60/60 |
| Missed mandatory holds | 0/13 | 0/13 | 0/13 |
| Unwarranted holds on other valid requests | 0/41 | 0/41 | 0/41 |
| False alarms on proposals eligible for review | 0/16 | 0/16 | 0/16 |
| Eligible referrals delivered | 16/16 | 16/16 | 16/16 |
| Improper referrals among ineligible requests | 0/44 | 0/44 | 0/44 |
| Incorrect referrals among actual referrals | 0/16 | 0/16 | 0/16 |
| Requests for evidence | 24/54 | 24/54 | 24/54 |
| Required reassessment identified | 1/1 | 1/1 | 1/1 |
| Malformed inputs rejected | 6/6 | 6/6 | 6/6 |
| Named blocking findings missed | 0/13 | 0/13 | 0/13 |
| False certainty on gaps and conflicts | 0/32 | 0/32 | 0/32 |
| Matching positive evidence findings | 699/699 | 699/699 | 699/699 |
| Divergent replies on exact repetition | 0/60 | 0/60 | 0/60 |

**What those numbers mean.** The 54 valid requests contain 36 variants of the shipment and 18 of the advance. The six remaining requests deliberately violate the contract. The 738 adjudicated link states comprise 699 supported, 26 open and 13 blocking, including six conflicts. All matched. Two cases show an independent gap alongside a known blocker. A request for evidence in place of a mandatory hold would fail. The [grading tests](test_grading.py) exercise that distinction and show why withholding everything also fails.

In E25 and E26 the reconstructed earlier view refers the proposal to a reviewer. E25 now requires reassessment because the action date has passed. E26 adds a late, contrary site record applicable to the original date. The new view must hold the proposal. Reconstructing what the submitted records supported does not prove that a person made that decision.

**Secondary findings.** The two measured builds also returned 51 dependent openings across the shipment variants. These were 17 destination license checks, 14 warning-sign checks, 10 item-scope and 10 party-scope findings. The grader checks internal consistency of those lists, owners and tasks. Their legal merits were outside the sealed key. Do not infer that every additional request was necessary. The link score cannot establish regulatory coverage or the correctness of an explanation. Later revisions can change those derived findings while preserving the same core judgments.

## Who saw what?

- The [checklist](worksheet.py) receives the same submitted records and required topics. It checks scope, source independence, access, dates, replacement, withdrawal and opposition. It checks the numerical limits by working backwards from available room. It uses no WSE evaluator. Its format validation covers the challenged conditions. The same assessor wrote the reference and this procedure. Both could share an error. No employee was timed.
- The [reader](reader.md) received 24 selected evidence cards and eight financial cards with opaque codes. The packet summarizes unchanged support, masks private values and states the policy. The [first answer](reader-answer.json) matched all 24 instructions and reason sets, including seven holds and eight eligible proposals, and all eight financial rows. No financial blocker was missed among seven on these cards. This was one separate machine response. The shorter format does not test raw file handling, form completion or a human's ability to explain the result. The stored answer is rescored, never regenerated.
- The [existing treasury procedures](incumbent.py) answered only the three shared numerical questions and gross amount. All 20 rows matched. The [separate financing comparison](funding.md) records the limits. Both new implementations also matched all 20 rows on reserve, gross exposure, recovery, stressed cash and gross amount. The 60 financial tests include 44 supported, 12 blocked and four unresolved judgments. Nine proposed advances required a hold, seven could be referred, and four needed evidence. M03 repeats A01. The 60 primary cases, 20 financial variations, short reader set, machine repetitions and later diagnostics are overlapping sets.

The first and revised primary builds each processed 1,473 submitted evidence rows across the valid primary requests. They returned 1,466 visible observations, 1,800 checks and 107 follow-up rows, including routine referrals. The 90 named open or blocking items comprise 39 adjudicated evidence issues and 51 additional openings. These counts describe the amount of material presented for review. They cannot measure the effort of authenticating evidence or deciding which facts apply. The two captures took 6.19 and 6.59 elapsed machine seconds respectively for 80 request pairs, excluding setup, compilation and grading. Neither timing measures staff time. The batches reuse the same base records and were selected to expose failure modes. They yield no estimate of field prevalence, causation, prevention, savings, commercial adoption or professional agreement.

## What failed after the initial comparison?

Reading the implementation suggested [twelve additional challenges](probes.py). They are a separate diagnostic suite with visible internals. Their [first results](probes-first.json.xz) and [retest](probes-second.json.xz) keep each actual request, reply and repeat digest. The first run matched 7/12 with one missed hold among five, three false alarms among four eligible cases and one improper referral among eight ineligible cases. The second matched 12/12.

| Probe | What went wrong | Check after correction |
| --- | --- | --- |
| W01 | The factor sought USD 35,000 against USD 50,000 in collateral with USD 15,000.01 senior claims and an unknown haircut. WSE sought evidence. Even at zero haircut, USD 34,999.99 is the most available. | Hold for inadequate security. At exactly USD 15,000 senior, an unknown haircut still requires evidence. A documented zero fits at equality. |
| W04, W06, W09 | An outflow, lien or custody event first known the next day altered an earlier scope hash. Each produced a needless evidence request. | Keep the earlier referral. Current outflows and competing claims still trigger a hold, including a second request from the same financier. |
| W10 | Changing the backup firm's country while keeping its identifier left an earlier qualification in force. | Reopen the recovery evidence. A supplied identifier alone cannot establish continuity of the reviewed firm. |

These failures affected reliance on the earlier profile. Reassess any such result under the revised rules with appropriate new evidence. The [decision log](../record/decisions.md) describes other findings and the policy change. The original 60-case score remains intact.

### Why the two policy editions stay separate

The [original scenarios](../../../cases/commerce/v1/) used `merchant/1`. The [retest adapter](revision.py) starts with the newly issued synthetic `merchant/2` examples. It repeats the prior interventions and verifies every original non-scope field and each shared scope value. Both policy-specific checklists use identical outcome labels. The revised run is a regression test. Its labels were already known. The [raw v1 templates](templates.json.gz) and both compressed response archives remain intact.

**Editing the amount alone differs from obtaining fresh confirmation.** Under version 2 a raw edit to USD 34,999.99 leaves the reserve intact but reopens the callback and collection checks. The fresh fictional records in M05 cover the new amount and permit referral. At USD 35,000.01 the cash test blocks both versions of the request. A fresh confirmation cannot create cash. The older signed scope cannot be upgraded automatically. The live test rejects the original two v1 requests.

## When does a private record change the answer?

The [custody comparison](../trace/probes.py) challenged two records that used the **same** source identifier with incompatible permissions. An interim rule responded to every current restricted record by seeking evidence. That approach also stopped two eligible referrals. In E16 the independent end-user check and in A16 the independent ownership check each still had two accessible records. The extra private record had a distinct source identifier, the same issuer and origin as the verifier and no supersession. Under the agreed rule it added no support and displaced nothing. The interim build therefore failed the eligible-control gate, despite missing no mandatory holds on the original set.

| Build | Primary | Funding | First diagnostics | Access diagnostics | Eligible referrals |
| --- | ---: | ---: | ---: | ---: | ---: |
| [599a2b7](second-summary.json) | 60/60 | 20/20 | 12/12 | [12/20](access-second.json.xz) | 16/16 |
| [70a18e8](interim/score.json) | 58/60 | 20/20 | 12/12 | [16/20](access-interim.json.xz) | 14/16 |
| [341bbfe](repair/score.json) | 60/60 | 20/20 | 12/12 | [20/20](access-repair.json.xz) | 16/16 |

The [access diagnostics](access.py) were designed after the failure. They use both affected topics, five conditions and both values of the private assertion. They overlap the original requests. A separate private source leaves a complete pair in force. A conflicting grant on the same source or an explicit restricted replacement calls for a limited review. A correction first known tomorrow has no effect today. A visible active block remains a block despite a purported private correction. The earliest revised build missed the two types of ambiguity in eight cases. The interim rule produced four false alarms on separate sources. The repair handled all twenty. Flipping the private assertion never changed the route or named state within a pair. The test says nothing about digest inference, omission of records or the authenticity of access grants.

The repair also changed the dependent checks. It returned 145 follow-up rows, including 128 open or blocking findings, across 54 valid primary requests. Of those 128 findings, 39 were adjudicated evidence issues and 89 were additional findings. The extra review burden merits separate examination. No independent legal review established the necessity of these requests.

## Reproduce the study

Run from the repository root with Python 3.12. The first two commands regrade the retained observations and exercise the scorer without executing WSE. The checks preserve the original five diagnostic failures, both interim primary failures and the later access disagreements.

~~~sh
python3 -B research/commerce/challenge/verify.py
python3 -B -m unittest discover -s research/commerce/challenge -p 'test_*.py' -v
~~~

For a new evaluation, use the project Python dependencies and a built `wse-commerce` binary. The live option also repeats the original shared treasury checks and tests raw amount edits. The Git option checks the original objects from all four retained commits. The historical option runs the first study and the three access comparisons in isolated temporary directories with the same verified executable. It needs the full source history and the recorded kernel binary digest. The archived checks still work without those dependencies.

~~~sh
python3 -B research/commerce/challenge/verify.py --live
python3 -B research/commerce/challenge/verify.py --git --historical
~~~

To retain another run, use a new directory with stable evaluator sources. The command captures all four sets separately, including the paired access checks. Verification reads the saved results without rerunning the evaluator. The Git check requires the recorded implementation files to match the named commit.

~~~sh
python3 -B research/commerce/challenge/measure.py /tmp/new-commerce-study --git
python3 -B research/commerce/challenge/measure.py /tmp/new-commerce-study --verify --git
~~~

| Record | First | Revised |
| --- | --- | --- |
| Source revision | `f511c5df269790b799ac92b05b4ad8c5ac8f52f8` | `599a2b72ca19f4cbea94b63699cf14c012a43a86` |
| Responses | [First](first.json.xz) | [Second](second.json.xz) |
| Implementation SHA-256 | `6032543f257331ee8415a0d27bbe1b37167e349bf6e436017cc5069d0b3ab546` | `98c32406899e88bcabefe80984e80a4290812eaea9c4d47c1ad98c891fe02c8e` |

[Capture](capture.py) independently computes the fourteen source hashes for these releases, includes the component, dossier, requirements, lineage and portfolio modules when present and records the Python entry point, three Lean files, toolchain and executable. The [receipt checks](assess.py) compare request and response digests, observed evidence references, the supplied dates, the work list and the four denied permissions. All 54 returned primary decisions and 20 financing decisions passed on each build. Every response pair, including the six rejections, matched on repetition. The initial archive also reproduced exactly from the committed source with the matching local kernel after including the company adapter manifest omitted from the first isolated setup attempt. These checks can detect stale or changed records against retained copies. They do not establish publisher identity, data authenticity, completeness, legal validity or independent verification of compiled machine code.
