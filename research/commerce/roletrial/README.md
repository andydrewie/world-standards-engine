# What did the buyer check miss?

**Private synthetic machine trial · 17 December 2026** · [繁體中文](README.zh-Hant.md) · [Prospective agreement](../record/party-study.md) · [Frozen protocol](protocol.md)

**The extra records changed the answer. A careful worksheet found the same issues.** Across 161 distinct valid files, both the WSE application and a conventional worksheet with the same information chose every expected whole-file referral. Neither could detect a secret change absent from all records. We found no routing advantage for WSE over the complete worksheet.

The first implementation accepted an invalid party reference. A repair rejected it. **Both runs still fail the original acceptance test** over one role assignment. Our answer key used information from the following day. We retained that score and tested the alternative separately.

## Start with the shipping desk

In the fictional `move.deliverTo/stop` file, sales identifies the buyer and the transport record names a different physical recipient. This is allowed. An independent reviewer supports the delivery record. A second officer enters a current stop for that exact record. Both opinions were available on 14 December for a 15 December action.

| What the institution has on file | Internal next step |
| --- | --- |
| Physical recipient field withheld | Seek evidence. The recipient is unresolved. |
| Independent review of that recipient, with no objection | Refer to a human. |
| A second officer has a question, or the stop names another date range | Seek evidence. Locate the relevant record and reconcile the opinion. |
| The stop binds to the current delivery record | Hold the proposal. Retain both opinions for the reviewer. |

The practical first step is to check the institution’s own permitted records, including unresolved objections, before requesting duplicate evidence from a supplier. Neither the role difference nor the stop establishes a legal violation. A human reviewer still needs to verify identities, scope, authority and actual permission to act.

## What changed when information was removed?

The decision unit is an entire proposed order file. We varied one synthetic export seed across 19 groups. The 197 evaluations cover 196 distinct inputs. One file appears twice for the secret-change control. We counted it once. Of the 161 valid files, 48 require a hold, 78 require evidence and 35 qualify for human review. The other 35 inputs are malformed. R, Q and H in the [score record](retest.json) mean human review, inquiry and hold.

| Procedure | Missed holds / 48 | Gaps sent to review / 78 | Eligible files delayed / 35 | False holds / 113 | Wrong overall / 161 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Existing merchant result alone | 45 | 75 | 0 | 0 | 120 |
| Worksheet requiring six proposal roles | 17 | 32 | 0 | 0 | 49 |
| Same six plus physical recipient | 12 | 20 | 0 | 0 | 32 |
| Six visible, all ten still required | 17 | 0 | 35 | 0 | 52 |
| All ten, hold on every current stop regardless of binding | 0 | 0 | 0 | 14 | 14 |
| Complete conventional worksheet | 0 | 0 | 0 | 0 | 0 |
| WSE, first and repaired versions | 0 | 0 | 0 | 0 | 0 |

An inquiry instead of a required hold counts as a miss. A delayed eligible file includes any unnecessary inquiry or hold. A false hold is counted among all 113 non-hold files. The first five rows change the information or policy and are judged against the complete agreement. These are counterfactuals. They do not show that the original merchant failed its narrower duty.

The worksheet reconciled exact IDs, dates, scope, identities and opinions, then counted exceptions by role. Both procedures used the original merchant evaluation and the same JSON functions. Only the submitted file went to each procedure. The same independent machine reviewer prepared the worksheet and key, so they can share mistakes. The developer knew the specification and pinned the application separately. The reviewer did not inspect or execute that application before the input freeze. The two agents shared a workspace. No person performed a professional review.

## A limit that no decision rule can overcome

Ten balanced groups each contain twelve versions of the same file. Only one role varies per group. With that role withheld, all ten files require evidence. Restoring it in the other 110 versions produces 24 human referrals, 50 continuing inquiries and 36 holds. More data can resolve an uncertainty in either direction.

Four roles have no direct proposal counterpart. These are billing party, physical recipient, processor and economic beneficiary. For each of these four groups, a procedure seeing the six proposal roles receives **identical bytes across twelve different cases**. The intended outcomes are three referrals, six inquiries and three holds. Even the best single answer misses six. Across the four groups, any deterministic procedure using only that projection must therefore miss at least **24 of 120** decisions. To catch every required hold, it must hold the nine other cases in each group too, producing at least **36 false holds**. This lower bound applies to those constructed files alone.

A [follow-up calculation](coverage.py) examines all 16 choices of additional fields. On the balanced files, any one of the four extra roles reduces the six-role worksheet’s errors from 36 to 27. Physical recipient appears strongest across all 161 files because the additional date cases concentrate on that role. That result cannot set a collection priority for a real exporter. The narrower worksheets assume that removing a field also removes its opinions. A desk with a shared inbox might still receive an unmatched objection.

The six-role worksheet received 1,037 field rows and 1,102 opinions across the valid files. The complete file required 1,732 and 1,853 respectively. The extra 1,446 rows include records shared across synthetic variants. They measure the size of the inputs. We measured neither manual work nor the cost of obtaining reliable records.

## The failed test and the mistaken key

| Frozen result | First candidate | Repaired candidate | Original worksheet |
| --- | ---: | ---: | ---: |
| Whole decisions matching the key | 161/161 | 161/161 | 161/161 |
| Individual role decisions matching | 1,609/1,610 | 1,609/1,610 | 1,610/1,610 |
| Malformed files rejected | 34/35 | 35/35 | 35/35 |
| Merchant handoffs retained | 161/161 | 161/161 | 161/161 |
| Opposing records located by ID | 53/53 | 53/53 | 53/53 |
| Permission errors among returned results | 0/162 | 0/161 | 0/161 |

**Invalid organization.** In `invalid-field/party-1`, the buyer field named a nonexistent local organization. The first application returned an inquiry. The agreement requires rejection. The repair checks every non-null party reference against the local register before filtering dates. A pair of explicit nulls remains valid and unresolved. This was the only change in the recorded decision vectors. All 161 merchant reports were retained in full in both runs.

**Review before receipt.** In `dates/unseen-review`, reviewer record `r10` was available on 14 December. Its target field was received on 15 December. Another complete, reviewed delivery record was already available. The frozen worksheet and key assigned the inquiry to delivery using the later field’s role. The candidate requested evidence and kept `r10` unassigned. It could not tell which role to reopen from the admitted facts.

After unblinding, we changed only the later role to billing. All then-known records, including the opinion and binding, were identical. The frozen worksheet moved the inquiry to billing. WSE kept the same roles and unassigned inquiry. Only its request and result digests changed. Do not expose these digests as a privacy guarantee. A revised worksheet first filters by receipt date and lists unmatched opinions separately. It also kept the inquiry unassigned. With this **alternative** judgment, the repaired application and the revised worksheet each matched all 1,610 roles. [The supplemental results](sensitivity.json) keep both readings. This comparison followed inspection of the results and cannot replace the frozen score.

**A policy difference remains.** In a separate, unscored probe a current stop binds exactly to a field filed under the wrong proposal. The worksheet asks for reconciliation. The application holds the internal file and also flags the scope problem. This is a defensible precaution against acting on a misfiled objection. A reviewer must decide which rule the institution wants. Neither interpretation attributes misconduct to the named party.

**A secret change remains invisible.** With exactly the same submitted packet in both worlds, one delivery was secretly redirected. The full output of each procedure stayed identical across the two worlds. An omitted instruction, concealed recipient, false permission or incomplete feed requires evidence beyond this application. No estimate of detection rates, legal sufficiency, loss prevention, staff productivity or deployment value follows.

## Reproduce locally

Use this private checkout with Python 3.12, the [pinned packages](../../../requirements.txt) and the [specified Lean version](../../../lean-toolchain). Run from the repository root. Historical replay needs both commits in the local Git object store. No remote access is used.

~~~sh
lake build wse-commerce
python -m research.commerce.roletrial.trial check
python -m research.commerce.roletrial.trial show move.deliverTo/stop
python -m research.commerce.roletrial.replay --check --live
python -m research.commerce.roletrial.coverage
~~~

[Replay](replay.py) extracts the required sources into temporary directories and uses the local binary with the archived kernel source checks. `--check` requires exact bytes for both original score files and compares the later sensitivity probes separately. `--live` checks current judgments, diagnostics and comparisons against the repaired record while allowing build hashes to change. **Exit 0 means the recorded results reproduced.** Direct `python -m research.commerce.roletrial.trial score` prints the original grading structure and exits 1 for the disputed role. The recorded scores stay untouched.

| Record | Local revision or file |
| --- | --- |
| Candidate pinned before grading | `5fae8d1d0ed4f9b067fbb10f42de0f692e112a2c` |
| Independent [lock](lock.json) and first replay tree | `e1cb1c57b8af1c855033bac1c783b37311114168` |
| [First failure](first.json) preserved | `fc3a7fc3677d4481abc6b0ee28efdce051972b6f` |
| [Repair retest](retest.json) | `542bdcdea51e27dd2f85e691d5e636b690fb0bc1` |
| [Judgments](cases.py) · [Worksheet](worksheet.py) · [Grader](trial.py) | SHA-256 of lock file `4d441937e2ee39a774367a360b0bf169563d357b674bdd2bad0e5156a8d81c88` |

The first and repaired runs began on 17 December 2026 at 14:46:38 and 14:48:16 UTC. The isolated archive initially omitted a shared records schema and adapter imports. Both omissions stopped setup before candidate scoring. The replay includes those dependencies. Python 3.12.14, jsonschema 4.26.0 and Lean 4.24.0 were available. An independent kernel rebuild from the repaired revision matched the local executable SHA-256 of `e422abf63658d1db3dc19980d8ea2ba53e782b6e40375b15e0cf26018b01e321`. Call and recording times for the candidate were 14.62 and 14.18 seconds. The worksheet took 2.09 seconds in each run and reused cached merchant results. These timings cannot support a speed comparison.

The next independent test should decide how to handle misfiled stops before implementation and have a separate reviewer label the cases using only the dated extract. The inherited merchant assumptions, source authenticity, complete field mapping and actual authority to act all require their own checks.
