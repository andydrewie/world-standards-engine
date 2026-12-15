# A supplier changed the payee. Can the advance still go ahead?

[Explore ten fixed examples](https://andydrewie.github.io/world-standards-engine/treasury/) · [檢視十個模擬案例](https://andydrewie.github.io/world-standards-engine/treasury/zh-Hant.html) · [Methods and results](../research/treasury/publication.md)

[English](#english) · [繁體中文](#繁體中文) · [Follow the decision](TREASURY-FLOW.md) · [Coverage and gaps](TREASURY-AUDIT.md) · [Reproduce a handoff](../runs/treasury/README.md)

## English

**Hold this advance.** The proposed USD 50,000 would take gross exposure to USD 110,000. The buyer's limit is USD 100,000. A claimed guarantee cannot reduce that total. Reducing the payment to USD 40,000 removes the excess. It leaves a different question open. Can the new payee collect the money and discharge the buyer's debt?

This is a local exercise with an invented order and buyer policy. Use fictional data only. A person or agent can submit a proposal. Authorized people decide separately. The software cannot authorize, send money, verify an account or contact a supplier.

### Open the workspace

Use a trusted copy of **this revision** with Bash, Python 3.12 and [Elan](REPOSITORY_SETUP.md#run-a-reviewed-checkout). First setup may download pinned dependencies. From the repository root run

~~~sh
scripts/review --decision
~~~

Open [Supplier advance](http://127.0.0.1:8765/treasury/) or [the next reviewer's desk](http://127.0.0.1:8765/treasury/receive.html). In the [local chooser](http://127.0.0.1:8765/reviews/) select **Review a changed payee**. This candidate runs on loopback. The published site still contains the earlier prepared examples. Close the server with Ctrl+C.

1. **Start with the payee.** In *Scenario*, choose *Original request*, then *Payee changed*. The supplier now wants its affiliate paid. Five of the original twelve conditions retain support. Seven reopen. Under *Checks*, look at the account confirmation. A callback for `payment-v1` does not establish who controls `vault-02`.
2. **Find the decisive issue.** Choose *Advance increased*. USD 60,000 is outstanding. The new amount reopens financial capacity and exposure review, leaving nine of the original twelve open. Five additional buyer questions are open. The separate gross test already requires a hold. Fifteen matters are grouped into eleven follow-ups. Each underlying finding remains visible.
3. **Compare the options.** Open *Terms*. Try *Reduce to the limit*, *Restore the first amount* and *Pay the supplier directly*, returning to the earlier terms after each simulation. Each change creates a dated entry. The first two remove the excess but require evidence. Paying the supplier directly at USD 50,000 retains the hold. Change the amount to USD 40,000.01 for a one-cent excess.
4. **Read the reasons.** *Conflicting legal opinions* preserves both records even though no question is counted as open. *New evidence received* can go to a human. *Confirmation withdrawn* reopens the account check. These are distinct fictional files. Only a dated withdrawal can retire an earlier, live adverse party record.
5. **Separate past and present.** In *History*, inspect 14 December inside the later file. A dated referral survives as history while the current action is to reassess. Flag a newer revision. Navigating back cannot clear the warning. Save a request and its result under *Files* before replacing a scenario or closing the tab. Edits are held only in that tab. Inspect the full JSON if you need the dates and evidence references behind a finding.

### Pass a file to another reviewer

Save the request and the **first full result** (`treasury-result/1`) together. A second review produces a **comparison** (`treasury-recheck/1`). Keep it separately. The comparison tells the recipient what to do today. It does not replace the result or describe all the evidence available at the original cutoff.

When opening another request, check the full filename under the selector. Switching languages keeps the selection. Only *Open and check* evaluates it. *Return to prior result* cancels the selection. A filename alone says nothing about the file's contents.

Keep the trusted original request separately. At the next desk, reproduce it against the saved result on the same build. Supply a dated register statement from a separately verified custodian. The page includes a training case. The same statement reproduces the hold on 16 December. On 17 December the next reviewer must reassess. The saved restriction remains visible.

| What arrived | What the receiver does |
|---|---|
| The request, matching result and same-day register statement | Returns a handoff for the supplied exercise, including the dated payee and instruction |
| No statement, an old result, an unconfirmed revision or the same declared reviewer and custodian | Preserves the earlier findings and directs the file owner to reassess |
| Malformed data, changed result or different evaluator | Rejects the comparison and provides no usable instruction |

The register is a supplied statement. The comparison cannot authenticate identities, check the delivery channel, determine whether records were omitted, establish the real day or detect an unseen amendment. Identify the custodian, confirm the contents and preserve earlier files independently. Day-level cutoffs cannot order two changes within a day. The exercise accepts **one buyer**, tokenized payment details, USD and a narrow date window. Its two declared market records cannot establish real legal eligibility. No production register, bank, screening feed, identity provider, customer storage or outbound integration is connected.

### Inspect the rules

- The [underlying review](standards/advance.md) retains twelve assertions, their sources and a separate gross calculation. Count open, supported and blocked findings independently.
- The [five party conditions](TREASURY-PARTY.md) examine ownership, restrictions, an independent callback, the contract and the provider. The [seven capital conditions](TREASURY-CAPITAL.md) examine purpose, cash, stress, delegation, separation of duties, concentration and recovery. Their concrete thresholds belong only to this fictional buyer.
- The [Lean guard](../research/treasury/guard.md) selects the handoff from three supplied booleans. Proof covers that choice. It assumes the inputs are correctly classified. The [challenge record](../research/treasury/README.md) distinguishes tested behavior, first failures and evidence still required from people.

## 繁體中文

**先暫緩預付。** 買方尚有 6 萬美元的預付款未結清。這次若再預付 5 萬，總曝險達 11 萬，超過 10 萬美元的上限。所稱保證無法抵減。即使預付款降至 4 萬美元，也要另外確認新收款人有權代收，且付款後買方的債務確實消滅。

這是本機模擬。請只用虛構資料。人或代理程式都可以提出方案，核准仍由具權限的人另行辦理。WSE 不會撥款、查驗真實帳戶或聯絡供應商。

### 本機操作

使用含有本次修改的版本，備妥 Bash、Python 3.12 和 [Elan](REPOSITORY_SETUP.md#run-a-reviewed-checkout)。在專案根目錄執行 `scripts/review --decision`，開啟[供應商預付款](http://127.0.0.1:8765/treasury/?lang=zh-Hant)或[交接覆核](http://127.0.0.1:8765/treasury/receive.html?lang=zh-Hant)。首次安裝可能需要下載相依套件。完成後按 Ctrl+C 關閉伺服器。

1. 在「模擬案例」依序選「原始申請」及「變更收款人」。原先十二項中，五項仍有佐證，七項要重查。在「查核」確認先前回電只涵蓋舊的付款指示。
2. 選「提高預付款」。財務能力與曝險另須重查。原先十二項有九項待查，另外十二項買方條件中有五項待查。加上超限，十五項問題整理為十一項分工。超限本身就足以暫緩。
3. 在「條件」逐一試算「調降至上限」、「恢復原始金額」、「改付供應商」，每次回到原條件再試。前兩個方案都需要補件。改付供應商但維持 5 萬美元，仍然超限。
4. 比較「法律意見相左」、「收到新佐證」及「撤回帳戶確認」。分別要暫緩、送交權責人員審查、補齊佐證。未列待查的項目仍可能有明確的暫緩原因。
5. 在「沿革」回看 12 月 14 日。當時可以送審，完整檔案已有新紀錄，現在須重審。「檔案」可另存輸入和結果。更換案例或關閉分頁前請先保存。

### 交接時要核對什麼

請一併保存原始輸入與**首次完整審查結果**（`treasury-result/1`）。接手後產生的**比對紀錄**（`treasury-recheck/1`）只說明覆核當日應如何處理，必須另存，不能取代原結果。

另選輸入檔時，請核對選檔按鈕下方的完整檔名。切換語言會保留所選檔案。按「開啟並查核」才會重新審查。按「返回上次結果」則取消選檔。不能只憑檔名認定內容正確。

接手者應另行取得可信輸入檔，使用相同版本重現結果，並向獨立的檔案保管人取得當日登錄證明。教學案例在 12 月 16 日確認暫緩，隔天再用舊證明就要重審。舊的限制仍會保留。未附證明時要重審。格式有誤、結果被改動或程式版本不同時，比對會失敗。

模擬資料無法證明身分、管道、檔案完整性或實際日期。以日為單位也無法確認同一天內兩項變更的先後順序。此版本只適用於範例買方、美金及指定期間。請另行查核司法管轄區、支付服務商資格、契約效力及帳戶真偽。

[圖解流程](TREASURY-FLOW.md#繁體中文) · [交易對手與合約](TREASURY-PARTY.md) · [資金與供應](TREASURY-CAPITAL.md) · [重現指令](../runs/treasury/README.md) · [研究方向](JUDGMENT.md#繁體中文)
