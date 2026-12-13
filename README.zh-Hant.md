# World Standards Engine

**你簽下的，究竟是什麼？** 新建一條封裝產線，預估最高要花 **新臺幣 7.1 億元**。客戶的同意書已經到手，預算卻卡在一個字母上。World Standards Engine 依你選定的法規、標準、合約與內規，核對提案與佐證，找出合規缺口，留下可供稽核的決策紀錄。

<a href="https://andydrewie.github.io/world-standards-engine/before/?lang=zh-Hant">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="media/before/posters/landscape.jpg">
    <source media="(max-width: 560px)" srcset="media/sign/previews/portrait-cmn-zh-Hant.webp">
    <img width="100%" src="media/sign/previews/landscape-cmn-zh-Hant.webp" alt="《在你答應之前》客戶同意的製程版本與提案不同，主管在預算書前停筆。點選播放國語有聲版。">
  </picture>
</a>

**[▶ 在你答應之前 · 國語有聲版 · 59.4 秒](https://andydrewie.github.io/world-standards-engine/before/?lang=zh-Hant)**　[英語旁白・繁體字幕](https://andydrewie.github.io/world-standards-engine/before/?lang=zh-Hant&audio=en)　[English](README.md)

客戶同意的是 **B 版** 製程，協力廠卻計畫採用 **C 版**。預估成本上限下修五千萬元，仍缺客戶同意 C 版的佐證。這場模擬審查以集團合併資產的 0.01% 作為規劃上限。公司能動用多少現金，仍須另行查核。

哪份補件讓主管簽准預算？為什麼一份佐證撤回後，72 項判斷中只有一項要重審？

[閱讀決策摘要（PDF，第 2 頁）](media/sign/paper/decision.pdf) · [重播五次評估](media/sign/README.md#five-reviews) · [下載影片](media/sign/README.md)

[**試用決策摘要 →**](https://andydrewie.github.io/world-standards-engine/?lang=zh-Hant) · [選擇審查](https://andydrewie.github.io/world-standards-engine/reviews/zh-Hant.html) · [本機執行](#本機執行) · [代理程式指南](docs/EXECUTIVE.md#使用方式)

## 16 項通過 15 項，可以出貨嗎？

供應商想在產品驗證後更換黏著劑。新材料通過測試，客戶也同意了嗎？

<picture>
  <source media="(max-width: 699px)" srcset="docs/media/executive/summary-zh-small.svg">
  <img src="docs/media/executive/summary-zh.svg" width="100%" alt="虛構訂單的 16 項檢查中有 15 項具備佐證。只有舊同意書時仍待確認。若買方拒絕，雖然同為 15 項，提案卻不通過。取得新書面同意後，16 項均有佐證，可送人工審查，生產仍須另行核准。">
</picture>

若同意書只涵蓋舊款，**向客戶補取書面同意**。若客戶已明確拒絕，**停止替換**。兩種情況都是 16 項中有 15 項具備佐證。光看分數，分不出該採取哪個行動。

[切換客戶回覆](https://andydrewie.github.io/world-standards-engine/?lang=zh-Hant#executive)，查看下一步、負責人和[具體條款](research/chain/product.md)。開會時可列印決策摘要，亦可匯出[結構化判斷](runs/chain/brief.json)供代理程式追查。網站提供預先計算的案例。自己的資料可在本機審查。

## 本機執行

備妥 Python 3.12、Bash 與 [Elan](https://lean-lang.org/install/)，在專案根目錄執行下列指令。

~~~sh
./scripts/review --decision
~~~

開啟[本機工作區](http://127.0.0.1:8765/reviews/zh-Hant.html)，選擇供應訂單，再從「訂單細節」開始新審查。離開前請儲存。檔案未加密。

也可直接從終端機重現範例，供自動化流程或代理程式使用。

~~~sh
./scripts/review --brief supply runs/chain/change.json --view executive --format text --lang zh-Hant
~~~

[觀看《一項變更》](https://andydrewie.github.io/world-standards-engine/film/?lang=zh-Hant) · [四種檢視方式](docs/EXECUTIVE.md#使用方式) · [操作指南](docs/DECISION.md) · [版本紀錄](docs/DECISION_HISTORY.md)

## 怎麼接單，才守得住承諾又有利潤？

生產需要 120 萬度電，可證明符合客戶再生電力要求的只有 90 萬度。補足其餘 30 萬度，報價該怎麼調整？

<picture>
  <source media="(max-width: 599px)" srcset="docs/media/decision/bid-zh-small.svg">
  <img src="docs/media/decision/bid-zh.svg" width="100%" alt="模擬訂單，用電維持 120 萬度。90 萬度有佐證，缺口 30 萬度。依假設成本，原價時接單機率需達 50%，或在 40% 接單機率下每件加價 4.50 美元，才可回收投入。">
</picture>

[報價案例](research/decision/apple/README.md)採用 Apple 公開的供應商規範與虛構的交易條件。一萬件產品，每件多花 2 美元，前期另投入 1 萬美元，合計增加 3 萬美元。調高報價會改變獲利試算。採購團隊仍須補足 30 萬度電的佐證。

[重現六個版本](runs/decision/offer-v2.json?raw=true) · [核對客戶條款](research/decision/apple/requirements.md) · [查看實際採購案例](research/decision/apple/procurement.md)

## 客戶的要求，會一路傳到哪裡？

一款黏著劑即使不計入[包裝重量](research/chain/product.md)，仍可能受客戶的物質規範約束。負責採購的人需要同時看懂這兩項規定。

<picture>
  <source media="(max-width: 699px)" srcset="docs/media/chain/route-zh-small.svg">
  <img src="docs/media/chain/route-zh.svg" width="100%" alt="示意路徑從原料、精煉、零組件、組裝到運輸、零售、使用與回收。各段移交均須有獨立佐證。">
</picture>

[跟著一支手機走](research/chain/README.md)，從原料一路看到回收。地圖結合不同年度與專案的公開紀錄，用來追蹤各環節的要求，無法據此還原某一支手機的實際流向。

[台積公司列出五家主要客戶](research/decision/network/foundry.md)，同時也向上游採購設備與材料。公司在 [2025 年申報文件第 22 頁](https://www.sec.gov/Archives/edgar/data/1046179/000162828026025362/tsm-20251231.htm)說明，每季考核原料供應商的品質與交期，結果會影響後續訂單分配。

[客戶與標準對照](research/decision/network/README.md) · [供應商佐證](research/decision/apple/supplier.md) · [資安案例](research/decision/network/spacex.md) · [換個產品試試](research/chain/transfer/README.md)

## 重現設備審查

**六項工具週一要上線，哪些能送交放行主管？** 週三有三項符合條件。到了週五，其中兩項失去佐證，另一項則補齊了。

<picture>
  <source media="(max-width: 599px)" srcset="docs/media/decision/review-zh-small.svg">
  <img src="docs/media/decision/review-zh.svg" width="100%" alt="模擬設備審查。ProbeLog 測試未通過，TrayCount 版本不符，WaferMap 補齊證據，BinSort 仍缺隔離測試。其餘兩台結論不變。">
</picture>

復原測試涵蓋 TC112 版，廠區要安裝的卻是 TC113 版。請營運團隊提供新版測試紀錄。隔離與完整性的判斷仍然有效。[檢視 27 筆紀錄](research/decision/revision/ledger.json)，或在設定完成後執行下列指令。

~~~sh
.venv/bin/python -m wse.rollout research/decision/revision/ledger.json
~~~

文件換版也可能不影響原有判斷。[NIST 目錄比對](docs/DECISION.md#has-the-equipment-standard-changed)發現，兩份不同檔案中對應的三項敘述文字完全相同。

## 稽核時能查到什麼？

- **哪條規定適用？** 審查人員確認法律、標準、合約或內規，以及生效日期與適用原因。[涵蓋範圍](COVERAGE.md)列出已實作的檢查。
- **數字指的是同一件事嗎？** [申報工作區](https://andydrewie.github.io/world-standards-engine/scope/?lang=zh-Hant)保留申報主體、期間與單位。可匯入通過驗證的 [xBRL-JSON](adapters/scope_xbrl/README.md)，並追溯[原始佐證](docs/SCOPE.md)。
- **當時知道什麼？** [Lean 證據解析器](engine/Wse/BoardEvidence.lean)依截止日選取紀錄，保留衝突。[形式證明](engine/Wse/BoardProofs.lean#L106-L115)說明後來的觀察不會改變先前的判斷。[評估器](engine/Wse/Semantics.lean)執行模型中的規則，Python 對應佐證並試算成本。資料品質與最後簽核由人負責。

## 如果提早發現，是否值得投入？

事後的申報文件揭露**新臺幣 25.96 億元**的事故成本。以這個損失規模試算，假設預防措施花費 100 萬元，事故機率須降低約 0.038521 個百分點才能損益兩平。公開資料無法證明措施能達到這個效果。

四個代理程式在三件隱去身分的歷史案例中都選擇暫緩。獨立機器評分結果為只用公開資訊 27/30，加入 WSE 檢查後 30/30。六項工具的測試兩組同為 18/18。[檢視佐證與試算](research/decision/README.md) · [盲測回答](research/decision/experiment/replies.md) · [2018 年事件回顧](research/replay/continuity/README.md)

[全球願景](CHARTER.md)延伸至台灣案例以外。列名企業是公開資料研究對象，這些範例無法證明企業參與、採用或實際節省金額。使用前請確認[來源權利](docs/SOURCES.md)。專案尚未選定整體授權條款。

[進度](STATUS.md) · [架構](ARCHITECTURE.md) · [設定與驗證](docs/REPOSITORY_SETUP.md) · [參與開發](AGENTS.md) · [Lean U.S. Law 參考](docs/media/landing/README.md) · [開發紀錄](STATUS.md#development-credit)
