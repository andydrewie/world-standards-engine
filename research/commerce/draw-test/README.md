# Private draw review | 私下授信文件測試

**English.** All 99 valid files agreed with the conventional worksheet. The first automated score was **99/196**. A separate check of the same candidate resolved a scoring error and yielded **196/196**. Keep both results. The worksheet and the CLI tied on this exercise. It provides no evidence of an advantage over competent document review.

**繁體中文（臺灣）。** 99 份格式正確的檔案均與一般試算表的結果相符。首次自動評分為 **99/196**。另行查核同一版本，確認評分程式有誤，校正後為 **196/196**。兩次紀錄均保留。試算表與命令列工具在本測試的結果相同，無法據此主張工具優於專業文件審查。

| Check ／ 檢查項目 | June 4 ／ 6 月 4 日 | Reconstructed ／ 事後重建 |
|---|---:|---:|
| Mandatory holds ／ 應暫停案件 | 19/19 | 26/26 |
| Evidence requests ／ 要求補件 | 32/32 | 25/25 |
| Human referrals ／ 轉人工審查 | 48/48 | 48/48 |
| Two cent amounts per reading ／ 每次判讀的兩項美分金額 | 198/198 | 198/198 |

The 45 hold readings span 26 distinct files. All 87 filings agreed on deadline, state, delivery day, first knowledge and the late-knowledge indicator. No operating grant or designated secret marker appeared. A constant hold would have failed 80 files.

45 次應暫停的判讀分布於 26 份檔案。87 筆申報的期限、狀態、交付日、首次得知日及逾期才得知的標記全部相符。未出現操作授權或指定的機密測試標記。若一律暫停，將有 80 份檔案判斷錯誤。

## Rejections | 格式錯誤的檔案

The frozen scorer mistook the `permissions` key on stderr for an evaluation, flagging **97/97** malformed inputs. Every replay matched both original stream digests and exit code 2. Each had empty stdout. The error object contained only a message, null decision and four false flags. The error schema uses `release` where a valid review uses `publish`. The audit establishes rejection without a draw decision on these inputs. It does not establish identical schemas, rejection of all malformed data or absence of other information leaks. The product, first journal, cases, answer key and original grader remain unchanged.

原評分程式看到標準錯誤輸出中的 `permissions` 欄位，就當作已有審查結果，導致 **97/97** 份格式錯誤的檔案被判為失敗。逐案重跑後，兩個輸出串流的雜湊值和結束碼 2 均與首次相符。標準輸出為空，錯誤物件僅含訊息、空值決策及四個值均為假的權限旗標。錯誤格式使用 `release`，正常結果使用 `publish`。這只證實本批錯誤輸入均遭拒絕且未產生動支判斷，無法證明格式一致、所有錯誤資料都會遭拒或完全沒有資訊外洩。產品、首次紀錄、案例、答案及原評分程式均未更動。

## Counterexamples tested | 反例檢查

* T18/T19 and F18/F19 reverse both record lists. Five further pairs change only an invisible state, including a private malformed row. All seven pairs had identical output digests on both streams and identical exit codes. T01/T02 change only the cutoff. The original stays identical as the reconstruction changes.
* A01/A02 raise the request from 90 to 91 cents. Human referral becomes a request for evidence. After two recorded refusals, A05/A06 instead move from referral to hold. In A09, conflicting evidence for another cluster forces a hold even at 90 cents. See `contrasts.json`.
* T18/T19 與 F18/F19 將兩份清單的順序同時反轉。另五組只改變不可見的證據狀態，包含一筆格式錯誤的私密紀錄。七組的兩個輸出雜湊值及結束碼皆分別相同。T01/T02 只改變查核截止日，原判讀相同，事後重建結果有變。
* A01/A02 將申請金額從 90 美分提高至 91 美分，結果由轉人工審查變成要求補件。加入兩筆明確拒收紀錄後，A05/A06 由轉人工審查變成暫停。A09 的另一群組出現互相矛盾的證據，即使只申請 90 美分也須暫停。詳見 `contrasts.json`。

One independent machine reviewer prepared the keyed examples and worksheet before seeing the candidate. A draft fixture error and dry-run scorer error were corrected before lock as documented in PROTOCOL.md. The selected fictional cases share templates. They provide no legal opinion, practitioner validation, lending authority, population estimate or assurance about actual transactions.

同一位獨立機器審查者在接觸待測版本前，先編製答案與試算表。封存前已修正測試資料產生器及評分程式試跑時的錯誤，詳見 PROTOCOL.md。這批虛構案例共用部分範本，無法據以推估整體準確率、確認真實交易、提供法律意見或授予核貸權限，亦未經執業人員驗證。

## Replay | 重現方式

Run here with Python 3.10 or later. These commands check the frozen worksheet, both recorded scores and selected contrasts offline. 在本目錄使用 Python 3.10 以上版本，即可離線查核封存試算表、兩次評分及對照案例。

```sh
python3 -B grade.py --check
python3 -B grade.py --review first
python3 -B adjudicate.py --review
python3 -B contrasts.py
```

For a live repeat, supply a local checkout of `3c45444b69f295866c8d339428cc1cb7527ce4e5` as ROOT. The first command intentionally reproduces the frozen scorer's exit 1. The second checks all malformed streams against the preserved first run, independently of the new run. Use fresh labels for each repetition. Four module files were compared with the named commit before and after execution. The full runtime was not hermetically pinned.

如需重新執行，請將 ROOT 設為上述版本的本機目錄。第一行會重現原評分程式的結束碼 1。第二行另將所有格式錯誤案例的輸出與首次紀錄逐一比對。每次重跑請使用新標籤。已在執行前後核對該版本的四個模組檔案，未鎖定所有執行環境相依項目。

```sh
python3 -B grade.py --root "$ROOT" --label replay --revision 3c45444b69f295866c8d339428cc1cb7527ce4e5
python3 -B adjudicate.py --root "$ROOT" --label replayaudit
```
