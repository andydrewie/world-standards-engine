# World Standards Engine

**給決策者與 AI 代理的決策引擎。** 將提案、要核對的要求和審查過的佐證交給 World Standards Engine。它在本機執行，產出一份決策摘要，讓簽核人掌握關鍵，也讓 AI 代理能讀取結構化 JSON，準備下一步。

[選擇任務](docs/standards/tasks.md) · [規範目錄](https://andydrewie.github.io/world-standards-engine/standards/?lang=zh-Hant) · [在本機執行](#在本機執行) · [代理介面](docs/decision-brief-v1.json) · [輸出範例](runs/chain/brief.json) · [English](README.md)

[▶ 在你答應之前 · 國語 59.4 秒](https://andydrewie.github.io/world-standards-engine/before/twin-pinions.html?lang=zh-Hant) · [橫式 MP4](https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/landscape-cmn-zh-Hant.mp4) · [直式 MP4](https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/portrait-cmn-zh-Hant.mp4) · [製作紀錄](media/sign/README.md)

<a href="https://andydrewie.github.io/world-standards-engine/before/twin-pinions.html?lang=zh-Hant">
  <picture>
    <source media="(max-width: 560px) and (orientation: portrait) and (pointer: coarse) and (hover: none)" srcset="media/before/posters/portrait.jpg">
    <img width="100%" src="media/before/posters/landscape.jpg" alt="播放《在你答應之前》。手機直拿時播放直式版，電腦播放橫式版。">
  </picture>
</a>

## 從提案到決策摘要

**工廠能把黏著劑從 A1 換成 A2 嗎？** 在這筆模擬訂單中，A2 通過了工廠測試，但買方原先只核准 A1。依訂單條款，換料前須取得買方書面同意。

[試看三種買方回覆](https://andydrewie.github.io/world-standards-engine/?example=refused&lang=zh-Hant#executive) · [輸入 JSON](runs/chain/change.json) → [輸出 JSON](runs/chain/brief.json)

<picture>
  <source media="(max-width: 720px)" srcset="docs/media/decision-io/flow-zh-small.svg">
  <img width="100%" src="docs/media/decision-io/flow-zh.svg" alt="只核准 A1 時，A2 仍待確認。買方拒絕就暫緩換料，書面同意則送交人工審查。三種結果都不授權執行。">
</picture>

**切換買方回覆。** 選「僅舊核准」或「拒絕變更」，都有 16 項中的 15 項獲得佐證。前者要向買方確認，後者要暫緩換料。選「書面同意」，提案才可送交人工審查。

**審查自己的訂單。** [在本機執行](#在本機執行) `./scripts/review --decision`。開啟[訂單工作區](http://127.0.0.1:8765/chain.html?lang=zh-Hant)，選「訂單細節 → 新增審查」。輸入買賣雙方、場址、原用與擬用材料及適用條款，逐筆登錄審查結果、日期和佐證出處。公開範例使用預先計算的結果。

**買方拒絕 A2 時，AI 代理收到的資料**節錄自 [`decision-brief/1`](runs/chain/brief.json)

~~~json
{
  "answer": "no",
  "handoff": "hold-proposal",
  "primary": "consent",
  "owner": ["Account lead", "客戶主管"],
  "permissions": {
    "execute": false,
    "publish": false
  },
  "changes": {
    "revised": ["consent"]
  }
}
~~~

AI 代理可以從摘要找出負責人和待辦事項。客戶主管可向買方提出修訂方案，變更仍須由有權人員核准。

## 為什麼換料需要買方同意？

工廠向上游採購，也向下游客戶供貨。計算包裝纖維占比時不計入黏著劑重量，所以換料不影響這項計算。訂單另有換料條款，仍須取得買方同意。

<picture>
  <source media="(max-width: 720px)" srcset="docs/media/decision-path/flow-zh-small.svg">
  <img width="100%" src="docs/media/decision-path/flow-zh.svg" alt="A2 通過工廠測試，但買方拒絕換料。工廠沿用 A1。產地、批次與運輸路線紀錄仍有效。">
</picture>

**同一份[決策摘要](docs/EXECUTIVE.md#read-one-decision-at-four-levels)，四種用法**

- **決策主管** · 暫緩換料，沿用已通過資格認定的黏著劑，由客戶主管就新提案重新徵求同意。
- **財務** · [成本比較](runs/chain/brief.json)只涵蓋運輸，無法據此推算整筆訂單的利潤。
- **稽核** · 依[產品報告註 5](research/chain/product.md)查明重量計算排除哪些項目，再核對買方規範第 6.1 節及訂單採用的變更條款。
- **AI 代理** · 讀取 `changes.revised`，將 `consent` 交給客戶主管。[摘要](runs/chain/brief.json)不授予執行或發布權限。

<details>
<summary>追蹤一支手機從原料、零售到回收的歷程</summary>

<picture>
  <source media="(max-width: 720px)" srcset="docs/media/chain/route-zh-small.svg">
  <img width="100%" src="docs/media/chain/route-zh.svg" alt="從原料、精煉、零件、組裝、運輸、零售到回收的示意路徑。">
</picture>

[探索各階段](research/chain/README.md) · [下載互動地圖](runs/chain/phone.html?raw=true) · [追溯來源](research/chain/product.md)

路徑圖示範各交接點應查的問題。規範來自公開資料，訂單與買方答覆為模擬情境。

</details>

## 哪些事由人決定？

AI 代理可以準備提案，供董事會表決。**哪些條件必須滿足？哪些取捨可以接受？** 比較合格方案時，價格是考量之一。再低的報價也補不了缺少的買方同意。影片的[預算案例](media/sign/README.md#five-reviews)也把核准預算和准許開工分開。是否投入資金，仍由人決定。

## 要查哪些要求？

**證書還在效期內，涵蓋的卻可能是另一座工廠。** 先確認法人、場址及服務範圍。軟體建置版本另須佐證。[執行供應商審查](docs/standards/supplier.md)，或[檢視撤回同意如何影響財報、個資與生產判定](docs/standards/usage.md)。

[**瀏覽全部 17 個領域**](docs/standards/README.md) · [搜尋來源](https://andydrewie.github.io/world-standards-engine/standards/?lang=zh-Hant) · [建立審查](docs/standards/usage.md) · [來源資料](catalog/atlas/) · [研究界線](research/atlas/README.md)

<!-- atlas-count -->
**910 筆資料**，涵蓋標準、法規、買方條款、指引及 18 份 WSE 範本。其中 **281 筆**附有 **566 項佐證問題**，其餘 **629 筆**供查閱。[決策規則](COVERAGE.md)另行統計。
<!-- /atlas-count -->

| 決策問題 | 可查閱的依據 |
| --- | --- |
| 報告要涵蓋哪些資訊？ | [GRI](docs/standards/corporate-governance.md#wse-gri-2)、[ISSB 的 IFRS S1](docs/standards/sustainability-environment.md#wse-ifrs-s1) 與 [S2](docs/standards/sustainability-environment.md#wse-ifrs-s2)、[CSRD](docs/standards/sustainability-environment.md#wse-eu-csrd)、[ESRS](docs/standards/sustainability-environment.md#wse-eu-esrs-2)、[溫室氣體盤查議定書](docs/standards/sustainability-environment.md#wse-ghg-corporate) |
| 設備成本或收入能否認列？ | IASB 的設備準則 [IAS 16](docs/standards/financial-accounting.md#wse-ias-16)、收入準則 [IFRS 15](docs/standards/financial-accounting.md#wse-ifrs-15)、[ISA、PCAOB 與 IESBA](docs/standards/assurance-ethics.md)、[稅務與 XBRL 申報](docs/standards/tax-regulatory-reporting.md) |
| 上市公司要揭露哪些資訊？ | [美國會計準則](docs/standards/financial-accounting.md#wse-us-asc-606)、[SEC Regulation S-K](docs/standards/cybersecurity-ot.md#wse-sec-sk-106)、[SOX 第 404 條](docs/standards/assurance-ethics.md#wse-sox-404)、[臺灣證交所](docs/standards/sustainability-environment.md#wse-market-twse)與[當地採用情形](COVERAGE.md#verification-and-open-boundaries) |
| 這筆投資由誰核准？ | [公司治理、COSO 與反賄賂](docs/standards/corporate-governance.md)、[巴塞爾規範、FATF 與支付](docs/standards/payments-financial-crime.md) |
| 資安查核涵蓋哪些範圍？ | [ISO/IEC 27001](docs/standards/cybersecurity-ot.md#wse-digital-iso-iec-27001)、[證書範圍](docs/standards/cybersecurity-ot.md#wse-iaf-certsearch-scope)、[UKAS CertCheck](docs/standards/cybersecurity-ot.md#wse-uk-ukas-certcheck)、[Cyber Essentials Plus](docs/standards/cybersecurity-ot.md#wse-uk-cyber-essentials-plus) 及 [SOC 2 報告](docs/standards/assurance-ethics.md#wse-soc-2-examination) |
| 交付的軟體與受審版本相同嗎？ | [NIST SP 800-53](docs/standards/cybersecurity-ot.md#wse-digital-nist-800-53)、[CSF 2.0](docs/standards/cybersecurity-ot.md#wse-digital-nist-csf)、[軟體物料清單](docs/standards/software-hardware-supply-chain.md#wse-digital-ntia-sbom)、[SLSA 建置來源](docs/standards/software-hardware-supply-chain.md#wse-digital-slsa-provenance) |
| 能把資料交給這家服務商嗎？ | [GDPR](docs/standards/privacy-data.md#wse-eu-gdpr)、[英國 GDPR 跨境移轉](docs/standards/privacy-data.md#wse-uk-gdpr-44a)、[歐盟 AI 法](docs/standards/ai-systems.md#wse-eu-ai-act)、[NIST AI RMF](docs/standards/ai-systems.md#wse-digital-nist-ai-rmf) |
| 哪些歐盟要求涉及供應商？ | [NIS2](docs/standards/cybersecurity-ot.md#wse-eu-nis2)、[DORA](docs/standards/cybersecurity-ot.md#wse-eu-dora)、[CSDDD](docs/standards/labor-human-rights.md#wse-eu-csddd)、[森林砍伐](docs/standards/trade-export-sanctions.md#wse-eu-eudr)、[衝突礦產](docs/standards/materials-circularity.md#wse-eu-conflict-minerals) |
| 英國採購團隊應核對什麼？ | [政府採購資安要求](docs/standards/cybersecurity-ot.md#wse-uk-ppn-014)、[分包付款](docs/standards/contracts-ip-competition.md#wse-uk-procurement-73)、[現代奴役聲明](docs/standards/labor-human-rights.md#wse-uk-modern-slavery)、[防賄措施](docs/standards/corporate-governance.md#wse-uk-bribery-act)、[董事義務](docs/standards/corporate-governance.md#wse-uk-ca-172) |
| 能更換供應商或軟體版本嗎？ | [Apple 與物質限制](docs/standards/materials-circularity.md)、[台積電、軟體來源與 CRA](docs/standards/software-hardware-supply-chain.md)、[ISO 9001 與車用品質](docs/standards/product-safety-quality.md) |
| 產線能開工和出貨嗎？ | [SEMI 與廠務條件](docs/standards/facilities-local-operations.md)、[RBA 與勞動人權](docs/standards/labor-human-rights.md)、[海關、出口管制與 CBAM](docs/standards/trade-export-sanctions.md)、[貨櫃總重](docs/standards/trade-export-sanctions.md#wse-imo-solas-vgm) |
| 方案改變後，哪些責任仍在？ | [合約、智財與競爭](docs/standards/contracts-ip-competition.md)、[營運韌性](docs/standards/continuity-commercial-viability.md)、[內規與商業考量](docs/standards/templates.md) |

審查者確認版本與條款是否適用。WSE 依日期核對範圍、衝突及撤回紀錄。價格再低也無法補足客戶同意書。僅供查閱的項目仍須另行查核。

<details>
<summary>查看既有流程中各項決策規則與實作範圍</summary>

審查人員選定政策，確認適用的版本、司法管轄區與條款。[Lean 4](engine/README.md) 執行已建模的規則，[XBRL](adapters/company_ixbrl/README.md) 保留申報數據對應的主體、期間與單位。各流程的檢查項目與限制詳見[涵蓋範圍](COVERAGE.md)。

| 來源與版本 | WSE 檢查的內容 |
| --- | --- |
| NIST [SP 800-53 第 5 版與 CSF 2.0](cases/decision/policy.json) | 核對隔離環境測試與完整性佐證是否涵蓋預定使用的設備及軟體版本。[比對控制措施原文](wse/standards.py)。 |
| Apple [管制物質規範 069-0135-N](research/chain/product.md) | 依[訂單審查政策](cases/chain/policy.json)核對資格認定與買方同意書是否涵蓋擬議的材料變更。 |
| Apple [供應商行為準則與標準第 5 版，溫室氣體標準第 6 節](research/decision/apple/requirements.md) | 依[買方政策](cases/decision/buyer.json)比對同一期間符合條件的再生能源電量與全球製造 Apple 產品的用電量。 |
| [ISO 14064-1:2018 與 14064-3:2019](docs/SCOPE.md#exactly-what-is-assessed) | 逐份比對查證聲明與範疇一排放主張的主體、期間、廠區、數量、盤查準則及查證程序。[技術吻合與能否據以使用](research/scope/interface.md)分開判定。 |
| 金管會[公開發行公司取得或處分資產處理準則，2025 年 7 月 24 日版](cases/investigations/corporate-governance-tw-related-party/README.md) | 就臺灣公開發行公司向關係人取得不動產或設備的特定交易，判斷估價、事前核准與公告申報要件。 |

</details>

### 規範來源改版時

NIST 的 OSCAL [v1.5.0](research/decision/prior-catalog.json) 與 [v1.6.0](research/decision/catalog-check.json) 中，WSE 追蹤的三段條文文字都相同，但 `ID.RA-09` 所屬的控制措施紀錄有變動。可比對兩份結果中的 `textSha256` 與 `controlSha256`。

兩份目錄檔都有變動，WSE 因此標出**隔離環境測試**與**軟體版本完整性**，交由審查人員[複核來源](docs/DECISION.md#has-the-equipment-standard-changed)，判斷是否需要修訂政策。復原測試另依 WSE 政策處理，不受這次來源比對影響。請保留原始案件檔及對應版本的程式碼，以便重現判定。

## 在本機執行

先安裝 Git、Bash、Python 3.12 與 [Elan](https://lean-lang.org/install/)。下列指令只下載最新版本。首次執行審查指令會建立虛擬環境、安裝指定版本的套件、編譯 Lean 執行檔，並以 JSON 輸出介面說明。

~~~sh
git clone --depth 1 https://github.com/andydrewie/world-standards-engine.git
cd world-standards-engine
./scripts/review --brief --describe
~~~

**審查自己的資料。** 執行 `./scripts/review --decision`，開啟[本機工作區](http://127.0.0.1:8765/reviews/zh-Hant.html)，輸入提案、登錄有日期的審查結果與佐證出處並比較歷次修訂。離開前請先儲存，檔案未加密。[公開網站](https://andydrewie.github.io/world-standards-engine/reviews/zh-Hant.html)只提供預先算好的案例。

**核對 NIST 最新版本。** 下列指令下載公開目錄，與[固定版本的控制措施](research/decision/control-pins.json)比對。案件資料留在本機。來源更新後，比對結果可能改變。

~~~sh
.venv/bin/python -m wse.standards --latest
~~~

若目錄變動或無法取得而需要複核，比對指令會以代碼 1 結束。請查看 JSON 中的 `reviewChecks`。

## 命令列與 JSON

安裝前可先查閱 [JSON 欄位說明](docs/decision-brief-v1.json)，內容與 `--brief --describe` 的輸出一致。以下指令可重跑[供應訂單測試檔](runs/chain/change.json)，也可換成自己儲存的訂單。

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
