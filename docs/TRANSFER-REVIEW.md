# Compare two reviews of one proposal

[Capacity](CAPACITY.md) · [Lot, data use and subsidiary cash](MATCH.md) · [Decision API](ROUTE.md) · [繁體中文](#兩次審查之間有什麼變化)

**The buyer withdrew consent for lot L-42.** The account lead needs written approval for the proposed installation. The fab manager's earlier referral stays visible for comparison. Use **`current.handoff`** to decide who reviews the file next. Even `human-review` grants no authority to act.

## Try the handoff

After [local setup](REPOSITORY_SETUP.md#run-a-reviewed-checkout), activate the project environment at the repository root. These examples use six [fictional requests](../research/treasury/transfer/) for an action on 21 December 2026. Each is a separate copy of what the team had on the named date.

~~~sh
d=research/treasury/transfer
python -B -m wse.transfer_review "$d/lot-15.json" "$d/lot-16.json"
python -B -m wse.transfer_review "$d/lot-16.json" "$d/lot-17.json"
python -B -m wse.transfer_review "$d/capacity-15.json" "$d/capacity-16.json"
python -B -m wse.transfer_review "$d/capacity-16.json" "$d/capacity-17.json"
~~~

| Review dates in December | Earlier → later handoff | What to check |
| --- | --- | --- |
| Lot, 15 → 16 | `hold-proposal` → `human-review` | The refusal gives way to `SIM-BUYER-CONSENT`. The fab manager must still check installation safety separately. |
| Lot, 16 → 17 | `human-review` → `seek-evidence` | `SIM-BUYER-WITHDRAWAL` reopens `buyer`. The account lead follows up. |
| Capacity, 15 → 16 | `hold-proposal` → `seek-evidence` | Reducing the deposit from NT$12m to NT$8m leaves exactly NT$20m. The board and finance team still need the mandate and restrictions checks for those terms. |
| Capacity, 16 → 17 | `seek-evidence` → `human-review` | The board secretary and counsel supply reviews of the NT$8m terms. A person decides whether to reserve the line. |

**Try skipping the middle date.** Comparing the 15 and 17 December lot files puts `buyer` in both `blocking.noLongerListed` and `open.added`. The same issue moved lists. An absent ID alone cannot establish clearance, continuing support or permission to reuse evidence.

These teaching copies retain every observation known through their cutoffs from the [lot history](../cases/match/lot.json) and [reservation history](../cases/capacity/reconsidered.json). The full lot history includes a reissue on 18 December. Reviewing that full packet at the 16 December cutoff gives `status=human-review` and **`handoff=reassess`** because it excludes two later records. Keep all known records in a current submission. Never trim later records to recover a favorable referral.

## Inspect and replay

~~~sh
python -B -m wse.transfer_review "$d/lot-15.json" "$d/lot-17.json"
python -B -m wse.transfer_review "$d/lot-16.json" "$d/lot-17.json" --json
python -B -m wse.route "$d/lot-17.json"
python -B -m unittest tests.atlas.test_transfer_review -v
~~~

The [local comparison](../wse/transfer_review.py) calls `wse.route.evaluate` twice. The stock API accepts one cutoff at a time for these workflows. The text view gives the current next step first. The `transfer-review/1` JSON contains both complete `decision-route/1` replies under `previous` and `current`, plus `changes` for the two lists. Each reply retains its own cutoff, action date, owner, next step, historical flag and denied permissions. `approve`, `execute` and `publish` remain false.

Follow a rule ID to `native.findings` for its evaluation, reason and interpretation. For capacity, follow `evidenceKey` to `native.evidence` and check the relevant terms. For scope reviews, inspect the finding's expected scope and dated records. Each side retains `packetSha256`, `requestSha256`, `digest` and the native visible packet and engine digests. The outer `digest` covers the comparison before adding that field, using [WSE canonical encoding](../wse/records.py). Keep the original requests, trusted hashes, policy and build separately. A new binary can change a digest.

### Check two expected failures

Run these commands individually. Both comparisons should exit 2 and write a fixed error to stderr without a partial report. The first mixes proposals. The second uses the earlier comparison's digest after the file has changed.

~~~sh
python -B -m wse.transfer_review "$d/capacity-15.json" "$d/lot-17.json"
old=$(python -B -m wse.transfer_review "$d/lot-15.json" "$d/lot-16.json" --json | python -B -c 'import json,sys; print(json.load(sys.stdin)["digest"])')
python -B -m wse.transfer_review "$d/lot-16.json" "$d/lot-17.json" --check "$old"
~~~

## Limits

- Supply two complete `decision-request/1` files. Include `expectedWorkflow` (`capacity` or `match`) and a trusted `expectedPacketSha256` for each. A result file cannot replace either input. Python callers can use `wse.transfer_review.compare(previous, current, expected_digest=trusted_digest)` to check a repeat.
- Use a strictly later second cutoff. The workflow, entire context, requested action or case, and full subject must match. A changed entity, role, purpose, mandate, policy, lot or proposal needs separate review. Preserve the previous records and terms in order. Append only observations recorded after the earlier cutoff. Two cutoffs on the same full packet are also supported.
- A zero exit code means the comparison ran. Exit 1 means evaluator failure. Exit 2 means a request, comparison or digest check failed. Stop on any error. The files are unsigned and unencrypted. Check for missing or newer material independently. Anyone who can replace both a packet and its pin can recompute the digest.
- This is a local, read-only comparison of existing fictional policies. Python compares lists and checks bindings. It adds no decision rule, legal opinion, access control, durable event history, formal proof or practitioner assurance. [Regression cases](../tests/atlas/test_transfer_review.py) also cover historical routing, changed roles, disagreement between replies and inputs, and a clause becoming inapplicable while consent remains open.

## 兩次審查之間有什麼變化

請以 **`current.handoff`** 決定下一步。12 月 16 日，買方同意使用 L-42 批次，可交廠長審查。17 日買方撤回同意，客戶主管須重新取得書面核准。直接比較 15 日與 17 日，`buyer` 已從阻擋清單移到待查清單，仍未解決。請另查最新完整紀錄。若檔案已含較晚資料，須依 `reassess` 重新審查。

產線訂金從新臺幣 1,200 萬元降至 800 萬元，餘額剛好達到 2,000 萬元底線。董事會和財務團隊仍須確認新條件的授權及限制。上方指令在本機重算兩份模擬請求。加上 `--json` 即可查閱完整結果、日期、依據及摘要值。請分開保存原始請求及可信摘要值。任何結果都不能授權核准、執行或發布。
