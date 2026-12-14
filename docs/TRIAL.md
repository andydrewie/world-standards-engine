# Is a checklist enough?

[Try the handoff](https://andydrewie.github.io/world-standards-engine/trial/) · [繁體中文演練](https://andydrewie.github.io/world-standards-engine/trial/?lang=zh-Hant) · [中文說明](#一張清單就夠了嗎)

**Keep the checklist in this example.** Purchasing asks for one fewer duplicate, but the team does five extra person-minutes of work. Both methods leave the same 90-minute wait for the buyer. Try one fictional order with the person who prepares it and the director who would fund a change.

## Prepare the handoff

The buyer approved packaging adhesive A1 on 4 January 2027. A2 passed testing on 12 January. On 13 January **the buyer refused A2**. Hold the change. Keep A1 within its approved scope. [Trace the refusal](DECISION-RECORD.md) · [Check the source and scope](../research/chain/product.md)

1. Choose the account lead or order clerk to log the reply on RFQ 21 at TW-41. The account lead checks the original and remains responsible for follow-up. The proposed division of work grants no authority.
2. Choose the record to check before asking for another copy. The laboratory reviewer can point purchasing to the A2 test record if the scope still matches. The packaging lead can confirm whether the same carton and calculation still apply. A revised proposal needs fresh written consent. The buyer controls that wait.
3. Download or print the handoff. The lower buttons include the work log. Try the sample figures or fill in invented values. No installation, file upload or account is needed. The page keeps entries in memory. Use only fictional data. Downloaded files are unencrypted.

## Read the comparison

Every figure below is invented. The dates of the records tell us nothing about actual waiting time.

| Per fictional order | Checklist | With WSE |
| --- | ---: | ---: |
| Setup and entry, person-minutes | 8 | 19 |
| Review, handoff and corrections, person-minutes | 17 | 11 |
| Total staff effort, person-minutes | 25 | 30 |
| Duplicate requests for still-valid records | 2 | 1 |
| Elapsed minutes waiting on duplicates | 30 | 10 |
| Elapsed minutes waiting for the buyer | 90 | 90 |

Count training and the recorder's entry under setup. Review includes the account lead's check, the reviewer's scope check, the handoff to purchasing and corrections. Count each person's time once per task. Two people working together for ten minutes use twenty person-minutes.

**Check both methods first.** Did either miss the refusal of A2 or wrongly hold A1 within its approved scope? Stop and investigate any yes or unsure answer. Leave unmeasured values blank. Enter 0 only for an observed zero. The worksheet accepts whole numbers from 0 to 9999 per field and compares only complete, undisputed pairs with neither error.

## What would have to change?

Setup takes 11 extra person-minutes and review takes 6 fewer. To **tie** the checklist, subtract the WSE task you hold fixed from 25. Keep every required check.

- With review at 11, setup must fall from 19 to **14** to tie. Only **13 or less** reduces staff time.
- With setup at 19, review must fall from 11 to **6** to tie. Only **5 or less** reduces staff time.

If the fixed task takes all 25 person-minutes, zero for the other task only ties. If it takes more, even zero cannot close the gap. Keep an equally reliable checklist on a tie. If staff time falls, investigate any longer wait before testing another order. Waits may overlap with work or each other. A 20-minute drop in repeat wait cannot establish an earlier handoff.

**Try one inexpensive change first.** Have the reviewer link the dated record on the existing checklist. Can purchasing find the right evidence without asking twice? Count repeat requests and time everyone's work, including making and checking the link. Measure elapsed time from receipt to a correct handoff separately. One exercise cannot justify rollout. An [earlier machine comparison](../research/scope/effort/README.md) established no efficiency advantage.

For a [separate authorized trial](../research/commitment/pilot/README.md), agree on the outcome and stop conditions first. Preserve the ordinary checklist before revealing WSE's result. Give separate teams the same dated evidence, controls and deadline. Have an independent reviewer compare the outputs without knowing the method. Keep the private log in approved storage. Count every attempted pair, including withdrawals. Record whether the team voluntarily brings a different authorized case.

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

**這筆模擬訂單先沿用清單。** 使用 WSE 後，重複索取資料從 2 次降為 1 次，等補寄的時間從 30 分鐘降為 10 分鐘。兩種做法等買方回覆都花了 90 分鐘。等待時間可能彼此重疊，也可能和工作同時進行。少等 20 分鐘，未必提早 20 分鐘交接。

準備與登錄包含訓練及承辦人登錄回覆的時間。審查與更正包含客戶主管核對原件、審查人員確認適用範圍、採購交接與補正。兩人各工作 10 分鐘就是 20 人分鐘。每格填 0 到 9999 的整數，未量測請留白，確實沒有才填 0。

先檢查兩種做法。若漏掉買方拒絕 A2、誤擋原核准範圍內的 A1，或判讀仍待釐清，應停止並查明原因。兩欄都填妥且沒有上述問題，才比較工時。

**怎樣才會省工？** 清單共花 8 ＋ 17 ＝ 25 人分鐘。使用 WSE 後，準備與登錄多花 11 人分鐘，審查與更正少花 6 人分鐘，合計 19 ＋ 11 ＝ 30 人分鐘。維持相同管控措施，一次只調整一項。

- 若審查與更正維持 11 人分鐘，準備與登錄須從 19 降到 **14** 才打平，降到 **13 以下**才省工。
- 若準備與登錄維持 19 人分鐘，審查與更正須從 11 降到 **6** 才打平，降到 **5 以下**才省工。

若固定項目就用完清單的總工時，另一項降到 0 也只能打平。若已超過，單靠調整另一項無法打平。同樣可靠、工時相同就沿用清單。即使工時減少，若等待時間變長，也須查明原因。

**先試一個小改動。** 請審查人員在現有清單附上註明日期的佐證連結。採購能否直接找到正確資料？記下重複索取次數及每個人的工時，包含建立與核對連結。另計從收件到正確交接的時間。

正式比較須另獲授權，在核准的環境內保存私人紀錄。先約定停止條件並保存現行作法的結果，兩組使用相同資料、期限與管控措施。由不知道分組方式的獨立人員核對。納入所有嘗試，包括中途退出的案例。單一案例不足以決定導入。
