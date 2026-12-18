# 商務決策資料交換規格

[English](COMMERCE-PROTOCOL.md) · [操作指南](COMMERCE.zh-Hant.md) · [獨立讀取器](../research/commerce/consumer/README.zh-Hant.md) · [重現與驗證](../research/commerce/VERIFY.md)

**內部評估規格 v1，第二期研究版。** 提案人、評估程式與覆核人可以依此交換一項行動的資料，也可以附上前一版以供比對。訂單管理人、銀行與出口審查人員各有不同的資訊、責任及期限，必須分別審查自己要採取的行動。所有訊息都只有建議效力。

## 同一張訂單，改一個關鍵角色

在虛構案例中，賣方擬從美國出口 800 台 AC-8 設備至新加坡，總價 400 萬美元。經銷商仍是買方、付款人及收貨人。營運商沒換，但最終使用者換了。以 2026 年 12 月 15 日為審查日，兩版結果如下。

| 內部紀錄 | 第一版 | 第二版 |
| --- | --- | --- |
| 輸入 | [原提案](../cases/commerce/export.json) | [改列最終使用者](../cases/commerce/evidence/changed-user.request.json) |
| 完整輸出 | [37 項檢查](../cases/commerce/evidence/export.result.json) | [37 項檢查](../cases/commerce/evidence/changed-user.result.json) |
| 尚缺什麼 | 所查項目無待補件 | 18 項待補，包括身分、所有權、最終用途、名單比對及許可範圍 |
| 下一步 | 交有權人員覆核 | 就新使用者補證 |
| 程式可否放行 | 不可 | 不可 |

[精簡 JSON](../cases/commerce/evidence/summary.json) · [完整比對報告](../cases/commerce/evidence/change.json)

**19 項須重審，18 項維持原判，其中 17 項仍有佐證。** 另一項 `ear.permission` 在兩版中都不屬這條審查路徑，不能當成正面證據。產品分類及保管紀錄仍可供查核。訂單上的公司名稱沒變，無法證明新的使用者符合原許可。結論只及於實際檢查的範圍。

依[操作指南](COMMERCE.zh-Hant.md)完成設定後，在儲存庫根目錄執行以下指令。先重算兩版結果，再用獨立的 Node 程式比對原始資料、摘要及最終使用者的判斷。

~~~sh
python -m research.commerce.record.walkthrough --check
d=cases/commerce/evidence
node research/commerce/consumer/check.mjs "$d/change.json" \
  --previous cases/commerce/export.json --request "$d/changed-user.request.json" \
  --expect 67ba1746aa6446f07a58aa9f549835e5edf8c20600c3de7e268938863fe281df \
  --challenge end-user
~~~

此處固定的是本版示例摘要。正式採信時，應從獨立驗證的管道取得預期值，因為寄件人也能重新計算雜湊。[前版相容性範例](../research/commerce/consumer/export.report.json)保留當時的評估器版本，雜湊值不同。

## 送交審查

[欄位定義](../wse/commerce/schema.py)使用 JSON Schema 2020-12。以下指令可在本機取得三份規格及可執行規則登錄表。

~~~sh
sdir=$(mktemp -d)
for s in request result change; do
  python -m wse.commerce schema "$s" > "$sdir/$s.json"
done
python -m wse.commerce registry
~~~

1. `version` 固定為 `wse.commerce/1`，`policyId` 為 `merchant/2`。這套虛構政策示範限額、復原天數與覆核分工，對實際機構沒有約束力。拒收未知版本、缺少必要欄位，或在封閉物件中另加欄位的資料。只有規格容許時才可用 `null` 表示未知。
2. 指定行動 `action` 及提案 `proposal`。行動可為出口 `export`、預付 `advance`、預留產能 `reserve`、應收帳款融資 `factor`、存貨融資 `inventory`、訂單融資 `po`、信用狀 `credit`、保證 `guarantee` 或併購 `acquire`。沿用穩定的識別碼，列出目的、訂單、契約、品項、批次、金額、數量、路線及帳戶等。`Minor` 以整數美分表示，`Bps` 為基點，萬分之一為一基點。某項條件下的上限仍須接受其他條件檢驗。
3. `actionDate` 是擬採取行動的日期，`asOf` 是納入資訊的截止日。請用年、月、日各四、二、二位數的 ISO 日期。基本規格以日為單位，明天才取得的證據不能證明今天已知。要釐清秒或分鐘，請分別參考[申報時點](../research/commerce/edgar-clock/)及[匯款時序](../research/commerce/wire-test/zh-Hant.md)。
4. 分開登錄 `entities` 及 `proposal.roles` 的十項角色。買方、賣方、付款人、收款受益人、收貨人、所有人、營運者、最終使用者、控制者及融資人可能各不相同。須有依據才能使用相同的實體識別碼。收款人不一定是最終經濟受益人。帳單對象、集團控制、間接委託、算力使用權與經濟權益各須查證。參考[角色測試](../research/commerce/roletrial/README.zh-Hant.md)及[間接採購人測試](../research/commerce/principal-test/assessment.md)。
5. 依[行動規則](../wse/commerce/profile.py)把 `links` 綁定到具體對象。`evidence` 應包含原始聲明和獨立查核紀錄。提供 `terms` 與 `finance`，並依適用範圍填入 `regulatory`、`custody`、`operations`。程式處理的是送入的紀錄，無法自行發現隱匿的工廠、查驗實物或向主管機關查證。

### 一份紀錄能支持什麼判斷

每份紀錄包含識別碼、關係、出具人、源頭、出處、角色、類型、覆核人、方法、範圍、閱覽及揭露權、知悉與有效日期、撤回、更正、內容與限制。七種類型分別是事實 `fact`、聲明 `declaration`、假設 `assumption`、估計 `estimate`、預測 `forecast`、解釋 `interpretation` 及決定 `decision`。類型說明提供者如何陳述。文件真偽及現實情況均須另行核實。

需要兩方佐證時，聲明方可提交聲明或事實。查證方須依規定方法提出事實。核對覆核分工、資料來源、當下可否閱覽、適用範圍、有效期間、撤回及最新事件。已知出自同一原始資料或互相引用的紀錄，不能各算一次獨立佐證。兩方若隱瞞共同來源，仍可能通過。參閱[證據處理程式](../wse/commerce/evidence.py)與[獨立挑戰測試](../research/commerce/challenge-current/)。

以 `supersedes` 指出被更正的紀錄，維持同一出具人、角色、關係及範圍。更正日期須晚於原紀錄，並保留兩者。替代紀錄通過適用的採認條件後，才有機會解除原先的異議。更正內容到期不會使舊證據復效。換了審查對象就要另取證據，不得把原始紀錄改寫成符合新提案的內容。

## 讀懂輸出

| 要問的問題 | 查看欄位 |
| --- | --- |
| 要做什麼，目的及限制為何 | `action`、`proposal`、`institutionalIntent`、`asOf`、`actionDate` |
| 誰對誰提出什麼主張 | `entities`、`relationships`、`observations`、`model`。從一項關係追回原紀錄、適用範圍、限制及依賴該關係的決定。 |
| 為什麼某項條件重要 | 在 `checks` 看 `id`、`question`、`state`、`reason`、`explanation`、`requirement`、`rule`、`owner`、`method` 及 `next`。另核對 `refs`、`inputs`、`sources`、`excluded` 與範圍、依據兩個雜湊。 |
| 風險部位及下一步 | 核對 `calculations`、適用的專項輸出、`blocking`、`open`、`worklist`、`handoff`、`historical`、`limits`、`permissions`。從補救措施回查原本未滿足的條件。 |
| 能否重現 | `requestSha256`、`reproducibility`、`policyId`、`engine`、`digest`。保存原始位元組及確切程式版本。 |

單一報告按以下次序判斷。

1. 任何 `block` 或 `conflict` 一律 `hold-proposal`，包括互相衝突的強制指示。交權責人員釐清。再高的利益也無法抵銷。
2. 若沒有上述情形，事後回看一律 `reassess`。`historical` 以同一提案條件重建當日可見部分。沒有版本時間的欄位限制了還原能力。要查當時實際看到的內容，須取得當時的檔案。
3. 其餘案件只要有 `open` 就 `seek-evidence`。缺少支持與已有反證須分開處理。
4. 其餘才交 `human-review`。`supported` 只在證據範圍內成立，`outside` 對排除的問題不作結論。`approve`、`authorize`、`execute`、`publish` 必須全部為假。

格式有誤或不支援時，應回報錯誤，不產生決策。程式正常結束也可能得到暫停結論。若剖析、結構、摘要、權限、分流一致性或重播有誤，須隔離結果。缺少報告或發生錯誤都不得視為放行。

### 重審及同時申請

`wse.commerce-change/1` 包含兩版結果、外層分流、未解決歷史問題及五張清單。行動類型和案號相同，知悉日期不可倒退。變更提案或行動日須提高版本號。重新評估兩版，比對項目識別碼、範圍、依據、狀態及時效。記錄新增 `added`、移除 `removed`、未變 `unchanged` 與重審 `reconsidered`。仍有佐證的 `retainedSupport` 是未變項目的子集。即使單看新檔可交人員覆核，仍要看**外層分流**。前版爭議、失效許可或已付款項可能改變結論。

| 只看兩版會漏掉什麼 | 另行執行 | 尚需獨立提供 |
| --- | --- | --- |
| 兩版前就消失的事實 | `sequence gap`、`reconcile` | 經驗證且完整的歷次版本清冊 |
| 各自可行的兩張訂單共用額度 | `batch shared`、`balance` | 額度管理人核對過的數量及金額 |
| 合計一致但個別金額互抵 | `values offset`、`value-review` | 各筆交易獨立確認的計價依據 |
| 同時申請時兩人都看到同一餘額 | `queue shared`、[本機日誌](../wse/commerce/pending.py) | 外部保管的最新摘要及完整參與。先後順序可能影響效益，系統沒有實際圈存。 |
| 貸方收到遲來的異議 | `wire minute-after --at 12:01` | 實際時間、送達、法律效果、契約條款以及當下能否介入 |

貸方、曝險、保管、環境、時間軸與隱私各有獨立語意。請依個案加做對應檢查。基本報告不涵蓋完整的銀行、法律或供應網路審查。

## 標準編碼與信任邊界

輸入為 UTF-8 JSON，每份讀入上限 2,000,000 位元組。建立物件前就要檢查重複欄名。拒絕浮點數、指數記法、NaN 及無窮大。整數介於 −(2⁵³−1) 和 2⁵³−1。字串須已正規化為 NFC，拒收 Unicode Cc、Cf、Cs 類別及 `__proto__`、`constructor`、`prototype` 三個欄名。根節點深度為零，最大深度 24。每個物件至多 512 個欄位，陣列至多 2,048 項，字串至多 8,192 個 Unicode 純量值。提案另限 128 個實體、64 項關係、384 筆證據等。

序列化時不加空白、位元組順序記號或末尾換行。依 Unicode 純量值排序欄名，保留陣列順序。整數使用一般十進位。雙引號及反斜線依 JSON 規則跳脫，其他允許的字元以 UTF-8 輸出。以 SHA-256 算出小寫十六進位字串。計算各物件摘要只排除自己的 `digest`，外層包含兩份內層摘要。提案摘要涵蓋整份提案。檔案最末的換行不屬標準編碼。見[位元組實作](../wse/commerce/wire.py)及[獨立 Node 查驗器](../research/commerce/consumer/wire.mjs)。

報告及識別碼均視為未受信任的私人文字。預設 `withhold`，不對外揭露。[簽章接收端](../research/commerce/receiver/zh-Hant.md)僅處理受限目的及對象。有效簽章也可能對應錯誤或不完整的主張，收件人更可能拼湊多次獲准的回覆。交換資料前先讀[揭露測試](../research/commerce/disclosure-test/zh-Hant.md)。本版沒有自動轉送或上鏈功能。
