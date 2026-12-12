# World Standards Engine

**今天可以承諾什麼？哪些新證據會改變決定？**

營運、法務和財務團隊可用 WSE 核對決策當時的規範與證據。輸入擬議行動、佐證和成本假設，取得一份審查摘要，列出可提送的方案、待解問題、負責人，以及預防措施在什麼條件下才划算。

[**在本機審查決策 →**](#本機執行) · [閱讀歷史回測](research/decision/README.md) · [English](README.md)

**週一要接入六台設備，哪些可以送交主管審核？** 週三有三台符合條件。到週五，其中兩台失去佐證，另有一台補齊資料。單看總數，會錯過這三項變化。

<picture>
  <source media="(max-width: 599px)" srcset="docs/media/decision/review-zh-small.svg">
  <img src="docs/media/decision/review-zh.svg" width="100%" alt="模擬設備審查。ProbeLog 測試未通過，TrayCount 版本不符，WaferMap 補齊證據，BinSort 仍缺隔離測試。其餘兩台結論不變。">
</picture>

**以 TrayCount 為例。** 最新復原測試對應 TC112，工廠卻打算安裝 TC113。WSE 重啟該設備的復原審查，保留隔離測試與版本完整性的結論。下一步請營運團隊提供 TC113 的測試紀錄。[查看 27 筆紀錄](research/decision/revision/ledger.json) · [重現判定](#重現設備審查)

## 本機執行

備妥 Python 3.12、Bash 和 [Elan](https://lean-lang.org/install/)，在專案目錄執行下列指令。

~~~sh
./scripts/review --decision
~~~

開啟[本機工作區](http://127.0.0.1:8765/decision.html)，選擇繁體中文。可以從空白案件開始，或試用虛構範例。填入行動、日期、各項審閱結果和來源。修訂後可比較版本，匯出摘要及可重現的 JSON。匯出檔未加密，請妥善保管。

| 決策 | 關鍵證據 | 等待期間的替代作法 |
| --- | --- | --- |
| 將新設備接入生產網路 | 隔離測試、實際安裝版本的完整性、復原驗證 | 獨立測試，安全時維持其他產線運作 |
| 採用外部設計資料 | 逐項確認來源與授權，獨立查核草稿歷程 | 以已核准的資料重建 |
| 採用新的試運轉期限 | 適用條件、有效核准、可行時程 | 維持原期限並驗證安全備案 |

每項流程有三項明確檢查。系統依日期選取參考版本。團隊仍須確認適用要求和證據真實性，符合條件的案件交由權責人員決定。[規則與版本](cases/decision/policy.json) · [操作說明](docs/DECISION.md)

**標準更新了嗎？** [比對 NIST 最新發布的目錄](docs/DECISION.md#has-the-equipment-standard-changed)，查出可能受影響的設備審查項目。v1.5.0 與 v1.6.0 版的檔案有變動，但本案對應的三段條文內容一致。

## 如果提早發現，是否值得投入？

我們分別重建生產中斷、設計資料使用及工程期限三個案例。四名獨立 AI 審閱者只取得事前公開資料，案件名稱已隱去。各組都暫緩承諾。依事先訂定的標準，獨立 AI 評閱者給僅用公開資料組 **27/30**，加入 WSE 檢查的組別 **30/30**。差異在判斷理由與後續查核行動。上方六台設備測試則雙方均為 **18/18**。

設備案例的事後公告指出，連線前漏了隔離程序。該事件列入營業成本的損失約 **新臺幣 25.96 億元**。若以此為單次損失，假設額外投入 100 萬元，須將事件發生機率降低 **0.038521 個百分點**才達損益平衡。公開資料無法估計實際降幅。另一案例中，即使全額避免罰鍰，仍無法回收假設的投入。

[**查核原始資料及成本試算 →**](research/decision/README.md) · [下載英文離線報告](runs/decision/report.html?raw=true) · [盲測回答](research/decision/experiment/replies.md)

## 重現設備審查

完成設定後，執行下列指令。加上 `--trace` 可取得各項佐證及評估輸入。

~~~sh
.venv/bin/python -m wse.rollout research/decision/revision/ledger.json
~~~

[Lean 證據解析器](engine/Wse/BoardEvidence.lean) 依截止日選取當時最新紀錄，核對範圍並保留衝突。[形式證明](engine/Wse/BoardProofs.lean#L106-L115) 說明為何較晚登錄的事件不會改變先前判定。[決策評估器](engine/Wse/Semantics.lean) 執行選定規則。Python 負責資料對應、版本比較及條件式成本試算。適用性、來源品質與核准權限仍須由人確認。

[申報工作區](docs/SCOPE.md) 可匯入經驗證的 xBRL-JSON 聲明，與原始文件段落比對，匯出審閱封包及經驗證的 XBRL 報告。設備測試和合約保留原始來源。[線上範疇一範例](https://andydrewie.github.io/world-standards-engine/) · [XBRL 格式](adapters/scope_xbrl/README.md)

## 探索其他決策

- [準備生產承諾](https://andydrewie.github.io/world-standards-engine/prepare/)，核對人力、客戶同意、資金和供水。
- [審閱委員會提案](https://andydrewie.github.io/world-standards-engine/board/)或[瀏覽台灣案例](https://andydrewie.github.io/world-standards-engine/portfolio/)。
- [測試用電成長](https://andydrewie.github.io/world-standards-engine/replay/#power)與不同排放係數的影響。
- [重建 2018 年停產後的交貨決策](research/replay/continuity/README.md)或[重現其他歷史案例](docs/REPLAY.md)。

[全球願景](CHARTER.md)涵蓋法規、標準、合約和內部政策。[目前範圍](COVERAGE.md)從台灣特定案例開始。網站呈現預先計算的案例，新資料在本機審查。列名企業為公開資料研究對象，尚無企業參與、採用或可歸因節省的證據。請確認[來源使用權](docs/SOURCES.md)。專案授權條款尚未選定。

[進度](STATUS.md) · [架構](ARCHITECTURE.md) · [設定與驗證](docs/REPOSITORY_SETUP.md) · [參與開發](AGENTS.md) · [Lean U.S. Law 參考](docs/media/landing/README.md) · [開發紀錄](STATUS.md#development-credit)
