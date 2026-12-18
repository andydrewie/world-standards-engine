# Two plausible files, one dangerous change

A supplier asks to draw **$35,000**. Its $50,000 invoice is genuine. The cash reserve permits the draw. Yesterday's file recorded $15,000.01 paid. Today's file encloses the original invoice from before that payment.

Each file supports its own request when examined in isolation. The first request was only $25,000. **Compare them.** The earlier paid balance leaves $34,999.99. The reviewer has two alternatives. Attach the current ledger and reduce the request by a cent, or obtain independent evidence that the payment record itself was wrong. An earlier referral granted no authority to pay.

~~~sh
python -m wse.commerce demo older-invoice --brief en
python -m wse.commerce pair older-invoice --brief en
python -m wse.commerce pair reduced-draw --brief en
python -m wse.commerce pair reconciled-draw --brief en
python -m wse.commerce pair past-due --brief en
python -m unittest tests.commerce.test_boundaries
python -m research.commerce.extensions.verify
~~~

On the second command inspect the outer `handoff` and `unresolvedHistory`. Both inner records say `human-review`. The comparison says `hold-proposal` for `invoice-balance`. In the last comparison, rent crossed its due date. Moving the start of the cash projection cannot explain what happened to cash. The reviewer needs a refreshed balance. These are fictional USD amounts and internal controls. A recorded opinion can itself be false.

## What the reviewers broke

The [test agreement](../record/assurance-boundaries.md) and original files at `68d45b2` precede the repairs at `dffab9f`. Reviewers saw the implementation. This is directed criticism, separate from the withheld trials.

| Independent review | First inspection | Recheck |
| --- | --- | --- |
| [Custody and parties](trace/README.md) | 14 of 17 prespecified routes. A rewritten seal, a changed serial and a changed minority holder slipped through. Four additional valid comparisons failed the Node reader. | 17 of 17 routes and all four comparisons accepted by the independent reader. Two exploratory variants remain separately identified. |
| [Trade controls](regimes/assessment.md) | The isolated conditional logic passed 12,384 comparisons. Five changes still used old supporting material when composed with the evidence layer. | Each change now requires further evidence. All five corresponding fresh reviews reach a human. |
| [Money, priority and rights](credit/README.md) | Same invoice, different balance. Same date range, unrefreshed cash. Shared collateral with a missing opinion and a filing still on record. Some role labels also attached the right finding to the wrong relationship. | Recheck the full dated file, the visible pool, the claimant's right and the reviewers' common source. The tests cover draw reductions, independent corrections and the bank's own examination. |

An initial test for receivables financing also had a faulty positive key. USD 34,999.99 passes the invoice cap. With a 15% haircut the collateral limit in this case is **$29,749.99** after rounding down. The independent collateral finding still blocks the draw. See `5e55d1a`, the [tests](../../../tests/commerce/test_boundaries.py) and the [first results](credit/reversals.report).

## Professional boundary

A 30% equity stake alone does not establish the result for a separately named custodian. Screen roles on their own terms. The notice check for a selected 15 CFR 744.24(e) premise does not exhaust notification or license duties. See [the regulator review](regimes/assessment.md) on General Prohibition Nine, 15 CFR 750.7(a)(1), the changes in 15 CFR 750.7(c), OFAC program-specific scope and the limits of an application file. A lawful decrease in price, a change of destination and a change in the party using the goods call for different questions. Qualified reviewers must establish jurisdiction, active law, conditions, exceptions and authority.

No two-file reader can find a material record that both submitted files omit. A holder must preserve earlier evidence and the grounds for an authorized correction. Presenting a hash does not establish that the entire file was kept.

## 兩次各自可送審，比對後卻須暫停

原發票金額為 50,000 美元。上次申請 25,000 美元，當時的明細顯示已付 15,000.01 美元。本次申請 35,000 美元，現金也足夠，附件卻是付款前的原始發票。兩份資料分開看都可送審。合併核對後，未付餘額只有 **34,999.99 美元**。請以最新明細少申請一美分，或取得獨立證據證明先前的付款紀錄確有錯誤。

把上方命令的 `--brief en` 改成 `--brief zh`。應先讀最外層的 `handoff`，再查 `unresolvedHistory`。覆核不等於付款授權。測試也曾把發票餘額誤當擔保品上限。另扣 15% 後，本例可採計的擔保價值只剩 29,749.99 美元。若兩份檔案均漏列早期異議，單靠比對這兩份檔案無法復原異議。
