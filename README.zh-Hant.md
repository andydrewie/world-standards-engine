# World Standards Engine

**查證意見書能支持申報的範疇一排放量嗎？** 報導與確信團隊可在本機比對排放聲明及 PDF 原文或摘錄，匯出附有出處、證據缺口與後續行動的審查摘要。

[**開啟線上範例 →**](https://andydrewie.github.io/world-standards-engine/?lang=zh-Hant) · [在本機審查自己的文件](#本機執行) · [English](README.md)

**噸數相同，場址卻差了一處。** DNV 的意見書涵蓋附錄 A 所列場址。若申報範圍多一處廠區，請補齊該廠區的佐證，或更正申報範圍。即使技術條件吻合，仍須確認信賴權限。

<picture>
  <source media="(max-width: 599px)" srcset="docs/media/scope/decision-zh-small.svg">
  <img src="docs/media/scope/decision-zh.svg" width="100%" alt="DNV 意見書載明台積電 2025 年範疇一排放量為 2,196,516 公噸 CO₂e。假設新增一處場址，母體即不符。更正為附錄 A 後技術條件吻合，模擬撤回則失去支持。信賴權限仍待釐清。">
</picture>

線上範例使用預先評估的公開資料，無法上傳文件。選擇「**改為附錄 A**」，只有母體的判定改變。第二份文件仍排除溫室氣體直接查證。選擇「**撤回意見**」可模擬第一份文件失去效力，前兩版仍可查閱。

[下載離線版](runs/scope/review.zip?raw=true)後解壓縮，開啟 `index.html` 並切換至繁體中文。

**在承諾投入前，先檢驗決策。** 依據法規、標準、合約與內部政策，比較供應商、投產計畫及投資方案。佐證一旦改變，就能看出哪些判定需要重審。

[20 家企業的 40 個決策案例](runs/tw20/README.md) · [Lean 4](engine/Wse/Semantics.lean) · [XBRL](adapters/scope_xbrl/README.md) · [Codex 與 GPT-6.3 Astra](STATUS.md#development-credit)

## 本機執行

請備妥 Python 3.12、Bash 與 [Elan](https://lean-lang.org/install/)，在此版本的專案根目錄執行下列指令，從空白案件開始。

~~~sh
./scripts/review
~~~

開啟[本機工作區](http://127.0.0.1:8765/?lang=zh-Hant)。輸入完整聲明或匯入 [WSE xBRL-JSON](adapters/scope_xbrl/example.json)。加入有權處理的文件，對照原文逐欄審查，說明法人及場址的對應依據。可匯出摘要、能重播的 JSON 與通過驗證的 XBRL。**請另存備份。** 瀏覽器儲存空間未加密，資料包內含文件文字。

[新案操作指南](docs/SCOPE.md#本機審查) · [初次摘要](runs/scope/sample/training-1-zh-Hant.txt) · [撤回後摘要](runs/scope/sample/training-2-zh-Hant.txt) · [安裝與測試](docs/REPOSITORY_SETUP.md#processor-and-test-modes)

## 查核判定依據

本例評估基準日為 **2026 年 12 月 12 日（UTC）**。本例以 [DNV 於 2026 年 10 月 1 日出具的意見書](https://esg.tsmc.com/file/public/ISO14064_TSMC_2025%281%29.pdf)所載 **2025 年度**範疇一排放聲明及合理確信程度為目標。新增場址與撤回均屬模擬。[來源研究](cases/investigations/assurance-ethics-tw-evidence-fit/README.md)說明直接查證與永續報告書確信各涵蓋哪些內容。

- [研究政策](research/scope/interface.md)逐份文件比對十一項條件，包括 ISO 14064-1:2018 盤查準則與 ISO 14064-3:2019 查證程序。技術吻合後，仍須請委任負責人確認預定用途的信賴權限。
- [Lean](engine/Wse/Targets.lean) 證明必要條件未知時，規則不會判為滿足。[Python](wse/scope.py) 處理審查對應、精確數量及歷史重播。[Arelle](adapters/scope_xbrl/README.md) 驗證 WSE 的 XBRL 交換資料。文件真偽、實際排放量、法規資格與完整 ISO 符合性仍須另外查證。
- [獨立機器審查](research/scope/transfer/README.md)在事先保留的意見書中發現盤查準則不符，十二個欄位需人工對應。[比較結果](research/scope/effort/README.md)顯示，試算表、附引文的模型審查及 WSE 都找出相同的五項警示。尚未量測人員工時。

[版本紀錄與測試](runs/scope/README.md) · [審閱 PR #8](https://github.com/andydrewie/world-standards-engine/pull/8) · [公開檔案清單](https://andydrewie.github.io/world-standards-engine/site-manifest.json)

## 佐證改變後，哪些判定仍然成立？

- **還能如期投產嗎？** 在[模擬投產案](runs/commitment/meeting-zh.txt)中，撤回一項環境承諾期限的佐證後，原先首選的方案需要重審。三個方案合計[只有一項判定改變，其餘 71 項維持不變](tests/commitment/test_packet.py#L28-L36)。
- **新增企業時需要改寫引擎嗎？** 介面固定後，[另一個 Codex 代理](research/tw20/transfer-author.md)只靠新增資料，就為另外五家企業建立十個假設決策案例。[重播原來的 90 次評估](operations/portfolio_replay.py#L79-L106)，結果完全一致。
- **評估有用到事後才知道的資訊嗎？** 移除每個決策日當時無法取得的觀察資料後，六個歷史案例的 [38 次評估](tests/replay/history.py#L21-L36)結果均維持不變。

[開發紀錄](STATUS.md#development-credit) · 依專案負責人 [@andydrewie](https://github.com/andydrewie) 說明，開發時在 Codex 使用 GPT-6.3 Astra。Lean 執行規則，XBRL 傳遞結構化商業資料。決策責任仍由人員承擔。

## 歷史案例 · 能否承諾交期？

**2018 年 8 月 5 日**，台積電公告，約八成受影響機台已復原。假設客戶要求確認交期，你能承諾什麼？

你可以先擬一份初步說明。若要承諾交期，仍須逐單核對批次、經驗證可用的產能與客戶條款。進入[決策回放](https://andydrewie.github.io/world-standards-engine/replay/?lang=zh-Hant)，選擇「**下一期**」。即使營收預估好轉，交期仍待確認。

### 從公告到證明

本專案受 [Lean U.S. Law](https://github.com/lexifina/lean-us-law) 啟發，讓讀者能從原始資料逐步核對判定結果。

1. **來源**　台積電在 [8 月 5 日公告](https://www.sec.gov/Archives/edgar/data/1046179/000119312518238914/d590392d6k.htm)說明機台復原情形及與客戶協調交期的進度。[8 月 6 日公告](https://www.sec.gov/Archives/edgar/data/1046179/000119312518238975/d588173d6k.htm)將當季營收影響預估從約 3% 修正為最多 2%。
2. **解讀**　[審查模型](cases/replay/tsmc-recovery.json#L28-L71)列出全面確認交期前須核對的三項條件。這是研究假設。台積電實際的內部決策流程仍未知。
3. **結果**　比對 [8 月 5 日紀錄](https://andydrewie.github.io/world-standards-engine/replay/tsmc-recovery-2018-08-05.json)與 [8 月 6 日紀錄](https://andydrewie.github.io/world-standards-engine/replay/tsmc-recovery-2018-08-06.json)。預估值已更新，全面確認交期的方案 `commit` 仍為 `review-required`，須再審查。
4. **證明**　[Lean 證明](engine/Wse/BoardProofs.lean#L106-L115)新增[截止日](engine/Wse/BoardTargets.lean#L34-L38)之後才記錄的觀察資料，不會改變該組證據在當時的判定。[另一項測試](tests/replay/history.py)移除後續資料，重新執行全部 38 份已發布的歷史評估。工廠能否如期交貨，仍須由營運團隊確認。

[來源紀錄](research/replay/continuity/sources.json) · [預先固定的測試案例](tests/replay/challenges.md) · [失敗紀錄與修正](tests/replay/review.md)

**事前預防值得投入多少？** 以上述事件後來認列的費用[試算損益兩平點](https://andydrewie.github.io/world-standards-engine/replay/?lang=zh-Hant#cost)。實際可避免的損失比例仍未知。

## 探索其他決策

**用電增加，排放總量也能下降嗎？** 聯電母公司用電增加，市場基準法計算的範疇二排放量卻下降。台積電每 12 吋晶圓光罩層的範疇二排放強度下降，市場基準法的排放總量則上升。[試算用電成長 →](https://andydrewie.github.io/world-standards-engine/replay/?lang=zh-Hant#power)

<p>
<a href="https://andydrewie.github.io/world-standards-engine/replay/?lang=zh-Hant#power">
  <picture>
    <source media="(max-width: 700px)" srcset="docs/media/landing/electricity-zh-small.svg">
    <img src="docs/media/landing/electricity-zh.svg" width="100%" alt="2024 至 2025 會計年度。聯電母公司用電增加 7.32%，市場基準範疇二排放減少 4.03%。台積電用電約增 12.60%，市場基準範疇二排放增加 1.58%。">
  </picture>
</a>
</p>

請在各自的報導邊界內比較年度變化。這些數據無法單獨證明某一份購電合約的成效。[聯電資料](research/replay/value/README.md) · [台積電資料](research/replay/power/README.md) · [下載 WSE 轉換的聯電 XBRL 資料](https://andydrewie.github.io/world-standards-engine/replay/umc-parent-xbrl.zip) · [WSE 轉換方式](research/replay/xbrl/README.md)

- **[準備投產提案](https://andydrewie.github.io/world-standards-engine/prepare/?lang=zh-Hant)**　檢查排班、回收水系統測試與客戶同意。撤回模擬的環評展延佐證後，一項判定須重審，另 71 項維持不變。[董事會議摘要](runs/commitment/meeting-zh.txt)
- **[進入決策室](https://andydrewie.github.io/world-standards-engine/board/?lang=zh-Hant#labor)**　檢視排班、環評期限、委外、銀行限額或技術授權。[五個決策模型](docs/BOARD.md#本機操作)
- **[探索臺灣 20 家發行人](https://andydrewie.github.io/world-standards-engine/portfolio/?lang=zh-Hant#2330-tool-review)**　體驗 40 個決策案例，或核對 [25 筆股利分派紀錄](https://andydrewie.github.io/world-standards-engine/replay/?lang=zh-Hant#dividends)。[涵蓋範圍](COVERAGE.md)

[重現六個歷史案例](docs/REPLAY.md)

## 範圍與限制

[全球章程](CHARTER.md)涵蓋 17 個領域的法規、標準、合約與內部政策。實作案例從臺灣起步，[各司法管轄區的涵蓋程度](COVERAGE.md#network-context)不同。[臺灣認可版本查核 T4](cases/taiwan/law/edition-verification-requirements.json)僅部分完成。

這是研究軟體。列名企業僅供研究參考，並未表明客戶關係或背書。尚無證據顯示企業採用 WSE 或因此提升效率、節省成本。實際採用前須確認適用版本、[來源使用權](docs/SOURCES.md)、內部證據及專業解讀。專案整體的程式碼授權條款尚未決定。

[系統架構](ARCHITECTURE.md) · [進度](STATUS.md) · [貢獻指南](AGENTS.md) · [首頁設計研究](docs/media/landing/README.md)
