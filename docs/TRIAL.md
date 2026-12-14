# Is a checklist enough?

[Try the handoff](https://andydrewie.github.io/world-standards-engine/trial/) · [繁體中文演練](https://andydrewie.github.io/world-standards-engine/trial/?lang=zh-Hant) · [中文說明](#一張清單就夠了嗎)

**Could purchasing avoid a second request for a report?** Try one fictional order with the person who prepares it and the director who would fund a change. A paper checklist can carry the same information. Test whether software adds enough value to justify the work of entering and checking it.

## Prepare the handoff

The buyer approved packaging adhesive A1 on 4 January 2027. A2 passed testing on 12 January. On 13 January **the buyer refused A2**. Hold the change. Keep A1 within its approved scope. [Trace the refusal](DECISION-RECORD.md) · [Check the source and scope](../research/chain/product.md)

1. Choose the account lead or order clerk to log the reply on RFQ 21 at TW-41. The account lead checks the original and remains responsible for follow-up. The proposed division of work grants no authority.
2. Choose the record to check before asking for another copy. The laboratory reviewer can point purchasing to the A2 test record if the scope still matches. The packaging lead can confirm whether the same carton and calculation still apply. A revised proposal needs fresh written consent. The buyer controls that wait.
3. Download or print the handoff. The lower buttons include the work log. Try the sample figures or fill in invented values. No installation, file upload or account is needed. The page keeps entries in memory. Use only fictional data. Downloaded files are unencrypted.

## Read the comparison

The sample deliberately makes one repeat request disappear while total staff effort **rises by five person-minutes**. Every figure below is invented. The dates of the records tell us nothing about actual waiting time.

| Per fictional order | Checklist | With WSE |
| --- | ---: | ---: |
| Setup and entry, person-minutes | 8 | 19 |
| Review, handoff and corrections, person-minutes | 17 | 11 |
| Total staff effort, person-minutes | 25 | 30 |
| Duplicate requests for still-valid records | 2 | 1 |
| Elapsed minutes waiting on duplicates | 30 | 10 |
| Elapsed minutes waiting for the buyer | 90 | 90 |

Count each person's time once. Two people working together for ten minutes use twenty person-minutes. Track elapsed waits separately, including when they overlap with active work. Blank means unmeasured. Zero means the reviewer observed none. Record whether each method missed the single A2 refusal or wrongly stopped the in-scope A1 alternative.

**Stop and investigate a missed blocker, a false hold or an unresolved disagreement.** If the checklist is as reliable with no more work, keep it. One example cannot justify funding. An [earlier machine comparison](../research/scope/effort/README.md) established no efficiency advantage.

For a [separate authorized trial](../research/commitment/pilot/README.md), agree on the outcome and stop conditions first. Preserve the ordinary checklist before revealing WSE's result. Give separate teams the same dated evidence, controls and deadline. Include training, setup, entry, review, handoff and corrections. Have an independent reviewer compare the outputs without knowing the method. Keep the private log in approved storage. Count every attempted pair, including withdrawals. Record whether the team voluntarily brings a different authorized case.

## Verify the example

The [site builder](../wse/trial_site.py) pins the [fictional input](../runs/chain/change.json), replays it through the [decision interface](ROUTE.md) and checks the [native brief](../runs/chain/brief.json) before publication. The browser only assembles the checklist and compares figures. The recorder and repeat-request choices leave the engine's result intact.

Under **Inspect the dated evidence and WSE result**, download the input and result JSON files. After [local setup](REPOSITORY_SETUP.md#run-a-reviewed-checkout), run the following from the repository root with the downloaded input in that directory.

~~~sh
python -m wse.route TW-41-request.json
~~~

Compare the returned `native.assessment`, `blocking` and `handoff` with the downloaded result. The blocker is `consent`, the handoff is `hold-proposal` and all three permissions remain false. For new records use the [local order workspace](CHAIN.md). Independent practitioner review and evidence of operating benefit remain open.

## 一張清單就夠了嗎？

[開始演練](https://andydrewie.github.io/world-standards-engine/trial/?lang=zh-Hant) · [核對模擬訂單](DECISION-RECORD.md#買方已拒絕換料)

2027 年 1 月 4 日，買方核准包裝黏著劑 A1。A2 在 1 月 12 日通過測試，隔天買方仍拒絕換料。**暫緩改用 A2，僅在原核准範圍內沿用 A1。**

1. 指定客戶主管或訂單專員登錄 TW-41 廠 RFQ 21 的回覆、日期及出處。客戶主管負責核對原件並追蹤。分工不代表授權。
2. 選一份可能不用重複索取的資料。實驗室審查員核對 A2 報告是否涵蓋相同配方、廠區與用途，或由包裝主管核對紙盒及纖維重量的計算方式。若修改提案，仍須重新徵得買方書面同意。何時回覆由買方決定。
3. 下載或列印交接單，頁面下方的按鈕可一併匯出比較表。公開頁面只顯示預先算好的結果，免安裝、無須上傳、不自動儲存。請只用假設數字，勿填機密或個資。下載檔未加密。

**模擬數字只供練習。** 雖然少索取一次、少等 20 分鐘，兩種做法等買方回覆都花了 90 分鐘。計入準備、登錄、審查、交接與更正後，清單共花 25 人分鐘，使用 WSE 則花 30 人分鐘。兩人各工作 10 分鐘就是 20 人分鐘。等待時間另計。空白代表未量測，0 代表確實沒有。

正式比較須另獲授權，在核准的環境內進行。先保存現行作法的結果，兩組使用相同資料、期限與管控措施，再由獨立人員核對。若漏掉買方拒絕、誤擋原核准範圍內的 A1，或仍有爭議，應停止並查明原因。若清單同樣可靠且不多花工時，就沿用清單。單一案例無法證明效益。
