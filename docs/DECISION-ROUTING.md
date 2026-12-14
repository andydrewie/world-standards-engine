# Before the commitment

[繁體中文](#決策分流構想) · [How the engine fits](../README.md#where-wse-fits) · [Inspect the saved input and output](DECISION-RECORD.md)

**Which action is someone about to take, and what could they still change?** Approving a budget, placing a nonrefundable deposit and starting work can involve the same proposal. They need different evidence and different authority.

## What you can try now

- [Replay a change of material](EXECUTIVE.md). The [order history](../runs/chain/change.json) and [decision brief](../runs/chain/brief.json) show the evidence, required checks, outstanding work and agent permissions. A missing reply and a refusal can yield the same count with different next steps.
- [Combine checks](standards/usage.md) for a counterparty, trade route and payment. Attach a [dated mandate](../research/atlas/intent.json) to record the purpose, owner, values, authority reference and reasons to reconsider. A reviewer determines which sources apply.
- [Challenge an acquisition assumption or a bond funding plan](DILIGENCE.md). Each example tests a particular claim. The [capital guide](CAPITAL.md) describes the wider diligence those decisions require.

[The local decision API](ROUTE.md) routes eight workflows by their original input formats. [Match a record to the proposed action](MATCH.md) before relying on a certificate, data permission or group balance. Reviewers still choose the scope. [Compare the supplier’s payment changes](https://andydrewie.github.io/world-standards-engine/advance/) or [test a board’s production options](https://andydrewie.github.io/world-standards-engine/capacity/). Only the production example compares weighted preferences among eligible alternatives.

The broader controls below remain **design proposals**. The API does not discover obligations, monitor accounts, exchange private evidence, sign receipts or enforce authorization in another system.

## A proposed decision router

Give a person or an agent a single place to submit an action for review. Keep the routine path short. Spend review time where a wrong decision can do lasting harm.

| Proposed action | What the router would do |
| --- | --- |
| Read an existing brief | Check the caller’s permission, purpose and record version. Return a permitted view and its date. |
| Change a proposal | Identify which facts changed. Preserve the prior record and reopen findings that depend on those facts. |
| Commit money, time, data access or capacity | Check the **exact** revision, party, amount, action, applicable requirements and authority immediately before commitment. A material change or expired approval sends it back for review. |
| Receive a correction after commitment | Notify the owner, identify affected commitments and record the response. Keep the decision as it was understood at the time. |

An institution would set a minimum review for each action and jurisdiction. A manager could add checks or adjust local priorities within a recorded delegation. The agent proposing a payment could never waive a required check, grant itself access or act as its own approver. Record every exclusion, the reason and who accepted it. Uncertain applicability stays visible.

A downstream system would check for a separate authorization tied to the same action and revision. A favorable brief alone would grant no right to move funds, sign, publish or start work.

## A family manufacturer has three options

**Fictional example, in NT$ millions.** A customer wants a new production line but has yet to commit to a minimum order. The company has 28 in available cash and a board policy requiring 20 to remain available. Assume no other cash flows before the next review.

| Alternative | Cash left | What the board learns |
| --- | ---: | --- |
| Pay a nonrefundable 12 now | 16 | The proposal misses the reserve by 4. A higher sales forecast cannot close that gap. |
| Spend 2 on a capped pilot | 26 | The reserve holds. Confirm the pilot carries no further purchase obligation and define the evidence needed to expand. |
| Wait for a signed order | 28 | Liquidity is preserved. The production slot could go to someone else. |

A signed order would improve the demand evidence. It would **still leave the cash shortfall** unless the payment terms, financing or cash balance changed. A counteroffer limiting the immediate deposit to 8 would meet this one condition exactly. The board would still need to consider risk, authority and the value of waiting.

**Look for upside with limited downside.** At 30 days, check cancellation rights and maximum exposure. At six and twelve months, compare utilization, margins and the best other use of that capacity. At three to ten years, test concentration, ownership, resilience and succession. Compare each scenario with doing nothing. Name the assumption that would reverse the preference. A pilot limits the cash at risk only if contracts, staff time and lost alternatives support that conclusion.

## Keep conditions separate from preferences

| Kind of information | How the proposed review should treat it |
| --- | --- |
| Applicable law, contract or mandatory policy | Record the exact source, edition, scope and effective date. Flag a conflict for a qualified reviewer. A high score cannot erase a restriction. |
| Institutional mandate | Interview the people who hold authority. Test their stated priorities against prior decisions, document disagreements and have them sign off on a version. Keep amendment and exception rules explicit. |
| Measured fact or market observation | Store source, unit, geography, observation time, retrieval time and expiry. Use licensed data and authorized connectors. If access is revoked or data goes stale, say what cannot be established. |
| Estimate or forecast | Show a range, method, assumptions and competing explanation. A supplier margin inferred from prices is an estimate. A social post is a lead to verify. |
| Preference | Let authorized teams weight cost, resilience or emissions among eligible alternatives. Show original units, weight owner, version and sensitivity. Count correlated signals once where appropriate. |

For example, logistics could favor continuity and finance could favor liquidity. Show both rankings and the weight at which the preferred option changes. An emissions gap calls for checking period, inventory boundary, activity data and method. It cannot establish a counterparty’s intent.

An organization may adopt a reviewed faith-based financing requirement, trading calendar or charitable mandate. Identify the instrument and its scope. Never infer terms from an individual’s religion, name or location. A voluntary sustainability goal or a personal calendar preference carries only the authority explicitly given to it. A belief about timing supplies no evidence of financial return.

**Where Lean can help.** Given explicit definitions and premises, a proof can check an invariant such as “no preference weight makes a failed mandatory condition pass.” Two clauses that look inconsistent may refer to different dates, entities or actions. Check scope before formalizing a conflict. A proof says nothing by itself about the authenticity of the source, the legal interpretation or the accuracy of a forecast.

## What the next decision should remember

<img src="media/decision-flow/history-print.svg" width="460" alt="Proposed review cycle. Preserve the proposal and mandate, the evidence and assumptions known at the time, and the human decision with its reasons. Compare the forecast with the actual outcome. A new review records what changed in a new version.">

[Mermaid source](media/decision-flow/history.mmd) · [Editable diagram](media/decision-flow/history.svg)

Keep the original assumptions intact. A successor should be able to ask what the founder expected, what actually happened, who disagreed and what would justify a different decision. Record changes to the mandate separately. The governing instrument and applicable law determine who may vote or grant an exception. Trustees retain their duties and custody remains separate.

**Three audiences, three records.** Keep the full review private with encryption, access controls and retention limits. Provide a redacted reason to a counterparty where permitted, with a way to correct the evidence. For example, “We cannot reserve this line on the proposed terms. We can reconsider a smaller deposit and a signed minimum order. Please send revised terms to procurement.”

If authorized, issue a signed receipt for the disclosed version. Only where independent public verification is needed, consider anchoring a cryptographic commitment with fresh private randomness. Keep documents, identities, votes and sensitive reasons off public ledgers. A matching commitment can help verify that a record is unchanged. It cannot prove that the decision was fair or that the evidence was true.

## 決策分流構想

**這次究竟要授權什麼？** 核准預算、付訂金和開工是三個不同的行動。每一步都要確認適用條件、佐證和權限。

目前可在本機[重算訂單](DECISION-RECORD.md#買方已拒絕換料)、[合併查核項目](standards/usage.md)、[記錄決策目的](standards/intent.md)，或[檢視收購與債券案例](DILIGENCE.md)。[本機決策介面](ROUTE.md#本機決策介面)已可依輸入格式分流八種審查，範圍由人選定。可[核對零件批次、客服資料用途或子公司的可用資金](MATCH.md#核對範圍與日期)。[產能案例](https://andydrewie.github.io/world-standards-engine/capacity/?lang=zh-Hant)可對符合必要條件的方案加權排序。自動找出適用義務、跨公司共享佐證和公開存證仍是設計構想。

- **每次行動先確認範圍。** 查閱摘要時確認存取權與版本。提案有變動時，重查受影響的項目。在投入資金、時間、資料權限或產能前，再核對金額、交易對象、條件和授權。摘要本身無權付款或開工。
- **先看必要條件，再比較得失。** 假設一家家族工廠有新臺幣 2,800 萬元可動用，董事會規定至少保留 2,000 萬元。付 1,200 萬元不可退訂金後只剩 1,600 萬元，還差 400 萬元。即使客戶簽了最低採購量承諾，也不會自動補足現金。可改談 800 萬元以內的訂金、花 200 萬元試產，或等訂單確定再投入。
- **把推估和事實分開。** 比較一個月內的損失上限、半年到一年的毛利與產能利用率，以及未來三到十年的客戶集中度和接班風險。各部門可依授權調整偏好權重，不能略過必要條件。Lean 可核對已形式化的性質，條文解讀和佐證真偽仍須由專業人員確認。
- **讓接班人看得懂前因後果。** 保留當時的假設、異議、核准條件和實際結果。誰能表決或核准例外，須依適用法規和治理文件判斷。對外僅在取得授權後說明可改善的原因及補件方式。原件、投票與敏感資料應保密。
