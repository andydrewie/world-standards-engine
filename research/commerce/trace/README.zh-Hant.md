# 倉庫收到的真是同一批 800 件貨嗎？

[English](README.md) · [標準與適用範圍](sources.md) · [來源查核紀錄](receipts.json) · [失敗案例與修正](repairs.md) · [匯入程式](../../../wse/commerce/epcis.py)

**收到更正後，應暫緩這筆提案。** 倉庫起初記載 LOT-08 的封條編號為 SEAL-8，後來更正為 SEAL-9。工廠的出貨紀錄仍為 SEAL-8。物流主管應調出出貨單、原始收貨紀錄、封條檢查結果和換封授權，並安排獨立盤點。單憑編號不符，無從斷定實物遭拆封或有人舞弊。

[出口範例](../../../cases/commerce/export.json)中的商家計畫日後將貨物由美國運至新加坡。這次驗證止於美國境內的備貨倉。紀錄無法證明貨物已出口、國外買方已驗收、貨物為真品、所有權已移轉、貨物未設擔保，或實際用途符合許可。公司、貨物、日期、查核者及判斷均屬虛構。請勿用於實際放行。

## 重現同一筆提案在不同日期的結果

在專案根目錄，使用已安裝專案相依套件的 Python 3.12 環境與本機 Lean 4.24.0 的 `wse-commerce` 執行檔。匯入程式不會連網。

~~~sh
python -m wse.commerce.epcis --example corrected --as-of 2026-12-13
python -m wse.commerce.epcis --example corrected --as-of 2026-12-14
python -m unittest discover -s tests/commerce -p test_epcis.py -v
~~~

先看 `result.handoff` 的處置建議，再看 `result.blocking`、`result.open` 和 `trace.history`。在兩次評估中，`result.permissions` 的核准、授權、執行及發布權限均為假。

| 2026 年日期 | 當時可查核的資料 |
| --- | --- |
| 11 月 10 日 | 製造商在 FAB-1 登錄產品 AC-8、批號 LOT-08，序號 30101 至 30900，共 800 件。 |
| 11 月 11 日 | 製造商記載貨物以 SEAL-8 封存後交運。 |
| 11 月 13 日 | 倉庫記載在 DEPOT-4 收貨，封條編號 SEAL-8。 |
| 11 月 14 日 | 另有資料對當時的保管關係提出主張及查證結果。 |
| 12 月 11 日 | 倉庫就 11 月 13 日的紀錄提出更正。商家尚未收到。 |
| 12 月 13 日 | 以商家已收到的資料判斷，可送人工審查。 |
| 12 月 14 日 | 商家收到更正。原查核資料只涵蓋舊事件，`custody` 待補證。封條紀錄相互矛盾，`custody-chain` 判為衝突，提案須暫緩。 |
| 12 月 15 日 | 原訂行動日。衝突仍未排除。 |

同一件事有多個時間。事件發生時間、來源系統登錄時間、更正聲明時間、文件建立時間及商家收件日期各有不同。以 UTC 日期判斷當時已知事項。事後收到的更正不得倒填成先前已知。系統只保留日級順序，同日多個交接步驟須另行釐清，不能以事件編號推定先後。此版本拒絕匯入原訂行動日後才收到的資料。請保留原評估，後續決策應另立具有真實日期的提案。

### 換一項事實再看建議

將指令的 `--example` 參數改為下列任一值。未指定截止日時，採範例中的 12 月 15 日。

| 參數 | 變動 | 建議 |
| --- | --- | --- |
| `aligned` | 原始紀錄與另行查證的範圍均相符 | `human-review` 送人工審查 |
| `corrected` | 有連結至原事件的更正，封條編號改變 | `hold-proposal` 暫緩提案 |
| `withdrawn` | 倉庫聲明原收貨事件未曾發生 | `seek-evidence` 追查交運後由誰保管 |
| `altered` | 只收到一份收貨紀錄，沿用原識別碼但封條編號已變 | `hold-proposal` 核對獨立保存的原件 |
| `statement` | 倉庫只提供陳述 | `seek-evidence` 索取另有來源的觀察紀錄 |
| `private` | 審查者無權閱覽收貨紀錄 | `seek-evidence` 轉請有權者核查 |

即使更正後的封條編號相符，舊查核仍只涵蓋原事件，必須重新查證。匯入工具無權代替查核者出具新證明。

## 從原生文件開始

[產生器](fixtures.py)會逐件寫出完整識別碼。以下每個文件前的日期由收件方另行提供。指令的結果為暫緩提案。

~~~sh
d=$(mktemp -d)
python -m research.commerce.trace.fixtures commission > "$d/commission.json"
python -m research.commerce.trace.fixtures dispatch > "$d/dispatch.json"
python -m research.commerce.trace.fixtures receive > "$d/receive.json"
python -m research.commerce.trace.fixtures correct > "$d/correct.json"
python -m wse.commerce.epcis --document 2026-11-10 "$d/commission.json" \
  --document 2026-11-11 "$d/dispatch.json" --document 2026-11-13 "$d/receive.json" \
  --document 2026-12-14 "$d/correct.json"
~~~

程式介面用法如下。以 `Delivery(Path(path).read_bytes(), day)` 取代範例中的個別文件時，請確認有權讀取。已知文件存在但無權查閱時，只給 `Delivery(b"", day, access="private")`。若另有可信管道提供原始位元組的 SHA-256，可另填 `expected_sha256`。雜湊不符即停止。發件人自行提供的雜湊無法排除整包資料遭替換。

~~~python
from pathlib import Path
from wse.commerce import evaluate
from wse.commerce.epcis import Delivery, demonstration, project
from wse.commerce.wire import decode

packet = decode(Path("cases/commerce/export.json").read_bytes())
deliveries = demonstration('corrected')
review = project(packet, deliveries)
result = evaluate(review["packet"])
assert review["trace"]["requestSha256"] == result["requestSha256"]
~~~

每次應以原始存貨申報及當時可用的完整收件紀錄重建。請另存原件、收件與存取依據、原始提案、程式版本、評估結果及稽核紀錄。稽核摘要不足以還原原件。

* 只接受指定的 EPCIS 2.0 JSON 格式及固定的 2.0.0 語境。資料以保留的範例網域表示，未取得任何實際 GS1 識別碼。每批限 64 份收件資料、可讀部分合計 200 萬位元組。每個事件限 1 至 2,048 件同產品、同批號且序號不重複的物品。
* 登錄、交運與收貨分開核對。交運的目的地表示預期接收方，尚須收貨方的紀錄。持有貨物與擁有貨物是兩個問題。聲稱已掃描仍需查核來源、設備、地點及當事人資格。
* 更正聲明須能對應至先前已收的有效事件，且在較晚的一天收到。`incorrect_data` 須附另一個有新識別碼、同日同業務步驟的替代事件。`did_not_occur` 取消該事件的效力，保留原件。實際換封、退貨與修理須另行處理。
* `trace` 保留原件及正規化後的雜湊、事件時間、有效識別碼、受限件數、單純陳述件數及暫停採用的關係。遇有受限文件或單純陳述，只在工作副本中暫停採用涉及保管與倉儲的關係。保留原申報的保管人、既有查核資料及可見矛盾。
* 批號混合、拆批、併批、僅有數量、未知欄位或不支援的事件均須另行處理。格式不受支援時，工具無法作成判斷。

## 這些試驗能說明什麼？

[GS1 結構試驗](validation.json)採 2.0.0 和 2.0.1 兩份 JSON Schema。兩者都接受七份範例，也都接受封條改變、中間缺一件和不同語境的文件。結構驗證無法保障實物一致。未測 JSON-LD 展開或 SHACL。可依[英文說明](README.md)以另行取得的指定檔案在本機重做。

[序號試驗](comparison.md)逐一刪除、重複替換及輪換 800 個位置。只比首尾序號，刪除和重複替換各只能發現 2 次。逐件讀取再核對實際件數及範圍，能辨識全部 800 次缺件、拒絕全部 800 次重複，並接受全部 800 次換序。逐件核對的完整清單也達到相同結果。這 2,400 個變體出自同一批虛構貨物，無從推估人員工時或真品比例。

[失敗紀錄](repairs.md)保留共同評估程式的七個錯例，以及匯入工具因覆寫保管人而掩蓋矛盾的錯例。修正後均以相同輸入重驗。[Lean 證明](../formal/README.md)針對已提供的判斷，未證明來源真實、資料齊全或 Python 匯入正確。

[標準分析](sources.md)列出 GS1、IPC-1782、SEMI、NIST、TCG、ISO、W3C 等資料的版本、適用限制與查核分工。IPC、SEMI 及 ISO 部分僅依公開目錄與摘要。品質主管應核對合約採用的授權版本與例外。設備紀錄須追溯至實際組裝件，驗收時須另查硬體參考資料與獨立量測。若仿品複製了所有標示，單憑這組文件無法識別真偽。
