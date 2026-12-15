# Same payment, different board limits · 同一筆預付款，兩套董事會限額

[English](#english) · [繁體中文](#繁體中文) · [Reproduce · 重現](#reproduce) · [Six pairs · 六組比對](exhibit.json)

## English

**The stricter mandate changed the next step in four of six files. It added reasons to hold in all six.** A reviewer who sees only “hold” could miss three problems with the larger advance. Even a referral for human review carries no authority to approve, execute or publish.

The [six files](../examples/) describe one fictional buyer considering a payment on 18 December 2026. Each row compares two versions of the same file as known on the indicated day. The board sets the mandate at the outset. Only the mandate and the hashes that depend on it change within a pair. The original payment review, five counterparty findings, exposure and open questions stay the same.

| File and December cutoff | Balanced | Guarded | Open under both |
|---|---|---|---:|
| [First request](../examples/initial.request.json) · 14 | Human review | Hold | 0 |
| [New payee, account and instructions](../examples/change.request.json) · 15 | Seek evidence | Hold | 12 |
| [Fresh supporting records](../examples/renewed.request.json) · 16 | Human review | Hold | 0 |
| [Account confirmation withdrawn](../examples/withdrawn.request.json) · 17 | Seek evidence | Hold | 1 |
| [Counsel disagree about discharge](../examples/conflict.request.json) · 16 | Hold | Hold | 0 |
| [Advance raised to USD 50,000](../examples/limit.request.json) · 16 | Hold | Hold | 14 |

### Why the last two holds differ

Three [buyer limits](../../../docs/TREASURY-CAPITAL.md) apply together. Equality satisfies each limit. The reviewer cannot switch mandates to clear a shortfall.

| Requirement | Balanced | Guarded | Same facts in both runs |
|---|---:|---:|---|
| Cash floor after payment and again after 30 days without receipts | USD 30,000 | USD 60,000 | The USD 25,000 advance leaves USD 60,000 after stress. The larger advance leaves USD 35,000. |
| Maximum supplier share of Line 7 critical units planned for 30 days | 60% | 45% | 55% |
| Maximum interruption beyond stock cover | 2 days | 1 day | Backup took 10 days in a drill. Stock covers 8 days. |

[Compare the first USD 25,000 request](../../../docs/atlas/mandates-en.svg) · [Phone](../../../docs/atlas/mandates-en-small.svg) · [Mermaid](../../../docs/atlas/mandates-en.mmd)

The guarded policy adds concentration and recovery restrictions to every fixed file. In the legal dispute, opposing opinions about whether the payment settles the debt already require a hold. Zero open questions can coexist with a blocking finding.

For the larger advance, keep two calculations separate.

* **Cash after stress** is USD 150,000 available less 50,000 advanced, 40,000 committed and 25,000 of additional estimated spending. USD 35,000 remains. That misses the guarded floor by USD 25,000.
* **Gross exposure** is USD 60,000 outstanding plus USD 50,000 proposed. The [gross limit](../../../docs/standards/advance.md) is USD 100,000. The claimed guarantee offsets none of the USD 10,000 excess. Both mandates retain this restriction.

That gives one reason to hold under the balanced policy and four under the guarded policy. Nine payment questions and five [counterparty questions](../../../docs/TREASURY-PARTY.md) still need evidence. Resolving the excess alone would leave those questions outstanding.

### What the 300 runs establish

Only **12 runs** isolate the bundled policy change. The other **288** change facts near each mandate's thresholds. For each of the six files and two mandates we crossed three stress balances (one US cent below the floor, exactly on it, one cent above), two shares (at the ceiling or one basis point over), two recovery gaps (at tolerance or one day over) and two register states (matched or newer). Each trial starts from a separate copy. A newer entry calls for reassessment while preserving the dated findings.

All 300 matched the precomputed targets. The current instructions were 144 reassessments, 136 holds, 10 evidence requests and 10 human reviews. All 50 larger advances retained the gross restriction. The 26 current files required a hold and the 24 older files required reassessment. Across these 50, the numbers with one, two, three and four blocking reasons were 9, 20, 16 and 5 respectively.

**Corrections to the first reading.** We initially said only the next step varied across those 50. The [eight combinations of blocking reasons](exhibit.json) disprove that reading. We also overstated what a successor can recover. The record gives evidence references. Preserve original documents separately. The earlier table omitted units. The data now label USD cents, basis points (100 per percentage point) and whole days explicitly. These corrections left the predictions and outcomes unchanged.

**Which limits should a successor keep?** Record who chose the interruption tolerance, why the business could absorb that gap and what evidence would change the choice. These overlapping simulations cannot isolate the effect of one limit, establish a real hold rate, authenticate evidence, measure commercial benefit or show that a tighter rule improves judgment. Neither mandate has been tested with a real board. [Research questions](../../../docs/JUDGMENT.md) · [Separate challenge results](../README.md)

## 繁體中文

**採用較嚴的授權條件後，六案中有四案改變下一步，六案都增加了暫緩理由。** 只看「暫緩」，接手人可能漏掉提高預付款後的三項新限制。送審只表示交由權責人員審查，系統沒有核准、執行或發布權限。

同一名虛構買方擬於 2026 年 12 月 18 日付款。[六個情境](../examples/)各按表列日期當時已知的資料比對。每組從一開始就分別套用兩套董事會授權條件，只有授權條件與連帶的雜湊值改變。原付款審查、五項交易對手查核、曝險及待查問題均相同。

| 情境及 12 月審查截止日 | 均衡 | 審慎 | 兩案待查項數 |
|---|---|---|---:|
| 首次申請 `initial` · 14 日 | 送審 | 暫緩 | 0 |
| 更換收款人、帳戶與付款指示 `change` · 15 日 | 補件 | 暫緩 | 12 |
| 補齊佐證 `renewed` · 16 日 | 送審 | 暫緩 | 0 |
| 撤回帳戶確認 `withdrawn` · 17 日 | 補件 | 暫緩 | 1 |
| 法律意見相左 `conflict` · 16 日 | 暫緩 | 暫緩 | 0 |
| 預付款提高至 50,000 美元 `limit` · 16 日 | 暫緩 | 暫緩 | 14 |

### 同樣暫緩，要處理的問題有何不同？

[買方內規](../../../docs/TREASURY-CAPITAL.md)的三項門檻同時適用，剛好達標仍合格。審查人員不得自行改用較寬鬆的方案。

| 門檻 | 均衡 | 審慎 | 兩案相同的事實 |
|---|---:|---:|---|
| 預付後及連續 30 天無收款後都要保留的最低現金 | 30,000 美元 | 60,000 美元 | 預付 25,000 美元後，壓力情境下剩 60,000 美元。提高至 50,000 美元後剩 35,000 美元。 |
| 未來 30 天供應商占七號線關鍵零件計畫用量的上限 | 60% | 45% | 占 55% |
| 庫存用盡後容許的供貨缺口 | 2 天 | 1 天 | 備援演練需 10 天恢復供貨，庫存可用 8 天。 |

[圖解首次預付 25,000 美元的申請](../../../docs/atlas/mandates-zh.svg) · [手機版](../../../docs/atlas/mandates-zh-small.svg) · [Mermaid](../../../docs/atlas/mandates-zh.mmd)

審慎方案下，六案都因供貨占比及供貨缺口超限而多了兩項限制。法律爭議案中，付款能否消滅債務的意見相左，已足以暫緩。待查項數為零，仍可能有明確的暫緩理由。

提高預付款時，必須分開算兩筆帳。

* **壓力情境下的現金**從可動用的 150,000 美元扣除預付款 50,000、已承諾支出 40,000 及額外支出估計 25,000，剩下 35,000 美元，比審慎方案下限少 25,000 美元。
* **總曝險**為尚未結清的 60,000 美元加上擬預付的 50,000 美元，合計 110,000 美元，超過[上限](../../../docs/standards/advance.md) 10,000 美元。所稱保證不能抵減總曝險，兩案均超限。

因此，均衡方案有一項暫緩理由，審慎方案有四項。即使排除總額超限，九項付款問題及五項[交易對手問題](../../../docs/TREASURY-PARTY.md)仍待補證。

### 300 次測試說明了什麼？

只有 **12 次**固定事實，能比較兩套授權條件的整體差異。其餘 **288 次**會隨各方案的門檻調整數值。每個情境與方案都試算三種壓力情境現金餘額（比下限少一美分、剛好達標、多一美分）、兩種供貨占比（等於上限、多一個基點）、兩種供貨缺口（等於上限、多一天）及兩種登記簿狀態（相符、另有新版）的所有組合。每次都從獨立副本開始。另有新版時必須取回最新檔案重審，保留原審查日的限制。

300 次均符合預先列出的結果，其中重審 144 次、暫緩 136 次、補件 10 次、送審 10 次。預付款為 50,000 美元的 50 案中，全數保留總額超限的紀錄，26 份現行檔案須暫緩，24 份舊檔案須重審。暫緩理由有一、二、三、四項的分別為 9、20、16、5 案。

**初稿更正。** 初稿說這 50 案只有下一步不同，逐案核對後發現暫緩理由有[八種組合](exhibit.json)。初稿也高估了接手人可以還原的資料。紀錄提供佐證索引，原始文件須另行保存。先前表格漏列單位，現已明列美分、基點（100 基點為一個百分點）及整天數。這些更正未改變原有預期及結果。

**接手人應保留哪些限額？** 請記下由誰設定供貨缺口上限、公司為何能承受這段中斷，以及哪些佐證會改變判斷。六案來自同一名虛構買方，資料重疊。測試無法分離單一門檻的影響、推估實際暫緩比例、驗證佐證真偽、衡量商業效益，或證實條件較嚴就能提升判斷品質。兩套政策均未經真實董事會試用。

## Reproduce

From the repository root, use Python 3.12. The first two commands require only its standard library. The second prints the guarded larger advance, trial 125 counting from zero.

請在專案根目錄執行。前兩個指令只需 Python 3.12 標準函式庫。第二個指令顯示審慎方案下提高預付款的輸入，編號由 0 算起為 125。

~~~sh
python3 -I research/treasury/mandates/verify.py
python3 -I research/treasury/mandates/verify.py --request 125
~~~

[verify.py](verify.py) reconstructs the requests from the six examples. It checks the seven capital states, the separate gross test, the dated and current outcomes, and the [exhibit](exhibit.json) against [recorded observations](observations.jsonl) and the [frozen predictions](mandate-targets.json). Its assumptions about original payment and party questions are specific to these examples. The checksum identifies the original predictions but cannot independently establish when they were made.

核對程式從六份範例重建輸入，依範例已知的付款及交易對手問題，分別核算七項資金條件、總曝險、當時判斷與目前處置，再比對觀察紀錄、預期結果及統計表。雜湊值能核對內容，無法獨立證明預測時間。

For live replay, use the [project environment and Lean executables](../../../docs/REPOSITORY_SETUP.md#run-a-reviewed-checkout). The tests include the full replay and deliberate changes to amounts, permissions, restrictions, units and paired records. The last command emits the 300 full fresh results as JSON Lines.

要重新執行評估，請先備妥專案環境及 Lean 執行檔。測試包含完整重現，並刻意改動金額、權限、限制、單位及配對紀錄。最後一個指令以 JSON Lines 格式輸出 300 筆完整新結果。

~~~sh
python -m unittest research.treasury.mandates.test_mandates
python -m research.treasury.mandates.replay --records
~~~

* `label` gives file ID, mandate, trial type, cash offset in USD cents, share offset in basis points, gap offset in days and whether a newer register entry exists. The three offsets are null for each fixed file.
* `observationsSha256` hashes the parsed array of observations as compact UTF-8 JSON with sorted keys. `recordSha256` is the original result's digest. [Replay](replay.py) checks the live outer and base digests before comparing `portableSha256`, which omits the three executable hashes and those two dependent digests. All other fields remain in that comparison. Use the original build for exact receipt matching.
* `label` 依序列出情境、方案、測試類別、現金差額（美分）、占比差額（基點）、供貨缺口差額（天），以及登記簿是否另有新版。固定事實時三個差額均為空值。`recordSha256` 保留原結果的雜湊值。重現程式先驗證新結果及原付款審查的雜湊值，再比對排除三個執行檔雜湊值與上述兩個連帶雜湊值的 `portableSha256`。其餘欄位均納入比對。正式核對原紀錄仍須使用相同版本的執行檔。

[Diagram generator](../../../docs/atlas/mandates.py) · Check both languages and widths with `python -m docs.atlas.mandates --check`. 此指令核對兩種語言與兩種寬度的圖表。
