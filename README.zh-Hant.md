# World Standards Engine

World Standards Engine 依指定版本的法規、標準、合約與內規審查企業決策提案。引擎以 Lean 4 執行規則，並透過 XBRL 保留申報數據的脈絡。團隊與 AI 代理可在本機執行審查、追溯判定依據並比對歷次修訂。

[涵蓋範圍](COVERAGE.md) · [NIST 比對結果](#可直接查核的結果) · [在本機執行](#在本機執行) · [命令列與 JSON](#命令列與-json) · [English](README.md)

<a href="https://andydrewie.github.io/world-standards-engine/before/?lang=zh-Hant">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="media/before/posters/landscape.jpg">
    <source media="(max-width: 560px) and (orientation: portrait)" srcset="media/sign/previews/portrait-cmn-zh-Hant.webp">
    <img width="100%" src="media/sign/previews/landscape-cmn-zh-Hant.webp" alt="《在你答應之前》客戶同意的製程版本與提案不同，主管在預算書前停筆。點選播放國語有聲版。">
  </picture>
</a>

[在你答應之前 · 59.4 秒](media/sign/README.md) · [已發布的國語有聲版](https://andydrewie.github.io/world-standards-engine/before/?lang=zh-Hant) · [英語配繁中字幕](https://andydrewie.github.io/world-standards-engine/before/?lang=zh-Hant&audio=en)

## 規範來源與已實作的檢查

每次審查都採用有版本紀錄的政策。審查人員須先確認適用的合約、司法管轄區、版本與日期。下表列出部分對應關係。各流程的實作範圍與待釐清事項詳見[涵蓋範圍](COVERAGE.md)。

| 來源與版本 | WSE 檢查的內容 |
| --- | --- |
| NIST [SP 800-53 第 5 版與 CSF 2.0](cases/decision/policy.json) | 核對隔離環境測試與完整性佐證是否涵蓋預定使用的設備及軟體版本。[比對控制措施原文](wse/standards.py)。 |
| Apple [管制物質規範 069-0135-N](research/chain/product.md) | 依[訂單審查政策](cases/chain/policy.json)核對資格認定與買方同意書是否涵蓋擬議的材料變更。 |
| Apple [供應商行為準則與標準第 5 版，溫室氣體標準第 6 節](research/decision/apple/requirements.md) | 依[買方政策](cases/decision/buyer.json)比對同一期間符合條件的再生能源電量與全球製造 Apple 產品的用電量。 |
| [ISO 14064-1:2018 與 14064-3:2019](docs/SCOPE.md#exactly-what-is-assessed) | 逐份比對查證聲明與範疇一排放主張的主體、期間、廠區、數量、盤查準則及查證程序。[技術吻合與能否據以使用](research/scope/interface.md)分開判定。 |
| 金管會[公開發行公司取得或處分資產處理準則，2025 年 7 月 24 日版](cases/investigations/corporate-governance-tw-related-party/README.md) | 就臺灣公開發行公司向關係人取得不動產或設備的特定交易，判斷估價、事前核准與公告申報要件。 |

### 可直接查核的結果

NIST 的 OSCAL [v1.5.0](research/decision/prior-catalog.json) 與 [v1.6.0](research/decision/catalog-check.json) 中，WSE 追蹤的三段條文文字都相同，但 `ID.RA-09` 所屬的控制措施紀錄有變動。可比對兩份結果中的 `textSha256` 與 `controlSha256`。

兩份目錄檔都有變動，WSE 因此標出**隔離環境測試**與**軟體版本完整性**，交由審查人員[複核來源](docs/DECISION.md#has-the-equipment-standard-changed)，判斷是否需要修訂政策。請保留原始案件檔及對應版本的程式碼，以便重現判定。

## 在本機執行

先安裝 Git、Bash、Python 3.12 與 [Elan](https://lean-lang.org/install/)。下列指令只下載最新版本。首次執行審查指令會建立虛擬環境、安裝指定版本的套件、編譯 Lean 執行檔，並以 JSON 輸出介面說明。

~~~sh
git clone --depth 1 https://github.com/andydrewie/world-standards-engine.git
cd world-standards-engine
./scripts/review --brief --describe
~~~

**核對 NIST 最新版本。** 下列指令下載公開目錄，與[固定版本的控制措施](research/decision/control-pins.json)比對。案件資料留在本機。來源更新後，比對結果可能改變。

~~~sh
.venv/bin/python -m wse.standards --latest
~~~

若目錄變動或無法取得而需要複核，比對指令會以代碼 1 結束。請查看 JSON 中的 `reviewChecks`。

**審查自己的資料。** 執行 `./scripts/review --decision`，開啟[本機工作區](http://127.0.0.1:8765/reviews/zh-Hant.html)，輸入提案、登錄有日期的審查結果與佐證出處並比較歷次修訂。離開前請先儲存，檔案未加密。[公開網站](https://andydrewie.github.io/world-standards-engine/reviews/zh-Hant.html)只提供預先算好的案例。

## 命令列與 JSON

從標準輸入讀取[供應訂單測試檔](runs/chain/change.json)，將輸出與[留存的決策摘要](runs/chain/brief.json)比對。測試檔的 `handoff` 應為 `hold-proposal`。換成自己儲存的訂單，即可重新評估。

~~~sh
./scripts/review --brief supply - < runs/chain/change.json > brief.json
~~~

[介面規格](docs/EXECUTIVE.md#integration-contract)涵蓋供應訂單、買方要求的聲明、設備、設計資料及試用展延。預設輸出一個雙語 `decision-brief/1` 物件。**結束代碼 0 只表示評估成功執行。** 派送工作前請先讀取 `handoff`。

- `seek-evidence` 表示仍待釐清或補件。`hold-proposal` 表示已有不利判定，應暫緩提案。
- `reassess` 表示案件含有晚於截止日的紀錄，需重新評估。`human-review` 表示可送交有權審查的人員。命令列工具不會自動送件。
- `tasks` 列出負責角色與所需佐證。`changes` 區分已補足佐證與移出審查範圍的項目。[保留原始案件檔](docs/DECISION_HISTORY.md)才能重跑。

## 評估與驗證

- **XBRL。** [Arelle](adapters/company_ixbrl/README.md) 處理選定的 Form 20-F 申報資料，保留主體、期間、單位、維度與精度。[範疇一匯入介面](adapters/scope_xbrl/README.md)另採 WSE 的 xBRL-JSON 格式。[CycloneDX 1.6](adapters/native/README.md) 與已審閱的文件保留原始佐證出處。
- **Lean 4。** [求值器](engine/Wse/Semantics.lean)執行已建模的規則。[佐證判讀器](engine/Wse/BoardEvidence.lean)的[已驗證定理](engine/Wse/BoardProofs.lean#L106-L115)指出，加入截止日之後才記錄的佐證會保留原先的判定。完成安裝後，可執行 `python3 engine/check_board.py` 查核證明目標。
- **Python 與人工審查。** [Python 介接程式](ARCHITECTURE.md)對應輸入資料、計算成本並產生摘要。適用性、佐證品質及執行權限由人員判斷。形式證明只涵蓋模型中指定的性質，無法鑑定文件真偽或授權執行。

[安裝與驗證](docs/REPOSITORY_SETUP.md) · [來源使用權](docs/SOURCES.md) · [進度](STATUS.md) · [章程](CHARTER.md) · [參與開發](AGENTS.md) · [設計參考 Lean U.S. Law](docs/media/landing/README.md#the-anchor-is-lean-us-law)

本專案為研究軟體，尚未選定全專案適用的授權條款。
