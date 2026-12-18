# 用 Node 覆核商務決策報告

[English](README.md) · [重播紀錄](replay.md) · [檢查邏輯](inspect.mjs) · [位元組與結構檢查](wire.mjs)

收到一份完整的 JSON 建議報告，或同一案件前後兩次的比較，內部覆核人員可以用這個工具核對原始提案、分辨移交對象，並找出有疑義的判斷。讀取程式只用 Node 內建功能，不需要 Python，也不會呼叫原評估程式、連線、核准交易或對外傳送資料。

## 用保存的範例試跑

在專案根目錄，以 Node 24 執行

~~~sh
d=research/commerce/consumer
node "$d/check.mjs" "$d/export.report.json" \
  --request cases/commerce/export.json \
  --expect d44045e61f7b69147c10f46448d863f294f9b5543621fba340d5e098049075ee \
  --challenge end-user
node "$d/tests.mjs"
~~~

範例是假設放行 800 件加速器。37 項檢查之中，沒有列為待查或阻擋的項目。移交結果是 `human-review`，四項權限均為 `false`。選取的問題是「誰操作這批硬體？最終使用者是誰？」報告列出兩筆紀錄，交由出口法務人員覆核。**兩筆紀錄一致，仍無法證實實際操作人。**

若有疑義，先核對兩筆紀錄是否涵蓋同一操作人、最終使用者、場址及提案版本，再查兩者是否出自同一份聲明。保留原提案、報告、摘要值及有爭議的檢查項目編號。更正須交由負責人處理。工具只在本機產生 `sent: false` 的摘錄，原始紀錄維持不變。

範例所列的預期摘要值與檔案一同保存，任何取得這份專案的人都能看到。若要用摘要值確認報告身分，應透過另經驗證的管道取得可信的預期值。

## 接入本機應用程式

傳入檔案的原始位元組，讓讀取程式在資訊流失前，偵測重複欄名、不合法的 UTF-8 或超出安全範圍的整數。

~~~js
import {readFileSync} from 'node:fs'
import {inspect} from './research/commerce/consumer/inspect.mjs'

const receipt = inspect(readFileSync('research/commerce/consumer/export.report.json'), {
  request: readFileSync('cases/commerce/export.json'),
  challenge: 'end-user'
})
console.log(receipt.externalPin, receipt.handoff, receipt.challenge.current.reason)
// absent human-review corroborated
~~~

命令列的第一個參數是報告檔案路徑。任一輸入檔可用 `-` 代表標準輸入，每次限用一次。

| 命令列選項 | JS 參數 | 用途 |
|---|---|---|
| `--request FILE` | `request` 位元組陣列 | 比對本次提案 |
| `--previous FILE` | `previous` 位元組陣列 | 比對比較報告中的前次提案 |
| `--expect HEX` | `expect` 字串 | 比對完整報告或比較報告最外層的摘要值 |
| `--challenge ID` | `challenge` 字串 | 摘錄指定項目，若有前次判斷則一併列出 |

檢查完成時，命令列結束碼為 0，輸出一份本機 JSON 覆核紀錄。`sourceVersion` 及 `sourceDigest` 描述原始報告。`requestMatched: false` 表示沒有提供提案，`externalPin: absent` 表示沒有提供預期摘要值。即使報告要求暫停交易，讀取程式仍可能成功完成檢查。

若輸入格式有誤、檔案互相矛盾或選項無效，程式會以結束碼 2 結束，並在標準錯誤輸出留下簡短代碼。JS 函式會拋出例外。此時請保留原始資料，交由內部覆核，勿採用移交結果。檔案與摘錄可能包含機密識別碼及未經驗證的文字。請限制存取，用純文字顯示，避免將文字當成指令執行。

## 比較報告須看最外層

若已備妥專案的 Python 環境及本機商務引擎，可執行

~~~sh
set -o pipefail
python3 -m wse.commerce pair network | \
  node research/commerce/consumer/check.mjs - --challenge ear.cloud
~~~

本次單獨評估得到 `human-review`。比較前後兩次紀錄後，`unresolvedHistory` 還列出 `ear.cloud`、`ear.hq`、`ear.notice`。因此**比較報告最外層的移交結果是 `seek-evidence`**。應併讀前後兩次判斷。讀取程式能核對報告明列的歷史項目，無從找出所有未揭露的不利事實。

| 依序檢查的情況 | 移交結果 | 內部處理 |
|---|---|---|
| 有阻擋或互相矛盾的判斷 | `hold-proposal` | 暫停提案，保留各方紀錄並轉交覆核 |
| 無阻擋，仍有待查項目或尚未釐清的歷史紀錄 | `seek-evidence` | 請負責人補查 |
| 列出的問題均已處理，評估日已過預定行動日 | `reassess` | 新決定前重新評估 |
| 列出的問題均已處理，評估日在行動當日或之前 | `human-review` | 交由另具權限的人員決定 |

一般報告的狀態依序為 `hold`、`investigate`、`reassess`、`human-review`。營運紀錄不一致可以引起調查，銀行單據檢查也可以保留是否付款的決定。工具核對報告所列判斷的移交規則，不代替決策者。

## 查核範圍與限制

* 支援 `commerce-review/1` 依 `merchant/2` 產出的完整 `wse.commerce/1` 報告，以及 `wse.commerce-change/1` 比較報告。[request.json](request.json) 及 [change.json](change.json) 保存命令列匯出的結構規格。後者含完整報告規格。會另用現行程式核對三份規格。單獨的提案、簡報和多案聯合額度結果均不在支援範圍。
* 每份輸入最多 2,000,000 位元組，深度最多 24 層。每個物件最多 512 個欄位，陣列最多 2,048 個元素，字串最多 8,192 個 Unicode 純量值。拒絕解碼後重複的欄名、涉及原型的保留名稱、非 NFC 文字、控制字元、格式字元、不成對的代理碼、小數、指數、負零及不安全整數。個別欄位可能有更嚴格的限制。超出本機規格時，應另行覆核。
* 依 Unicode 純量值順序排列欄名，保留陣列的原順序，對無多餘空白的 UTF-8 JSON 計算 SHA-256。提案涵蓋所有欄位。每份報告略去本身最外層的 `digest`，比較報告則保留前後兩份報告各自的摘要值。若有停工及替代成本，超過安全整數範圍的十進位字串會用 `BigInt` 查核，覆核紀錄以美分字串保留精確金額，未知則顯示 null。
* 工具核對移交先後順序、待辦覆蓋範圍、判斷與關係圖的連結、狀態、權限及前後版本差異。若提供原始提案，還可核對案件條件與當時可見的來源、共同出處、更正及撤回紀錄。可見的更正聲明可能提及非公開前件的編號，編號本身無從證明前件內容。
* 讀取程式只處理已固定版本的規格所用的關鍵字，對部分開放欄位只核對指定資料。它不重算交易、重新適用規則、辨識簽發人真偽或證實來源獨立性，也無法判定所述事實是否屬實。新的版本、規格及狀態代碼須另行審查。

[重播紀錄](replay.md) 保留一項反例。改寫理由並重新計算摘要值後，報告仍通過內部檢查。只有比對改寫前另行保存的可信摘要值，才能在這項測試中辨識改動。
