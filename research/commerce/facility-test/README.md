# Can two advances use the same recovery?

**Independent machine review · 17 December 2026 · synthetic USD facility**

[繁體中文](zh-Hant.md) · [Agreement](../record/facility.md) · [Frozen cases](oracle.py) · [Arithmetic receipts](first.json) · [First linked review](linked-first.json) · [Repaired review](linked-second.json)

**The arithmetic held. The first linked review missed adverse claims held by a different desk.** A verified filing for $20,000 against the staged lot caused a hold when filed with the inventory desk. The same filing in the purchase-order file left the combined $35,000 proposal eligible for human review. The repair caught each displaced claim. A human referral never authorized funding.

Two different experiments answer different questions. The arithmetic reference was fixed before inspecting the candidate. The later integration probes were chosen after examining the candidate and some example outcomes. Those probes can show a failure and test its repair. They cannot estimate a population error rate or validate WSE’s commercial advantage.

## 1. Frozen arithmetic test

The [agreement](../record/facility.md) was read at commit `93a508e131a4c89ad2cfee6f034f979f73756ca4`. Only its numerical interface informed the reference design. At 12:22 UTC, before seeing the implementation, the independent reviewer sent the integration lead the denominator and digests for the [oracle](oracle.py), [lock](lock.json) and ordered stream of input cases and expected answers. The lock fixes the inputs, answers, order and counts. The record of this exchange is internal. These digests do not supply an independent timestamp or prove who wrote a file.

| Item | SHA-256 |
| --- | --- |
| Frozen oracle | `b968cc735d698f7c34735d906fc9f434f234e1f901333b9c2e71730550490351` |
| Lock | `2271459a8e3a7783348bbecd0826febbcd1a4461f1b7425856855c5a48108631` |
| Ordered cases and answers, also both observed streams | `925673fdc165fc90ef3b9d7003a1f1394d6cdb40dd5a3ee051ae5aac855adb35` |

At each complete setting the reference enumerates every pair of nonnegative whole-cent draws. The first and second limits are each at most two cents in this grid, so enumeration through two is exhaustive. Membership decides support. Taking the largest sum among feasible pairs gives the joint maximum. Taking the largest second draw among pairs with the requested first draw gives the residual. An empty set yields null. These two answers can differ even when a request is blocked.

With incomplete evidence the reference tests each certified upper bound against the relevant draw or total. A known violation still blocks. The remaining incomplete requests stay open, including a zero draw missing necessary evidence. No exact maximum is reported while inputs are unresolved. Unknown gross has no implied cap. A known exact limit must have the same companion bound where that field exists.

| Grid dimension | Choices |
| --- | --- |
| Each requested draw | 0, 1 or 2 cents |
| Each separate limit | Exact 0–2, unknown with upper 0–2, or both unknown |
| Cash | The seven patterns above and exact or optimistic −1 |
| Gross | −1, 0, 1, 2 or unknown |
| Recoveries | Seven shared-pool patterns, independent or unresolved |

The grid has 3 × 3 × 7 × 7 × 9 × 5 × 9 = **178,605** cases. The [runner](replay.py) compares state, total, maximum and remaining second draw with exact scalar types. Additional result fields are outside the numerical agreement. Only a ValueError counts as rejecting a malformed input.

| Cases per revision | Supported | Block | Open | ValueError | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Complete grid | 488 | 4,696 | 0 | 0 | 5,184 |
| Partial grid | 0 | 152,084 | 21,337 | 0 | 173,421 |
| Agreement example and directly labeled limits | 8 | 12 | 3 | 0 | 23 |
| Malformed | 0 | 0 | 0 | 168 | 168 |
| **Total** | **496** | **156,792** | **21,340** | **168** | **178,796** |

[First](first.json) and [repaired](second.json) implementations matched every field in every case. The large cases include the ±10¹²-cent input boundaries, a total of 2 × 10¹² cents, a one-cent excess and a request with the wrong split. Malformed inputs include missing and extra keys, null requests, booleans, floats, nesting, invalid pool shapes, out-of-range amounts and inconsistent bounds. Two [harness import failures](harness.json) preceded the first completed run. Both evaluated zero cases. The isolated package copy first lacked the record schema, then an adapter. Adding both dependencies from the same commit left the locked cases unchanged.

## 2. What went wrong between desks

[Exploratory probes](linked.py) replay the exporter, inventory lender, production lender and credit examiner with synthetic documents. The linked test uses 20 November 2026 as the knowledge date. It proposes $20,000 and $15,000 against $35,000 available cash and $40,000 remaining gross capacity. A $50,000 pool less 15% equals $42,500. Cash binds. Each dossier can be coherent in isolation while a joint conclusion is wrong.

We fixed 37 probes before testing the repair. Twenty-four prescribe a funding disposition. Thirteen observe the funding result without scoring it. All 37 check the bank’s handoff, supplied deadline, days remaining, preservation of examination, absence of an honor decision and absence of permissions whenever a report exists. A missing report fails. Reissuing documents in these artificial examples stands in for a newly reviewed file. No user records were re-signed.

| Test and evidence | First revision | Repaired revision |
| --- | --- | --- |
| Current adverse claim on either LOT-08 or PO-800, placed once in each of four files | Only 2 of 8 placements triggered a hold. Six gave a ready referral with a $35,000 ceiling. | All 8 held. The supported ceiling is withheld. |
| Court direction at the bank and displaced lot claim in the production file | Bank hold preserved. Funding still reached ordinary review. | Both issues held separately. This repeats the displaced-claim mechanism. |
| Invoice paid one cent over face, once per loan | Both negative unpaid balances escaped the numerical interface as exceptions. | Both hold. The additional capacity on the overpaid invoice is zero. |
| Zero cash and both commitments and stress at 10¹² cents each | Computed deficit exceeded the compact input range. The joint report and response clock were lost. | Hold with the separate bank clock intact. |
| Known withdrawal on 21 or 22 November, action 22 November | Both dates left a usable review. | Both require fresh evidence. The control with withdrawal on 23 November remains usable. |

These are **12 first flags**, including three missing reports, and zero flags on the regenerated repair cases. All 12 changed results used identical inputs. Controls included a later filing, a claim effective after the action, an unrelated asset, a release, a duplicate and a conflicting release. The claim is a reason to reconcile priority. Its amount does not establish loss or legal seniority. Treating a supplied withdrawal as a known scheduled cutoff is a policy assumption. A production file needs separate dates for receipt and effect.

The first implementation inspected security in the selected line’s own file. The repair reconciles current claims across the linked records, preserves individual examinations and separates a conditional calculation from an unresolved asset ceiling. It also admits larger internally derived deficits while retaining the public numerical input limits. See each commit’s `wse/commerce/facility.py`, especially the repaired `_reconcile`, `_join`, `_money` and `review`, together with `wse/commerce/obligations.py` for per-file checks.

### One compatibility difference matters

The 37 regenerated packets produced **36 identical input digests** across the two revisions. In the remaining control a filing dated 21 November was supplied to a review as of 20 November. The old digest bound the later row. The new digest excludes it. [An exact replay](migration.json) confirms that only `review.subject` changed. Sending the original bytes to the new evaluator returns `different-terms` and requests evidence. A synthetic reissue using just the cutoff information gives the same subject as the no-claim baseline and permits ordinary review. Both paths retain the bank deadline.

A real reviewer would have to authenticate the old file, establish the cutoff, obtain a renewed review if appropriate and retain both versions. No time or price was measured for that work. Silent re-signing would conceal the change.

### The bank still has its own clock

In the ordinary example the supplied response deadline is **24 November**, four calendar days after the cutoff. An underlying sale dispute holds the discretionary proposal while the bank’s examination proceeds to its own reviewer. An injunction or discrepant documents triggers the bank’s own hold. The deadline remains visible. An absent deadline stays unknown, a passed date shows −1 day and the current day shows zero. Missing or elapsed time merits immediate escalation. These are date differences under the synthetic terms. They neither compute a jurisdictional notice period nor determine payment, refusal or reimbursement.

## 3. Evidence still determines the economic answer

* **Is there a second recovery?** In `trapped`, a 50% haircut on $50,000 leaves $25,000, short of the two draws by $10,000. The `relation-only` example leaves all four component packets unchanged, removes the shared pool and asserts independent rights including an insurance escrow in a freshly bound opinion. The maximum rises to $35,000. A reviewer must establish the escrow balance, coverage, exclusions, beneficiaries, priority and independence of proceeds. A string identifying the right cannot supply those facts. The $10,000 is sensitivity to an assumption.
* **Which balance sheet and which proceeds?** Changing the credit packet’s cash to zero leaves the loan inputs unchanged. Reducing the export sale face and requested sale amount to one cent also leaves the separately supplied recovery unchanged. Those may represent distinct accounts and alternative liquidation proceeds. If the same bank account or sole sale proceeds are meant, the minimum evidence is a reconciliation by account, right, owner and date. The example cannot distinguish these realities.
* **What changes for the exporter?** The smaller proposal can fit a $25,000 ceiling. In the restored example the exporter’s $80,000 purchase obligation plus $4,701.37 carrying cost yields $84,701.37 gross cash if performance is required. A reviewed 25% exit fee plus the same carry yields $24,701.37. The $60,000 difference is conditional on a valid exit and omits the value of performance. A net benefit or prevented loss cannot be inferred. The repriced control alone supplies no reviewed exit right.

A capable reviewer with the same four files can search the same asset identifiers, reconcile the same claims and reproduce the limits. The test establishes a specific improvement over the first WSE revision. It supplies no measured advantage over that reviewer, no right to act and no assurance that unseen records agree.

## Reproduce

The first candidate is `be3813ad444de0483f3066a72d39d33235e258f0` and the repair is `b9a6c2b1cae772b17ee70ca78ae11fcaa2484625`. Run from this directory with Python 3.12. The first two commands regenerate the locked reference and check archived results without running either candidate.

```sh
python3 -I -B oracle.py | cmp - lock.json
python3 -I -B check.py
```

Full execution requires a trusted local repository containing the three named commits. The scripts read the frozen blobs into temporary directories without switching the checkout. The arithmetic test uses Python alone with local Git. The linked cases additionally require the previously built local Lean executable at `.lake/build/bin/wse-commerce` with the SHA-256 recorded in [the first linked receipt](linked-first.json). A different binary requires a separately identified experiment.

```sh
python3 -I -B replay.py ../../.. be3813ad444de0483f3066a72d39d33235e258f0
python3 -I -B check.py --full
```

The last command compares both numerical results, both linked receipts and the [migration test](migration.py) with fresh execution. [Local digests](pins.json) identify this test edition when compared with a separately trusted copy. No network service, external case, customer information or practitioner sign-off is involved.
