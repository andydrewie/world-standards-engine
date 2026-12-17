# WSE 圖解導覽

[English](README.md) · [開啟互動圖解](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html) · [圖解編輯方式](EDITING.md)

[**商務研究版**](commerce/README.zh-Hant.md) · 追查半導體訂單中的交易角色、融資與佐證。

先看**誰來做決定**，再從案例了解 WSE 能查核什麼。最後一組探討機構如何從歷次決策中學習。

[決策架構](#architecture) · [兩套限額](#mandates) · [四個面向](#philosophy) · [組織記憶](#memory)

**已實作** · [誰來做決定？](#architecture) · [接手者會收到什麼？](#review) · [何時必須暫緩付款？](#treasury) · [哪些要求會往上游傳遞？](#materials) · [同一份訂單，三種買方回覆](#replies) · [通過項目多，還能被擋下嗎？](#brief) · [查證意見涵蓋這個廠區嗎？](#assurance) · [哪些判定改變了？](#tools)

**實驗模型** · [事實相同，限額不同](#mandates) · [一支手機能追溯多遠？](#supply) · [投標值得多付這筆錢嗎？](#bid) · [每個交期都能承諾嗎？](#delivery) · [用電與排放同步嗎？](#electricity)

**研究假說** · [WSE 想研究什麼？](#philosophy) · [WSE 可以在哪裡協助決策？](#stack) · [一份報告，三個問題](#reuse) · [接手的人應該知道什麼？](#memory)

<a name="architecture"></a>

## 01 · 誰來做決定？

**已實作** · 人或代理程式提出行動方案。WSE 依提供的規則與佐證進行查核。只有權責人員能核准，執行另由其他系統負責。

<picture>
  <source media="(max-width: 760px)" srcset="architecture-zh-small.svg">
  <img width="100%" src="architecture-zh.svg" alt="人或代理程式提出行動方案。WSE 依提供的規則與佐證進行查核。只有權責人員能核准，執行另由其他系統負責。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#architecture) · [Mermaid](architecture-zh.mmd) · [直式 SVG](architecture-zh-small.svg) · [橫式 SVG](architecture-zh.svg) · [依據與限制](../../ARCHITECTURE.md)

<a name="review"></a>

## 02 · 接手者會收到什麼？

**已實作** · 同一份評估同時產出摘要與結構化結果。事實有變時，保留原紀錄並另行送審。

<picture>
  <source media="(max-width: 760px)" srcset="../media/decision-flow/review-zh-small-print.svg">
  <img width="100%" src="../media/decision-flow/review-zh-print.svg" alt="同一份評估同時產出摘要與結構化結果。事實有變時，保留原紀錄並另行送審。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#review) · [Mermaid](../media/decision-flow/review-zh.mmd) · [直式 SVG](../media/decision-flow/review-zh-small-print.svg) · [橫式 SVG](../media/decision-flow/review-zh-print.svg) · [依據與限制](../ROUTE.md)

<a name="treasury"></a>

## 03 · 何時必須暫緩付款？

**已實作** · 這筆模擬預付款超過買方上限一萬美元。日後即使需要重審，當時的暫緩原因仍會保留。

<picture>
  <source media="(max-width: 760px)" srcset="../media/treasury-flow/review-zh-small-print.svg">
  <img width="100%" src="../media/treasury-flow/review-zh-print.svg" alt="這筆模擬預付款超過買方上限一萬美元。日後即使需要重審，當時的暫緩原因仍會保留。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#treasury) · [Mermaid](../media/treasury-flow/review-zh.mmd) · [直式 SVG](../media/treasury-flow/review-zh-small-print.svg) · [橫式 SVG](../media/treasury-flow/review-zh-print.svg) · [依據與限制](../TREASURY.md)

<a name="materials"></a>

## 04 · 哪些要求會往上游傳遞？

**已實作** · 貨物流向下游，買方的合約要求可能往上游傳遞。即使通過工廠測試，仍要另查買方是否同意換料。

<picture>
  <source media="(max-width: 760px)" srcset="../media/decision-path/flow-zh-small-print.svg">
  <img width="100%" src="../media/decision-path/flow-zh-print.svg" alt="貨物流向下游，買方的合約要求可能往上游傳遞。即使通過工廠測試，仍要另查買方是否同意換料。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#materials) · [Mermaid](sources/materials-zh.mmd) · [直式 SVG](../media/decision-path/flow-zh-small-print.svg) · [橫式 SVG](../media/decision-path/flow-zh-print.svg) · [依據與限制](../CHAIN.md)

<a name="replies"></a>

## 05 · 同一份訂單，三種買方回覆

**已實作** · 原核准、明確拒絕與書面同意會導向不同處置。即使有書面同意，仍須交由權責人員審查。

<picture>
  <source media="(max-width: 760px)" srcset="../media/decision-io/flow-zh-small-print.svg">
  <img width="100%" src="../media/decision-io/flow-zh-print.svg" alt="原核准、明確拒絕與書面同意會導向不同處置。即使有書面同意，仍須交由權責人員審查。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#replies) · [Mermaid](sources/replies-zh.mmd) · [直式 SVG](../media/decision-io/flow-zh-small-print.svg) · [橫式 SVG](../media/decision-io/flow-zh-print.svg) · [依據與限制](../DECISION-RECORD.md)

<a name="brief"></a>

## 06 · 通過項目多，還能被擋下嗎？

**已實作** · 十五項查核有佐證，仍可能漏掉決定性問題。更改訂單前，先取得針對這次替代材料的同意。

<picture>
  <source media="(max-width: 760px)" srcset="../media/executive/summary-zh-small.svg">
  <img width="100%" src="../media/executive/summary-zh.svg" alt="十五項查核有佐證，仍可能漏掉決定性問題。更改訂單前，先取得針對這次替代材料的同意。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#brief) · [Mermaid](sources/brief-zh.mmd) · [直式 SVG](../media/executive/summary-zh-small.svg) · [橫式 SVG](../media/executive/summary-zh.svg) · [依據與限制](../EXECUTIVE.md)

<a name="assurance"></a>

## 07 · 查證意見涵蓋這個廠區嗎？

**已實作** · 用假設的變動測試公開排放查證意見。即使廠區與期間相符，使用者能否據此判斷仍須另查。

<picture>
  <source media="(max-width: 760px)" srcset="../media/scope/decision-zh-small.svg">
  <img width="100%" src="../media/scope/decision-zh.svg" alt="用假設的變動測試公開排放查證意見。即使廠區與期間相符，使用者能否據此判斷仍須另查。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#assurance) · [Mermaid](sources/assurance-zh.mmd) · [直式 SVG](../media/scope/decision-zh-small.svg) · [橫式 SVG](../media/scope/decision-zh.svg) · [依據與限制](../SCOPE.md)

<a name="tools"></a>

## 08 · 哪些判定改變了？

**已實作** · 新佐證讓六項設備示例中的四項判定改變。其他軟體版本的測試通過，仍無法證明目前版本符合要求。

<picture>
  <source media="(max-width: 760px)" srcset="../media/decision/review-zh-small.svg">
  <img width="100%" src="../media/decision/review-zh.svg" alt="新佐證讓六項設備示例中的四項判定改變。其他軟體版本的測試通過，仍無法證明目前版本符合要求。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#tools) · [Mermaid](sources/tools-zh.mmd) · [直式 SVG](../media/decision/review-zh-small.svg) · [橫式 SVG](../media/decision/review-zh.svg) · [依據與限制](../DECISION.md)

<a name="mandates"></a>

## 09 · 事實相同，限額不同

**實驗模型** · 兩套董事會限額讓六份模擬檔案的判斷依據都改變，其中四份的下一步也不同。這項測試無法決定哪套限額更好。

<picture>
  <source media="(max-width: 760px)" srcset="mandates-zh-small.svg">
  <img width="100%" src="mandates-zh.svg" alt="兩套董事會限額讓六份模擬檔案的判斷依據都改變，其中四份的下一步也不同。這項測試無法決定哪套限額更好。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#mandates) · [Mermaid](mandates-zh.mmd) · [直式 SVG](mandates-zh-small.svg) · [橫式 SVG](mandates-zh.svg) · [依據與限制](../../research/treasury/mandates/README.md)

<a name="supply"></a>

## 10 · 一支手機能追溯多遠？

**實驗模型** · 從開採到回收，每次移轉都要核對來源與保管紀錄。這條供應鏈僅供說明，未指涉特定供應商。

<picture>
  <source media="(max-width: 760px)" srcset="../media/chain/route-zh-small-print.svg">
  <img width="100%" src="../media/chain/route-zh-print.svg" alt="從開採到回收，每次移轉都要核對來源與保管紀錄。這條供應鏈僅供說明，未指涉特定供應商。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#supply) · [Mermaid](sources/supply-zh.mmd) · [直式 SVG](../media/chain/route-zh-small-print.svg) · [橫式 SVG](../media/chain/route-zh-print.svg) · [依據與限制](../CHAIN.md)

<a name="bid"></a>

## 11 · 投標值得多付這筆錢嗎？

**實驗模型** · 分開看電力佐證缺口與補足缺口的成本。損益兩平點說明哪些條件必須改變，投標才划算。

<picture>
  <source media="(max-width: 760px)" srcset="../media/decision/bid-zh-small.svg">
  <img width="100%" src="../media/decision/bid-zh.svg" alt="分開看電力佐證缺口與補足缺口的成本。損益兩平點說明哪些條件必須改變，投標才划算。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#bid) · [Mermaid](sources/bid-zh.mmd) · [直式 SVG](../media/decision/bid-zh-small.svg) · [橫式 SVG](../media/decision/bid-zh.svg) · [依據與限制](../DECISION.md)

<a name="delivery"></a>

## 12 · 每個交期都能承諾嗎？

**實驗模型** · 依二〇一八年的公開時間軸，不同日期能支持的行動也不同。圖中的行動為模擬提案，並非公司實際決策。

<picture>
  <source media="(max-width: 760px)" srcset="../media/landing/decision-zh-small.svg">
  <img width="100%" src="../media/landing/decision-zh.svg" alt="依二〇一八年的公開時間軸，不同日期能支持的行動也不同。圖中的行動為模擬提案，並非公司實際決策。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#delivery) · [Mermaid](sources/delivery-zh.mmd) · [直式 SVG](../media/landing/decision-zh-small.svg) · [橫式 SVG](../media/landing/decision-zh.svg) · [依據與限制](../media/landing/README.md)

<a name="electricity"></a>

## 13 · 用電與排放同步嗎？

**實驗模型** · 在各自的報導邊界內比較變化。用電與市場基礎法的範疇二排放可能反向變動，單憑圖表無法判定原因。

<picture>
  <source media="(max-width: 760px)" srcset="../media/landing/electricity-zh-small.svg">
  <img width="100%" src="../media/landing/electricity-zh.svg" alt="在各自的報導邊界內比較變化。用電與市場基礎法的範疇二排放可能反向變動，單憑圖表無法判定原因。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#electricity) · [Mermaid](sources/electricity-zh.mmd) · [直式 SVG](../media/landing/electricity-zh-small.svg) · [橫式 SVG](../media/landing/electricity-zh.svg) · [依據與限制](../media/landing/README.md)

<a name="philosophy"></a>

## 14 · WSE 想研究什麼？

**研究假說** · 由下往上讀，從研究、引擎、開放協定走向實務應用，再沿箭頭回到研究。即使應用失敗，也可能揭示值得研究的問題。

<picture>
  <source media="(max-width: 760px)" srcset="philosophy-zh-small.svg">
  <img width="100%" src="philosophy-zh.svg" alt="由下往上讀，從研究、引擎、開放協定走向實務應用，再沿箭頭回到研究。即使應用失敗，也可能揭示值得研究的問題。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#philosophy) · [Mermaid](philosophy-zh.mmd) · [直式 SVG](philosophy-zh-small.svg) · [橫式 SVG](philosophy-zh.svg) · [依據與限制](../JUDGMENT.md)

<a name="stack"></a>

## 15 · WSE 可以在哪裡協助決策？

**研究假說** · 不同系統能否交換同一份請求與判定？目前預付款重現仍需相符的評估程式版本。跨系統互通尚待驗證。

<picture>
  <source media="(max-width: 760px)" srcset="stack-zh-small.svg">
  <img width="100%" src="stack-zh.svg" alt="不同系統能否交換同一份請求與判定？目前預付款重現仍需相符的評估程式版本。跨系統互通尚待驗證。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#stack) · [Mermaid](stack-zh.mmd) · [直式 SVG](stack-zh-small.svg) · [橫式 SVG](stack-zh.svg) · [依據與限制](../DECISION-ROUTING.md)

<a name="reuse"></a>

## 16 · 一份報告，三個問題

**研究假說** · 工廠看批次，買方看版本，稽核人員看期間。即使獲准共用佐證，三方仍須各自判斷。

<picture>
  <source media="(max-width: 760px)" srcset="../media/decision-flow/report-zh-small-print.svg">
  <img width="100%" src="../media/decision-flow/report-zh-print.svg" alt="工廠看批次，買方看版本，稽核人員看期間。即使獲准共用佐證，三方仍須各自判斷。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#reuse) · [Mermaid](../media/decision-flow/report-zh.mmd) · [直式 SVG](../media/decision-flow/report-zh-small-print.svg) · [橫式 SVG](../media/decision-flow/report-zh-print.svg) · [依據與限制](../DECISION-ROUTING.md)

<a name="memory"></a>

## 17 · 接手的人應該知道什麼？

**研究假說** · 保留結果揭曉前的佐證與假設。比較預測與實際結果，再記下接手者應重新思考的問題。

<picture>
  <source media="(max-width: 760px)" srcset="memory-zh-small.svg">
  <img width="100%" src="memory-zh.svg" alt="保留結果揭曉前的佐證與假設。比較預測與實際結果，再記下接手者應重新思考的問題。">
</picture>

[線上檢視](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#memory) · [Mermaid](memory-zh.mmd) · [直式 SVG](memory-zh-small.svg) · [橫式 SVG](memory-zh.svg) · [依據與限制](../JUDGMENT.md)

早期研究 · [原始記憶模型](../media/decision-flow/history.mmd)與[向量圖](../media/decision-flow/history-print.svg)。
