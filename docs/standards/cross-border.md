# The payee changed. Can we still pay? · 收款人變更了，還能付款嗎？

**Hold the transfer while treasury confirms the new instructions.** In this example, the overseas seller asks a UK buyer to pay an affiliate. The reviewer spots a discrepancy in the invoice reference and withdraws confirmation of the request. The seller’s identity and the payment firm’s permissions still have support. Neither settles who is entitled to the money.

**暫緩匯款，請財務人員重新確認收款指示。** 在這個例子中，境外賣方請英國買方把款項匯給關係企業。審查者發現發票編號有出入，撤回了先前確認該指示的紀錄。賣方身分及支付機構的業務許可仍有佐證，收款權限則須另查。

## Replay invoice 42 · 重現第 42 號發票的審查

Run after [local setup](../../README.md#run-the-engine). The [review packet](../../research/atlas/invoice-42.json) contains six narrow questions, synthetic evidence references and a dated withdrawal. The recommendation to pause is the example reviewer’s judgment.

[安裝後](../../README.zh-Hant.md#在本機執行)執行下列指令。[模擬案件](../../research/atlas/invoice-42.json)含六項問題、模擬佐證索引及一筆有日期的撤回紀錄。暫緩付款是範例中審查者的判斷。

~~~sh
python -m wse.atlas assess \
  research/atlas/invoice-42.json \
  --compare-from 2026-12-14 \
  --cutoff 2026-12-15
~~~

| Date · 日期 | Result · 結果 |
| --- | --- |
| 14 Dec | All six checks had support.<br>六項皆有佐證。 |
| 15 Dec | **Payee confirmation reopened.** The other five still had support.<br>**收款指示待確認。** 其餘五項仍有佐證。 |

The five remaining checks cover the seller’s name and registration, the UK payment provider’s identity and permission, and the independent contact used for the call.

其餘五項涵蓋賣方名稱與登記、英國支付機構身分與業務許可，以及獨立取得的聯絡方式。

Inspect `comparison.changed[0]`. Only `fbi-bec.payment-change` reopens. The previous finding remains available. A withdrawal leaves a question open. An explicit denial would yield `condition-unmet`. The reviewer must record any further affected checks. Both reports return `executionAuthorized: false`.

查看 `comparison.changed[0]`。只有 `fbi-bec.payment-change` 需要重審，原判斷仍可查閱。撤回使結果待確認，若賣方明確否認，則為條件未滿足。其他受影響項目也須由審查者登錄。兩次結果都不授權匯款。

[Compare a change to the payment instructions themselves](advance.md). In that separate example the reviewer records a revised transaction and WSE reopens the questions that depend on it.<br>
[比較付款指示本身變更的案例](advance.md)。在另一個範例中，審查者登錄新版交易後，系統會重啟相關查核。

## Three reviews for one order · 一筆訂單，三種審查

1. **[Counterparty](tasks.md#task-counterparty)** — Verify the contracting entity, signatory and ultimate owners. GLEIF Level 2 identifies accounting parents. Use additional evidence for natural persons who own or control the company. Offshore incorporation alone establishes no misconduct.<br>**交易對手** — 核對簽約法人、簽署人權限與最終實質受益人。GLEIF 第二層資料記載合併報表母公司，辨識持有或控制公司的自然人仍需其他佐證。僅憑境外註冊無法推定違規。
2. **[Shipment](tasks.md#task-trade)** — Map the origin, destination, route, classification, end user and use. Confirm each applicable export and sanctions regime, including ownership rules and exceptions. Keep dated screening records. A name search can miss an entity subject to ownership restrictions.<br>**出貨** — 釐清原產地、目的地、運送路線、品項分類、最終使用者及用途。分別確認適用的出口管制、制裁制度、持有規則與例外，保存篩查日期及紀錄。只比對名稱可能漏掉因持股關係受限制的實體。
3. **[Payment](tasks.md#task-payments)** — Identify who collects its own invoice and who moves money for others. For a payment service, check the provider’s exact legal entity, activity, territory, date, permission and any exclusions. Separately confirm the beneficiary, the contractual basis for a third-party payment, account ownership and internal release authority. Verify changes through a previously established channel.<br>**付款** — 區分自行收取貨款與代他人移轉資金。依機構、業務、地區及日期核對支付服務許可與例外。另查收款人、付款給第三方的合約依據、帳戶歸屬及內部付款核准權限，並透過既有管道複核變更。

For UK activity, check the [statutory scope](https://www.legislation.gov.uk/uksi/2017/752/schedule/1) and the [FCA register](https://www.fca.org.uk/firms/financial-services-register). For an EU payment institution, trace [EBA records](https://www.eba.europa.eu/risk-and-data-analysis/data/registers/payment-institutions-register) to the competent national authority and check any applicable cross-border arrangements. A foreign invoice alone cannot determine a licensing obligation. Review the actual services and local law in each relevant market.

英國業務請核對法規範圍及 FCA 登錄資料。歐盟支付機構則從 EBA 名冊追查各國主管機關的紀錄及適用的跨境安排。僅憑境外發票無法判斷是否需要許可，應依實際服務和各地法律審查。

For a US connection, check the specific sanctions program, [ownership through intermediaries](tasks.md#task-counterparty) and any relevant authorizations. In the payment review, distinguish the business activity, federal money services business registration and state licensing. A registration number alone cannot answer all three questions.

涉及美國時，請核對適用的制裁計畫、經由中間實體的持股關係及相關許可。審查付款時，須分別檢視實際業務、聯邦層級的貨幣服務商登記及各州許可。僅憑登記號碼不足以回答這三個問題。

To build a broader packet, combine `--task counterparty --task trade --task payments` with the [start command](usage.md). Shared sources appear once. **No automatic screening, registry lookup or payment occurs.** Keep account numbers and personal records in approved systems. Use references in the review.

建立完整案件時，可在[建立指令](usage.md)合併使用上述三組任務。重複來源只計一次。**系統不會自動篩查、查詢名冊或付款。** 帳號及個資留在核准的系統中，審查只填索引。
