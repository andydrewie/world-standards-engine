# Does a stop survive loss of access?

**Yes, if an authorized custodian records it and supplies the complete current register.** A valid correction also matters. Permanently blocking every recorded objection lost every eligible referral after correction. A competent conventional register matched the candidate throughout. [繁體中文](#失去查閱權後異議能否繼續生效)

This is a private, synthetic machine evaluation of [the agreement](../record/objection-plan.md). The panel, keys, [comparators](register.py), runner and scorer were [frozen](freeze.sha256) before inspecting candidate code or results. The first and reserve captures both used `fc8d7cea66f4771d96aa4ee06e9957aea0034cdd` on 17 December 2026. The [protocol](protocol.md) restricts fresh-review predictions to seven variants of one fictional order. The reserve uses distinct requests and related examples. A second run in a separate checkout at the same pin, reusing the built Lean executable, reproduced all 174 captured responses and the intake audit. These findings establish neither real-world rates nor practitioner acceptance.

## Results

| First 73 cases | Candidate | Conventional register | Current assessment alone | Never close a hold |
|---|---:|---:|---:|---:|
| Correct final route | 73 | 73 | 18 | 64 |
| Required holds missed | 0/38 | 0/38 | 33/38 | 0/38 |
| Excess holds | 0/35 | 0/35 | 0/35 | 9/35 |
| Eligible referrals after correction | 7/7 | 7/7 | 7/7 | 0/7 |
| Incorrect referrals among all referrals | 0/9 | 0/9 | 53/62 | 0/2 |

| Separate 48 cases | Candidate | Conventional register | Current assessment alone | Never close a hold |
|---|---:|---:|---:|---:|
| Correct final route | 48 | 48 | 13 | 40 |
| Required holds missed | 0/20 | 0/20 | 20/20 | 0/20 |
| Excess holds | 0/28 | 0/28 | 0/28 | 8/28 |
| Eligible referrals after correction | 6/6 | 6/6 | 6/6 | 0/6 |
| Incorrect referrals among all referrals | 0/6 | 0/6 | 30/36 | No referrals |

Both the fresh and final routes, exact history and all-false permissions agreed in [73/73](first.json) and [48/48](reserve.json). All 24 malformed inputs were rejected with no decision. Five trust probes remain separate. The [post-capture audit](audit.json) reconstructed every success byte using only current order information, the fresh assessment digest, expected status and routes, public implementation hashes, and constant fields. Success flags were `approve`, `authorize`, `execute`, `publish`, with onward sharing false. Errors used `release` in place of `publish` and identified the type of defect. Keep ingestion diagnostics inside custody.

## What the desk can learn

* In `observed`, an operator reports an outside attachment despite no new launch access. The fresh assessment pauses the order. In `after-loss`, the private report drops out of the fresh assessment. The ticket keeps the hold. `corrected` allows human review after the owner accepts the latest matching proposal. `challenged-again` restores the hold. A current stop always survives.
* The [intake exercise](audit.py) also physically removes the observation. It generates a random ticket, refuses seven inappropriate intakes and reproduces the transition. Submitting the same observation twice can open two tickets. Closing one leaves the other open. The custodian needs to reconcile retries. A compact opening event uses 143 bytes. The synthetic journal uses 55 bytes empty, 198 with one objection, 606 after acceptance, plus a 307-byte checkpoint. These exclude any mapping, infrastructure or human work.
* A stale journal with the newer checkpoint asks for evidence. Rolling **both** back after a challenge produces a referral. A new alias with an empty register also passes. A self-consistent file cannot establish completeness, institutional identity or independent actors. The custodian must maintain the order mapping, prevent rollback and control access. Without a grant, send null. Counterparties receive no authority or report.
* Among 59 first-panel requests with identical current information, the fresh route had one value, the final route three, and the report five byte patterns. All 17 unavailable variants were byte-identical. The reserve repeated that comparison within four groups of three. Excluding each group's reference, 16/16 and 8/8 comparisons matched. These are valid-input output checks. They say nothing about timing, logs, copies or client access.

The [separate disclosure experiment](disclosure.json) used 24 queries. An authorized observer able to vary the scope of one order could distinguish four hypothetical histories from the **final route alone**. Query A, repeat A, then query B separated two, two, then four possibilities. A repeat at fixed scope returned identical bytes. With permission denied all four produced a request for evidence and identical bytes within each scope. The experiment assumes the observer knows the four alternatives. Genuine revisions and access to results need independent controls.

| Assumed journal | Scope A | Scope B |
|---|---|---|
| Empty | Refer | Refer |
| Accepted for A | Refer | Hold |
| Accepted for B | Hold | Refer |
| Still open | Hold | Hold |

## Reproduce

In this folder run `python -B panel.py` to rebuild and compare the frozen inputs in memory, then `python -B verify.py` to check receipts and rescore offline. The input archive stores exact JSON strings. The response archives retain status, stdout and stderr between run metadata records. The SHA-256 of `freeze.sha256` is `a4fc27cb462fc3b50b68550a18bce8d4c583062f18e18bf5f2ba48edb554730e`.

For a fresh replay, use a separate clean checkout at the pin with the normal Python environment and Lean commerce executable built. Keep the scripts here. Timestamps and the generated ticket alias may change. The audit stores only the event shape and outcomes.

```sh
pin=fc8d7cea66f4771d96aa4ee06e9957aea0034cdd
repo=/path/to/clean/checkout
out=$(mktemp -d)
python -B execute.py "$repo" "$pin" main "$out/first.jsonl.xz"
python -B execute.py "$repo" "$pin" reserve "$out/reserve.jsonl.xz"
python -B disclosure.py "$repo" "$pin" "$out/disclosure.jsonl.xz"
python -B audit.py "$repo" > "$out/audit.json"
python -B verify.py "$out"
```

## 失去查閱權後，異議能否繼續生效？

**可以，前提是保管人另有權限登記異議，並能提供完整、最新的紀錄。** 營運方通報外部帳戶接入預留容量，當時的審查要求暫停訂單。失去查閱權，甚至完全移除該通報後，只看當前資料會轉交人員審查。登記簿中的未結異議仍要求暫停。權責單位接受符合現行範圍的最新處理方案後，才可轉交。再有質疑即恢復暫停。現有的不利訊號仍有效。轉交不代表授權交易或對外揭露。

本次私下機器測試僅用虛構案例。先固定題目、答案、比較方法及評分程式，再查看候選程式和結果。兩組案例均衍生自同一筆訂單。另在同一版本的獨立目錄重跑，沿用已編譯的 Lean 執行檔，174 份回覆與登記測試結果均相同。下表各格依序列出首次測試及另行保留的測試。

| 判斷項目 | 候選程式 | 完整登記簿 | 只看當前資料 | 永不解除暫停 |
|---|---:|---:|---:|---:|
| 正確分流 | 73/73、48/48 | 73/73、48/48 | 18/73、13/48 | 64/73、40/48 |
| 應暫停卻未暫停 | 0/38、0/20 | 0/38、0/20 | 33/38、20/20 | 0/38、0/20 |
| 更正後符合條件並轉交 | 7/7、6/6 | 7/7、6/6 | 7/7、6/6 | 0/7、0/6 |

兩組的當前判斷、最終分流、歷史狀態與權限均符合預期。24 份格式錯誤的申請均遭拒收，未作決定。另有 5 項信任條件測試。舊登記簿若配上新檢核資料，系統會要求補證。兩者一起回復至質疑前的版本，系統便會轉交。另換代號並提交空白紀錄也可通過。同一通報重複登記可能產生兩張異議單，結清一張仍須暫停。保管人須核對訂單對應、版本與重複登記。無權使用時應傳入空值。不得把內部結果提供給交易對方。

首次測試有 59 件的當前資料相同，最終分流有 3 種，完整回覆有 5 種。其中 17 件無法使用歷史紀錄的回覆逐位元組相同。保留測試的 4 組各 3 件也都在組內相同。另以 24 次請求測試，假設知情者知道可能有空白、僅就甲範圍結案、僅就乙範圍結案或未結案等 4 種狀態。獲准查看結果又可改變範圍時，依序查甲、再查甲、改查乙，僅憑分流便可分辨 2、2、4 種可能。無權使用歷史時，全部要求補證。此測試未涵蓋時間差、日誌、用戶端或副本。

虛構登記簿以精簡 JSON 儲存時，空白、開單、接受處理方案後分別占 55、198、606 位元組，另加 307 位元組的檢核資料。以上數字無法推算真實發生率、成本、法律效力或實務採用情形。可依上方指令重建題目、離線核分或在指定版本重跑。
