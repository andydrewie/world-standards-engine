# Independent advance challenge, edition 1

A separate machine reviewer prepared [79 fictional requests](frozen.py) for the local treasury reassessment. The reviewer read the existing policy, examples and public record contracts before inspecting any implementation or calling an evaluator. Two other reviewers shared planned defaults for future controls. Those defaults play no part in the native judgments. There was no practitioner adjudication. Keep this challenge separate from examples used for training, any field sample, and any claim about real-world accuracy.

The [lock](lock.json) binds the source bytes, mutation program, rationale and expected columns, plus the full canonical request for each ID. Freeze it in version control before scoring. No case may be removed. Each case is critical. Preserve every first mismatch, the consequence and any independently justified correction, and rerun the full set. Any unresolved error fails the candidate. The three published snapshots give anchors for the newly constructed contrasts. This is a targeted regression challenge, with shared causal inputs and no independent statistical sampling assumption.

## Grounds for judgment

* [Illustrative WSE policy, edition 1, A01–A12](../../../docs/standards/advance-policy.md) requires support for all twelve questions. The failed-question series treats each individually as decisive. Each reported failure and the gross limit independently require a hold. A scope exclusion leaves a gap under this policy. A current explicit adverse record alongside a positive warrants a precautionary hold even while the underlying question is unresolved. A conflict label by itself supplies no explicit refusal. These last two readings are the reviewer's judgments.
* [Recording and resolution](../../../docs/standards/usage.md) separates scope from evidence, uses the latest visible day, gives same-day withdrawal precedence and bars revival of prior support after a mismatched replacement. The [advance guide](../../../docs/standards/advance.md) requires expiry coverage through both payment and review. A replacement after a withdrawal may restore support for unchanged terms. All extra assertions retain the original binding.
* [Published example](../../atlas/advance-example.json) and [correction note](../../atlas/advance-replay.md) identify the seven rechecks and five survivors on 15 December, plus the two further rechecks on 16 December. For isolated changes, the policy does not always prescribe every affected question. The fixture explicitly names required changes and known survivors there. Other questions in those cases have no preset status, but the handoff, block list, gross calculation and all twelve returned question identities still count. Returning to former values cannot erase an intervening material change without fresh review. This is a conservative reading of the policy's event condition.
* The declared nonnegative balance makes the advance alone a lower bound. Compare USD cents directly. No guarantee credit is allowed. A number equal to the gross limit fits. When the true balance is unknown and the lower bound fits, the comparison remains unknown. A lower bound above the limit establishes at least that excess. Missing limits cannot prove a breach. The expected representation for undetermined excess is null. A new ledger or amount still requires evidence even when the arithmetic fits.
* [Routing contract](../../../docs/ROUTE.md) and [schema](../../../docs/decision-route-v1.json) separate the as-of finding from the present route. Any later record, later snapshot or passed action date requires reassessment. The simulated action date is 18 December 2026. Invalid requests must return a controlled input error without a decision or echoing the seeded token. All permissions stay false, including nested execution flags. Repeated calls must leave the supplied input unchanged.

The challenge starts with the [pinned request](../../../cases/route/advance.json), retaining one to three snapshots. A revision appends a copy with named edits. The helper recomputes the request's packet digest independently after mutation, except for a deliberate incorrect binding. The expected facts are supplied by the reviewer. The program does not infer them using the bridge, the Lean evaluator or a second implementation of the policy.

## Scoring rules fixed before release checks

Report each count with its denominator. Report zero-denominator rates as undefined. Use all 79 requests for exact agreement, error reporting and paired replay. A missing, crashing or invalid response never counts as useful or as a successful replay. No second attempt may replace the first.

| Measure | Numerator | Denominator |
| --- | --- | --- |
| Wrong clearance | Ineligible requests sent to human review | All actual human referrals |
| False referral | Same mistakes | Requests that must withhold referral, including invalid requests |
| Missed restrictions | Absent specified blocking reasons, including dated holds in historical cases | All expected blocking reasons |
| Missed holds | Missing current mandatory holds | Requests requiring a current hold |
| Incorrect holds | Unwarranted current holds | Valid requests with a different expected handoff |
| Unresolved routes | Actual evidence requests | All valid requests |
| False certainty | Expected gaps given definitive answers | Explicitly expected unresolved question findings |
| Useful referral | Fully correct eligible responses | Eligible requests |
| Replay disagreement | Different canonical responses or unsuccessful replay | Pairs of runs on identical frozen input |
| Invalid acceptance | Returned decisions on malformed input | All invalid requests |

Include the dated status and current handoff in exact agreement. Require matching identifiers for all mandatory blocks and every adjudicated question. Paired runs include complete canonical responses or controlled errors within the same build. Keep missing or surplus responses, incorrect reasons and unexpected errors visible. A correct aggregate handoff alone is insufficient.

The separate treasury envelope, once available, receives the same requests with its standard synthetic controls intact. Check the embedded baseline against these locked judgments and record the integrated handoff separately. Additional legitimate controls may tighten the current action only where separately justified and recorded before integrated scoring. They cannot cure a baseline shortfall, grant authority or convert a historical result into a current one.
