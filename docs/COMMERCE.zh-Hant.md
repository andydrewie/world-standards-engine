# 承諾出貨或付款前，先把條件查清楚

[English](COMMERCE.md) · [輝達研究](../research/commerce/NVIDIA.zh-Hant.md) · [研究索引](../research/commerce/README.zh-Hant.md) · [重現與驗證](../research/commerce/VERIFY.md)

**第二期研究版，2026 年 12 月 17 日。** WSE 是一套決策模型。人員先界定擬採取的行動、目的及權限，再提供適用條件、事實與佐證。系統列出暫停理由、待確認事項，以及何時可交由有權人員決定。沒有付款、出口、簽署、預留額度或對外發布的功能。請只使用虛構資料。

## 先花五分鐘看一個例子

在本機選「交易覆核」及「共用額度」，或安裝後執行下列指令。兩個團隊各自看到足夠的額度。併在一起，才發現兩邊都少看了一筆。

~~~sh
python -m wse.commerce batch shared --brief zh
python -m wse.commerce batch returned --brief zh
python -m wse.commerce batch released --brief zh
~~~

<picture>
  <source media="(max-width:760px)" srcset="atlas/commerce/balance-zh-small.svg">
  <img width="100%" src="atlas/commerce/balance-zh.svg" alt="剩餘 800 台，兩筆合計需要 801 台，整批暫停。">
</picture>

[本案公司規定](../research/commerce/record/balance.md)不准超額。貨物實際退回，不表示許可額度也恢復。若原本僅預留、尚未出貨，並有獨立紀錄證實已撤銷該筆預留，才可能釋出空間。請比較三種不同歷程。系統沒有指定哪一筆優先，也沒有鎖定餘額。真正承諾前，仍須依最新登錄簿再次查核，防止兩人同時動用同一額度。

**合計相同也要逐筆查。** 在「交易覆核 → 金額核對」切換「差額互抵」與「逐筆相符」。兩組都是 10,000 美元。第一批原始計價是 6,001 美元，簿上卻是 6,000 美元。第二批差 1 美元，方向正好相反。應分批核實後再採用餘額。

~~~sh
python -m wse.commerce values offset --brief zh
python -m wse.commerce values matched --brief zh
python -m wse.commerce mentions --date 2022-05-23 --party ASUS --brief zh
~~~

最後一行查到的是供應展望。選「歷史回放 → 供應網路 → 文件具名清單」即可查看原文拼法。[名單索引](../research/commerce/mentions/mentions.md)補上文件中列舉的公司，不能用來補足特定交易的證據。另見[資料協定](COMMERCE-PROTOCOL.zh-Hant.md)。

## 在本機執行

已有儲存庫的讀者可直接從根目錄開始。首次下載請保留 Git 歷程，以便[重現研究結果](../research/commerce/VERIFY.md#繁體中文複核摘要)。

~~~sh
git clone --single-branch --branch main --no-tags \
  https://github.com/andydrewie/world-standards-engine.git
cd world-standards-engine
~~~

下列指令在複製後的儲存庫根目錄以 Bash、Git 和 Python 3.12 執行。離線前請備妥 [Elan](https://lean-lang.org/install/)、[指定版本](../lean-toolchain) 的 Lean 與 Python 相依套件。

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install jsonschema==4.26.0 referencing==0.37.0
lake build wse-commerce Wse.CommerceProofs
python -m wse.commerce list --brief zh
python -m wse.commerce serve --port 8781
~~~

在同一台電腦開啟終端機顯示的本機網址，切換至繁體中文。按 Ctrl+C 停止。服務會檢查主機、來源及頁面權杖。沒有正式的權限管理、機密庫、資料隔離或永久登錄簿。請勿對外開放連接埠，勿使用真實交易內容或不受信任的檔案。

**只想查看案例**，可直接閱讀[原始訂單](../cases/commerce/export.json)、[更換使用者的提案](../cases/commerce/evidence/changed-user.request.json)及[前後比對結果](../cases/commerce/evidence/change.json)。[圖解集](atlas/commerce/README.zh-Hant.md)說明判定依據。自訂條件及重新計算須啟動本機評估工具。

## 改變一項事實

下例把最終使用者換成另一家公司。分類及保管紀錄可能仍適用。身分、控制關係、名單篩查及許可範圍都要再查。前次審查無法直接回答新提案。

~~~sh
d=$(mktemp -d)
python -m wse.commerce example export > "$d/v1.json"
python -m wse.commerce example changed-user > "$d/v2.json"
python -m wse.commerce evaluate "$d/v1.json" > "$d/report.json"
python -m wse.commerce compare "$d/v1.json" "$d/v2.json" > "$d/change.json"
python -m wse.commerce replay "$d/v1.json" "$d/report.json"
python -m wse.commerce pair changed-user --brief zh
~~~

改動金額時，保留原始佐證，讓系統辨識哪些資料只涵蓋舊條件。切勿為了過關而改寫證據的適用範圍。

~~~sh
python -m wse.commerce example advance > "$d/base.json"
printf '%s\n' '{"proposal.amountMinor":3500001}' > "$d/edit.json"
python -m wse.commerce amend "$d/base.json" "$d/edit.json" > "$d/next.json"
python -m wse.commerce compare "$d/base.json" "$d/next.json" --brief zh
~~~

本機介面提供欄位及完整 JSON 編輯。內容更動後，原結果即失效。請重新計算，再於關閉分頁前儲存申請及結果。

### 先讀最外層結論

| 欄位 | 如何解讀 |
| --- | --- |
| `handoff` | `hold-proposal` 表示有必須處理的限制或矛盾。`seek-evidence` 待補證。`reassess` 需重審。`human-review` 可送人工決定，仍未核准。 |
| `previous`、`current` | 比較時各自重算前後兩份報告。即使本次資料齊全，早先爭議仍可能未解。 |
| `reconsidered`、`retainedSupport` | 查看哪些判斷須重做、哪些仍有依據。兩次結論相同，理由也可能不同。 |
| `checks`、`observations`、`relationships` | 核對來源、效期、查閱權、檢查者、觀察限制及關係。證據不足與有明確反證應分開。 |
| `calculations`、`questions`、`worklist` | 試算有前提。符合現金上限不會取得許可、解決爭議或產生付款權。 |
| `permissions`、`disclosure`、`digest` | 所有執行權限均為假，檔案限內部使用。另存的可信摘要可偵測內容被換掉。若連摘要也被換掉，控制就會失效。 |

JSON 採用 UTF-8、唯一鍵名、正規化文字、整數最小貨幣單位、整台數量及明確日期。一個檔案路徑可改用 `-` 從標準輸入讀取。格式有誤時不會產生決策。**成功算出暫停也會回傳結束碼零。** 不得按結束碼授權。去掉 `--brief zh` 即可取得完整 JSON。

### 登錄簿必須另行保管

~~~sh
python -m wse.commerce sequence gap --brief zh
python -m wse.commerce sequence-example gap > "$d/sequence.json"
python -m wse.commerce sequence-register gap > "$d/index.json"
python -m wse.commerce reconcile "$d/sequence.json" "$d/index.json" --brief zh
python -m wse.commerce batch-example shared > "$d/orders.json"
python -m wse.commerce batch-register shared > "$d/receipt.json"
python -m wse.commerce balance "$d/orders.json" "$d/receipt.json" --brief zh
~~~

範例登錄簿只對應虛構案例。`reconcile` 把同一提案的每一版與本次申請核對。`balance` 合計不同提案對同一項次的需求，比較整台數量及經覆核的美元扣抵金額。發票金額未必就是扣抵金額。兩者都須另有可信的完整記錄。詳見[歷次審查](../research/commerce/history-trial/)、[合併測試](../research/commerce/balance-test/assessment.md)及[協定](COMMERCE-PROTOCOL.md)。

## 其他可查的決策

| 在 `python -m wse.commerce` 後輸入 | 想回答的問題 |
| --- | --- |
| `history --date 2025-04-09 --actor exporter --mode A` | 出口商何時可重新審查？切換 B，再移至 4 月 15 日，看看費用估計何時才公開。 |
| `map --date 2025-04-15 --party TSMC` | 當時有哪些公開關係？還缺哪些個別批次資料？ |
| `trial withdrawal --date 2025-06-04` | 取得許可時可查的矛盾，和 6 月 8 日仍保留的暫停指示有何不同？此為虛構情境。 |
| `inspection --at 2026-11-16T21:15:11Z` | 美國法規在正式刊登前已供公眾查閱，此時可以先查什麼？生效日仍須另查。 |
| `principal purchase` | 服務占比四成，為什麼還要查間接採購人？ |
| `queue shared` | 比較兩種申請順序。正確登錄餘額，是否就能得到最好的配置？ |
| `borrowing partial` | 成本上限 90 萬美元，能否滿足 100 萬美元的一般最低動支額？另查例外條款。 |
| `borrowing unconfirmed` | 60 萬美元的叢集已確認尚未驗收，還是尚未取得驗收紀錄？現有額度相同，潛在空間卻不同。 |
| `wire minute-after --at 12:01` | 改在 `13:10` 再看。貸方何時才知道款項已匯出？ |
| `roles minority` | 持有客戶 1% 股權的公司本身也要加工這批設備，應如何處理？再比較 `tier`、`below`。請查[完整角色](../research/commerce/role-join/README.zh-Hant.md)，訂單摘要可能缺人。 |
| `service permitted`、`service idle-right` | 是否曾有其他客戶取得預留容量的權利但一直未使用？再看 `service interested`，確認誰提供佐證。[使用權和服務](../research/commerce/rights-test/zh-Hant.md)。 |
| `continuation withdrawn`、`continuation continuing`、`continuation cleared` | 停用新啟動權限後，既有分配是否仍有效？已執行的執行個體能否再轉入？[檢查整段期間](../research/commerce/continuation/zh-Hant.md) |
| `objection removed`、`objection pending`、`objection resolved`、`objection reopened` | 看不到報告後，訂單就能繼續嗎？查看[異議登記紀錄](../research/commerce/objection/zh-Hant.md)。本次檔案維持不變。 |
| `roles address` | 只查姓名或公司名稱，是否忽略實際加工地址？ |
| `trace corrected` | 更正原始紀錄後，[保管鏈](../research/commerce/trace/README.zh-Hant.md)是否改變？ |
| `notice hidden` | 當重要事件沒被登錄，雙方可能都忽略什麼？ |
| `demo ordinary`、`demo stress`、`demo advance`、`demo cent`、`demo delay` | 現金上限、差一美分、多等一天，各有什麼影響？ |
| `joint change`、`joint amendment`、`joint restored` | 出口限制改變後，買賣、融資、銀行審單是否還有不同期限？ |
| `lease --credits-end 2029-11-01` | 假設日期差一天，是否改變第一期本金償還日？採已申報契約與假設時點。 |
| `option receipt` | 哪些期限下，較早收到資料的價值可能超過費用？ |
| `registry`、`schema request` | 哪些條件已可執行？需要哪些欄位、依據與審查？ |

### 確認草稿前先讀原文

~~~sh
python -m wse.commerce intake "$d/base.json" --text "Pay USD 35,000 to affiliate ACCOUNT-9." > "$d/draft.json"
~~~

在本機編輯器比對來源段落與提議條件，寫明理由並親自確認。確認只會更新提案，新的收款人仍須核實。[文件、影像、語音與影片測試](../research/commerce/capture/zh-Hant.md)發現，兩種讀取方法可能同時認錯金額。沒有存取螢幕、連線 Astra 或自動核准的功能。[簽章回執](../research/commerce/receiver/)及[隱私實驗](../research/commerce/privacy/)需另裝套件，使用測試金鑰。請勿透過此工具交換申報文件或客戶機密。

[獨立 Node 讀取器](../research/commerce/consumer/README.zh-Hant.md) · [驗收條件](../research/commerce/record/acceptance.md) · [重現方法](../research/commerce/VERIFY.md) · [圖解集](atlas/commerce/README.zh-Hant.md)
