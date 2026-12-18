# 從口述提案到決策審查

[English](README.md) · [通用流程](#通用流程) · [現有的預付款審查](../TREASURY-FLOW.md#繁體中文)

**設計構想。** 假設你出示文件或螢幕錄影，說「這筆款項改付給供應商的關係企業」。Astra 會先擬出提案並標示各項資料的來源，等你核對後再交給 WSE 審查。[現有的預付款審查工具](../TREASURY.md)從結構化資料開始，目前尚未串接 Astra，也無法接收語音或螢幕錄影。

<picture>
  <source media="(max-width: 760px)" srcset="zh-phone.svg">
  <img width="100%" src="zh.svg" alt="Astra 擬出改付關係企業 4 萬美元的提案，經人員核對後交由 WSE 審查。預付款總額剛好達到上限。財務須核對帳戶，法務須查明代收權限。付款仍須由獲授權人員另行核准。">
</picture>

[手機版](zh-phone.svg) · [桌面版](zh.svg) · [Mermaid 原始檔](zh.mmd)

## 核對提案，能確認什麼？

**你確認的是提案內容。** 假如畫面顯示 4 萬美元，口述卻是 1 萬 4 千美元，介面應同時列出兩個來源，保留草稿，等你釐清差異再送審。

**收款人能否代收，仍須另查。** 在[模擬案例](https://andydrewie.github.io/world-standards-engine/treasury/zh-Hant.html#cap/summary)中，尚未結清的 6 萬美元加上這次預付的 4 萬美元，剛好達到買方的 10 萬美元上限。下一步是補查佐證（`seek-evidence`）。先前的回電只核對了賣方的帳戶。財務須透過獨立管道核對新帳戶，法務須確認付給關係企業後能否清償貨款。這只是[待查事項](../TREASURY-PARTY.md)中的兩項。

**只改一個條件。** 預付款多 1 美分就會超限，必須暫緩提案（`hold-proposal`）。金額調回來後，超額問題就解除了，代收權限仍待查證。

## 通用流程

提案輸入的構想到你確認內容為止。[現行審查流程](../TREASURY-FLOW.md#繁體中文)會列出當時的判斷和現在該做的事。條件有變時，保留原有結果，再將新提案送審。只有符合人工審查條件（`human-review`）的提案，才交由獲授權的人員另行決定。

```mermaid
flowchart TB
    accTitle: 從口述提案到結構化審查
    accDescr: 設計構想。Astra 擬出提案並標示來源。人員先釐清重要差異，再將確認過的內容交給 WSE 審查。若條件改變，需重新核對。只有符合送審條件的案件才交由獲授權人員另行決定。
    subgraph intake["提案輸入構想"]
        proposal["出示文件或螢幕錄影<br/>口述想變更的事項"]
        draft["Astra 擬出提案<br/>標示出處與待釐清之處"]
        confirm{"你能逐項確認<br/>重要內容嗎？"}
        clarify["釐清差異<br/>未釐清前保留草稿"]
        proposal --> draft --> confirm
        confirm -->|否| clarify
        clarify -. 修正草稿 .-> confirm
    end
    inputs["組織目標與限額<br/>適用規定與合約<br/>有日期的佐證與風險金額"]
    wse["WSE 審查結構化資料"]
    review["摘要與 JSON<br/>當時的判斷、目前的下一步與負責人"]
    revisit["找出哪些條件會改變結果<br/>比較替代方案或補充佐證"]
    decision["在 WSE 之外<br/>由獲授權人員另行決定"]
    confirm -->|已核對的提案| wse
    inputs --> wse --> review
    review --> revisit
    revisit -. 條件或佐證有變 .-> confirm
    review -->|僅限符合送審條件者| decision
    classDef core fill:#103637,stroke:#09645a,color:#fffefa
    classDef fact fill:#e2f1e9,stroke:#09645a,color:#103637
    classDef person fill:#fff2d9,stroke:#91401e,color:#703114
    class wse core
    class proposal,inputs,review fact
    class confirm,clarify,decision person
```

[繪圖程式](draw.py) · 備妥 Inkscape 1.4、Liberation 與 Noto CJK 字型，在專案根目錄執行 `python docs/proposal-intake/draw.py` 可重新產生圖檔。加上 `--check` 可核對兩種版面和兩份文件內的流程圖。
