# Should we reserve the production line? · 值得付訂金預留產線嗎？

**Hold the NT$12 million reservation.** Paying the nonrefundable deposit would leave NT$16 million, **NT$4 million below** the board's cash floor. Treasury can seek a deposit of NT$8 million or less. Sales still needs a signed minimum order. The board can consider a separate capped pilot or wait.

**暫緩支付新臺幣 1,200 萬元訂金。** 付款後可動用現金只剩 1,600 萬元，距董事會規定的底線還差 400 萬元。財務主管可改談 800 萬元以下的訂金。業務部門仍須取得客戶簽署的最低採購量承諾。董事會也可以考慮限額試產或等待。

[Compare the dates](https://andydrewie.github.io/world-standards-engine/capacity/) · [試算董事會選項](https://andydrewie.github.io/world-standards-engine/capacity/?lang=zh-Hant) · [Initial proposal](../cases/capacity/reservation.json) · [Native result](../cases/capacity/reservation-result.json) · [Revised terms and evidence](../cases/capacity/reconsidered.json) · [Other capital decisions](CAPITAL.md)

The company, documents, board policy and dates are fictional. All amounts are whole **NT$ millions**. A positive review grants no permission to approve, pay, sign, publish or start work. 本例的企業、文件與政策均屬虛構。通過查核只能送交有權人員審議，付款、簽約、公布或開工都須另行授權。

## Reproduce the review

After [local setup](REPOSITORY_SETUP.md#run-a-reviewed-checkout), run these commands at the repository root with the Python environment active.

~~~sh
python -m wse.capacity reservation
python -m wse.capacity reconsidered --cutoff 2026-12-16
python -m wse.capacity reconsidered --cutoff 2026-12-17
python -m unittest tests.atlas.test_capacity -v
~~~

The action date stays **21 December 2026**. Read `handoff` before using the result. The first packet ends on 14 December. The second extends that same history. Replaying the longer packet at a past cutoff keeps the finding for that date and returns `handoff: reassess` whenever it excludes later entries. `excludedLater` adds the separate counts of terms and evidence records. A zero exit code means the calculation ran.

| Known by | Reservation status | Why it changed |
| --- | --- | --- |
| 14 Dec | `hold` | Cash is short and the order is conditional. Only the pilot and waiting enter comparison. |
| 15 Dec | `hold` | The customer signs. Giving capacity all 100 points still leaves the same cash shortfall. |
| 16 Dec | `investigate` | The revised deposit of 8 leaves exactly 20. Sales checks the order again. The earlier mandate and restrictions reviews cover the 12 million terms. |
| 17 Dec | `human-review` | The board secretary and counsel check the new terms. At 60% weight on capacity the reservation and pilot tie. An authorized person decides. |

## What this board requires

This is the complete scope of the fictional **family-board/1** screen, known and effective from 14 December 2026. It applies to the three alternatives below. No rule here states a legal requirement. The jurisdiction is recorded for the reviewers. The software makes no determination of local law, trust powers or contract enforceability.

| Check | Applies to | Evidence and consequence |
| --- | --- | --- |
| Cash reserve | All three options | Treasury reviews cash net of restrictions, assuming no intervening flows through the action date. At least 20 must remain after the immediate outlay. Without support, available cash and the shortfall remain unknown. |
| Minimum order | Full reservation | Sales confirms a signed minimum order covering these terms. A conditional order leaves the question open. Refusal stops this reservation. |
| Pilot cap | Pilot | Procurement confirms that the separate pilot costs at most 2, can proceed without a minimum order and creates no later purchase obligation. The calculation charges the full cap. |
| Mandate | Each paid option separately | The board secretary checks the proposed terms against the board delegation, matters reserved to trustees and the current succession arrangement. A predecessor's mandate cannot establish a successor's power to bind the company. |
| Restrictions | Each paid option separately | Counsel checks the supplier, contract, use of funds and route for unresolved restrictions. A reported restriction holds that option. |

Waiting costs zero, protects zero days and creates no new contract under these assumptions. A lost slot could still matter. Review displaced orders, contractual exposure, utilization, ongoing liquidity, trustee duties and actual authority separately. Preserve any dissent and the human decision with the exact proposal.

## What if the customer cancels? · 如果客戶取消訂單呢？

The [fictional policy](../wse/capacity.py) treats the full reservation deposit as nonrefundable once paid. The [dated terms](../cases/capacity/reconsidered.json) put that deposit at **12** on 14–15 December and **8** on 16–17 December. The separate pilot costs at most **2** and requires no further purchase. Waiting commits no cash and protects no days.

**Net loss remains unknown.** The signed order check establishes neither a collectible amount nor the value of reusing the line. On [17 December](https://andydrewie.github.io/world-standards-engine/capacity/?date=2026-12-17), copy the review questions for Sales, counsel and Operations. Identify any amounts due on cancellation, the terms that support collection and any replacement orders. Copying the questions sends nothing and leaves the review unchanged.

依本例政策，整線訂金一經支付就不能退。12 月 14、15 日的訂金為新臺幣 1,200 萬元，16、17 日降為 800 萬元。試產上限為 200 萬元，無須追加採購。暫緩投入不用付款，也無法保留產能。**淨損失仍無法估算。** 請在[12 月 17 日的審查](https://andydrewie.github.io/world-standards-engine/capacity/?date=2026-12-17&lang=zh-Hant)複製問題，請業務與法務核對取消訂單後可收取的款項及條款依據，並請生產部門確認能否改排其他訂單。複製問題不會傳送訊息或更改審查結果。

## How a preference can change the comparison

Only alternatives admitted by the [Lean evaluator](../engine/Wse/Semantics.lean) can earn points. The board's illustrative capacity weight is `w` whole points out of 100. The other points reward cash flexibility.

~~~text
available = cash − restricted cash
room      = available − outlay − 20
points    = w × estimated protected days / 30 + (100 − w) × room / (available − 20)
~~~

The example starts with **8** above the floor. The pilot preserves an estimated 15 days out of 30 and leaves 6 of that 8. At equal weights it scores **25 + 37.5 = 62.5**, compared with **50** for waiting. The reservation has no score while held. Estimated days are assumptions. Points do not forecast profit or the chance of delivery.

On 17 December, `comparison.capacityWeightSensitivity` shows how the leading option changes over every whole percentage point. Waiting leads at 0–33, the pilot at 34–59, both paid options at 60 and the reservation at 61–100. `highestPreference` lists every leader. There is no automatic tiebreak. The selected action keeps its own `status` even if another plan ranks higher.

**Why 60%?** The example assumes this weight and gives no business reason for it. The reservation earns all 60 capacity points and leaves no cash above the floor. The pilot earns 30 for 15 of 30 days and 30 for keeping 6 of the 8 above the floor. Try **59%, 60%, 61%**. The board must judge whether the extra 15 estimated days justify committing another NT$6 million. Changing the preview leaves the original scores and mandatory checks in place.

**為什麼給產能 60% 的權重？** 這是案例假設，紀錄沒有說明理由。預訂整線可得 60 分，剩餘現金剛好達到底線。試產保留 30 天中的 15 天，得 30 分，另保留高於底線的 800 萬元中的 600 萬元，再得 30 分。試算 **59%、60%、61%**，依序是試產領先、兩案並列、預訂整線領先。為了預計多保留的 15 天，是否值得多付 600 萬元，由董事會判斷。試算不會改變原始分數或必要條件的審查結果。

The [Python adapter](../wse/capacity.py) compares exact fractions before rendering numeric scores. `exactScore` retains the fraction as text. If a weighted input is missing for an eligible plan or the cash denominator is zero with positive cash weight, `comparison.missingBasis` identifies the gap and the review names no leader. A zero weight removes only that preference from the calculation.

## Prepare another simulation

1. Copy the [initial packet](../cases/capacity/reservation.json) locally. Keep `schema` set to `wse-capacity/1`. Select `reserve`, `pilot` or `wait` in `requestedAction`. Give the proposal, parties, site, jurisdiction and dates stable identities. Record the purpose, decision owner, board instrument, trust and succession references in `context.mandate`. Start with an empty `records` array. Preserve the prior packet separately if the mandate changes.
2. Start `terms` on `preparedOn`. Append one complete snapshot per revision day in ascending order through `actionDate`. Use distinct references for the reservation, order and pilot. Change a reference when the underlying instrument changes. Enter whole, nonnegative cash amounts, restricted cash no greater than cash and a positive deposit. The policy fixes the 20 floor, 2 pilot cap and 30-day horizon. Estimates can be 0–30 days or `null`.
3. Generate evidence bindings for the date when the reviewer records the claim. For example, run `python -m wse.capacity reservation --scopes` for the initial example. Replace `reservation` with a local JSON path or `-` for standard input. Pass `--cutoff YYYY-MM-DD` for another review date. The default date is `preparedOn`.
4. Append a record with `key`, `scope`, `reviewer`, `ref`, `recorded`, `validFrom`, `validThrough` and `state`. Use the scope for that key and date only after reviewing the underlying evidence. For `minimum-order`, use `signed`, `conditional` or `refused`. Other checks take `yes` or `no`. Every stream also accepts `unknown`, `conflict` and `withdrawn`. A reference or digest cannot authenticate a document.
5. Run the review. Follow `blocking` and `open` to the requested action's `findings`. Each issue names an owner and next step. Follow `evidenceKey` to the latest records and their fit. The same checks for all three plans appear under `alternatives`. A known failure takes priority over open questions. An unresolved mandatory check always prevents eligibility.

The [evidence resolver](../engine/Wse/BoardEvidence.lean) uses the latest day visible by the inclusive cutoff. Opposing same-day claims conflict. Evidence must cover the action date inclusively. Withdrawal, expiry and a mismatched scope cannot revive earlier support. The scope binds the proposal context, policy, claim and relevant transitions. Changing a deposit or reservation reference reopens the order, mandate and restrictions reviews for that reservation. Returning to an earlier amount cannot restore old evidence. A change in weight alone leaves evidence intact.

Keep the input and result private. The JSON is unencrypted and unsigned. `visiblePacketSha256` covers the packet through the cutoff. The result records input and executable digests for both Lean runs. Retain a trusted copy separately to detect replacement. The [regression tests](../tests/atlas/test_capacity.py) exercise date handling, bindings, arithmetic, ranking and failure paths. These Python mappings have no new formal proof or practitioner approval.
