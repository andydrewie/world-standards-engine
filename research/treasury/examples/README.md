# A supplier names a new payee · 供應商指定新的收款人

[Compare online](https://andydrewie.github.io/world-standards-engine/treasury/) · [線上比較](https://andydrewie.github.io/world-standards-engine/treasury/zh-Hant.html) · [Verification methods](../publication.md)

Run `python -m research.treasury.examples.check` from the repository root to check the archived records and both reading views. With the original evaluator build, run `python -m research.treasury.examples.record /tmp/wse-fresh-examples` in a fresh destination and compare `SHA256SUMS`. The capture checks the saved build fingerprint. Another build may produce different hashes.

**Training only.** This package has 27 fictional JSON files. It holds no clearance, bank validation, identity proof or instructions to transfer money. The three components in the handoff exercise are bundled for practice. In real use they would need independent control.

## English

Start with `limit.request.json` and `limit.result.json`. Look at `handoff`, `owner` and `nextStep` before the details. The order proposes USD 50,000 on top of USD 60,000 outstanding. Gross exposure exceeds the buyer's USD 100,000 limit by USD 10,000. Read `blocking`, `exposure`, `open` and `followUp.matters`. There are 14 open questions and one binding restriction. They lead to 11 tasks. Every permission is false.

Every row names two files. For `change`, read `change.request.json` followed by `change.result.json`.

| Pair | What changed | Instruction on the supplied file |
|---|---|---|
| `initial` | First USD 25,000 request | Refer for human review |
| `change` | New payee, account and payment instruction | Ask for evidence. Seven original checks reopen. Five remain supported. |
| `limit` | New payee and a USD 50,000 advance | Hold for excess gross exposure |
| `cap` | Reduce the advance to USD 40,000 | Ask for evidence. The gross cap is exactly met. |
| `original-amount` | Reduce to USD 25,000 | Ask for evidence about the payee |
| `seller` | Pay the seller directly at USD 50,000 | Hold. The gross excess remains. |
| `renewed` | Supporting records for the new payee at USD 25,000 | Refer for human review |
| `conflict` | Counsel disagree about discharge | Hold until resolved |
| `withdrawn` | Account confirmation withdrawn | Reopen the account check |
| `history` | Read the 14 December view inside a later file | Reassess. The original referral is historical. |

Only `initial`, `change` and `limit` describe the opening sequence. The alternatives are separate simulations. A referral allows a person to consider the file. It confers no authority.

**At the next desk.** In the receiver use `limit.request.json`, `limit.result.json` and `register.json`. On 16 December 2026 expect `receipt.16.json`. Change the review date to 17 December. Expect `receipt.17.json`. The earlier hold stays visible and the current instruction becomes `reassess`. A comparison receipt cannot replace the saved result. A different build can reject these files even if it agrees on the amounts.

**Other decisions.** `capacity.15-16.json` and `capacity.16-17.json` compare two changes in a capacity reservation. The two `lot` files compare an installation decision. Both retain the earlier and later findings. They have their own requirements. They are outside the treasury receiver.

## 繁體中文

**僅供模擬練習。** 本資料夾含 27 份虛構的 JSON 檔案，不能據以核准或付款，也無法驗證身分或銀行帳戶。練習時三份交接檔放在一起，無法證明來源獨立。

先看 `limit.request.json` 與 `limit.result.json`。從 `handoff`（目前處置）、`owner`（承辦角色）與 `nextStep`（下一步）開始。買方已有 6 萬美元未結清，擬再預付 5 萬美元，合計 11 萬美元，超過 10 萬美元上限 1 萬美元。`blocking`、`exposure`、`open` 與 `followUp.matters` 列出一項限制和 14 項待查問題，合併為 11 件工作。所有權限均為關閉。

每組各有一份 `.request.json` 輸入檔和 `.result.json` 結果檔。`initial` 為原始申請，`change` 改收款人、帳戶與付款指示，12 項原條件中 5 項仍有佐證，7 項重查。`limit` 提高預付款後超限。其餘為不同模擬情境。`cap` 降至 4 萬美元及 `original-amount` 降回 2.5 萬美元仍需補證。`seller` 改付原供應商仍超限。`renewed` 補齊佐證後可送審，`conflict` 法律意見相左須暫緩，`withdrawn` 撤回帳戶確認須重查。`history` 以後來的檔案回看 12 月 14 日，當時的送審結論只供追溯，目前須重審。送審不等於核准。

**接手審查時**，依序選取 `limit.request.json`、`limit.result.json` 與 `register.json`。核對日為 2026 年 12 月 16 日時應符合 `receipt.16.json`。改為 17 日時應符合 `receipt.17.json`，保留原超限紀錄，目前處置改為重審。比對結果不能代替原審查結果。不同版本的評估程式可能拒收舊檔。

`capacity` 和 `lot` 各兩份檔案，分別比較預留產能和批次安裝決策的前後變化，各有適用條件。這四份檔案不適用於預付款核對頁。
