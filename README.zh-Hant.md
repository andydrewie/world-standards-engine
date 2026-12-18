# World Standards Engine

**買方沒變，晶片改由另一家公司使用，還能出貨嗎？** 在這筆模擬訂單中，原有的商品分類與保管紀錄仍適用。先前的查核無法證明許可涵蓋新的最終使用者。

World Standards Engine（WSE）是**依明確規則運算的決策模型**。輸入提案、適用要求與有日期的佐證，便能看出哪些判定有變、哪些問題阻礙決策、該由誰跟進。決策者看摘要，AI 代理讀 JSON。承諾支出或開工仍須由權責人員核准。

[**在本機執行商務研究版**](docs/COMMERCE.zh-Hant.md) · [輝達個案研究](research/commerce/NVIDIA.zh-Hant.md) · [查閱研究依據](research/commerce/README.zh-Hant.md) · [English](README.md)

[▶ 在你答應之前 · 國語 59.4 秒](https://andydrewie.github.io/world-standards-engine/before/twin-pinions.html?lang=zh-Hant) · [橫式 MP4](https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/landscape-cmn-zh-Hant.mp4) · [直式 MP4](https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/portrait-cmn-zh-Hant.mp4) · [製作紀錄](media/sign/README.md)

<a href="https://andydrewie.github.io/world-standards-engine/before/twin-pinions.html?lang=zh-Hant">
  <picture>
    <source media="(max-width: 560px) and (orientation: portrait) and (pointer: coarse) and (hover: none)" srcset="media/before/posters/portrait.jpg">
    <img width="100%" src="media/before/posters/landscape.jpg" alt="播放《在你答應之前》。手機直拿時播放直式版，電腦播放橫式版。">
  </picture>
</a>

**降價能補上買方的同意嗎？** 片中的產線成本估計上限下修了新臺幣 5,000 萬元。買方核准的是 B 版，工廠要做的卻是 C 版。團隊仍須確認買方同意 C 版，並查核水回收測試的展延依據。最後簽准的是預算，開工和撥款仍須另行授權。

## 決策流程

人或 AI 代理提出方案。審查人員列明適用要求、附有日期的佐證，以及組織的目標與限制。WSE 依截止日當時掌握的佐證做出判定，另列目前該做的事。權責人員決定是否核准，後續執行在 WSE 之外另行辦理。條件或佐證有變時，再將提案送審。

<picture>
  <source media="(max-width: 720px)" srcset="docs/atlas/architecture-zh-small.svg">
  <img width="100%" src="docs/atlas/architecture-zh.svg" alt="人或 AI 代理提案。WSE 核對適用要求、佐證及組織的決策目標，列出當時的判定與現在的下一步。權責人員決定是否核准，另行執行。條件改變時可重審。">
</picture>

[**WSE 圖解導覽**](docs/atlas/README.zh-Hant.md) · [半導體交易與融資](docs/atlas/commerce/README.zh-Hant.md) · [WSE 的四個面向](docs/atlas/README.zh-Hant.md#philosophy)

<a name="要查哪些要求"></a>

## 哪些標準和法規會左右決策？

測試報告回答技術問題，合約可能另行要求買方同意，法律也有適用範圍。**先釐清要做的決定，再找出必須核對的要求。**

| 決策問題 | 可查閱的依據 |
| --- | --- |
| [決策目的](docs/standards/tasks.md#task-intent)是什麼？ | [ISO 37000](docs/standards/corporate-governance.md#wse-iso-37000)、ISO 31000、授權範圍 |
| [運算加速器可以轉手嗎](research/commerce/regimes/README.md)？ | 美國《出口管理條例》、許可條件、[各段適用的管制](research/commerce/regimes/jurisdictions.md) |
| [同一筆應收款](research/commerce/record/reconciliation.md)誰有權收取？ | [債權讓與、受償順位與銀行義務](research/commerce/finance/instruments.md)、收付款紀錄 |
| [兩家供應商](docs/standards/tasks.md#task-dependencies)會同時斷供嗎？ | [NIST SP 1326](docs/standards/software-hardware-supply-chain.md#wse-nist-sp-1326)、ISO/IEC 27036、ISO 22301 |
| 能[驗收這批硬體](docs/standards/tasks.md#task-hardware)嗎？ | [NIST SP 1800-34](docs/standards/software-hardware-supply-chain.md#wse-nist-sp-1800-34)、TCG、IPC-1782、GS1 EPCIS |
| [境外交易對手](docs/standards/tasks.md#task-counterparty)更換收款人，可以付款嗎？ | FATF 實質受益人、[跨境出貨](docs/standards/tasks.md#task-trade)、[支付服務許可](docs/standards/tasks.md#task-payments) |
| [預付貨款](docs/standards/tasks.md#task-advance)後，對方若無法履約怎麼辦？ | [財力與追償](docs/standards/tasks.md#task-credit)、[誠信調查](docs/standards/tasks.md#task-conduct)、[關鍵第三方](docs/standards/tasks.md#task-outsourcing) |
| 可以[換料](docs/standards/tasks.md#task-material)嗎？ | [Apple 物質規範](research/chain/product.md)、[ISO 9001](docs/standards/product-safety-quality.md)、買方條款 |
| 可以[採信證書](docs/standards/tasks.md#task-certificate)嗎？ | [ISO/IEC 27001](docs/standards/cybersecurity-ot.md#wse-digital-iso-iec-27001)、[認證範圍](docs/standards/cybersecurity-ot.md#wse-iaf-certsearch-scope)、[UKAS](docs/standards/cybersecurity-ot.md#wse-uk-ukas-certcheck) |
| 能讓 [AI 代理讀取資料](docs/standards/tasks.md#task-agent)嗎？ | [GDPR](docs/standards/privacy-data.md#wse-eu-gdpr)、[歐盟 AI 法](docs/standards/ai-systems.md#wse-eu-ai-act)、[NIST AI RMF](docs/standards/ai-systems.md#wse-digital-nist-ai-rmf)、[ISO/IEC 42001](docs/standards/ai-systems.md#wse-iso-iec-42001-2023) |
| 該[揭露哪些資訊](docs/standards/tasks.md#task-reporting)？ | [GRI](docs/standards/corporate-governance.md#wse-gri-2)、[IFRS S1](docs/standards/sustainability-environment.md#wse-ifrs-s1) 與 [S2](docs/standards/sustainability-environment.md#wse-ifrs-s2)、[ESRS](docs/standards/sustainability-environment.md#wse-eu-esrs-2)、[IASB 準則](docs/standards/financial-accounting.md) |
| [軟體](docs/standards/tasks.md#task-software)能出貨嗎？ | [NIST CSF 2.0](docs/standards/cybersecurity-ot.md#wse-digital-nist-csf)、[SBOM](docs/standards/software-hardware-supply-chain.md#wse-digital-ntia-sbom)、[SLSA](docs/standards/software-hardware-supply-chain.md#wse-digital-slsa-provenance) |
| [英國政府採購](docs/standards/tasks.md#task-tender)有哪些要求？ | [採購條款](docs/standards/contracts-ip-competition.md#wse-uk-procurement-73)、[投標資安要求](docs/standards/cybersecurity-ot.md#wse-uk-ppn-014) |
| 能[追溯歐盟進口礦產](docs/standards/tasks.md#task-minerals)嗎？ | [衝突礦產規範](docs/standards/materials-circularity.md#wse-eu-conflict-minerals)、供應商紀錄 |
| [收購公司](docs/standards/tasks.md#task-acquisition)後，最大客戶能解約嗎？ | [控制權變更條款、營收集中度、替代訂單](docs/ACQUISITION-DILIGENCE.md) |
| [非投資等級債券](docs/standards/tasks.md#task-high-yield)的發行人還得出錢嗎？ | [債券契約、到期表、已承諾的融資額度](docs/HIGH-YIELD.md) |

[**逐項查看原有的 12 項查核。**](https://andydrewie.github.io/world-standards-engine/advance/?lang=zh-Hant) 收款人變更後，7 項須重查。預付金額提高後，還要重查財務能力與曝險。[查看規則](docs/standards/advance.md) · [輸入](cases/route/advance.json) → [結果](runs/route/advance.json)

**手上的佐證適用於這次提案嗎？** 切換三個模擬案例的日期，看看對方拒絕、補件或撤回同意後，下一步有何不同。

- **品管** · [這份檢驗證明涵蓋即將裝上的零件批次嗎？](https://andydrewie.github.io/world-standards-engine/match/?case=lot&lang=zh-Hant)
- **資料使用** · [客服廠商能用客戶工單訓練模型嗎？](https://andydrewie.github.io/world-standards-engine/match/?case=purpose&lang=zh-Hant)
- **財務** · [子公司最遲能在 12 月 21 日動用新臺幣 800 萬元嗎？](https://andydrewie.github.io/world-standards-engine/match/?case=pool&lang=zh-Hant)

[核對規則與紀錄](docs/MATCH.md#核對範圍與日期) · [兩家供應商，共用一座晶圓廠](docs/standards/intent.md) · [跨境付款查核](docs/standards/cross-border.md)

[20 家企業的模擬問題](docs/standards/sectors.md) · [晶圓廠機台](docs/standards/tasks.md#task-factory) · [製程安全](docs/standards/tasks.md#task-process) · [海運](docs/standards/tasks.md#task-maritime) · [航空](docs/standards/tasks.md#task-aviation) · [電信](docs/standards/tasks.md#task-telecom) · [銀行](docs/standards/tasks.md#task-banking) · [食安](docs/standards/tasks.md#task-food)

<!-- atlas-count -->
**957 筆資料**，涵蓋標準、法規、買方條款、指引及 21 份 WSE 範本。其中 **344 筆**附有 **744 項佐證問題**，其餘 **613 筆**供查閱。[決策規則](COVERAGE.md)另行統計。
<!-- /atlas-count -->

[**瀏覽全部 17 個領域**](docs/standards/README.md) · [搜尋來源](https://andydrewie.github.io/world-standards-engine/standards/?lang=zh-Hant) · [建立審查](docs/standards/usage.md) · [來源資料](catalog/atlas/) · [研究界線](research/atlas/README.md)

<details>
<summary>展開 12 個決策問題，涵蓋財務、供應鏈、英國與歐盟法規、資安等領域</summary>

**證書還在效期內，涵蓋的卻可能是另一座工廠。** 先確認法人、場址及服務範圍。軟體建置版本另須佐證。[執行供應商審查](docs/standards/supplier.md)，或[檢視撤回同意如何影響財報、個資與生產判定](docs/standards/usage.md)。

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

</details>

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

## 出口商來得及知道什麼？

[2024 年 12 月已有分析師討論 H20 風險](research/commerce/precursor/README.md)。2025 年 1 月 30 日，兩位美國眾議員[公開建議](research/commerce/nv-controls/README.md)考慮管制 H20。輝達後來披露，4 月 9 日收到許可要求通知。這 **69 天**足以提出一個問題，當時哪些訂單還能改？[事後公開的委託書](research/commerce/option-falsification/README.md)顯示，輝達 3 月已就 H20 管制加嚴預設薪酬調整條件。公開資料未指出任何一筆採購當時能如何撤改，也無從估算可避免的損失。

<picture>
  <source media="(max-width: 760px)" srcset="docs/atlas/commerce/ecosystem-zh-small.svg">
  <img width="100%" src="docs/atlas/commerce/ecosystem-zh.svg" alt="公開資料可指出供應商、系統廠、通路、算力服務商與融資機構各自的角色。特定批次、使用者或貸款之間的關係仍待查證。">
</picture>

[逐一核對圖中來源](docs/atlas/commerce/README.zh-Hant.md#ecosystem) · [重建決策時間軸](research/commerce/replay/zh-Hant.md) · [質疑 WSE 的價值](research/commerce/nv-critique/AFTER.md) · [原始文件提到哪些公司？](research/commerce/mentions/mentions.md)

**試著更換最終使用者。** 這筆 800 顆加速器的訂單是獨立的模擬案例，與歷史研究分開。先[在本機建置商務評估工具](docs/COMMERCE.zh-Hant.md#在本機執行)，再執行下列指令。

~~~sh
python -m wse.commerce pair changed-user --brief zh
python -m wse.commerce pair changed-user > change.json
~~~

比對後有 17 項原判定仍有佐證。另重查 19 項，其中 18 項仍待補件。由 `end-user` 找到負責人，再核對許可範圍。下一步由 `human-review`（送交人工決策）改為 `seek-evidence`（補取證據）。兩者均未授權出貨。

[原提案](cases/commerce/export.json) → [修訂提案](cases/commerce/evidence/changed-user.request.json) · [前後比對 JSON](cases/commerce/evidence/change.json) · [交換規格](docs/COMMERCE-PROTOCOL.zh-Hant.md) · [獨立 JSON 檢查工具](research/commerce/consumer/README.zh-Hant.md) · [兩筆未如預期送審的案件](research/commerce/challenge-current/README.md)

**為什麼要前後比對？** [第二次申請 35,000 美元](research/commerce/extensions/README.md)符合現金限額，但所附的真實發票早於上次付款。昨天的明細只剩 **34,999.99 美元**可付。分開看，兩次都可送審。用 `python -m wse.commerce pair older-invoice --brief zh` 比對，便能找出須暫停的原因。[閱讀 NVIDIA 完整研究](research/commerce/NVIDIA.zh-Hant.md)

**總額對了，逐筆也對嗎？** 兩份紀錄合計都是 10,000 美元。第一批多記 1 美元，第二批少記 1 美元。執行 `python -m wse.commerce values offset --brief zh`，再將 `offset` 改成 `matched`。[獨立測試](research/commerce/basis-test/assessment.md)另列 10,420 美元發票、10,250 美元出口地價值及逐批動用額度。取得相同資料的試算表也找出這兩筆差異。

### 兩邊都核對過，合起來為什麼還有問題？

| 決策 | 多核對一項條件後的發現 |
| --- | --- |
| 兩張訂單都能接嗎？ | `queue shared` 比較兩種到件順序。各自看都在額度內，合計卻超出一台。[按序登錄的試算表](research/commerce/desk-race/README.zh-Hant.md)也能找出差異。 |
| 能按上限動支嗎？ | `borrowing partial` 依成本最多支持 90 萬美元。[一般最低動支額](research/commerce/minimum-test/)為 100 萬美元，代理行已拒絕這次例外申請，沒有符合兩項條件的一般金額。 |
| 還來得及嗎？ | `wire minute-after --at 12:01` 顯示距期限還有 59 分鐘。[13:10 收到的紀錄](docs/atlas/commerce/README.zh-Hant.md#wiretime)才顯示，在這個假設中，中午已匯出。 |

指令前加 `python -m wse.commerce`，末尾加 `--brief zh`。三個練習各用獨立的虛構資料。[成果與限制](research/commerce/ASSESSMENT.zh-Hant.md) · [重現與驗證](research/commerce/VERIFY.md)

## 這筆預付款能付嗎？

**供應商改由關係企業收款，昨天的查核還能沿用幾項？** 這筆模擬訂單原有 12 項查核，5 項仍成立。昨天回電確認的是供應商的帳戶，財務人員還得查證關係企業的帳戶。

**暫緩預付 5 萬美元。** 模擬買方尚有 6 萬美元的預付款未結清。若再預付 5 萬，總額將達 11 萬美元，超出上限 1 萬美元。即使將這筆預付款降至 4 萬美元，法務仍須確認買方向關係企業付款能否清償債務。

[比較三種替代方案](https://andydrewie.github.io/world-standards-engine/treasury/zh-Hant.html)，或查看撤回帳戶確認後，誰要接手、原因為何。公開網站只展示已儲存的案例，可分別下載各案的輸入與結果 JSON 檔。

<picture>
  <source media="(max-width: 720px)" srcset="docs/media/treasury-flow/review-zh-small-print.svg">
  <img width="100%" src="docs/media/treasury-flow/review-zh-print.svg" alt="核對提案、適用要求、買方限額與佐證，分列當時結果與目前該做的事。若檔案過時須重審，若超限則暫緩。由獲授權的人決定是否付款。">
</picture>

[圖解流程](docs/TREASURY-FLOW.md#繁體中文) · [在本機試算](docs/TREASURY.md#繁體中文) · [查核範圍](docs/TREASURY-AUDIT.md) · [Mermaid 原始碼](docs/media/treasury-flow/review-zh.mmd)

<details>
<summary>一般決策流程與 Mermaid 原始碼</summary>

<picture>
  <source media="(max-width: 720px)" srcset="docs/media/decision-flow/review-zh-small-print.svg">
  <img width="100%" src="docs/media/decision-flow/review-zh-print.svg" alt="人或 AI 代理提出方案。審查人員提供適用要求與佐證。WSE 產生決策摘要與 JSON，交由有權決策的人判斷。外部系統另依授權執行。有新佐證時可重審。">
</picture>

[Mermaid 原始碼](docs/media/decision-flow/review-zh.mmd)

</details>

適用哪些要求、誰有權執行，都由人確認。取得新佐證後可以重審。[實例](docs/DECISION-RECORD.md#買方已拒絕換料)中，買方的回覆改變了下一步，包裝纖維含量的計算依然有效。

[完整輸入](runs/chain/change.json) → [JSON 決策摘要](runs/chain/brief.json) · [設定決策目的](docs/standards/intent.md) · [本機決策介面](docs/ROUTE.md#本機決策介面) · [決策分流構想](docs/DECISION-ROUTING.md#決策分流構想)

## 為什麼換料需要買方同意？

在這筆**模擬訂單**中，工廠向上游採購，也向下游客戶供貨。工廠想把包裝黏著劑從 A1 換成 A2。新材料通過了測試，訂單另有條款要求事先取得買方書面同意。

<picture>
  <source media="(max-width: 720px)" srcset="docs/media/decision-path/flow-zh-small-print.svg">
  <img width="100%" src="docs/media/decision-path/flow-zh-print.svg" alt="貨物與紀錄從礦場經精煉廠、製造商及承運商送到客戶。買方要求可依合約往上游傳遞。原同意書涵蓋 A2 嗎？">
</picture>

## 從提案到決策摘要

**同樣是 16 項中有 15 項通過，下一步卻不同。** 如果手上只有 A1 的核准書，還要向買方確認。如果買方明確拒絕 A2，就必須暫緩換料。

[切換買方回覆](https://andydrewie.github.io/world-standards-engine/?example=refused&lang=zh-Hant#executive) · [訂單與佐證](runs/chain/change.json) → [結構化結果](runs/chain/brief.json)

<picture>
  <source media="(max-width: 720px)" srcset="docs/media/decision-io/flow-zh-small-print.svg">
  <img width="100%" src="docs/media/decision-io/flow-zh-print.svg" alt="只核准 A1，須再索取佐證。拒絕 A2，暫緩換料。書面同意 A2，可送交人工審查。三種結果都不授權執行。">
</picture>

**用手機交接。** 從[模擬訂單](https://andydrewie.github.io/world-standards-engine/?example=refused&lang=zh-Hant#executive)複製附日期的交接範例，或另取空白交接單。先查公司保存的買方回函，缺件或無法核實時再索取。

**改用 WSE 值得嗎？** 和採購一起[演練買方拒絕換料](https://andydrewie.github.io/world-standards-engine/trial/?lang=zh-Hant)。用同一筆虛構訂單，比較 WSE 和現行清單各要花多少時間登錄、核對和更正。[如何判讀結果](docs/TRIAL.md#一張清單就夠了嗎)

**同一份[決策摘要](docs/EXECUTIVE.md#read-one-decision-at-four-levels)，四種用法**

- **決策主管** · 暫緩改用 A2。A1 只限在原核准範圍內使用。提案若有修改，須重新取得同意。
- **財務** · [成本比較](runs/chain/brief.json)只涵蓋運輸，無法據此推算整筆訂單的利潤。
- **稽核** · [包裝纖維占比](research/chain/product.md)不計入黏著劑重量，換料仍可能受買方條款約束。核對規範第 6.1 節和訂單。
- **AI 代理** · 讀取 `changes.revised`，將 `consent` 交給客戶主管。[摘要](runs/chain/brief.json)不授予執行或發布權限。

<details>
<summary>查看拒絕換料時 AI 代理收到的 JSON 欄位節錄</summary>

<!-- brief-excerpt -->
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
<!-- /brief-excerpt -->

</details>

**審查自己的訂單。** [在本機執行](#在本機執行) `./scripts/review --decision`。開啟[訂單工作區](http://127.0.0.1:8765/chain.html?lang=zh-Hant)，選「訂單細節 → 新增審查」。輸入買賣雙方、場址、原用與擬用材料及適用條款，逐筆登錄審查結果、日期和佐證出處。公開範例使用預先計算的結果。

## 工廠之外，還有哪些環節？

跟著一支手機從原料開採走到回收。批次證明記載了材料的批號。買方是否核准製程變更、貨物由誰運送，都要另查紀錄。

<picture>
  <source media="(max-width: 720px)" srcset="docs/media/chain/route-zh-small-print.svg">
  <img width="100%" src="docs/media/chain/route-zh-print.svg" alt="供應鏈示意圖由原料、精煉、零組件、組裝、運輸、零售、使用走到回收。回收材料可再成為原料。">
</picture>

[探索各階段](research/chain/README.md) · [下載互動地圖](runs/chain/phone.html?raw=true) · [追溯來源](research/chain/product.md)

### 同一份報告，三個問題

**佐證共享構想。** 供應商可以分別授權各方讀取檢測報告中需要的部分，各方再針對自己的問題查核。

<picture>
  <source media="(max-width: 720px)" srcset="docs/media/decision-flow/report-zh-small-print.svg">
  <img width="100%" src="docs/media/decision-flow/report-zh-print.svg" alt="共享構想。供應商依授權提供報告欄位，工廠查批號、買方查版次、稽核人員查期間。">
</picture>

[Mermaid 原始碼](docs/media/decision-flow/report-zh.mmd)

供應商更正批號後，工廠須重新比對批次。更正批號本身無法證明買方同意換料。目前可在本機[查核證書範圍](docs/standards/supplier.md)，跨公司共享佐證仍是構想。

## 哪些事由人決定？

**價格更低，值得採用嗎？** 比較符合條件的方案時，價格是考量之一。折扣無法取代買方的書面同意。

AI 代理可以整理方案，供董事會表決。由董事決定接受哪些取捨、是否投入資金。影片中，[簽字核准的是預算](media/sign/README.md#five-reviews)，開工還要另行核准。

**同一套方法也能用於資本配置的盡職調查。** 收購案裡，最大客戶能否因控制權變更而解約？債券發行人說資金到位了，銀行確認了嗎？切換日期，查看哪個假設必須重審。

**[付訂金保留產線，還是先試產？](https://andydrewie.github.io/world-standards-engine/capacity/?lang=zh-Hant)** 即使客戶已下單，付完訂金後，工廠的現金仍比底線少 400 萬元。比較四個日期的三種選項，調整產能權重，看看哪些方案符合[董事會訂的條件](docs/CAPACITY.md)。

[八類資本配置決策](https://andydrewie.github.io/world-standards-engine/?lang=zh-Hant#capital) · [股權收購](https://andydrewie.github.io/world-standards-engine/diligence/?case=acquisition&lang=zh-Hant) · [非投資等級債券](https://andydrewie.github.io/world-standards-engine/diligence/?case=bond&lang=zh-Hant) · [盡職調查 JSON](docs/DILIGENCE.md)

<details>
<summary>再看兩個決定 · 會議收件紀錄與社區補助</summary>

- 供應商 09:42 發出更正通知，秘書 10:07 才收到。[10:00 開會前有哪些紀錄？](https://andydrewie.github.io/world-standards-engine/receipt/?lang=zh-Hant) 比對[兩個時間範圍](docs/RECEIPT.md#會前收到更正了嗎)。
- 市場書車預計服務 40 戶，但尚無場地同意紀錄。[提案能送審嗎？](https://andydrewie.github.io/world-standards-engine/community/?lang=zh-Hant) 依據[補助辦法](docs/COMMUNITY.md)，評審委員決定入圍名單，董事會決定補助案。

以上為獨立的模擬案例。決策 API 仍支援原有的八種流程。

</details>

## 在本機執行

要試算晶片訂單，請依照[商務評估工具的安裝步驟](docs/COMMERCE.zh-Hant.md#在本機執行)。以下指令啟動同一儲存庫中的原有決策工具。[驗證摘要](research/commerce/VERIFY.md#繁體中文複核摘要)說明四個案例為何仍未達到原先的驗收條件。

先安裝 Git、Bash、Python 3.12 與 [Elan](https://lean-lang.org/install/)。以下指令保留主分支的完整歷程，方便重現先前的覆核結果，並略過獨立的網站分支。首次執行審查指令會建立虛擬環境、安裝指定版本的套件、編譯 Lean 執行檔，並以 JSON 輸出介面說明。

~~~sh
git clone --single-branch --branch main --no-tags \
  https://github.com/andydrewie/world-standards-engine.git
cd world-standards-engine
./scripts/review --brief --describe
~~~

**啟動本機工作區。** 執行 `./scripts/review --decision`。離開前請先儲存，檔案未加密。

- [編輯供應商預付款](http://127.0.0.1:8765/treasury/?lang=zh-Hant)時，請只用虛構資料。修改金額或收款人後重新查核，再依另行取得的當日登錄證明[覆核已儲存的結果](http://127.0.0.1:8765/treasury/receive.html?lang=zh-Hant)。
- [選擇其他決策](http://127.0.0.1:8765/reviews/zh-Hant.html)，輸入提案、登錄有日期的審查結果與佐證出處，並比較歷次修訂。

**核對 NIST 最新版本。** 下列指令下載公開目錄，與[固定版本的控制措施](research/decision/control-pins.json)比對。案件資料留在本機。來源更新後，比對結果可能改變。

~~~sh
.venv/bin/python -m wse.standards --latest
~~~

若目錄變動或無法取得而需要複核，比對指令會以代碼 1 結束。請查看 JSON 中的 `reviewChecks`。

## 命令列與 JSON

[商務指令與協定](docs/COMMERCE.zh-Hant.md) · [兩筆融資與銀行獨立審單期限](research/commerce/record/facility.md) · [重現測試](research/commerce/VERIFY.md)

### 依買方內規審查預付款

`--treasury` 是獨立的審查指令。在原有的預付款查核之外，另依買方內規核對[交易對手與合約的 5 項條件](docs/TREASURY-PARTY.md)及[資金與供料的 7 項條件](docs/TREASURY-CAPITAL.md)。以下指令會重算[模擬申請](cases/treasury/limit.json)，再用同一套執行檔驗證儲存的結果。

~~~sh
out=$(mktemp -d)
./scripts/review --treasury cases/treasury/limit.json > "$out/result.json"
./scripts/review --treasury cases/treasury/limit.json --verify "$out/result.json"
~~~

[完整結果](runs/treasury/limit.json)中的 `status` 記錄截止日當時的判定，最外層的 `handoff` 指出目前該怎麼做。本例超過曝險上限（`gross-limit`），須暫緩提案（`hold-proposal`）。驗證成功只表示可以重現結果，無法確認檔案是否為最新版，也不授權付款。

[JSON 結構規格](docs/treasury-v1.json) · [在兩個日期覆核同一份檔案](runs/treasury/README.md) · [測試與限制](research/treasury/README.md)

**實驗結果如何？** 在付款事實相同的六組案例中，收緊董事會限額後，四組改變了下一步，六組都新增暫緩理由。[比較兩套限額](docs/atlas/README.zh-Hant.md#mandates) · [重現結果與初次失敗的案例](research/treasury/publication.md#繁體中文)

### 決策 API

**同一套[本機介面](docs/ROUTE.md#本機決策介面)支援八種審查流程。** 以下指令會重跑[原有的供應商預付款審查](cases/route/advance.json)，不含買方新增的查核。命令列與同源本機 API 會回傳相同的[審查結果](runs/route/advance.json)。

~~~sh
./scripts/review --route cases/route/advance.json > result.json
~~~

先看最外層的 `handoff`。本例超過曝險上限（`gross-limit`），須暫緩提案（`hold-proposal`）。若資料已有後續變更，即使 12 月 14 日當時可送核，重看當天也只會要求重審（`reassess`）。任何結果均不授權付款。[欄位及錯誤格式](docs/decision-route-v1.json) · [測試重送、過期資料與延遲回覆](docs/REPLAY-CONTRACT.md#重送預付款審查)

安裝前可先查閱 [JSON 欄位說明](docs/decision-brief-v1.json)，內容與 `--brief --describe` 的輸出一致。以下指令可重跑[供應訂單測試檔](runs/chain/change.json)，也可換成自己儲存的訂單。

~~~sh
./scripts/review --brief supply - < runs/chain/change.json > brief.json
~~~

[介面規格](docs/EXECUTIVE.md#integration-contract)涵蓋供應訂單、買方要求的聲明、設備、設計資料及試用展延。預設輸出一個雙語 `decision-brief/1` 物件。**結束代碼 0 只表示評估成功執行。** 派送工作前請先讀取 `handoff`。

- `seek-evidence` 表示仍待釐清或補件。`hold-proposal` 表示已有不利判定，應暫緩提案。
- `reassess` 表示案件含有晚於截止日的紀錄，需重新評估。`human-review` 表示可送交有權審查的人員。命令列工具不會自動送件。
- `tasks` 列出負責角色與所需佐證。`changes` 區分已補足佐證與移出審查範圍的項目。[保留原始案件檔](docs/DECISION_HISTORY.md)才能重跑。

### 規範來源改版時

NIST 的 OSCAL [v1.5.0](research/decision/prior-catalog.json) 與 [v1.6.0](research/decision/catalog-check.json) 中，WSE 追蹤的三段條文文字都相同，但 `ID.RA-09` 所屬的控制措施紀錄有變動。可比對兩份結果中的 `textSha256` 與 `controlSha256`。

兩份目錄檔都有變動，WSE 因此標出**隔離環境測試**與**軟體版本完整性**，交由審查人員[複核來源](docs/DECISION.md#has-the-equipment-standard-changed)，判斷是否需要修訂政策。復原測試另依 WSE 政策處理，不受這次來源比對影響。請保留原始案件檔及對應版本的程式碼，以便重現判定。

## 評估與驗證

- **XBRL。** [Arelle](adapters/company_ixbrl/README.md) 處理選定的 Form 20-F 申報資料，保留主體、期間、單位、維度與精度。[範疇一匯入介面](adapters/scope_xbrl/README.md)另採 WSE 的 xBRL-JSON 格式。[CycloneDX 1.6](adapters/native/README.md) 與已審閱的文件保留原始佐證出處。
- **Lean 4。** [求值器](engine/Wse/Semantics.lean)執行已建模的規則。[佐證判讀器](engine/Wse/BoardEvidence.lean)的[已驗證定理](engine/Wse/BoardProofs.lean#L106-L115)指出，加入截止日之後才記錄的佐證會保留原先的判定。完成安裝後，可執行 `python3 engine/check_board.py` 查核證明目標。
- **Python 與人工審查。** [Python 介接程式](ARCHITECTURE.md)對應輸入資料、計算成本並產生摘要。適用性、佐證品質及執行權限由人員判斷。形式證明只涵蓋模型中指定的性質，無法鑑定文件真偽或授權執行。

[安裝與驗證](docs/REPOSITORY_SETUP.md) · [來源使用權](docs/SOURCES.md) · [進度](STATUS.md) · [章程](CHARTER.md) · [參與開發](AGENTS.md) · [設計參考 Lean U.S. Law](docs/media/landing/README.md#the-anchor-is-lean-us-law)

本專案為研究軟體，尚未選定全專案適用的授權條款。
