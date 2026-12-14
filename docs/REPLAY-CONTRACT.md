# Can I retry a supplier review?

[繁體中文](#重送預付款審查) · [Example code](../research/route/replay.py) · [Request](../cases/route/advance.json) → [Full result](../runs/route/advance.json) · [API](ROUTE.md)

**Repeat the read-only calculation. Keep the payment on hold.** The supplier changed the payee, then raised the advance to USD 50,000. With USD 60,000 outstanding, the [fictional buyer’s policy](standards/advance.md) puts gross exposure USD 10,000 above its limit.

After [setup](REPOSITORY_SETUP.md#run-a-reviewed-checkout), run this command from the repository root with the project environment active. It uses only the public example, local Python and the compiled Lean evaluators. It keeps the JSON in memory and writes no review files.

~~~sh
python -B -m research.route.replay
~~~

Expected output

~~~text
2026-12-14 status=human-review handoff=reassess later=2 open=0
2026-12-15 status=investigate handoff=reassess later=1 open=7
2026-12-16 status=hold handoff=hold-proposal later=0 open=9
blocking=gross-limit approve=false execute=false publish=false
retry matched on this build (request and result)
stale packet rejected (exit 2, digest)
late reply rejected / truncated reply rejected
~~~

**Read the outer `handoff` first.** The `status` describes the finding at the requested cutoff. On 14 December the old instruction had support. Two later snapshots in the same packet make that view historical. On 15 December seven questions reopen. By 16 December the limit breach blocks the proposal, and nine questions remain open. Here `later` is the outer `excludedLater` count. Zero means only that this packet contains no later records. Confirm with the record owner that the submission is current.

## What the caller checks

The [exercise](../research/route/replay.py) pipes one UTF-8 JSON request to `python -B -m wse.route -` per call. The CLI returns one result on stdout or an error on stderr. It contacts no agent, bank or external service.

1. **Bind the request.** The `decision-request/1` supplies the full `packet`, `expectedWorkflow` set to `advance`, `expectedPacketSha256`, `cutoff` and, for a comparison, `previous`. The packet includes the proposed payment date, amounts in minor units, supplier and account references, policy editions and dated reviewer assertions. The example pins the full request in its source before making variations in memory.
2. **Check the reply.** Require the expected exit code, stream, [schema](decision-route-v1.json), workflow, dates and hashes. Inspect the outer permissions and the native review. A `decision-route/1` includes `blocking`, `open`, `manualSources`, a suggested `owner`, bilingual `nextStep` and the detailed `native` result. Even `human-review` only refers the scoped question to a person.
3. **Rehearse failure.** The CLI rejects an older packet with the final snapshot missing. Separately, the example gives the caller the 14 December reply for the 16 December request, then cuts a valid reply short. The caller rejects both. These delivery faults are deliberate.

| Identifier | What it covers |
| --- | --- |
| `packetSha256` | All supplied records and snapshots. The three dates share this hash. |
| `requestSha256` | The full request. Changing even `previous` changes this hash. |
| `native.visiblePacketSha256` | The packet visible at the cutoff. On 16 December, `native.comparison.previousSha256` matches the 15 December visible hash. |
| `digest` | The result excluding its own `digest` field. A different evaluator build can change the receipt and this hash. |

Use [WSE canonical encoding](../wse/records.py) for these hashes. Keep the trusted input and its expected digest separately. Anyone who can replace both can recompute a hash. A digest identifies content. It cannot authenticate a sender, prove freshness or distinguish two calls with identical inputs. A rule ID such as `wse-advance.account` can recur in other cases. Pair it with the workflow and request hash when linking a finding.

## When a call fails

These are the exit codes of `wse.route`. The exercise itself exits 0 after the expected rejections and 1 on an unexpected failure.

| CLI outcome | What the caller does |
| --- | --- |
| Exit 0 and a valid, matching result | Follow `handoff`. A hold is a successful calculation. |
| Exit 2, `digest` or `workflow` | Stop and retrieve the trusted record. Keep the expected hash and workflow checks in place. |
| Exit 2, `input`, `usage`, `request`, `cutoff` or `packet` | Correct the invocation, JSON, dates or evidence. Review the corrected request before submitting it. |
| Exit 1, `engine`, or a timeout | Suspend use of the result. Restore the evaluator or resolve the timeout. Recheck the request before retrying. |
| Missing, malformed, contradictory, unexpected or mismatched response | Discard the reply for routing. Investigate before using any result. Never fall back to yesterday’s answer. |

For example, the stale request produces this error on stderr.

~~~json
{
  "version": "decision-error/1",
  "error": "digest",
  "message": [
    "The packet differs from the expected copy. Retrieve the trusted record.",
    "資料與預期版本不同，請取回可信紀錄。"
  ]
}
~~~

The exercise deliberately repeats the 16 December request once on the same build and compares validated result digests. It never retries a failure automatically. After a lost reply, repeat only the read-only calculation if the same request still applies. Investigate a changed result on the same pinned inputs and build. Changes to the evidence, cutoff or policy require fresh review. The router stores no operation ID and provides no duplicate suppression. A caller must manage its own case and attempt IDs, permissions and downstream actions separately.

**Protect both directions.** Local JSON files are unencrypted. The result can include account tokens, reviewer names and evidence references. Keep originals in authorized storage, use opaque references, and keep payloads out of logs, tickets and version control. The [fault tests](../tests/atlas/test_replay_contract.py) check that a failed exercise emits no partial summary or private diagnostic text.

## 重送預付款審查

完成[本機設定](REPOSITORY_SETUP.md#run-a-reviewed-checkout)並啟用專案環境後，在專案根目錄執行上方指令。程式使用模擬資料，在本機重算，不會儲存審查結果或聯絡銀行。

**請依最外層的 `handoff` 決定下一步。** `status` 反映截止日當時的判斷。12 月 14 日的付款指示原可送交人工審查，但檔案已有兩次變更，須重新評估。15 日改收款人，七項須重查。16 日提高預付款後，曝險總額超出上限一萬美元，另有九項未決，應暫緩提案。請另向資料負責人確認是否有更新的指示。

- **重送前**先確認整份請求仍適用。`packetSha256` 涵蓋完整案件，`requestSha256` 另含截止日與比較日。`native.visiblePacketSha256` 只涵蓋截至當日可見的內容。摘要值無法驗證身分，也無法區分兩次相同的請求。
- **遇到錯誤**，結束碼 2 表示須核對指令或資料。若收到 `digest`，請取回可信版本。結束碼 1 且錯誤為 `engine` 時，請先恢復評估程式。逾時、回覆不完整或與請求不符時，請停止轉交並查明原因，不可沿用舊結論。
- **僅可重算審查。** 本例重送一次並比對結果。系統不會防止重複操作，任何結果都不授權付款、核准或發布。本機檔案未加密，請妥善保管原件，使用代碼，避免將請求或回覆寫入日誌。
