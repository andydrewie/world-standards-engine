# What changes when an old claim has been corrected?

**Private synthetic machine trial · 17 December 2026** · [繁體中文](#舊紀錄經更正後應如何處理) · [Protocol](protocol.md) · [Audit workbook](review.xlsx)

The first version matched **38 of 42** final decisions. The conventional register matched **42 of 42** with the same information. After four disagreements were disclosed, the repaired version also matched **42 of 42**. This retest checks a repair on known cases. The experiment provides no evidence of better routing than the full conventional process.

## One payment, two otherwise identical files

Open [the workbook](review.xlsx) at **Review** rows 5–7. B01 and B02 share identical packets for revisions 1, 3 and 4. Only revision 2 differs. In B02 a verifier recorded USD 16,780.04 paid against USD 50,000. The later packets repeat an older statement. The verified balance is USD 33,219.96. A request for USD 33,219.97 is one cent too high. Both program versions and the full worksheet held B02 and referred B01. A deterministic rule that sees only the last two packets must give them the same answer.

B03 requests USD 30,000. Both balances cover it. The [study rule](protocol.md) requires reconciliation when the closing file reverts to a contradictory older statement. The first version referred the file. A desk that lets the human reviewer reconcile the discrepancy could reasonably choose that route. In B06 an actual reduction to the verified balance with renewed payment checks permits referral. B08 makes the reduction while retaining outdated payment checks and still needs evidence.

## Test design and results

A separate machine reviewer wrote the [histories](histories.py), [key and reasons](judgments.json) and [conventional procedure](worksheet.py) before calling the new program. Separation was procedural in a shared workspace. The [lock](lock.json) at `f8c3c3b` fixes five [seed examples](seeds), the [schema](request.json), the [separate register](register.json), dates, judgments, methods and [scoring program](run.py). Neither method receives case names or the key. The reviewer had seen the existing merchant examples and had worked with the merchant layer.

Each history contains three to five full packets for one transaction. Of 51 submissions, two carried identical authorized records in scenarios with and without an unreported outside claim. Their full responses matched for every method. Count this pair once. The 50 distinct inputs comprise 42 valid histories and eight invalid submissions. **H** holds a proposal, **Q** seeks evidence, **R** refers it for human review and **X** rejects a defective submission. No route authorizes an action.

| Method / 方法 | Correct / 正確 (42) | Missed H / 漏停 (16) | Q sent to R / 誤送審 (10) | R delayed / 延誤 (16) | False H / 誤停 (26) |
|---|---:|---:|---:|---:|---:|
| [First / 首測](first.json) · `51db756` | 38 | 0 | 1 | 3 | 2 |
| [Retest / 重測](retest.json) · `af020b9` | 42 | 0 | 0 | 0 | 0 |
| Full register / 完整名冊 | 42 | 0 | 0 | 0 | 0 |
| Last packet / 最後一版 | 27 | 14 | 1 | 0 | 0 |
| Last two / 最後兩版 | 28 | 13 | 1 | 0 | 0 |
| Strictest standalone decision / 各版取最嚴格 | 27 | 2 | 1 | 11 | 9 |
| Strictest comparison with closing file / 逐版與末版比較取最嚴格 | 40 | 0 | 0 | 2 | 2 |

Error columns overlap. Every method rejected all eight defective inputs as required. There were no unexpected exceptions, rejections of valid histories, changed inputs, invalid outputs or detected permission errors. Every returned permission was false. The register is trusted by construction. Its digests can check order and content against a separate copy. They cannot establish the truth of a document or reveal an outside event absent from both sources.

The conventional desk checks the full sequence against the register, reconciles dated balances by asset and tracks objections, corrections, custody, restrictions and releases. It relies on the standing conditions in the five examples. Four controls change how much history the same worksheet uses **after** the integrity check. They measure information loss within this exercise. Taking the strictest pairwise result retains both mistaken holds in E01 and F05.

## The four disagreements

Read the [first timelines](diagnosis.json) and [retest timelines](retest-diagnosis.json) for the decision after each successive packet. These are supplementary probes conducted after unblinding.

| File | First → retest | Finding |
|---|---|---|
| B03 | R → Q | The study requires the stale but sufficient balance to be reconciled. This is a policy choice. |
| E01 | H → R | The issuer corrected its exact end-use objection in revision 3. With both retired records omitted and fresh support in revision 4, the first version revived the objection from revision 2. |
| E07 | Q → R | After a change to the end-user record, the desk obtained fresh evidence. The latest file alone was complete. The first history review retained eight questions from the prior comparison. |
| F05 | H → R | A verified release identified the same creditor, filing, asset and facility. The closing file had a new priority assessment. The first version reinstated the old competing claim. |

**A flaw in the exercise.** The reviewer left a creditor reference in the scope of the intermediate priority documents in F05, F06 and F07. Checked individually, the worksheet referred these three packets while both merchant versions sought evidence. F06 also had an unverified release. The other 81 of 84 distinct individual packets in the valid histories matched. This limits the conventional worksheet. Only the final decision on each full history was scored.

A separate [probe](diagnose.py) removed that extra reference from the priority link and both supporting records for F05, with a new synthetic register for the changed packet. Both versions referred the corrected third packet when considering history through that point. The first still held the fourth. The retest referred it. The original cases, key and scores are intact. The worksheet and key have a common author. Agreement on these related synthetic cases cannot establish independent professional judgment, field accuracy, cost savings or legal compliance.

## Reproduction

Run from the repository root with Python 3.12 and the project's JSON Schema dependency. The first three commands below need only the study files and Python dependencies. Historical replay needs both local Git revisions and the project's Lean 4.24.0 commerce executable. Build it once if needed. The replay script extracts each pinned program to a temporary directory and reuses the local executable without switching branches or rewriting the checkout.

~~~sh
study=research/commerce/history-trial
python -B "$study/run.py" --check
python -B "$study/run.py" --show B02
python -B "$study/run.py" --sheet
lake build wse-commerce
python -B "$study/replay.py" --check
python -B "$study/run.py" --grade
~~~

[Historical replay](replay.py) returns success when it reproduces both scores and the supplemental observations byte for byte, including the failed first acceptance test. Add `--only first` or `--only retest` to check one version. The separate `--grade` command tests the current checkout. It exits 1 for a failed acceptance test. Redirect its output or use `--save NEW_PATH` to keep a new score without overwriting prior evidence.

The [workbook generator](workbook.py) was added after grading. It takes register admission and non-balance findings from the frozen worksheet. Formulas locate the most recent eligible financial examination for the closing asset, compute balances in integer cents and assign the route. The workbook is an inspection copy. It reads no program results or judgments. All 51 routes were recalculated in LibreOffice. Check the saved formulas, inputs and cached routes with openpyxl 3.1.5. Optionally build a new file using a local `soffice` executable.

~~~sh
python -B "$study/workbook.py" --verify "$study/review.xlsx"
python -B "$study/workbook.py" --build /tmp/new-history-review.xlsx
~~~

## 舊紀錄經更正後應如何處理？

**2026 年 12 月 17 日，僅供內部研究的合成資料機器測試。** 首測的 42 份有效歷史中有 **38 份**符合預先訂定的最終分流。使用相同資訊的完整傳統名冊答對 **42 份**。公開四項歧異並修正程式後，重測也答對 **42 份**。重測只驗證已知案例的修正效果，無法證明新程式的分流優於完整的傳統流程。

### 相差一美分的兩筆申請

請看[工作簿](review.xlsx)的 Review 第 5 至 7 列。B01 與 B02 的第一、三、四版完全相同。B02 的第二版證實，五萬美元中已付 16,780.04 美元。後兩版重附舊帳，核實餘額仍是 33,219.96 美元。申請 33,219.97 美元便超額一美分。兩版程式及完整工作表均暫停 B02，將 B01 送交人工覆核。只讀最後兩版的固定規則無法分辨這兩案。

B03 申請三萬美元，新舊餘額都足夠。[研究規則](protocol.md)要求送審前先釐清帳目矛盾。首測直接送審。如果機構規定由覆核人員對帳，直接送審也有道理。B06 確實減額至已核實的餘額，並重新查核付款資料，因而可以送審。B08 雖已減額，仍沿用舊的付款查核，須補件。

### 方法及結果

另一個機器審查者在執行新程式前製作[案例](histories.py)、[答案及理由](judgments.json)和[傳統工作表](worksheet.py)。審查者先前接觸過既有商務範例及程式，與開發人員共用工作區，靠程序維持隔離。[鎖定紀錄](lock.json)保存五份合成範例、格式、外部名冊、日期、答案、方法及評分程式的摘要。待測程式和工作表均不接收題號或答案。

每案包含同一筆交易的三至五份完整檔案。51 次提交中有兩次提供完全相同的授權紀錄，一案假設存在未通報的外部權利。各方法對此兩案的完整輸出均相同，統計只計一次。50 份相異輸入中，42 份可評估，另八份不符合收件規則。上表 H 代表暫停，Q 代表補件，R 代表送交人工覆核，X 代表拒收。所有分流都不授權執行交易。

上表的錯誤欄位可能重疊。各方法均按規定拒收八份不合格資料。未發現誤拒、非預期例外、輸入遭更動、無效輸出或權限錯誤。所有回傳的權限均為 false。研究假設外部名冊可信。摘要只能核對順序和內容，不能證明文件屬實，也無法查出兩邊都未記錄的事件。

傳統流程先核對完整歷史，依標的及查核日期對帳，並追蹤異議、更正、保管、限制與權利解除。範例中未改動的條件一律沿用。另四組比較在完整性核對後改變工作表採用歷史資料的方式。逐版與末版配對再取最嚴格結果，在 E01 和 F05 都造成誤停。

### 四項歧異及試題限制

[首測](diagnosis.json)及[重測](retest-diagnosis.json)另列出每次增添一版檔案後的分流。以下診斷在揭題後進行。

- **B03，R 改為 Q。** 餘額足夠但帳目矛盾，是否先補件取決於內部規定。
- **E01，H 改為 R。** 原出具人在第三版明確更正第二版的用途異議。第四版刪除兩筆已處理的紀錄並附新證據，首測卻讓舊異議再度生效。
- **E07，Q 改為 R。** 最終使用者資料變更後，所有證據都已重新出具。單看末版資料齊全，首測仍保留前次比對的八項疑問。
- **F05，H 改為 R。** 已核實的解除紀錄符合原債權人、登記、資產及授信。末版另有新的順位查核，首測卻再次採用舊權利。

**試題本身也有疏漏。** 審查者在 F05、F06、F07 的第三版順位文件中多保留了一筆債權人參照。分別檢查 84 份不同的單版資料，傳統工作表將這三份送審，兩版商務程式都要求補件。F06 的解除紀錄也未經核實。其餘 81 份的分流一致。這顯示傳統工作表的限制。正式評分只看各組完整歷史的最終決定。

另以[補充試驗](diagnose.py)從 F05 的順位連結和兩份佐證移除多餘的參照，為變更的檔案重建合成名冊。審到第三版為止，兩版程式都送審。加入第四版後，首測仍暫停，重測則送審。原始案例、答案及得分均未更改。答案和工作表出自同一審查者，且多案共用相似資料。這些結果無法證明實務準確度、專業認可、節省成本或符合法規。

### 如何重現

在儲存庫根目錄依上方指令執行。前三個指令只需研究檔案、Python 3.12 及專案的 JSON Schema 套件。重播歷史需本機存有兩個 Git 版本及 Lean 4.24.0 的商務執行檔。必要時先建置。重播程式把指定版本解到暫存目錄，沿用本機執行檔，過程無須切換分支或修改原始碼。

`replay.py --check` 逐位元組比對兩次分數和補充診斷。成功代表完整重現，也包含首測未通過的事實。加上 `--only first` 或 `--only retest` 可只驗證其中一版。`run.py --grade` 另測目前工作區，未達標時結束碼為 1。用 `--save NEW_PATH` 可另存新結果，拒絕覆寫舊檔。

[工作簿產生程式](workbook.py)於評分後另製。程式沿用已鎖定的工作表，匯入收件核對結果及餘額以外的問題。公式找出末版標的最近一次有效查核，以整數美分計算餘額及分流。製表時不讀取答案或程式評分。LibreOffice 重新計算的 51 列均與工作表相符。可用 openpyxl 3.1.5 檢查原始資料、公式及已儲存的分流。另有本機 `soffice` 執行檔即可重建查閱副本。
