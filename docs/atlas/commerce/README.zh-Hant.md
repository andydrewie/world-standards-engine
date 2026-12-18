# WSE 圖解導覽 · 審查半導體交易

[English](README.md) · [儲存庫首頁](../../../README.zh-Hant.md) · [編輯與驗證圖解](EDITING.md)

**什麼情況下該暫緩？** 先認清訂單上的各方，再分開追查貨物、債權與佐證。試著改變一項條件，看看哪些判定需要重審。

交易案例均屬虛構。有些提案沿用同一批號或發票，方便比較不同情境。出口範例引用特定日期的美國法規版本。圖解不授予出貨、付款或揭露資料的權限。

* **已實作** 表示可在本機根據指定輸入執行檢查，仍須由權責人員決定。[決策架構](../README.zh-Hant.md#architecture)
* **實驗模型** 透過假設案例，檢驗在特定前提下能推論到什麼程度。實務成效仍待評估。
* **歷史紀錄** 與 **技術資料** 引用公開來源，並說明哪些問題仍待釐清。
* **研究假設** 包含從[四個面向](../README.zh-Hant.md#philosophy)持續學習，以及保留[機構記憶](../README.zh-Hant.md#memory)。原有圖解說明了這些目標。

## 選擇要審查的問題

**當事人與權利** · [誰會使用這批硬體？](#roles) · [這張倉單能證明什麼？](#flows) · [改由關係企業收款能清償債務嗎？](#counterparty)

**規則與佐證** · [11 月 19 日適用哪些規定？](#regulation) · [第二份紀錄能補強佐證嗎？](#evidence) · [哪條路線的排放量是 220 公斤 CO₂e？](#carbon)

**揭露、資金與更正** · [兩個回答就能推算出存量嗎？](#disclosure) · [能預付 4 萬美元嗎？](#exposure) · [這條產線能生產全部 800 件嗎？](#reconsider)

**NVIDIA 與獨立的時序實驗** · [H20 許可通知前後有何變化？](#h20) · [誰從這顆 GPU 的運算中受益？](#compute) · [多出三天，何時有用？](#receipt)

**公司角色與申報日期** · [NVIDIA 生態系中誰負責什麼？](#ecosystem) · [EDGAR 上何時能對照兩份資料？](#edgar) · [調降目標後，獎酬增加了嗎？](#proxy)

**額度、貸款文件與效益** · [剩餘額度夠兩筆申請嗎？](#balance) · [該追查哪份文件？](#postdraw) · [多查一次值得嗎？](#overlap)

**撥款與服務使用權** · [有符合兩項條件的金額嗎？](#minimum) · [貸款人來得及攔下匯款嗎？](#wiretime) · [使用紀錄能證明專屬使用權嗎？](#userights)

<a name="roles"></a>

## 01 · 誰會使用這批硬體？

**已實作** · 提案由 East Pier 下單、付款及收貨。Relay 將操作設備，供 Horizon Compute 使用。最終使用者和存取條件都要另行核實。

<picture>
  <source media="(max-width: 760px)" srcset="roles-zh-small.svg">
  <img width="100%" src="roles-zh.svg" alt="提案由 East Pier 下單、付款及收貨。Relay 將操作設備，供 Horizon Compute 使用。最終使用者和存取條件都要另行核實。">
</picture>

提案由 East Pier 兼任三個角色。營運商與最終使用者另有存取紀錄。Horizon Holdings 控制最終使用者，貨物則屬於 Orchard Devices。實際移交紀錄只到美國倉庫。

[Mermaid](roles-zh.mmd) · [手機版 SVG](roles-zh-small.svg) · [寬版 SVG](roles-zh.svg)

**依據** · [export.json](../../../cases/commerce/export.json) · [profile.py](../../../wse/commerce/profile.py)

<a name="flows"></a>

## 02 · 這張倉單能證明什麼？

**已實作** · Harbor Storage 已收存 LOT-08。Estuary Finance 擬以該批貨物為擔保提供融資。僅憑內部保管紀錄，無法判定債權順位。

<picture>
  <source media="(max-width: 760px)" srcset="flows-zh-small.svg">
  <img width="100%" src="flows-zh.svg" alt="Harbor Storage 已收存 LOT-08。Estuary Finance 擬以該批貨物為擔保提供融資。僅憑內部保管紀錄，無法判定債權順位。">
</picture>

另以存貨融資為例。箭頭分別表示實際移交、擬取得的擔保權和內部資料流向。核對批號、序號 30101 至 30900 及封條 SEAL-8，再查誰對同一批擔保品主張權利。

[Mermaid](flows-zh.mmd) · [手機版 SVG](flows-zh-small.svg) · [寬版 SVG](flows-zh.svg)

**依據** · [examples.py](../../../wse/commerce/examples.py) · [evidence.py](../../../wse/commerce/evidence.py) · [obligations.py](../../../wse/commerce/obligations.py)

<a name="counterparty"></a>

## 03 · 改由關係企業收款能清償債務嗎？

**已實作** · 發票仍與訂單相符。改由 Orchard Collections 收款，涉及收款人的佐證須重查。法務要確認收款權，財務須透過原有聯絡管道查證帳戶。

<picture>
  <source media="(max-width: 760px)" srcset="counterparty-zh-small.svg">
  <img width="100%" src="counterparty-zh.svg" alt="發票仍與訂單相符。改由 Orchard Collections 收款，涉及收款人的佐證須重查。法務要確認收款權，財務須透過原有聯絡管道查證帳戶。">
</picture>

僅更改預付款收款人，授權、所有權、交易限制、收款權、帳戶、法人身分與曝險佐證都須重查。原來直接付給賣方的條件也不足以證明關係企業有權收款。請索取有效的代收授權或債權讓與文件，確認付款能否清償這筆債務。

[Mermaid](counterparty-zh.mmd) · [手機版 SVG](counterparty-zh-small.svg) · [寬版 SVG](counterparty-zh.svg)

**依據** · [advance.json](../../../cases/commerce/advance.json) · [profile.py](../../../wse/commerce/profile.py) · [obligations.py](../../../wse/commerce/obligations.py)

<a name="regulation"></a>

## 04 · 11 月 19 日適用哪些規定？

**已實作** · 這筆美國出口至新加坡的提案缺少適用許可。依所選美國《出口管理條例》條文，2026 年 11 月 18 日仍待釐清，19 日版則須暫緩。若只掌握 18 日的資料，還無法判定新規的影響。

<picture>
  <source media="(max-width: 760px)" srcset="regulation-zh-small.svg">
  <img width="100%" src="regulation-zh.svg" alt="這筆美國出口至新加坡的提案缺少適用許可。依所選美國《出口管理條例》條文，2026 年 11 月 18 日仍待釐清，19 日版則須暫緩。若只掌握 18 日的資料，還無法判定新規的影響。">
</picture>

本例只比較美國《出口管理條例》（EAR）的部分規定。假設分類已核實，收貨人、使用者及各自母公司的總部均在新加坡，用途與資料中心無關。本案無適用許可，未主張例外或過渡措施，也無申報計畫。較早的條文與美國商務部工業與安全局暫不執法的指示仍須交法務判讀。其他管制另查。

[Mermaid](regulation-zh.mmd) · [手機版 SVG](regulation-zh-small.svg) · [寬版 SVG](regulation-zh.svg)

**依據** · [sources.json](../../../research/commerce/regimes/sources.json) · [regulation.py](../../../wse/commerce/regulation.py)

<a name="evidence"></a>

## 05 · 第二份紀錄能補強佐證嗎？

**已實作** · 就同一張發票而言，沿用同一來源仍待補證。獨立核對結果一致，才足以支持發票相符的判定。若佐證互相矛盾，須暫緩提案並查明原因。

<picture>
  <source media="(max-width: 760px)" srcset="evidence-zh-small.svg">
  <img width="100%" src="evidence-zh.svg" alt="就同一張發票而言，沿用同一來源仍待補證。獨立核對結果一致，才足以支持發票相符的判定。若佐證互相矛盾，須暫緩提案並查明原因。">
</picture>

保持發票主張不變，分別更改第二份紀錄的來源或結論。假設方法、日期、存取權與範圍均符合要求。紀錄真偽須由審查人員核實。

[Mermaid](evidence-zh.mmd) · [手機版 SVG](evidence-zh-small.svg) · [寬版 SVG](evidence-zh.svg)

**依據** · [advance.json](../../../cases/commerce/advance.json) · [evidence.py](../../../wse/commerce/evidence.py) · [Commerce.lean](../../../engine/Wse/Commerce.lean)

<a name="carbon"></a>

## 06 · 哪條路線的排放量是 220 公斤 CO₂e？

**實驗模型** · 一公噸貨物走兩條不同路線，試算結果都是 220 公斤 CO₂e。單靠排放量無法判定實際路線，須調閱承運與交接紀錄。

<picture>
  <source media="(max-width: 760px)" srcset="carbon-zh-small.svg">
  <img width="100%" src="carbon-zh.svg" alt="一公噸貨物走兩條不同路線，試算結果都是 220 公斤 CO₂e。單靠排放量無法判定實際路線，須調閱承運與交接紀錄。">
</picture>

以一公噸計，各段公里數乘以假設的每噸公里排放克數，再除以 1,000。海陸聯運三段分別排放 15、200 和 5 公斤，全程公路也得出 220 公斤。兩條假設路線的起訖點未必相同。圖中距離未按比例繪製。

[Mermaid](carbon-zh.mmd) · [手機版 SVG](carbon-zh-small.svg) · [寬版 SVG](carbon-zh.svg)

**依據** · [README.md](../../../research/commerce/operations/README.md) · [freight.py](../../../wse/freight.py)

<a name="disclosure"></a>

## 07 · 兩個回答就能推算出存量嗎？

**實驗模型** · 若存量可能是 10 至 17 件，買方得知至少有 14 件，貸方又得知不到 15 件，合併就能推知恰好有 14 件。對剩下四種可能存量，一律拒答第二題。

<picture>
  <source media="(max-width: 760px)" srcset="disclosure-zh-small.svg">
  <img width="100%" src="disclosure-zh.svg" alt="若存量可能是 10 至 17 件，買方得知至少有 14 件，貸方又得知不到 15 件，合併就能推知恰好有 14 件。對剩下四種可能存量，一律拒答第二題。">
</picture>

圖中示範要防範的洩漏。假設有揭露許可、掌握收件人共享的完整紀錄，而且原始存量為 10 至 17 件。回答前先檢查每種可能的答案。第一題後若改問是否至少有 16 件，兩種回答都各留下兩種可能。收件人另有資訊時，防護可能失效。

[Mermaid](disclosure-zh.mmd) · [手機版 SVG](disclosure-zh-small.svg) · [寬版 SVG](disclosure-zh.svg)

**依據** · [README.md](../../../research/commerce/privacy/README.md) · [privacy.py](../../../wse/commerce/privacy.py)

<a name="exposure"></a>

## 08 · 能預付 4 萬美元嗎？

**已實作** · 預付 4 萬美元未超過總曝險上限，但現金比底線少 5,000 美元。降到 35,000 美元並在十天內恢復供應，即符合本例資金條件。多一美分或多一天會分別觸及不同限制。

<picture>
  <source media="(max-width: 760px)" srcset="exposure-zh-small.svg">
  <img width="100%" src="exposure-zh.svg" alt="預付 4 萬美元未超過總曝險上限，但現金比底線少 5,000 美元。降到 35,000 美元並在十天內恢復供應，即符合本例資金條件。多一美分或多一天會分別觸及不同限制。">
</picture>

把預付申請從 35,000 元提高到 40,000 元。金額均為美元。壓力情境預留 45,000 元，包含額外的 20,000 元。買方須保留 30,000 元現金。其餘條件維持不變，另查恢復供應計畫。替代方案只比較資金條件。

[Mermaid](exposure-zh.mmd) · [手機版 SVG](exposure-zh-small.svg) · [寬版 SVG](exposure-zh.svg)

**依據** · [advance.json](../../../cases/commerce/advance.json) · [economics.py](../../../wse/commerce/economics.py) · [baseline.md](../../../research/commerce/record/baseline.md)

<a name="reconsider"></a>

## 09 · 這條產線能生產全部 800 件嗎？

**實驗模型** · 針對同一筆 12 月 15 日的決策，依 13 日資料最多只能有 799 件合格品。14 日更正電表紀錄後，上限提高到 800 件。保留兩次判定，另查實際產量。

<picture>
  <source media="(max-width: 760px)" srcset="reconsider-zh-small.svg">
  <img width="100%" src="reconsider-zh.svg" alt="針對同一筆 12 月 15 日的決策，依 13 日資料最多只能有 799 件合格品。14 日更正電表紀錄後，上限提高到 800 件。保留兩次判定，另查實際產量。">
</picture>

12 月 14 日以更正值取代撤回的電表讀數，並附上新的查證意見。每件投產至少耗電 12 度、良率上限 80% 皆為假設。10 月的廠內產量不含委外、庫存與期初在製品。各階段上限皆取整數，捨去小數。單看更正後的用電量，投產上限介於 1,001 和 1,006 件，材料與產能則限制在 1,000 件。

[Mermaid](reconsider-zh.mmd) · [手機版 SVG](reconsider-zh-small.svg) · [寬版 SVG](reconsider-zh.svg)

**依據** · [operations.py](../../../wse/commerce/operations.py) · [README.md](../../../research/commerce/operations/README.md)

<a name="h20"></a>

## 10 · H20 許可通知前後有何變化？

**歷史紀錄** · 2024 年 12 月已有 CSIS 分析師討論 H20 可能禁售中國。2025 年 1 月 30 日美國眾院公布建議管制的信函，距 4 月 9 日 NVIDIA 收到許可要求通知相隔 69 天。4 月 15 日公司公開說明，預估費用最高約 55 億美元。5 月 28 日公布首季費用 45.38 億美元。提前審查可省多少仍未知。

<picture>
  <source media="(max-width: 760px)" srcset="h20-zh-small.svg">
  <img width="100%" src="h20-zh.svg" alt="2024 年 12 月已有 CSIS 分析師討論 H20 可能禁售中國。2025 年 1 月 30 日美國眾院公布建議管制的信函，距 4 月 9 日 NVIDIA 收到許可要求通知相隔 69 天。4 月 15 日公司公開說明，預估費用最高約 55 億美元。5 月 28 日公布首季費用 45.38 億美元。提前審查可省多少仍未知。">
</picture>

CSIS 報告（FD-011）記錄了更早的討論。2024 年 12 月 12 日是 PDF 版本日期，首次公開時間與實際讀者均未確定。美國眾議院一個委員會於 2025 年 1 月 30 日公布兩位委員會領袖 29 日的信函，建議國家安全顧問考慮管制 H20（CT-037）。這項請求沒有改變法規。據 4 月 15 日申報，NVIDIA 於 9 日收到許可要求，14 日獲告知期限未定（B25）。許可要求涉及指定品項和目的地，也須查總部及最終母公司所在地。首季財務調節表列出後來認列的費用（C126）。69 天是從眾院公布信函到公司接獲通知的間隔。合約期限、可行替代方案與提前審查的效益仍未知。

[Mermaid](h20-zh.mmd) · [手機版 SVG](h20-zh-small.svg) · [寬版 SVG](h20-zh.svg)

**依據** · [更早的討論](../../../research/commerce/precursor/README.md) · [分析師紀錄](../../../research/commerce/nv-findings/ecosystem.json) · [管制證據時序](../../../research/commerce/nv-controls/ecosystem.json) · [金額與日期](../../../research/commerce/nvidia/timeline.json) · [財務紀錄](../../../research/commerce/nvidia/zh-Hant.md)

<a name="compute"></a>

## 11 · 誰從這顆 GPU 的運算中受益？

**技術資料** · 分開查設備及場址、合約權利、使用者與專案受益人。NVIDIA 在 2026 年 8 月修訂的文章列出三個支援 Fleet Intelligence 的 GPU 系列，其中兩個列有機群驗證。僅憑設備紀錄無法確認受益人。

<picture>
  <source media="(max-width: 760px)" srcset="compute-zh-small.svg">
  <img width="100%" src="compute-zh.svg" alt="分開查設備及場址、合約權利、使用者與專案受益人。NVIDIA 在 2026 年 8 月修訂的文章列出三個支援 Fleet Intelligence 的 GPU 系列，其中兩個列有機群驗證。僅憑設備紀錄無法確認受益人。">
</picture>

表格依據 NVIDIA 於 8 月 14 日修訂的文章（CT-015）。文中未列的功能，不能推論其他服務或日後版本也沒有。簽章清冊可供驗證報告來源及完整性。設備保管、租戶權限、允許用途與經濟受益人仍須分開核實。在虛構的租戶測試中，序號雖然相符，使用者紀錄卻有出入。這項測試未模擬 NVIDIA 的服務。

[Mermaid](compute-zh.mmd) · [手機版 SVG](compute-zh-small.svg) · [寬版 SVG](compute-zh.svg)

**依據** · [管制證據時序](../../../research/commerce/nv-controls/ecosystem.json) · [技術來源](../../../research/commerce/nv-environment/SOURCES.md) · [實驗設計與結果](../../../research/commerce/experiments/zh-Hant.md)

<a name="receipt"></a>

## 12 · 多出三天，何時有用？

**實驗模型** · 在 2025 年 6 月的虛構訂單中，C 與 D 都在 4 日收到紀錄，D 當天就能用，C 到 7 日才獲准使用。若兩者回應時間相同，需 0 至 1 天時都能在 8 日前或當天請求改約，需 2 至 4 天時僅 D 趕得及，需 5 天時都來不及。改約仍須對方同意。資料相同時，WSE 與檢核表的建議一致。

<picture>
  <source media="(max-width: 760px)" srcset="receipt-zh-small.svg">
  <img width="100%" src="receipt-zh.svg" alt="在 2025 年 6 月的虛構訂單中，C 與 D 都在 4 日收到紀錄，D 當天就能用，C 到 7 日才獲准使用。若兩者回應時間相同，需 0 至 1 天時都能在 8 日前或當天請求改約，需 2 至 4 天時僅 D 趕得及，需 5 天時都來不及。改約仍須對方同意。資料相同時，WSE 與檢核表的建議一致。">
</picture>

同一出口商在 C 與 D 兩種情境均於 6 月 4 日收到有爭議的收貨紀錄。C 依雙方約定於 7 日才獲准使用，D 透過授權網路在 4 日就可使用。從各自獲准使用當天加上相同的回應天數，按日曆日計，8 日當天仍可請求改約。需 0 至 1 天時兩者都來得及，需 2 至 4 天時僅 D 趕得及，需 5 天時都來不及。改約仍須對方同意。若內部檔案 A 也在 4 日可用，時間優勢就消失。整套實驗以同一套權限條件篩選證據，檢核表與 WSE 在 4,152 個對照視角的建議全數一致。

[Mermaid](receipt-zh.mmd) · [手機版 SVG](receipt-zh-small.svg) · [寬版 SVG](receipt-zh.svg)

**依據** · [回應時間](../../../research/commerce/option/zh-Hant.md) · [實驗設計與結果](../../../research/commerce/experiments/zh-Hant.md) · [逐日判定](../../../research/commerce/experiments/observations.json) · [scenarios.py](../../../wse/commerce/scenarios.py) · [option.py](../../../wse/commerce/option.py)

<a name="ecosystem"></a>

## 13 · NVIDIA 生態系中誰負責什麼？

**歷史紀錄** · NVIDIA 列出台積電與 SK hynix 為供應商。其他紀錄分別說明系統、經銷及雲端服務角色。另一份申報顯示，MUFG Bank 是 CoreWeave 子公司融資的行政代理行與貸款人之一。這些資料無法追蹤特定出貨。

<picture>
  <source media="(max-width: 760px)" srcset="ecosystem-zh-small.svg">
  <img width="100%" src="ecosystem-zh.svg" alt="NVIDIA 列出台積電與 SK hynix 為供應商。其他紀錄分別說明系統、經銷及雲端服務角色。另一份申報顯示，MUFG Bank 是 CoreWeave 子公司融資的行政代理行與貸款人之一。這些資料無法追蹤特定出貨。">
</picture>

請分支閱讀。具名公司的角色不能推及整個集團。下方另列 2026 年 3 月 30 日簽訂的延遲動支定期貸款協議。表末三筆紀錄均指同一筆融資。實際動支、擔保權設定及序號查閱權須另查。日期表示本圖所用公開版本可取得的時間。

[Mermaid](ecosystem-zh.mmd) · [手機版 SVG](ecosystem-zh-small.svg) · [寬版 SVG](ecosystem-zh.svg)

**依據** · [上游紀錄](../../../research/commerce/nv-upstream/ecosystem.json) · [系統、經銷與雲端](../../../research/commerce/nv-downstream/ecosystem.json) · [融資紀錄](../../../research/commerce/nv-finance/ecosystem.json) · [時序索引](../../../wse/commerce/ecosystem.py)

| 可用版本日期 | 紀錄 · 來源 | 紀錄涵蓋範圍 |
| --- | --- | --- |
| 2026-02-25 | `UP-085` · `nv26` | NVIDIA 列出台積電為晶圓代工廠，未指明廠址或批次。 |
| 2026-02-25 | `UP-082` · `nv26` | 同一份申報列出記憶體供應商 SK hynix，未載明型號或數量。 |
| 2025-04-14 | `UP-068` · `nv-az` | NVIDIA 亞利桑那州封測計畫列出矽品，未確定商轉日期。 |
| 2025-11-17 | `DN-034` · `DN-QCT25` | 廣達雲端科技（QCT）介紹將在 SC25 展示的 AI POD，未提供部署紀錄。 |
| 2026-07-30 | `DN-036` · `DN-WIS26` | NVIDIA 說明緯創沃斯堡 D1 廠生產 GB300，未指明產量。 |
| 2026-10-30 | `DN-038` · `DN-DSX` | 鴻海介紹 DSX POD 展示。現場驗收須另查。 |
| 2026-03-03 | `DN-055` · `DN-ING25` | 英邁將 NVIDIA 列為供應商，訂單條款須逐筆確認。 |
| 2025-09-23 | `DN-053` · `DN-NET25` | NVIDIA 肯定 TD SYNNEX 的經銷表現，未指明特定交貨。 |
| 2026-11-12 | `DN-080` · `DN-CW26Q3` | CoreWeave 表示使用 NVIDIA GPU，未獨立核實個別設備。 |
| 2023-08-14 | `DN-062` · `DN-P5` | AWS 7 月公告的 8 月版本說明推出搭載 H100 的 EC2 P5，未指明租戶。 |
| 2026-03-31 | `FN-036` · `CW-DDTL40` | CoreWeave 申報子公司取得融資額度，母公司僅就特定不當行為提供保證。 |
| 2026-03-31 | `DN-103` · `DN-CW40` | MUFG Bank, Ltd. 為行政代理行。借款人收到指定 GPU 清單後才須盡商業上合理努力提供副本。 |
| 2026-03-31 | `FN-030` · `CW-DDTL40A` | MUFG 另以貸款人之一的身分簽約。個別餘額與特定晶片的關係均未確認。 |

<a name="edgar"></a>

## 14 · EDGAR 上何時能對照兩份資料？

**歷史紀錄** · 2025 年 7 月 22 日，美國證交會（SEC）人員詢問 H20 能否另尋買家或用途。NVIDIA 申報，截至 7 月 27 日當季，來自中國境外一家未受限客戶的 H20 營收約 6.5 億美元，存貨備抵回轉 1.8 億美元。7 月 31 日，公司回覆稱 H20 在中國以外沒有市場，其他用途也極少。季度業績於 8 月 27 日在 EDGAR 公開，兩封信函則在 2026 年 1 月 13 日公開，距回函 166 天，距業績公布 139 天。需求能否持續仍未知。

<picture>
  <source media="(max-width: 760px)" srcset="edgar-zh-small.svg">
  <img width="100%" src="edgar-zh.svg" alt="2025 年 7 月 22 日，美國證交會（SEC）人員詢問 H20 能否另尋買家或用途。NVIDIA 申報，截至 7 月 27 日當季，來自中國境外一家未受限客戶的 H20 營收約 6.5 億美元，存貨備抵回轉 1.8 億美元。7 月 31 日，公司回覆稱 H20 在中國以外沒有市場，其他用途也極少。季度業績於 8 月 27 日在 EDGAR 公開，兩封信函則在 2026 年 1 月 13 日公開，距回函 166 天，距業績公布 139 天。需求能否持續仍未知。">
</picture>

美國證交會人員審閱 NVIDIA 對第一季費用的補充財務說明時，詢問 H20 能否另尋買家或用途。公司回函提及 H20 的市場及客戶偏好新一代 Blackwell 產品。季報提到一家客戶，並未列出銷售筆數、日期或訂單紀錄。存貨備抵回轉會減少費用，不可加計為營收。

EDGAR 記載的兩封信函申報及受理日期都在 7 月。這兩封信與 9 月 10 日的審閱完成函同列於隔年 1 月 13 日的公開發布索引。8 月 27 日已可在 EDGAR 查到季度業績，到隔年 1 月才可查到這些信函。一家客戶的交易與後續需求疲弱可能同時成立。何謂「市場」、誰在何時得知交易仍未釐清。這些紀錄不足以認定有不當行為，也無法據以計算可避免的損失。

[Mermaid](edgar-zh.mmd) · [手機版 SVG](edgar-zh-small.svg) · [寬版 SVG](edgar-zh.svg)

**依據** · [重建時序](../../../research/commerce/edgar-clock/README.md) · [事件與公開日期](../../../research/commerce/edgar-clock/clock.json) · [申報紀錄](../../../research/commerce/edgar-clock/sources.json) · [金額與日期](../../../research/commerce/nvidia/timeline.json)

**美國證交會原始資料** · [證交會人員來函第 1 頁，意見 1](https://www.sec.gov/Archives/edgar/data/1045810/000000000025007684/filename1.pdf) · [NVIDIA 回函第 1 點，中國境外市場段落](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000192/filename1.htm) · [第二季 10-Q，第 2 項第 24 至 25 頁](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000209/nvda-20250727.htm) · [8-K 附件 99.2，H20 調節表](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000207/q2fy26cfocommentary.htm) · [1 月 13 日發布索引，第 72 至 74 行](https://www.sec.gov/Archives/edgar/daily-index/2026/QTR1/master.20260113.idx)

<a name="proxy"></a>

## 15 · 調降目標後，獎酬增加了嗎？

**歷史紀錄** · 2025 年 3 月，NVIDIA 薪酬委員會訂明，若上半財年新增 H20 管制，將自動調低 2026 財年兩項最高獎酬門檻。4 月 9 日的許可通知符合條件。2026 年 5 月 12 日的股東會委託書顯示，營收 2,159 億美元，高於原訂的 1,900 億及調降後的 1,600 億。非 GAAP 營業利益 1,373 億美元，也高於原訂的 1,200 億及調降後的 960 億。依此業績計算，兩套門檻的獎酬比率均達相同上限。

<picture>
  <source media="(max-width: 760px)" srcset="proxy-zh-small.svg">
  <img width="100%" src="proxy-zh.svg" alt="2025 年 3 月，NVIDIA 薪酬委員會訂明，若上半財年新增 H20 管制，將自動調低 2026 財年兩項最高獎酬門檻。4 月 9 日的許可通知符合條件。2026 年 5 月 12 日的股東會委託書顯示，營收 2,159 億美元，高於原訂的 1,900 億及調降後的 1,600 億。非 GAAP 營業利益 1,373 億美元，也高於原訂的 1,200 億及調降後的 960 億。依此業績計算，兩套門檻的獎酬比率均達相同上限。">
</picture>

股東會委託書的受理日期是紐約時間 2026 年 5 月 12 日，當時臺北已是 13 日。文件回溯說明，薪酬委員會於 2025 年 3 月訂定條件，若 2026 財年上半年新增 H20 出口管制，最高獎酬門檻就自動調降。NVIDIA 於 4 月 15 日申報 9 日收到的通知。現有資料未載明 3 月的決定日期，也無法確認委員會是否預先知道具體通知內容。

以相同的 2026 財年實績分別套用兩套門檻。兩者的現金獎酬都達到目標額的 200%，單年度績效股票可歸屬股數也都達到目標股數的 150%（執行長）及 200%（其他列名高階主管）。這些是現金獎酬及可歸屬股數的比率上限。實際歸屬、最終報酬及行為是否改變須另查。兩圖皆從零起算，比例尺相同。

[Mermaid](proxy-zh.mmd) · [手機版 SVG](proxy-zh-small.svg) · [寬版 SVG](proxy-zh.svg)

**依據** · [檢驗其他解釋](../../../research/commerce/option-falsification/README.md) · [公式及原始紀錄](../../../research/commerce/option-falsification/index.json) · [金額與日期](../../../research/commerce/nvidia/timeline.json)

**美國證交會原始資料** · [8-K 第 8.01 項，通知及申報日期](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000082/nvda-20250409.htm) · [DEF 14A 第 44 至 48 頁，目標、上限及調節表](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000036/nvda-20260512.htm) · [5 月 12 日發布索引，第 113 行](https://www.sec.gov/Archives/edgar/daily-index/2026/QTR2/master.20260512.idx)

<a name="balance"></a>

## 16 · 剩餘額度夠兩筆申請嗎？

**實驗模型** · 虛構的 AC-8 出口案有兩項內部上限，分別為 1,200 台及 600 萬美元。已出貨 400 台、200 萬美元，剩餘 800 台、400 萬美元。A 申請全部餘額，B 申請 1 台、5,000 美元。兩筆分開看都未超額。已出貨與兩筆申請合計 1,201 台、6,005,000 美元，應暫緩整批申請。兩者沒有優先順序，也都未獲准出貨。

<picture>
  <source media="(max-width: 760px)" srcset="balance-zh-small.svg">
  <img width="100%" src="balance-zh.svg" alt="虛構的 AC-8 出口案有兩項內部上限，分別為 1,200 台及 600 萬美元。已出貨 400 台、200 萬美元，剩餘 800 台、400 萬美元。A 申請全部餘額，B 申請 1 台、5,000 美元。兩筆分開看都未超額。已出貨與兩筆申請合計 1,201 台、6,005,000 美元，應暫緩整批申請。兩者沒有優先順序，也都未獲准出貨。">
</picture>

2026 年 12 月 15 日，兩組看到同一筆餘額。若只執行 A（PO-800），餘額會歸零。若只執行 B（PO-801），會剩下 799 台及 3,995,000 美元。12 月 2 日的出貨只計一次，再合併檢查兩筆申請。合計數量和金額都超過上限。

本例的內部條件不允許超額，無法據此推定法定規則或容許差額。提請權責人員核准前，須先核對共用台帳。此項查核不會預留額度，也未指定哪一組優先。

[Mermaid](balance-zh.mmd) · [手機版 SVG](balance-zh-small.svg) · [寬版 SVG](balance-zh.svg)

**依據** · [測試設計](../../../research/commerce/record/balance.md) · [export.json](../../../cases/commerce/export.json) · [共用額度案例](../../../wse/commerce/allocations.py) · [餘額計算](../../../wse/commerce/balance.py)

<a name="postdraw"></a>

## 17 · 該追查哪份文件？

**實驗模型** · 假設 2026 年 6 月 4 日依 GPU 叢集驗收條款動支，代理行同意較低金額。7 月 7 日檢視時，尚無法確認 7 月 6 日到期的機房報告是否送達。另一份交貨與供電證明已於 7 月 2 日送達。機櫃序號到 8 月 3 日才到期。應先查證報告是否送達，現有資料不足以認定違約。

<picture>
  <source media="(max-width: 760px)" srcset="postdraw-zh-small.svg">
  <img width="100%" src="postdraw-zh.svg" alt="假設 2026 年 6 月 4 日依 GPU 叢集驗收條款動支，代理行同意較低金額。7 月 7 日檢視時，尚無法確認 7 月 6 日到期的機房報告是否送達。另一份交貨與供電證明已於 7 月 2 日送達。機櫃序號到 8 月 3 日才到期。應先查證報告是否送達，現有資料不足以認定違約。">
</picture>

條款出自 CoreWeave 於 2026 年 3 月 30 日簽訂、3 月 31 日申報的貸款協議（DN-CW40）。本例貸款與文件均屬虛構。另假設代理行依第 2.03(b) 條同意較低金額，借款人於 6 月 4 日動支。依「DC Funding Conditions」定義末段，在適用範圍內，有書面驗收和測試證明可視為已符合 (b) 至 (d) 款。仍須另查所有權、保險及安裝等要求。部分條文內容未公開。

假設未展延，按第 1.05 條及本例銀行營業日，7 月 4 日週六順延至 7 月 6 日週一。事後提交的主管證明涵蓋交貨、開始供電及供電合約，與動支時的測試證明有別。另一情境中，報告於 7 月 6 日送達，但到 8 日才得知。7 日檢視時，兩份檔案看來相同。60 天的期限適用於本筆貸款購置的機櫃序號。個別 GPU 序號另見第 5.22(b) 條。

[Mermaid](postdraw-zh.mmd) · [手機版 SVG](postdraw-zh-small.svg) · [寬版 SVG](postdraw-zh.svg)

**依據** · [貸款實驗設計](../../../research/commerce/record/borrowing.md) · [申報來源紀錄](../../../research/commerce/nv-downstream/sources.json) · [文件查核](../../../wse/commerce/draw.py) · [虛構貸款](../../../wse/commerce/draw_examples.py) · [承諾額案例](../../../wse/commerce/borrowing_examples.py)

**美國證交會原始資料** · [附件 10.1 第 1.01、1.05、2.03(b)、5.22 及 5.29 條](https://www.sec.gov/Archives/edgar/data/1769628/000176962826000129/ex1011.htm)

<a name="overlap"></a>

## 18 · 多查一次值得嗎？

**實驗模型** · 假設 100,000 筆查詢中有 1,000 件異常。原團隊已成功補救 250 件，新增查核可望補救 400 件。若重疊 250 件，僅新增 150 件，平均每筆淨損 111.68 美元。若完全不重疊，新增 400 件，平均每筆淨得 138.32 美元。每筆成本 261.68 美元，至少要新增 262 件補救才有正效益。兩種情境均屬假設。

<picture>
  <source media="(max-width: 760px)" srcset="overlap-zh-small.svg">
  <img width="100%" src="overlap-zh.svg" alt="假設 100,000 筆查詢中有 1,000 件異常。原團隊已成功補救 250 件，新增查核可望補救 400 件。若重疊 250 件，僅新增 150 件，平均每筆淨損 111.68 美元。若完全不重疊，新增 400 件，平均每筆淨得 138.32 美元。每筆成本 261.68 美元，至少要新增 262 件補救才有正效益。兩種情境均屬假設。">
</picture>

保留原有補救成果。1,000 件異常案件中，800 件及時取得回覆，其中 400 件可望靠新增查核補救。假設此時僅新增查核還來得及促成進一步補救，原有費用也無法省下。兩個長條把同一批 400 件分成兩種情境，須與原團隊已補救的 250 件逐案比對。圖中採研究表格第一列，未另設可補救總件數上限。

每多補救一件，扣除補救成本後可保全 100,000 美元。分母為全部 100,000 筆查詢，包括未獲回覆者。79,200 件按時回覆的正常案件中，假設 1% 誤報。這 792 件各延誤兩天，每天損失 2,000 美元，平均每筆查詢損失 31.68 美元，另付 230 美元查詢費。重疊至多 138 件才有正效益。以上為假設條件下的兩個極端情境，尚未實測商業報酬。

[Mermaid](overlap-zh.mmd) · [手機版 SVG](overlap-zh-small.svg) · [寬版 SVG](overlap-zh.svg)

**依據** · [成本研究](../../../research/commerce/net-benefit/zh-Hant.md) · [精確計算結果](../../../research/commerce/net-benefit/results.json) · [重現上下界](../../../research/commerce/net-benefit/study.py)

<a name="minimum"></a>

## 19 · 有符合兩項條件的金額嗎？

**實驗模型** · 這筆虛構的 GPU 貸款只有 100 萬美元的叢集取得書面驗收。假設沒有其他費用，按 90% 計，動支上限為 90 萬美元。一般申請下限是 100 萬美元。剩餘承諾額為 200 萬美元，代理行未同意本次 90 萬美元的申請。上下限相差 10 萬美元，沒有金額能同時符合兩者。這兩項檢查無法確認實際可貸額。

<picture>
  <source media="(max-width: 760px)" srcset="minimum-zh-small.svg">
  <img width="100%" src="minimum-zh.svg" alt="這筆虛構的 GPU 貸款只有 100 萬美元的叢集取得書面驗收。假設沒有其他費用，按 90% 計，動支上限為 90 萬美元。一般申請下限是 100 萬美元。剩餘承諾額為 200 萬美元，代理行未同意本次 90 萬美元的申請。上下限相差 10 萬美元，沒有金額能同時符合兩者。這兩項檢查無法確認實際可貸額。">
</picture>

本圖另設一筆虛構申請，採用第 17 圖的同一份公開協議。本例代理行未同意這筆 90 萬美元的申請。假設並非首次動支，也不適用追加動支條款。剩餘承諾額為 200 萬美元，沒有額外手續費、溢價、支出或其他計入成本。金額均為美元。只有叢集 A 取得書面驗收，故僅按 A 的採購價計算 90%。

按此算法，最高金額仍比一般申請下限少 10 萬美元。更改金額須另備佐證並如期重新申請。若剩餘承諾額正好為 90 萬美元，申請全額即可符合這項例外。若剩餘 900,000.01 美元，少申請一美分就無法適用。圖中距離未按比例繪製。僅憑這些條款無法確認實際可貸額或動支權限。

[Mermaid](minimum-zh.mmd) · [手機版 SVG](minimum-zh-small.svg) · [寬版 SVG](minimum-zh.svg)

**依據** · [申請下限](../../../research/commerce/record/minimum.md) · [申報來源紀錄](../../../research/commerce/nv-downstream/sources.json) · [合併查核](../../../wse/commerce/borrowing.py) · [承諾額案例](../../../wse/commerce/borrowing_examples.py) · [文件查核](../../../wse/commerce/draw.py)

**美國證交會原始資料** · [附件 10.1 第 1.01、2.03(b) 及 4.02(j) 條](https://www.sec.gov/Archives/edgar/data/1769628/000176962826000129/ex1011.htm)

<a name="wiretime"></a>

## 20 · 貸款人來得及攔下匯款嗎？

**實驗模型** · 2026 年 6 月 4 日紐約時間 12:01，覆核人員收到保險反證，離附帶條件的 13:00 匯款期限還有 59 分鐘，當時匯款狀態不明。13:10 收到報告才知貸款人已於 12:00 匯款，假設款項無法撤回，則反證晚了 1 分鐘。保險仍有疑義，應立即提報。尚無證據顯示異議已有效送達代理行或貸款人有權暫停撥款。

<picture>
  <source media="(max-width: 760px)" srcset="wiretime-zh-small.svg">
  <img width="100%" src="wiretime-zh.svg" alt="2026 年 6 月 4 日紐約時間 12:01，覆核人員收到保險反證，離附帶條件的 13:00 匯款期限還有 59 分鐘，當時匯款狀態不明。13:10 收到報告才知貸款人已於 12:00 匯款，假設款項無法撤回，則反證晚了 1 分鐘。保險仍有疑義，應立即提報。尚無證據顯示異議已有效送達代理行或貸款人有權暫停撥款。">
</picture>

第一個錶盤顯示 12:01 當時的判斷，第二個錶盤是事後回看。兩者一圈都是 60 分鐘。13:10 的報告只涉及貸款人中午匯出的款項。行政代理行收款、借款人入帳仍須分別查證。保險反證觸發內部覆核，須核實撥款條件、行動權限，以及書面異議是否依適用條款有效送達。本例的貸款人、時點和文件均屬虛構。條款與第 17、19 圖同樣出自 CoreWeave 於 2026 年 3 月簽訂的協議（DN-CW40）。

另設時間測試，假定匯款是第一個不可逆步驟。六筆有確切時間的警示中，兩筆在匯款前一分鐘送達覆核人員。若覆核、授權及有效送達代理行共耗時零個整分鐘，兩筆都可能提早送達。若耗時一分鐘，兩筆都只趕上匯款的同一分鐘，沒有一筆早於匯款。測試無法證實法律上的截止時點、成功攔阻或節省金額。

[Mermaid](wiretime-zh.mmd) · [手機版 SVG](wiretime-zh-small.svg) · [寬版 SVG](wiretime-zh.svg)

**依據** · [逐分鐘檢驗](../../../research/commerce/wire-test/zh-Hant.md) · [通知與權限](../../../research/commerce/wire-test/notice.md) · [條文位置](../../../research/commerce/wire-test/passages.json) · [延遲測試](../../../research/commerce/wire-test/lag.json) · [貸款人覆核](../../../wse/commerce/lender.py) · [時序案例](../../../wse/commerce/lender_examples.py)

**美國證交會原始資料** · [附件 10.1 第 2.04、4.02、8.04 及 9.01 條](https://www.sec.gov/Archives/edgar/data/1769628/000176962826000129/ex1011.htm)

<a name="userights"></a>

## 21 · 使用紀錄能證明專屬使用權嗎？

**實驗模型** · 審查追加訂單前，先查 2026 年 12 月 1 至 8 日既有的算力配額。當時承諾由單一客戶專享。兩案都有佐證顯示未向其他人提供服務。甲案的專屬使用權佐證涵蓋八天，轉交人工覆核。乙案的覆核人員指出，12 月 2 至 5 日間另有人享有使用權但未使用，確切日期不明。暫緩追加訂單。兩案均未證實算力遭轉用，也都不授權出貨。

<picture>
  <source media="(max-width: 760px)" srcset="userights-zh-small.svg">
  <img width="100%" src="userights-zh.svg" alt="審查追加訂單前，先查 2026 年 12 月 1 至 8 日既有的算力配額。當時承諾由單一客戶專享。兩案都有佐證顯示未向其他人提供服務。甲案的專屬使用權佐證涵蓋八天，轉交人工覆核。乙案的覆核人員指出，12 月 2 至 5 日間另有人享有使用權但未使用，確切日期不明。暫緩追加訂單。兩案均未證實算力遭轉用，也都不授權出貨。">
</picture>

12 月 14 日覆核預計於 15 日承接的追加訂單。查核對象是先前自共用算力池分配的一份額度，不涉及尚未出貨的設備。營運商和覆核人員的報告均指出，八天內沒有向其他人提供服務。其間可能有閒置時段。逐日核對的是報告的涵蓋範圍，無須逐筆調閱運算工作紀錄。

服務佐證相同，仍有三種處理方式。若欠缺權利佐證，先索取全期權利紀錄。甲案的營運商和覆核人員各自申報的來源沒有重疊，兩份佐證涵蓋八天，支持單一客戶全期專享。乙案的覆核人員指出，括號標示的期間內另有人持有使用權。這份額度即使未動用，也對專屬承諾構成疑義。括號無法表明是哪一天，也不表示權利持續四天。須由合約負責人釐清。兩案都不授權出貨。

另有一項裝置研究採用不同的兩日案例。即使完全掌握實際使用者，先前未動用的權利仍可能被忽略。須由獲授權的保管人核實範圍、來源與紀錄完整性。測試未衡量相對於取得相同資訊的覆核人員有何優勢。

[Mermaid](userights-zh.mmd) · [手機版 SVG](userights-zh-small.svg) · [寬版 SVG](userights-zh.svg)

**依據** · [覆核條件](../../../research/commerce/record/service.md) · [服務與權利查核](../../../wse/commerce/service.py) · [模擬案例](../../../wse/commerce/service_examples.py) · [裝置佐證的限制](../../../research/commerce/device-bounds/zh-Hant.md)
