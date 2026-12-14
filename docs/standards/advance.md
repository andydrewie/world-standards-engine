# Can we recover the advance? · 預付款能收回嗎？

**The supplier wants us to pay an affiliate.** The seller may be genuine. The affiliate may be in the same group. We still need evidence that the account belongs to the beneficiary and that the payment will settle the debt.

**供應商要求改付關係企業。** 即使賣方身分屬實，收款人也確屬同一集團，仍須核對帳戶歸屬及付款能否清償債務。

[Try the three scenarios](https://andydrewie.github.io/world-standards-engine/standards/?task=advance) · [繁體中文](https://andydrewie.github.io/world-standards-engine/standards/?task=advance&lang=zh-Hant) · [12 policy questions · 12 項查核](advance-policy.md) · [Results · 結果](../../research/atlas/advance-example.json)

## The decision · 決策

All figures, parties and evidence in this example are fictional. This buyer limits gross supplier advances to USD 100,000. An existing USD 60,000 is outstanding. A claimed USD 50,000 guarantee never reduces this limit calculation.

範例的金額、各方及佐證均為模擬資料。買方設定預付款總額上限為十萬美元，已有六萬美元未結清。所稱五萬美元的保證無法抵減本政策的總額計算。

| Date · 日期 | Result · 結果 |
| --- | --- |
| 14 Dec | **Human review.** A USD 25,000 advance brings exposure to USD 85,000. All 12 checks have support.<br>**送交人工審查。** 預付兩萬五千美元後，總額八萬五千美元。十二項都有佐證。 |
| 15 Dec | **Investigate.** The payee, account and instruction change. Seven checks reopen. Five keep their support.<br>**補查。** 收款人、帳戶及指示變更。七項重審，五項仍有佐證。 |
| 16 Dec | **Hold.** Increasing the advance to USD 50,000 brings exposure to USD 110,000. Even perfect paperwork would leave a USD 10,000 excess.<br>**暫緩。** 預付款提高到五萬美元，總額十一萬美元。即使補齊文件，仍超額一萬美元。 |

The buyer must recheck restrictions, conduct, recourse, provider permissions, account confirmation, debt discharge and internal authority on 15 December. The earlier assessment remains available. No status authorizes payment.

十二月十五日須重查交易限制、誠信、追償、支付機構許可、帳戶確認、債務清償及內部權限。舊版判斷可回查。任何結果均不授權付款。

## Where to look · 查核方向

- [Identity and control · 身分與控制](tasks.md#task-counterparty) — Match the legal entity and follow its ownership chain. 核對簽約法人並追查持有鏈。
- [Conduct · 誠信](tasks.md#task-conduct) — Resolve possible matches. A shared name, offshore address, public role or allegation alone cannot establish wrongdoing. 查明是否同一主體，勿僅憑同名、境外地址、公職或指控認定違法。
- [Credit and remedies · 財力與救濟](tasks.md#task-credit) — Check the seller’s capacity, guarantor and enforcement options. 查核賣方履約能力、保證人及執行途徑。
- [Critical providers · 關鍵第三方](tasks.md#task-outsourcing) — Check incident obligations, data access, supplier concentration, worker safeguards and tested exit options. 查核事件通報、資料存取、供應集中、勞工保護與退場演練。
- [Shipment · 出貨](tasks.md#task-trade) and [payment · 付款](tasks.md#task-payments) — Confirm the relevant jurisdictions, actual activity, route and recipient. 確認適用地區、業務、路徑及收款人。

## Replay · 重現案例

After [setup](../../README.md#run-the-engine) run from the repository root with the project environment active. The [initial packet](../../research/atlas/advance-reviewed.json) already contains the synthetic reviewer assertions. The later snapshots contain changed terms only.

[完成安裝](../../README.zh-Hant.md#在本機執行)並啟用專案環境後，在根目錄執行。初始案件已附模擬審查紀錄，後續版本只有條件變更。

~~~sh
d=research/atlas
python -m wse.atlas \
  revise-advance \
  "$d/advance-reviewed.json" \
  "$d/advance-affiliate.json" \
  > affiliate.json
python -m wse.atlas \
  revise-advance affiliate.json \
  "$d/advance-increase.json" \
  > increase.json
python -m wse.atlas assess increase.json --cutoff 2026-12-14
python -m wse.atlas \
  assess increase.json \
  --compare-from 2026-12-14 \
  --cutoff 2026-12-15
python -m wse.atlas \
  assess increase.json \
  --compare-from 2026-12-15 \
  --cutoff 2026-12-16
~~~

Inspect `advanceReview` for the disposition, open questions, blockers and gross exposure. Inspect `comparison.changed` and individual findings for evidence references. Reproduce the website’s fixed example with `python -m wse.atlas_advance`.

查看 `advanceReview` 取得處理方向、待查事項、阻礙與總額。查看 `comparison.changed` 及各項查核結果追溯佐證。網頁範例可用上述模組重現。

### Is this the latest review? · 這是最新的審查嗎？

**Check both counts before routing.** In `increase.json`, all reviewer assertions arrived on 14 December, so `excludedLater` is zero at all three cutoffs. The payment terms changed twice. On 14, 15 and 16 December, `excludedLaterSnapshots` is 2, 1 and 0 respectively. These counts describe only the supplied packet. The earlier findings, `advanceReview` and `visiblePacketSha256` still reflect exactly what was visible at the cutoff.

**轉交前請核對兩個數字。** 在 `increase.json` 中，所有審查紀錄都在十二月十四日登錄，因此三個截止日的 `excludedLater` 均為零。付款條件改了兩次，十四、十五、十六日的 `excludedLaterSnapshots` 依序為 2、1、0。數字只反映所提供的案件檔。先前的查核結果、`advanceReview` 及 `visiblePacketSha256` 仍以當時可見的資料為準。

If either count is positive, keep the result as history and reassess before using it for the current proposal. If an older advance report lacks the snapshot count, replay the original packet with the current reader. A comparison reports the earlier counts as `comparison.previousExcludedLater` and `comparison.previousExcludedLaterSnapshots`.

任一數字大於零時，請保存歷史結果，並在處理現行提案前重新審查。舊版報告若沒有交易版本計數，請用新版程式重讀原始案件檔。比較結果中的 `comparison.previousExcludedLater` 及 `comparison.previousExcludedLaterSnapshots` 顯示前一截止日的兩項數字。

An expired confirmation for an old account cannot support a new instruction. Recheck the beneficiary and instruction independently. [Correction and replay](../../research/atlas/advance-replay.md)

舊帳戶的過期確認紀錄無法佐證新指示。請透過獨立管道重新核對收款人及付款指示。[修正與重現紀錄](../../research/atlas/advance-replay.md)

## Prepare your own · 建立案件

1. Copy [the input](../../research/atlas/advance.json) privately as `advance.json`. Use stable references, including an opaque account token. Change references when records change. Keep bank and personal details outside WSE.<br>將範例複製為私有檔案。代碼須穩定，底層資料改變時更換對應代碼。請勿輸入真實帳號或個資。
2. Add `--advance advance.json` to [start](usage.md). This automatically includes the 12-question policy. Optional tasks add other sources. Selecting the policy as a source alone only creates a worksheet-style review.<br>建立案件時加入該參數會自動納入十二項政策查核，可另外選取來源。若只選政策來源，僅進行一般佐證審查。
3. Enter nonnegative integer minor units in one declared currency. Use `null` for an unknown existing balance or limit. Verify currency, scale, group perimeter and balances separately. Enter zero and a null reference when there is no claimed guarantee.<br>同一幣別以最小單位的非負整數填寫。未知餘額或上限使用 `null`，另核對幣別、單位、集團範圍及餘額。無保證時填零，索引填 `null`。
4. Record scope and evidence separately. Positive evidence needs `--valid-through YYYY-MM-DD` or the worksheet’s `ValidThrough` cell. It must cover the later of the proposed payment date and review cutoff. Unanswered policy questions, disputed exclusions and sources requiring manual investigation prevent referral.<br>分別登錄適用範圍及佐證。肯定佐證的效期須涵蓋付款日與審查截止日中較晚者。問題未答、政策排除有爭議或仍須人工查閱，都不得送核。
5. Use `revise-advance` with one new dated snapshot after the previous review day and by the payment date. Keep each previous file. For same-day changes start a separate review. Supplemental questions conservatively reopen on any revision. Compare cutoffs within the same packet.<br>以新日期加入交易版本，須晚於前次審查日，且不晚於付款日。保留舊檔。同日變更另建案件。補充來源遇到變更會全部重審。

**Limits.** This voluntary buyer model uses declared data and reviewed evidence. It cannot discover hidden changes, verify signatures or accounts, search live lists, assess every jurisdiction, authenticate a packet, forecast default or estimate recovery. A packet digest helps reproduce a view. Control access to the original records and obtain independent review.

**界線。** 此範例採用申報資料與審查紀錄，無法主動發現隱藏變更、驗證簽名或帳戶、即時查詢名單、判定所有司法管轄區的要求、鑑別案件真偽或預測違約與回收率。請妥善保管原始紀錄並獨立覆核。
