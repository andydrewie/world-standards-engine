# Can a funding desk rely on a correction filed elsewhere?

**A single contract objection can stop two decisions.** An objection to a bank's contract file stopped bank review. When another desk held the same objection, the common reviewer showed the issue but still referred an advance dependent on that sale. The error was in applying the finding. It would have persisted even with a perfectly authentic record.

This independent exploratory review started **after** the original [four-file trial](../crosscheck/). It reused a synthetic transaction, varied the records and validated all 56 generated requests. Results are paired tests of policy consistency. They cannot measure population frequency, human accuracy or delay. [Original critique](first.md) · [decision 20](../record/decisions.md) · [policy](../../../wse/commerce/reconciliation.py)

| Test family | First result | Retest | What can a reviewer now inspect? |
|---|---:|---:|---|
| Sale, reserve and independent bank review | 11/14 | 14/14 | Follow a disputed contract to the underlying sale, or a dependent verification to the reserve. Preserve the separate bank deadline. |
| Conditional collateral ceiling | 12/20 | 20/20 | An unsupported line no longer displays a $35,000 exact ceiling. Preserve the optimistic bound to expose even a best-case shortfall. |
| Operational ancestry | 5/6 | 6/6 | A plant source with and without the documented `RAW-` prefix remains one input when the report moves. |
| Permission, corrections and declarations | 8/16 | 15/16 | Both outcomes of a restricted record leave an identical question. A lone negative declaration prompts inquiry. The last disagreement is below. |

Retesting after reading the cases checks implementation against the revised policy. Do not pool the denominators with independent trials. The saved inputs use synthetic source aliases unique within this institution. Only a common reviewer permitted to read the relevant files and grant directory may use these findings.

## A contested hold

`copy-reverse` expects two referrals. A copy of a correction has reached the warehouse. The payment team still has a current objection. Under the proposed control, a correction issued to another file cannot silently release an earlier local stop. The funding route stays on hold. The bank continues its separate review. This is a missed positive under the independent reading. The economic cost of waiting is unknown. Counterparties could agree on an authoritative common disposition with queryable scope, acknowledgment and revocation, then measure avoided delay against invalid releases.

Try these fictional orders with the same amounts. Each command produces a local advisory review. Omit `--brief en` to inspect the issue indexes under `jointReview.commonEvidence.reliance`.

```sh
python -m wse.commerce joint bank-alert --brief en
python -m wse.commerce joint sale-objection --brief en
python -m wse.commerce joint priority-gap --brief en
python -m wse.commerce joint unacknowledged --brief en
python -m wse.commerce joint acknowledged --brief en
```

## Reproduce

`25f5f6a` preserved the first observations and programs. `first.jsonl`, `ceilings-first.jsonl`, `streams-first.jsonl` and `copies-first.jsonl` retain each input hash and the first results. Each run checks both the case identity and expected result before grading. The live check requires the stated set of differences to reproduce. To demand a perfect match, add `--require-pass` to the second command. It exits 1.

```sh
python -B research/commerce/joins/compare.py
python -B research/commerce/joins/compare.py --rerun
python -m unittest tests.commerce.test_facility tests.commerce.test_reconciliation
```

## 更正紀錄送到別處，能恢復撥款嗎？

相同的合約異議原本只擋下銀行審單，倉庫檔案內的異議未傳到以同一買賣契約為前提的融資覆核。修正後，系統會列出各受影響項目。若擔保權順位尚未查清，便不列 35,000 美元為確定上限，仍保留樂觀估算以辨識即使條件最有利也無法彌補的差額。銀行的獨立審單期限仍然有效。

這次是在原有測試後另行設計的探索性檢驗。原版的合約與準備額、融資上限、來源關聯各符合 11/14、12/20、5/6。修正後重測均符合。涉及權限、異議與更正的 16 案由 8 案符合增至 15 案。唯一保留的歧見是承辦單位尚未收到更正，另一單位已經收件。測試者認為應可送審，系統仍暫停融資。用 `--brief zh` 比較上列最後兩案，可看到更正到達承辦單位前後的差異。所有數據均來自虛構交易，未證明實際可節省的時間或損失。
