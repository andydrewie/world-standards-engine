# World Standards Engine

在投入資金與人力前，先依據法規、標準、合約與內部政策檢視提案。比較各種方案，看看證據改變時，哪些決定需要重新審議。

[**回到決策當天 →**](https://andydrewie.github.io/world-standards-engine/replay/?lang=zh-Hant) &nbsp; · &nbsp; [本機執行](#本機執行) &nbsp; · &nbsp; [English](README.md)

<a href="https://andydrewie.github.io/world-standards-engine/replay/?lang=zh-Hant">
  <picture>
    <source media="(max-width: 700px)" srcset="docs/media/landing/decision-zh-small.svg">
    <img src="docs/media/landing/decision-zh.svg" width="100%" alt="台積電交期演練。7 月 19 日已有依據要求逐批查核，8 月 5 日可擬定暫估區間。到了 8 月 6 日，逐單承諾交期仍須審查。">
  </picture>
</a>

**2018 年 8 月 5 日**，台積電公告，約八成受影響機台已復原。假設客戶要求確認交期，你能承諾什麼？

你可以先擬一份初步說明。若要承諾交期，仍須逐單核對批次、經驗證可用的產能與客戶條款。進入[決策回放](https://andydrewie.github.io/world-standards-engine/replay/?lang=zh-Hant)，選擇「**下一期**」。即使營收預估好轉，交期仍待確認。

## 查核判定依據

本專案受 [Lean U.S. Law](https://github.com/lexifina/lean-us-law) 啟發，讓讀者能從原始資料逐步核對判定結果。

1. **來源**　台積電在 [8 月 5 日公告](https://www.sec.gov/Archives/edgar/data/1046179/000119312518238914/d590392d6k.htm)說明機台復原情形及與客戶協調交期的進度。[8 月 6 日公告](https://www.sec.gov/Archives/edgar/data/1046179/000119312518238975/d588173d6k.htm)將當季營收影響預估從約 3% 修正為最多 2%。
2. **解讀**　[審查模型](cases/replay/tsmc-recovery.json#L28-L71)列出全面確認交期前須核對的三項條件。這是研究假設。台積電實際的內部決策流程仍未知。
3. **結果**　比對 [8 月 5 日紀錄](https://andydrewie.github.io/world-standards-engine/replay/tsmc-recovery-2018-08-05.json)與 [8 月 6 日紀錄](https://andydrewie.github.io/world-standards-engine/replay/tsmc-recovery-2018-08-06.json)。預估值已更新，全面確認交期的方案 `commit` 仍為 `review-required`，須再審查。
4. **證明**　[Lean 證明](engine/Wse/BoardProofs.lean#L106-L115)新增[截止日](engine/Wse/BoardTargets.lean#L34-L38)之後才記錄的觀察資料，不會改變該組證據在當時的判定。[另一項測試](tests/replay/history.py)移除後續資料，重新執行全部 38 份已發布的歷史評估。工廠能否如期交貨，仍須由營運團隊確認。

[來源紀錄](research/replay/continuity/sources.json) · [預先固定的測試案例](tests/replay/challenges.md) · [失敗紀錄與修正](tests/replay/review.md)

**事前預防值得投入多少？** 以上述事件後來認列的費用[試算損益兩平點](https://andydrewie.github.io/world-standards-engine/replay/?lang=zh-Hant#cost)。實際可避免的損失比例仍未知。

## 探索其他決策

**用電增加，排放總量也能下降嗎？** 聯電母公司用電增加，市場基準法計算的範疇二排放量卻下降。台積電每 12 吋晶圓光罩層的範疇二排放強度下降，市場基準法的排放總量則上升。[試算用電成長 →](https://andydrewie.github.io/world-standards-engine/replay/?lang=zh-Hant#power)

<a href="https://andydrewie.github.io/world-standards-engine/replay/?lang=zh-Hant#power">
  <picture>
    <source media="(max-width: 700px)" srcset="docs/media/landing/electricity-zh-small.svg">
    <img src="docs/media/landing/electricity-zh.svg" width="100%" alt="2024 至 2025 會計年度。聯電母公司用電增加 7.32%，市場基準範疇二排放減少 4.03%。台積電用電約增 12.60%，市場基準範疇二排放增加 1.58%。">
  </picture>
</a>

請在各自的報導邊界內比較年度變化。這些數據無法單獨證明某一份購電合約的成效。[聯電資料](research/replay/value/README.md) · [台積電資料](research/replay/power/README.md) · [下載八筆聯電 XBRL 事實](https://andydrewie.github.io/world-standards-engine/replay/umc-parent-xbrl.zip) · [WSE 轉換方式](research/replay/xbrl/README.md)

- **[準備投產提案](https://andydrewie.github.io/world-standards-engine/prepare/?lang=zh-Hant)**　檢查排班、回收水系統測試與客戶同意。撤回模擬的環評展延佐證後，一項判定須重審，另 71 項維持不變。[董事會議摘要](runs/commitment/meeting-zh.txt)
- **[進入決策室](https://andydrewie.github.io/world-standards-engine/board/?lang=zh-Hant#labor)**　檢視排班、環評期限、委外、銀行限額或技術授權。[五個決策模型](docs/BOARD.md#本機操作)
- **[探索臺灣 20 家發行人](https://andydrewie.github.io/world-standards-engine/#2330-tool-review)**　切換至「繁體中文」體驗 40 個決策案例，或核對 [25 筆股利分派紀錄](https://andydrewie.github.io/world-standards-engine/replay/?lang=zh-Hant#dividends)。[涵蓋範圍](COVERAGE.md)

## 本機執行

安裝 Python 3.12 與 [Elan](https://lean-lang.org/install/)，在專案根目錄重現開頭的交期判定。JSON 結果列出截至當日可用的證據、模型條件與 Lean 執行結果。

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
lake build Wse wse-eval wse-evidence
python -m wse.retrospective at tsmc-recovery 2018-08-05
~~~

將日期改為 `2018-08-06`，比對 `claims.estimate.currentIds`。公開網站提供預先計算的評估。要評估新提案，請以模擬資料[啟動本機評估程式](docs/PREPARE.md#操作重點)。

[完整驗證](docs/REPOSITORY_SETUP.md#processor-and-test-modes) · [重現六個歷史案例](docs/REPLAY.md#操作重點) · [盲測流程](research/replay/trial/README.md)

## 範圍與限制

[全球章程](CHARTER.md)涵蓋 17 個領域的法規、標準、合約與內部政策。實作案例從臺灣起步，[各司法管轄區的涵蓋程度](COVERAGE.md#network-context)不同。[臺灣認可版本查核 T4](cases/taiwan/law/edition-verification-requirements.json)僅部分完成。

這是研究軟體。案例中的公司是研究對象，尚無證據顯示公司參與、授權執行或因使用 WSE 而節省成本。實際採用前須確認適用版本、[來源使用權](docs/SOURCES.md)、內部證據及專業解讀。專案整體的程式碼授權條款尚未決定。

[系統架構](ARCHITECTURE.md) · [進度](STATUS.md) · [貢獻指南](AGENTS.md) · [首頁設計研究](docs/media/landing/README.md)
