# Replaying a correction without replaying a decision

**Private follow-up. Test plan frozen after the first objection study, 17 December 2026.** This new engineering experiment leaves the [original contract](objection-plan.md) and its candidate intact. Purely synthetic, local files in temporary directories. Independent operational approval and review of identity, retention authority, deletion, recovery and governance remain outside scope.

## Two failures to preserve

* If a recorder loses its reply and resubmits an earlier report, two independently sampled ticket numbers can create two open objections. Resolving one still leaves the other. The original test asked for distinct tickets, without a stable identity for a retry.
* Restoring both register and checkpoint returned an apparently favorable history. Authentication of an old pair cannot settle whether it is current.

## Narrow experiment

At one institution give each incoming **event**, independently of what a client submits, a persistent opaque request number. Assign it once at a separately authorized intake desk. Retain that same number over retries. Do not derive it from private content. It identifies the intake action, not the truth or the uniqueness of a claim. The recorder may be wrong or split one action across two numbers. Neither role names nor a simulation establish authority.

Assume a custodian of the minimal local record and a second office preserving the current journal commitment independently of a database recovery. Model both with separate SQLite files on a single computer. The second office must not receive the event text, previous report, real parties or evidence. It stores a random installation label and the current generation and digest. It may hold an intent for the next version while writing. The local record binds the request numbers, ordered events and case. The order desk uses only the existing `objection-review/1` decision report. Keep the actual order, underlying advice and independent current retention and use grant outside either file. The exercise adds no network and no execution capability.

A separate current authority input covers the stable installation, order, case, role directory, date and time limit. Reject a duplicate issuance with a different meaning. Accept an exact retry under the same action key as a previously recorded request, once. Use a distinct subsequent act if a closed file needs to be challenged. Serialize writes against a known parent. Recompute actual current holds before proposing a new objection. Verify that a proposed correction is for an existing ticket and accepted by the correct desk for these terms. A race does not imply that the other decision has seen a newly recorded stop. Recheck at use.

Never assume that an incomplete write is a complete journal. When in doubt, preserve any current hold and seek evidence otherwise. If the new event has only been prepared, the exact intent may be retried with the valid grant and original request. Reject any substitute. No permissive reliance until the local state and outside witness agree. No claims of atomic transactions spanning organizations. A coordinated rollback of every trusted copy remains an explicit failure.

## Criteria

* Reproduce the original duplicate and matched rollback on the same policy. Verify the control on a current clean file and on a file still reporting an objection. Test a correction, acceptance, loss of permission, new challenge and recovery.
* Submit an identical record concurrently through two independent processes and obtain a single accepted entry. Submit distinct records on the same expected parent and reject the stale one until reconciled. Check changed request, foreign installation, missing store, compromised local version, rollback of only one copy, repeated retries across restarts and absence of source terms in persisted records. Retain evidence about the failure under coordinated rollback.
* Exercise failures before any durable intent, after durable intent, after local persistence and after independent completion but before the caller receives confirmation. Test genuine recovery as well as spurious retry. No new favorable reliance while the history is incomplete. Denial of status access must reveal no journal fact in the order desk's response.
* A capable transactional register with an independent anchor should achieve the same results. Compare one additional office and its accepted state transitions against the actual failures addressed. No conclusions about live uptime, legal sufficiency, economic return or a need for distributed consensus.
