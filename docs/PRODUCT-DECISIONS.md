# Product decisions · 產品決策紀錄

## 15 December 2026 · What we want to learn

**Specialize commercially. Remain intellectually expansive. Build for institutional longevity.** [The founder's four ambitions](JUDGMENT.md) distinguish paid use, generality, independent implementation and research value. Measure them separately. Preserve failed predictions and unresolved questions even if an application is discontinued.

The first application asks whether a second treasury reviewer can recognize the new payment instruction, retain valid work and identify the decisive obstacle. [Read the result](TREASURY.md) or [inspect the original disagreement](../research/treasury/challenge/README.md). The controls belong to one invented buyer. Other workflows retain their own semantics. The [architecture record](../research/treasury/decisions.md) explains the trade-offs.

**專注應用，保留研究自由。** 第一個實務問題是供應商更換收款人時，接手者能否認出最新指示、沿用有效佐證、找出必要的暫緩原因。商業採用、跨情境重用、獨立實作和知識累積各自需要證據。即使一項應用停止，仍應保存當時的問題、不同解讀與修正歷程。

## Earlier direction

**Before anyone commits money, time, capacity or access, what can still change?** Show the proposed action, the decisive condition, who can resolve it and the evidence that would change the answer.

**接手時先看這裡。** 在組織投入資金、工時、產能或開放資料權限前，說明哪個條件會改變決定、由誰補件、何時重審。人員與代理程式可以準備提案，只有具權限的人能核准特定行動。先看[目前進度](../STATUS.md)及[實作範圍](../COVERAGE.md)，再[重現預付款案例](standards/advance.md)。下列規劃須逐項查證，模擬結果不能證明實際採用或效益。

This record explains choices at the **14 December 2026** baseline `8960b64c3555fcf9d41c240b8850bb5d73c53a10`. Links follow the checkout. Use [status](../STATUS.md) and [coverage](../COVERAGE.md) for subsequent releases. The [charter](../CHARTER.md) sets the mission.

## Adopted decisions

1. **Keep compliance and operations together.** A technically qualified material can still lack buyer consent. Two sellers can share [one foundry](standards/intent.md). A committee may need to challenge [one funding assumption](DILIGENCE.md). Preserve the [17 research domains](../catalog/domains.json). For each action, identify the binding instrument, edition, jurisdiction, owner and omissions. A directory entry only suggests where to look.
2. **Separate mandatory conditions from preferences.** Compare eligible alternatives under the institution's stated objectives. A discount cannot cure missing consent. Report the assumptions, range and horizon of an estimate. Preserve disagreement and record what would reverse a recommendation. The [routing proposal](DECISION-ROUTING.md) illustrates this distinction.
3. **Hand off a specific question.** In the [fictional order](DECISION-RECORD.md), old approval and explicit refusal both leave 15 of 16 checks supported. One calls for evidence, the other for a hold. With matching consent, the proposal goes to a person for review. An agent can prepare the brief. An authorized person decides. A downstream system needs separate authorization to act.
4. **Make the answer reproducible.** Keep the native packet, applicable date, knowledge cutoff, source versions and a trusted copy of the checksum. Append corrections and preserve earlier views. A [linked history](DECISION_HISTORY.md) is unsigned. [Lean](../engine/Wse/BoardProofs.lean) establishes specific properties such as preservation of a resolver's old result when later observations are appended. [Python mappings](../ARCHITECTURE.md), evidence authenticity, professional judgment and future outcomes need separate support.
5. **Let readers inspect the same result.** Lead the executive site with a choice. Keep the [repository introduction](../README.md) easy to follow from the film and relevant standards to installation, inputs and JSON. Preserve the [upstream and downstream map](../research/chain/README.md) and [bilingual phone and desktop layouts](media/README.md). The [signature in the film](../media/sign/README.md) covers the budget alone. Public examples use prepared results. New evaluations run locally.

## What the baseline actually did

The [brief](decision-brief-v1.json), [supplier advance review](../wse/atlas_advance.py) and [capital screens](../wse/diligence.py) had separate contracts. A successful command could return a hold. A historical assessment could still say `human-review`.

| Fictional cutoff | Supplier advance under [buyer policy 1](standards/advance-policy.md) |
| --- | --- |
| 14 Dec 2026 | USD 60,000 outstanding plus USD 25,000 proposed. All 12 checks supported. Refer for human review. |
| 15 Dec | A new payee, account and instruction reopen seven checks. Five retain support. Investigate. |
| 16 Dec | The proposed advance rises to USD 50,000. Gross exposure exceeds the USD 100,000 limit by USD 10,000. Hold. The claimed guarantee offsets none of it. |

**Why the date matters.** At `8960b64`, [source review](../wse/atlas.py) counted later assertions in `excludedLater`. Replaying 14 December from the full packet returned zero even though two later transaction snapshots existed. The [regression cases](../tests/atlas/test_advance.py) distinguish `excludedLaterSnapshots` from later assertions. Preserve the [dated results](../research/atlas/advance-example.json) and check both counts before routing current work. For older packets, inspect the full history. Neither a status nor the [gross calculation](../wse/atlas_exposure.py) verifies an account, sanctions screening, enforceability or recovery.

## Decisions after the replay

The [local router](ROUTE.md) now retains the native finding and separates it from the current next step. An earlier view with later changes routes to reassessment. Every returned grant is checked, including grants in prior assessments. Public readers show dated [order evidence](DECISION-RECORD.md), [payment changes](standards/advance.md) and [capacity alternatives](CAPACITY.md). The capacity example admits only eligible alternatives to its preference comparison. None of these checks measures staff savings.

## What carries over to another decision?

One [scope review](MATCH.md) now compares the requested action with dated support. A quality engineer needs the **right lot**, a data controller the **right purpose**, and a treasurer **cash this entity can draw on time**. A missing answer prompts a request. An applicable refusal stops the proposal. Withdrawal reopens the affected question. The same interface can preserve different reasons and owners.

A synthetic test caught a false match when a loader supplied the literal `undefined` for both lot identifiers. The shared input validator now rejects that marker regardless of case. [Replay the regression](../tests/atlas/test_scope_match.py). If an import used a missing-value code, set its results aside, correct the source mapping and replay before relying on them. A finite list of reserved names cannot verify local identifiers.

The [order handoff](TRIAL.md) compares preparation, checking and rework with a paper checklist. Its fictional example saves one request and still takes more staff time. The [replay example](REPLAY-CONTRACT.md) tests whether a caller can safely retry a calculation and catch a stale reply.

## What does the next person need?

A forwarded link should tell its recipient which question to answer. [Copy a question](https://andydrewie.github.io/world-standards-engine/reviews/) with its example, or copy a blank checklist from the [order](TRIAL.md). Check the approved file before asking the buyer to resend anything. Keep original documents and any completed checklist in approved storage. The public examples accept no customer documents.

- **Separate arrival, logging and use.** In the [meeting example](RECEIPT.md), purchasing had the new quote. The committee secretary received it seven minutes late. A backdated effective time cannot establish what was available to the committee. Preserve both the earlier view and subsequent corrections.
- **Name who can act.** In the [community example](COMMUNITY.md), a missing venue reply, a refusal and a correction lead to different next steps. A committee selects a shortlist. Only the foundation board can award a grant.
- **Expose the trade-off.** In the [capacity example](CAPACITY.md), moving the weight on capacity from 59% to 61% switches the leading eligible option. Ask the board what warrants the weight. Keep cash at risk separate from any estimate of eventual loss.

**交接時，保留問題、證據日期與負責人。** 先查核准檔案，缺件才向對方索取。會議紀錄要區分報價生效、送達、登錄與實際採用的時間。社區補助的入圍與撥款也要分開。評分只用來比較符合條件的方案，偏好權重應交由有權責的人說明。

## Recommended next tests

- **II · Supplier advance.** Can a second reviewer reconstruct the hold, assign each open item and identify what survived the change? Compare the same dated packet with existing controls. Investigate any missed hold before expanding.
- **III · Local JSON interface.** Reuse native evaluations. Preserve workflow, version, scope, cutoff, evidence references, blockers, owner, next step and denied permissions. If a common label hides a difference, retain the native reason. Test older views, withdrawal, conflicts and invalid input.
- **IV · Broader use.** Test another decision with an explicit question, independent expectations and evidence of what transfers. If the cost of entering data outweighs the benefit of fewer errors or faster review, simplify intake and retest.

**Unknown.** The [earlier comparison](../research/scope/effort/README.md) established no efficiency advantage. Measure missed blockers, false holds, preparation and correction time, and voluntary return with a different authorized case. Include withdrawals and denominators. [Pilot guidance](../research/commitment/pilot/README.md) separates rehearsal from field evidence.

## Resume after a break

1. Read [contributor instructions](../AGENTS.md) and the latest release record in [status](../STATUS.md). Check the branch, exact revision, local changes and active assignment.
2. After [setup](REPOSITORY_SETUP.md), replay the [advance](standards/advance.md) and [refusal](DECISION-RECORD.md). Check the cutoff, decisive finding, preserved checks and lack of execution rights.
3. If a result differs, retain both inputs and outputs. Suspend affected guidance, identify dependent reviews and [repair and replay](../EXECUTION.md) before restoring it.
4. When a decision changes, append the date, revision, superseded choice, evidence, limits and next test. Keep private records and restricted originals outside Git.
