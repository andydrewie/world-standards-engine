# The reply never arrived. Is the objection still open?

[繁體中文](zh-Hant.md) · [Study agreement](../record/custody-plan.md) · [Executable experiment](experiment.py) · [Recorded results](results.json) · [Custodian](../../../wse/commerce/custody.py)

**Engineering experiment with invented orders.** A processor’s report once required a stop. Access to the original report later ends. The order still appears ready on its current merits. The affected desk has a separate and limited right to consult the objection’s status. What happens when the registrar loses the confirmation just as a correction is being filed?

The [original procedure](../objection/README.md) could issue two tickets for one incident. Clearing the first left the decision paused for the second. A different failure after a restore was worse. An old register and a matching old checkpoint appeared current. Reviewing only the order missed the objection.

## What is worth retaining

An authorized intake desk assigns a random number to each act, saves that number against the request and reuses it on retry. Intake must supply this durable association. We do not deduplicate by retaining, fingerprinting or comparing the withdrawn report. Two different reports may independently justify a stop on identical terms.

| Who | What this experiment lets them keep or see |
| --- | --- |
| Intake custodian | An installation and case alias, request aliases, ordered tickets with dates, office roles, acts and correction references. A disposition and its acceptance bind to the terms via a digest. |
| Second office | Installation alias, generation, digest and at most one pending digest. Progress and repeated activity are observable. |
| Decision owner | The ordinary current review and a limited history status. No request aliases, events, prior evidence, register length or correction text. |
| External governance | Trusted installation, case, order, roles, access dates and permission. This is a premise. The two files cannot confer it. |

A digest of order terms may itself be sensitive or identifiable. It does not anonymize a record. The experiment checks stored fields and selected markers. It makes no assurance about logs, timing, database remnants, backups, legal authority or erasure. In the four-event example, the compact local and witness records contain **939 and 148 bytes** respectively. SQLite file size, security controls, the authority record and the durable intake association are excluded.

## A lost receipt is different from an unrecorded act

1. The second office records a proposed digest against the last confirmed generation.
2. The custodian persists the corresponding history, including the request number.
3. The second office confirms the resulting generation. Reliance requires agreement. A pending record cannot serve as a completed approval.

The implementation uses two SQLite files in an isolated temporary directory, takes write locks in a fixed order and checks the parent on every proposed transition. It injects exceptions at committed boundaries. This is a local simulation of two roles, with no network, proof of sender identity, hardware protection, physical power cut or independent disaster recovery.

The following results assume a fresh order with no visible objection of its own. **Review** sends the proposal to a person. It never authorizes a transaction. **Ask** means no reliance on the incomplete register.

| Interrupted act | Before any durable intent | After intent only | After local write | After confirmation, reply lost | After exact retry |
| --- | --- | --- | --- | --- | --- |
| Open | Review | Ask | Ask | Hold | Hold |
| Propose correction | Hold | Ask | Ask | Hold | Hold |
| Accept correction | Hold | Ask | Ask | Review | Review |
| Challenge again | Review | Ask | Ask | Hold | Hold |

An independently visible current stop prevailed at every interruption. All 16 retries left one entry per act. An exact retry returns a receipt, never an earlier decision. Reusing a request number with different contents is rejected. After the first durable step, an unrelated request cannot silently complete the pending write. If the original intent is lost, authority expires or the source cannot be revisited, an operator may need a separately governed reconciliation. There is no automatic timeout that clears the register.

## Counterexamples worth keeping

* **Two concurrent workers.** With the same request and ticket, one filed and one received an existing receipt. For two different requests against one parent, one won and one had to reconcile. Resubmitting the second as a new act produced two objections even though the same current report was present. Distinct numbers do not solve duplicate intake.
* **Backup restore.** Restoring either file in isolation led to a request for evidence. Removing either file did the same. An altered ticket, missing database row, malformed record and unreadable store were also unusable. **Restoring both files together still produced a mistaken referral.** A better hash cannot distinguish two internally consistent histories.
* **Before first write.** A lost opening or new challenge can leave a clean register. Establish when the intake desk accepts responsibility and reconcile its own outbox. A valid receipt does not reserve the future. A new challenge may arrive before the next decision.
* **Lost grant.** Four mismatched or lapsed grants yielded the same unavailable response as an absent grant. A continuing stop visible in the current evidence still applied. Other knowledge or changes in the proposed terms can reveal history, as shown by the [separate disclosure study](../objection-test/README.md).

## What would justify the extra office?

Each new entry adds one local commit and two witness commits. Four accepted acts require twelve state writes, plus initialization, access and authority management. A capable transactional register with stable request numbers and independently recoverable checkpoints can do the same. There is no demonstrated advantage over that control. Compare losses due to duplicated or missed acts against reconciliation, privacy, waiting and recovery costs before considering an additional office. Real institutions would need an authoritative current register, independent recovery, authenticated offices, bounded access, correction and deletion procedures, and checks immediately before use.

Run from the repository root with Python 3.12 and the project dependencies.

~~~sh
python -B research/commerce/custody/experiment.py --check
~~~

The experiment uses the [same request examples](../../../wse/commerce/objection_examples.py) and preserves the original classifier. Comparisons concern final states and counts. Random aliases and which worker won the race are deliberately excluded. This is an open follow-up, outside the earlier blind scores.
