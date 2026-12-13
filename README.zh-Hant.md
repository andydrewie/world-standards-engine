# World Standards Engine

**掌握決策依據，也知道何時該重新評估。**

輸入提案、相關承諾及附日期的佐證。主管先讀一頁摘要，團隊知道下一步由誰負責，稽核人員可追溯判讀依據，代理程式可重算結果。

[**試用決策摘要**](https://andydrewie.github.io/world-standards-engine/?lang=zh-Hant) · [選擇審查](https://andydrewie.github.io/world-standards-engine/reviews/zh-Hant.html) · [本機執行](#本機執行) · [代理程式指南](docs/EXECUTIVE.md#使用方式) · [English](README.md)

**取得認可後，可以更換黏著劑嗎？** 這筆虛構訂單的 A2 已通過測試，但買方同意書只涵蓋 A1。**維持使用 A1，請客戶主管取得買方對 A2 的書面同意。**

<picture>
  <source media="(max-width: 699px)" srcset="docs/media/executive/summary-zh-small.svg">
  <img src="docs/media/executive/summary-zh.svg" width="100%" alt="虛構訂單的 16 項檢查中有 15 項具備佐證。只有舊同意書時仍待確認。若買方拒絕，雖然同為 15 項，提案卻不通過。取得新書面同意後，16 項均有佐證，可送人工審查，生產仍須另行核准。">
</picture>

**同樣是 16 項中有 15 項具備佐證，下一步取決於缺的那一項。** 切換買方回覆、查閱[條款](research/chain/product.md)，再列印摘要或匯出[工作清單與佐證索引](runs/chain/brief.json)。網站提供預先計算的案例，輸入新資料請在本機執行。

<a href="https://andydrewie.github.io/world-standards-engine/before/?lang=zh-Hant"><img src="media/before/posters/landscape.jpg" alt="在你答應之前。一枝筆停在提案上方，紙面浮出整座工廠。" width="560"><br><strong>觀看《在你答應之前》· 59.4 秒，國語旁白與繁體字幕</strong></a>

**15 秒，看見合規缺口。** 估價降低了，買方同意的卻是舊版製程。這筆模擬預算該簽嗎？

[英語原版・繁體字幕](https://andydrewie.github.io/world-standards-engine/before/?lang=zh-Hant&audio=en) · [查看推演依據](media/before/truth/README.md) · [觀看《一項變更》工作流程示範](https://andydrewie.github.io/world-standards-engine/film/?lang=zh-Hant)

## 什麼條件下值得接單？

**能否爭取訂單，又履行用電承諾？** 某製造商為客戶生產需要 120 萬度電，目前有 90 萬度合格再生電力的佐證。擴產時，採購團隊能否取得剩餘 30 萬度合格電力，並備妥佐證？

<picture>
  <source media="(max-width: 599px)" srcset="docs/media/decision/bid-zh-small.svg">
  <img src="docs/media/decision/bid-zh.svg" width="100%" alt="模擬訂單，用電維持 120 萬度。90 萬度有佐證，缺口 30 萬度。依假設成本，原價時接單機率需達 50%，或在 40% 接單機率下每件加價 4.50 美元，才可回收投入。">
</picture>

[報價案例](research/decision/apple/README.md)採用 Apple 公開的供應商規範及虛構交易條件。一萬件產品，每件成本增加 2 美元，前期另投入 1 萬美元。試算價格與接單機率的影響。**獲利再高，也無法補足佐證。** 當供應商撤回更新文件，WSE 只重啟相關用電審查，並保留過往紀錄。

[下載六個版本](runs/decision/offer-v2.json?raw=true) · [核對客戶條款](research/decision/apple/requirements.md) · [實際採購案例](research/decision/apple/procurement.md)

## 本機執行

備妥 Python 3.12、Bash 和 [Elan](https://lean-lang.org/install/)，在專案目錄執行下列指令。

~~~sh
./scripts/review --decision
~~~

開啟[本機審查清單](http://127.0.0.1:8765/reviews/zh-Hant.html)，可審查供應變更、客戶用電聲明、設備、設計資料、試運轉日期或範疇一佐證。新增訂單請選「訂單細節 → 新增審查」。離開前請儲存檔案，檔案未加密。也可直接執行下列指令，重算已存的訂單。

~~~sh
./scripts/review --brief supply runs/chain/change.json --view executive --format text --lang zh-Hant
~~~

[四種檢視方式](docs/EXECUTIVE.md#使用方式) · [手機供應鏈圖](research/chain/README.md) · [客戶要求](research/decision/network/README.md)

調整價格後，技術判讀可能維持不變。開啟[六版報價範例](runs/decision/offer-v2.json)，核對團隊審閱的版本。新版決策檔逐版連結，[舊版檔案](docs/DECISION_HISTORY.md)可查證的範圍較小。請保留可信副本。簽核前仍須由人員確認[買方條款](cases/decision/buyer.json)、[其他適用規則](cases/decision/policy.json)及佐證。[操作說明](docs/DECISION.md)

**標準更新了嗎？** [比對 NIST 最新發布的目錄](docs/DECISION.md#has-the-equipment-standard-changed)，查出可能受影響的設備審查項目。v1.5.0 與 v1.6.0 版的檔案有變動，但本案對應的三段條文內容一致。

## 客戶要求如何沿供應鏈傳遞？

**供應商能否更換手機包裝盒的黏著劑？** Apple 的美國版 iPhone 17 零售包裝重量計算排除黏著劑，但[受管制物質規格](research/chain/product.md)仍涵蓋黏著劑。適用該條款的供應商在認可後變更，須先取得書面同意。示例中，纖維重量計算仍然成立，WSE 則重啟變更審查。

<picture>
  <source media="(max-width: 699px)" srcset="docs/media/chain/route-zh-small.svg">
  <img src="docs/media/chain/route-zh.svg" width="100%" alt="示意路徑從原料、精煉、零組件、組裝到運輸、零售、使用與回收。各段移交均須有獨立佐證。">
</picture>

[**探索供應鏈研究 →**](research/chain/README.md) · [下載離線版](runs/chain/phone.html?raw=true) · [在本機審查自己的訂單](http://127.0.0.1:8765/chain.html?lang=zh-Hant)

在決策摘要中點選「手機供應鏈」，選擇階段，檢視來源與缺口，再試著更換加工廠、改走空運或撤回佐證。[匯出工作清單](runs/chain/actions.json)可查受影響的承諾、負責角色與待補佐證。[檯燈訂單](research/chain/transfer/README.md)另示範相同審查方法如何用於其他產品。圖中各計畫及年份不同，無法追溯個別裝置。

[台積公司公開列出 Apple、NVIDIA、AMD、Broadcom 和 Qualcomm 等客戶](research/decision/network/foundry.md)，也對設備、材料和供應商另訂條件。要求下一層供應商配合前，要先核對具體條款及適用的工作範圍。

**什麼會影響下一筆訂單？** 台積公司在 [2025 年度申報文件第 22 頁](https://www.sec.gov/Archives/edgar/data/1046179/000162828026025362/tsm-20251231.htm) 說明，每季評估原物料供應商的品質與交貨表現，並依結果調整後續採購量。要衡量商業價值，可比較條件相近的訂單，核對評估結果和後續分配量。

[客戶與標準對照](research/decision/network/README.md) · [公開承諾與實績](research/decision/apple/supplier.md) · [核對資安假設](research/decision/network/spacex.md)

## 如果提早發現，是否值得投入？

我們分別重建生產中斷、設計資料使用及工程期限三個案例。四名獨立 AI 審閱者只取得事前公開資料，案件名稱已隱去。各組都暫緩承諾。依事先訂定的標準，獨立 AI 評閱者給僅用公開資料組 **27/30**，加入 WSE 檢查的組別 **30/30**。差異在判斷理由與後續查核行動。下方六台設備測試則雙方均為 **18/18**。

設備案例的事後公告指出，連線前漏了隔離程序。該事件列入營業成本的損失約 **新臺幣 25.96 億元**。若以此為單次損失，假設額外投入 100 萬元，須將事件發生機率降低 **0.038521 個百分點**才達損益平衡。公開資料無法估計實際降幅。另一案例中，即使全額避免罰鍰，仍無法回收假設的投入。

[**查核原始資料及成本試算 →**](research/decision/README.md) · [下載英文離線報告](runs/decision/report.html?raw=true) · [盲測回答](research/decision/experiment/replies.md)

## 重現設備審查

**週一要接入六台設備，哪些可以送交主管審核？** 週三有三台符合條件。到週五，其中兩台失去佐證，另有一台補齊資料。單看總數，會錯過這三項變化。

<picture>
  <source media="(max-width: 599px)" srcset="docs/media/decision/review-zh-small.svg">
  <img src="docs/media/decision/review-zh.svg" width="100%" alt="模擬設備審查。ProbeLog 測試未通過，TrayCount 版本不符，WaferMap 補齊證據，BinSort 仍缺隔離測試。其餘兩台結論不變。">
</picture>

**以 TrayCount 為例。** 最新復原測試對應 TC112，工廠卻打算安裝 TC113。WSE 重啟該設備的復原審查，保留隔離測試與版本完整性的結論。下一步請營運團隊提供 TC113 的測試紀錄。[查看 27 筆紀錄](research/decision/revision/ledger.json) · [重現判定](#重現設備審查)

完成設定後，執行下列指令。加上 `--trace` 可取得各項佐證及評估輸入。

~~~sh
.venv/bin/python -m wse.rollout research/decision/revision/ledger.json
~~~

[Lean 證據解析器](engine/Wse/BoardEvidence.lean) 依截止日選取當時最新紀錄，核對範圍並保留衝突。[形式證明](engine/Wse/BoardProofs.lean#L106-L115) 說明為何較晚登錄的事件不會改變先前判定。[決策評估器](engine/Wse/Semantics.lean) 執行選定規則。Python 負責資料對應、版本比較及條件式成本試算。適用性、來源品質與核准權限仍須由人確認。

[申報工作區](docs/SCOPE.md) 可匯入經驗證的 xBRL-JSON 聲明，與原始文件段落比對，匯出審閱封包及經驗證的 XBRL 報告。設備測試和合約保留原始來源。[線上範疇一範例](https://andydrewie.github.io/world-standards-engine/scope/?lang=zh-Hant) · [XBRL 格式](adapters/scope_xbrl/README.md)

**[選擇其他決策](https://andydrewie.github.io/world-standards-engine/reviews/zh-Hant.html)**，探索生產承諾、委員會提案、臺灣案例與歷史重建，包含 [2018 年停產事件](research/replay/continuity/README.md)。

[全球願景](CHARTER.md)涵蓋法規、標準、合約和內部政策。[目前範圍](COVERAGE.md)從台灣特定案例開始。網站呈現預先計算的案例，新資料在本機審查。列名企業為公開資料研究對象，尚無企業參與、採用或可歸因節省的證據。請確認[來源使用權](docs/SOURCES.md)。專案授權條款尚未選定。

[進度](STATUS.md) · [架構](ARCHITECTURE.md) · [設定與驗證](docs/REPOSITORY_SETUP.md) · [參與開發](AGENTS.md) · [Lean U.S. Law 參考](docs/media/landing/README.md) · [開發紀錄](STATUS.md#development-credit)
