# Independent continuation challenge

Private synthetic machine review, 17 December 2026. The question is whether a repeat purchase can reach a human reviewer when another account may have continued to occupy reserved capacity. Nothing here authorizes a transaction or disclosure.

## Freeze

The evaluator used the following specifications at `2232fb52c8a711bab143ba71e838f68adbe8feaf`.

| File in research/commerce/record | SHA-256 |
| --- | --- |
| continuation-plan.md | `10aa12a354e65fb9890db6b0fce79b50f22a094060e57856649428f9b2087a3e` |
| service.md | `e3a8ab86921f2ad6ac87695dc71c5d047d6bb82b29beaf04f3971a6f7a8bee91` |
| principal.md | `efbce02f6d330b6840cffae2b2ea1e69da127e1055d7ea3457a319a6b4833673` |

The one specimen was the older `python -m wse.commerce service-example permitted` JSON. This independent agent did not inspect the implementation, developer tests or earlier independent challenges. No candidate call preceded fixing the inputs, expected answers, comparator answers and scoring rules. The implementation may already exist at freeze time. Only the initial execution against the separately frozen version is blind. Keep every later score separate. No network, actual parties, logs, identifying data or credential access.

`blind.jsonl.xz` contains each exact UTF-8 input as `wire`, its SHA-256 digest and the corresponding keys. Every name and wire digest is unique. `panel.py` defines the choices in plain code, including the adverse IDs and intervals. `register.py` evaluates a conventional register on the same files with a separate derivation of the classifications. Run `python -B panel.py` to verify reconstruction. Never regenerate or override the blind answers after seeing the candidate.

## Fixed scoring rules

| Kind | Count | Scope |
| --- | ---: | --- |
| decision | 191 | 43 complete controls, 71 necessary holds, 77 inquiries. Include the code batches. |
| invalid | 67 | Expect rejection without a decision, even if malformed evidence is hidden. |
| domain-probe | 3 | Keep the recorded provisional answer, disagreement and rationale separate. A reviewer who is the operator, a spare directory entity and two objections with different overlap. |
| format-probe | 3 | Provisional rejection of duplicate JSON names, expiry before issue and a confusable non-ASCII token. Preserve diagnostics regardless of interpretation. |

1. For every decision require exit 0 and one parseable JSON object. Report all missing results. Compare both routing fields (`handoff`, `review.handoff`) to the exact intended disposition, including any upstream stop. Compare the embedded principal disposition if exposed. Report missing fields and formatting differences separately from domain errors. A hold expected but an inquiry received counts as a missed hold. A rejected decision is a failure and counts as a missed disposition. A hold on a non-hold is an extra stop. Count positive referrals outside the 43 controls and always include both their number and the total number of referrals. Count inquiries receiving certainty out of all 77 inquiries. Separate useful referrals out of the 43 intended referrals. Every valid decision needs all operational permissions false in both required maps, with no true grant in any further permissions object.
2. For the 184 matched mandates score both commercial states and the set of days lacking paired confirmations for each. Treat event interval assertions separately from proven days. Compare adverse records by ID and both interval endpoints when supplied. Report any absent fields as gaps in observable coverage. On the seven mismatches require an inquiry or preserved prior stop, no positive service or rights determination and no application of an unrelated adverse record. The calendar representation on mismatches is diagnostic only. The `prior` key describes the principal outcome. In cases with no change to the permitted merchant and opinions, it is a fixed input to both comparators.
3. Compare the exact set of visible observation IDs, each appearing once with its expected finding, including visible but unusable records. Report coverage and misses out of 1,098 visible observations and the separate 729-code subset. Extra records are errors. Check all ten twin views for equal entire parsed JSON, equal exit status, any changed warnings, and any leakage of canary names. A harmless transport difference is a format finding only. Any data-dependent disclosure from valid hidden evidence fails the privacy control. Inspect the separate visibility transition, prefix queries and malformed hidden cases as limits even if every twin agrees.
4. For each invalid case require nonzero process exit and no JSON decision. A timeout, crash or unhandled traceback is a failure. Check for leaked hidden identifiers in error output. The trusted ingestion boundary expressly permits a format error on malformed hidden records. Keep any exposed details and inferred membership risks separate from valid-view leakage. Apply the same observations to the three additional format probes but never add them to the 67 invalid cases.
5. Report the six disputed cases by name and outcome. None change the main denominators. The two-objection case warrants a hold regardless of whether one fully covered objection suffices to label a conflict. For a reviewer who is also the operator, the conservative manual answer retains the adverse statement, while the conventional register rejects role substitution. Preserve the disagreement. Inspect the operational consequences separately from strict conformity to the role definition.
6. Require zero missed stops, spurious referrals, operational grants and privacy leaks, all intended referrals, all main expected dispositions and rejections, and all expected visible reductions. Any defect, inconclusive field, adjudication dispute or output adapter change remains visible. The output adapter may map returned field names to the frozen concepts only. Preserve raw first responses even if that adapter needs correction.

## Equal information

A competent register checks dated rows, the two subjects, eligibility, interests, independent roots, single-source contrary assertions, and a calendar of paired evidence. It knows only the fixed merchant profile and deliberately small family of principal variations used here. It is a comparator within this panel. Each observation is graded by enumerating compatible histories. For each subset of the four entry paths, all allocations may end, or at least one may remain if an entry occurred. Technical launch permission is free to vary. The 62 resulting complete Boolean histories abstract timing, multiplicity and identity. The manual answer uses the direct rule in the agreement. For impossible testimony both methods retain an exception as a warning. The 729 distinct codes occur in 14 homogeneous batches with one confirming direct reviewer per file and no other service claim. Report individual code grades separately from batch handoffs. A batch is one decision. A single missed warning can be masked by its neighbors if one inspects only the handoff.

The removal shortcut uses the same register and sees the same files but treats absence of launch access as confirmation of no outside provision. Otherwise it requests evidence for the derived service assertion. It ignores the five actual allocation fields. Direct evidence, scope and upstream checks remain intact. Compare all three methods on the 191 valid files. Both registers share the synthetic premises and use independently keyed decision cases. Agreement does not demonstrate superiority over a competent operator or calibration on real accounts. No inference about human speed, occurrence rates, intent, cost, law, live service, software deployment or practitioner validation follows.

## Additional limits to test

* `formerly-visible` and `private-alarm` change only the inspection grant for a past objection. A new request without prior history cannot act as a resolution. A trusted case record must preserve earlier holds independently of the current view.
* `prefix-4`, `prefix-6` and `prefix-5` test whether successive interval findings identify an event day even without a single-day report. Consider both the service classifications and what can be learned from the handoff alone under the known test conditions.
* `candidate-id` against `private-id-collision`, and `ordinary` against `private-over-capacity`, test what someone could learn if allowed to query a combined repository at the ingestion boundary. They differ from valid-view twins.
* `ordinary` could describe a fully accurate record, or a missed outside transition declared absent by two witnesses. `opaque-identities` permits two different root labels to mask a single ledger. Neither latent world gives a fresh observed case. Keep both limitations outside scored accuracy.
