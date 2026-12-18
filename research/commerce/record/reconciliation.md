# Four files, one reviewer

**Can the bank rely on its file alone?** Compare the two commands below. Both start with the same warehouse loan and production advance, the same amount and the same cash cushion. Each desk submits a favorable local review in both examples.

```sh
python -m wse.commerce joint balanced --brief en
python -m wse.commerce joint bank-alert --brief en
python -m wse.commerce joint misfiled --brief en
python -m wse.commerce joint one-source --brief en
python -m wse.commerce joint same-net --brief en
```

| Case | Proposed funding | Bank review | Why |
|---|---|---|---|
| Balanced | Refer | Refer | Together the advances exhaust a $35,000 cushion. |
| Bank alert | Refer | Hold and escalate | A screening refusal in the shipping file identifies the exact bank action. Keep the 24 November response deadline. |
| Misfiled | Hold | Refer | The warehouse received a verified objection to the production payment account. |
| One source | Ask | Refer | The exporter holds the register linking the callback to the original account declaration. Obtain an independent check. |
| Same net | Hold | Refer | One record shows 1,716 received less 16 rejects. Its counterpart shows 1,717 less 17. Both deduct 100 previously allocated and both yield 1,600. The identical stocktake IDs purport to describe immutable lines. |

Every referral requires a separate human decision. Neither the issuing bank's duty to examine nor the effect of a refusal on actual legal rights is determined here. No funds are released.

## Policy and boundary

`shared-review/2` extends the original `shared-review/1` after an [independent review of financial dependencies](../joins/). This is a proposed internal policy of a **fictional** common reviewer. Its authority is [this decision](decisions.md) and the [predeclared extension](../crosscheck/design.md). Its five requirements, owners, exceptions, evidence and review status travel with the JSON result under `jointReview.commonEvidence.schedule`. It supplements the four single-action reports. This preserves each individual desk's original answer and lets another reviewer trace the difference. Its scope excludes cross-company pooling without permission. Different role permissions require different projections and a fresh review.

1. Find the addressed action by its complete scoped assertion, independent of filing location. Only a current inspectable and competent objection reaches another file. A correction is specific to its own issuer, role, record, scope and time. An unrelated favorable report cannot clear it. An examiner whose correction originates with the declarant lacks independence. The single-file examiner now also checks this before retiring a live denial.
2. Require a local affirmative pair. In the common namespace, trace references from each current input to the source records it names. An expired or withdrawn statement loses its support, yet can still identify dependence. Cycles cannot confer independence. Shared downstream summaries alone do not collapse the inputs. A genuinely separate alternative confirmation can restore support. This assumes truthful, complete, unique institutional handles and attested authority. Multiple documents using one handle are conservatively linked. Absent handles cannot reveal an unstated connection.
3. Compare production dates for the same completed batch with reviewable counts. Reconcile the three quantities of a stock observation by scoped line ID and observation role. One sole annex is sufficient for this optional test. Agreements do not sum to extra available units. Separate counts at different times and split production need a purpose-built profile.
4. Require a separate disposition and preserve examination even on a bank stop. A sales dispute does not, by itself, authorize dishonor. Funding is independently paused on its own conflicts. The route applies to a proposed action in this synthetic model. Governing law and the signed instrument may impose different restrictions.

5. Resolve contradictory current grant metadata on the same evidence source. Use only the grant directory. Follow the contract and undertaking to the affected financial premise. A disputed collateral source invalidates the exact bound on that line. Only the responsible file can clear its own local stop. An already admitted correction there also clears a byte-equivalent duplicate after the date and permission projection.

## Failure record

The [frozen study](../crosscheck) published its design and concrete inputs before the first run. It had 11 existing-rule cases and 15 proposed extensions. Eight extensions failed on the initial candidate. Keep that measurement. Replaying these same files after repair tests conformance to this policy, without evidence of generalization or superiority over the worksheet. A second set of owner-written probes in commit `bc76652` failed ten checks before the repair. An intended independent alternative was itself copied from the challenged source, with the same handle still used in the other file. The retest preserves that dependence, and adds a distinct control that actually changes the underlying source. This correction to the owner's test leaves all independent cases unchanged.

```sh
python -B research/commerce/crosscheck/verify.py --original
python -B research/commerce/crosscheck/verify.py --current --require-all
python -m unittest tests.commerce.test_reconciliation tests.commerce.test_facility
```

## 四份檔案，一位獲授權的覆核人

倉庫融資與生產預支共用 35,000 美元的資金餘裕。各部門單獨覆核都可送交人工決策，合併後卻可能有不同結果。可在上方指令使用 `--brief zh` 查看中文結果。

* **出貨檔案中的銀行警訊**只指向該筆信用狀的銀行審單。暫停並升級處理，保留 11 月 24 日的期限。不能自行推論應拒付，也不能用來阻擋無關融資。
* **放錯檔案的異議**雖由倉庫收件，實際針對生產款收款帳戶。須暫停撥款提案，銀行仍須另行審單。
* **來源重複**表示回電查證與原始聲明共用來源。應補取獨立佐證。兩份獨立資料若只是被同一份摘要引用，不能因此判定兩者互相依賴。
* **淨量相同**不代表帳目相符。同一盤點編號的兩份紀錄分別為收料 1,716、報廢 16 與收料 1,717、報廢 17，扣除已分配的 100 後都是 1,600。若編號代表不可改寫的同一筆紀錄，就須停下核對。

這是虛構機構擬議中的內規，前提為同一覆核人可依法查閱四份檔案、識別碼一致且來源關係完整。分批完工、不同時點盤點或第三方禁止揭露的情況須另行設計。原版在 11 組既有規則案例均符合，但在 15 組加測中有 8 組判斷不符。修正後重跑同一組資料只能證明符合指定條件，不能推算實際效益。
