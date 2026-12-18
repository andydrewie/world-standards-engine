# 可驗證的全球商務

**World Standards Engine｜第二期研究資料庫｜2026 年 12 月 17 日** · [English](README.md)

**輝達能否及時做出更好的決策？** 公開資料足以支持提早做壓力測試，卻無法指出哪筆損失原可避免。WSE 最值得試的是一個更具體的問題。承諾交付資金或設備前，能否先查明誰會受益、哪些條款仍適用，以及最後還能改變決定的時點？

[執行摘要](ASSESSMENT.zh-Hant.md) · [輝達研究](NVIDIA.zh-Hant.md) · [試一筆交易](../../docs/COMMERCE.zh-Hant.md) · [圖解集](../../docs/atlas/commerce/README.zh-Hant.md) · [重現結果](VERIFY.md)

## 從手邊的決策讀起

| 你的角色 | 先讀 | 再挑戰結論 |
| --- | --- | --- |
| 創辦人 | [哪種判斷值得長期投入？](JUDGMENT.zh-Hant.md) | [企業已有工具，還會付費嗎？](net-benefit/zh-Hant.md) |
| 主管或授信人員 | [匯出前還有時間嗎？](wire-test/zh-Hant.md) | [改動最低動撥額、時間或佐證](minimum-test/zh-Hant.md) |
| 工程師 | [執行範例並讀交換規格](../../docs/COMMERCE-PROTOCOL.zh-Hant.md) | [用另一種程式語言驗讀](consumer/README.zh-Hant.md) |
| 法務或稽核 | [訂單漏掉的作業角色](role-join/README.zh-Hant.md) | [核對法源與範圍](regimes/README.md)，再讀[未達標的測試](challenge-current/README.md) |
| 研究者 | [按時點比較](NVIDIA.zh-Hant.md) | [核對時序](record/counterfactual-reading.md)、[質疑觀察前提](device-bounds/zh-Hant.md)、[檢查封存案例](counterfactual-test/README.md) |

## 如何解讀

* **文獻紀錄。** 註明日期及來源，只支持特定主張。真實的申報文件也會含有估計或未查證的聲明。公司有往來，不能逕行推定某批貨的流向。
* **可執行。** 指定的虛構請求可以在本機產生可檢查的結果。形式證明只涵蓋列明的命題。專業解讀、授權與實際行動仍由人負責。
* **實驗。** 包括隱藏的情境、權限、虛構交易對手、成本假設、資訊擷取及收件憑證。程式不具交易權限。
* **待研究。** 機構是否願意分享、相較現行流程增加多少價值、能否可靠整合、是否有人付費，都還需要證據。[四個面向](JUDGMENT.zh-Hant.md)讓負面結果也能貢獻知識。

各研究保留各自的時點、輸入和限制。最新判讀見[執行摘要](ASSESSMENT.zh-Hant.md)，歷次成績與失敗版本仍可查閱。原始服務試驗須連同[股東與設備所有人的勘誤](record/interests.md)一起讀。內部檔案可能包含不得提供給對方的資料及連結。只使用虛構檔案。

## 研究目錄

以下連結從各研究的論證或成績開始，並可循文內連結找到程式、證據與驗證方法。優先連至繁體中文版，部分專業工作底稿及程式保留英文。多項研究可能重複使用同一筆交易，不能把題數相加估計真實錯誤率。

<!-- study index -->

### 輝達在當時可能知道什麼？

* [分開核對 H20、H200 揭露與會計期間](nvidia/zh-Hant.md)
* [中國以外的銷售收回原始成本了嗎？](sale-basis/README.md)
* [核對稅額調整與非公認會計原則口徑變動](after-tax/README.md)
* [檢查期限內仍能採取行動的案件數](referee/README.md)
* [尋找明確點名 H20 的預警](precursor/README.md)
* [用薪酬決策等紀錄反駁預警優勢](option-falsification/README.md)
* [按實際公開日讀美國證管會往來文件](edgar-clock/README.md)
* [期初預付款能約束哪些估計？](net-actual/README.md)
* [區分資金空間與可行救濟](nv-finance/zh-Hant.md)
* [核對許可、證詞、案件與 Fleet 版本](nv-controls/zh-Hant.md)
* [分開處分、指控、當事人與地址](adjudication/zh-Hant.md)
* [質疑能替公司省下損失的主張](nv-critique/zh-Hant.md)

### 供應鏈有哪些關係能成立？

* [五筆觀察、兩份檔案，如何追溯到同一篇公告？](record/public-receipts.zh-Hant.md)
* [核對晶圓、記憶體、封裝、測試佐證](nv-upstream/zh-Hant.md)
* [分清系統、通路、雲端及機房營運方](nv-downstream/README.zh-Hant.md)
* [有佐證才連結機架、發票與融資契約](bridges/zh-Hant.md)
* [先讀名單原文，再判斷能否建立關係](mentions/mentions.md)
* [檢查含時點的關係紀錄](nv-findings/ecosystem.json)
* [追查來源與權限](nv-findings/sources.json)
* [切換角色與資訊日](replay/zh-Hant.md)
* [找出提早採用或無權使用的資料](replay-audit/zh-Hant.md)
* [哪個法人有權收款？](counterparty/zh-Hant.md)
* [核對實際收貨單位和更正紀錄](trace/README.zh-Hant.md)

### 哪些管制會影響本次交付？

* [分清強制規則與篩查問題](regimes/README.md)
* [沿著每段移轉查當地主管機關](regimes/jurisdictions.md)
* [檢驗法律解讀與公告時點](legal-review/README.md)
* [依適用版本查算力總量條文](quantity-law/NOTE.md)
* [買方欄位漏了哪些人？](roletrial/README.zh-Hant.md)
* [少數股東同時負責加工](opinion-audit/摘要.md)
* [重現十項作業角色的遺漏](role-join/README.zh-Hant.md)
* [查核背後委託人與遠端使用情形](principal-test/assessment.md)
* [檢驗設備和工作負載欄位的推論界限](device-bounds/zh-Hant.md)
* [先讀封存試驗的覆核身分更正](record/interests.md)
* [下一筆訂單前，服務商能證明哪些事？](participation/zh-Hant.md)
* [關閉新啟動權限後，既有分配是否結束？](continuation/zh-Hant.md)
* [查閱權到期後，如何保留異議與更正？](objection/zh-Hant.md)
* [異議回執遺失或回復到舊備份，會發生什麼事？](custody/zh-Hant.md)
* [核算遺漏異議、誤攔與處置透露的資訊](objection-test/README.md)
* [重現初次漏列的九項觀察與修正後的評分](continuation-test/README.md)
* [營運方填錯角色的異議，是否應暫停處理？](attribution/README.md)
* [分開查明閒置權利與實際對外服務](rights-test/zh-Hant.md)

### 多一份證據有什麼用？

* [先查既有系統曾經留下什麼](desk-counterevidence/findings.md)
* [讓現行工具在合理條件下接受比較](incumbents/zh-Hant.md)
* [用既有資料庫重建同一項核對](incumbent-join/README.md)
* [用封存案例比較四種條件](counterfactual-test/README.md)
* [逐日變更權限，含雙方都看不到的事實](experiments/zh-Hant.md)
* [與更嚴謹的既有流程比較時效](crit-synthesis/README.md)
* [估算一次到期前的虛構選擇](option/zh-Hant.md)
* [計算額外收益與誤報代價](net-benefit/zh-Hant.md)
* [拿掉設備訊號，改用另一種排班](value-audit/README.md)
* [檢查歷年排放、用電和確信範圍](nv-environment/zh-Hant.md)
* [核對能源、良率與物流界限](operations/README.zh-Hant.md)
* [量測誤差能否翻轉結論？](meter-risk/README.md)

### 哪筆承諾還能改？

* [比較各種融資與風險](finance/zh-Hant.md)
* [重建晶圓合約、借款和重整](finance/wolfspeed.md)
* [測試回收、中斷、市價及替代方案](finance/economics.md)
* [確認會計與確信界限](finance/accounting.md)
* [租期改變一天，還款時點如何變？](lease/zh-Hant.md)
* [按成本基礎覆核申請動撥額](draw-test/README.md)
* [借款人能否實際動用算出的上限？](minimum-test/zh-Hant.md)
* [分開匯款和收到匯款通知的時間](wire-test/zh-Hant.md)
* [同一筆回收款是否被重複計入？](facility-test/zh-Hant.md)
* [對照融資與銀行審查的處置](joins/README.md)
* [抓出相同總額下互抵的差異](basis-test/assessment.md)
* [以共用上限核對多筆訂單](balance-test/assessment.md)
* [測試同時申請和重試](desk-race/README.zh-Hant.md)
* [驗證共用額度的特定性質](limit-proof/zh-Hant.md)
* [查明遺漏的中間版本](history-trial/README.md)
* [與試算表及持續維護的登記簿比較](history-econ/README.md)

### 誰可以採信哪個答案？

* [只要求對方有權提供的資料](permission/zh-Hant.md)
* [測試多次回答合併後洩露的資訊](privacy/zh-Hant.md)
* [驗證限定對象的簽章收據與重送](receiver/zh-Hant.md)
* [分開發出、收到和解除暫停通知](notice/zh-Hant.md)
* [挑戰收件覆核流程](notice-test/README.md)
* [逐一檢查不同收件者的畫面](disclosure-test/zh-Hant.md)
* [測試看不到異議的後果](crosscheck/README.md)
* [比較閱讀成本與捏造門檻](asymmetry/zh-Hant.md)
* [核對機器擷取與人工確認](capture/zh-Hant.md)

### 哪些主張經得起檢驗？

* [讀首次盲測與人工智慧對照](challenge/README.md)
* [以原件重評，查看兩次誤報](challenge-current/README.md)
* [現有資料能否消除這兩個誤報？](g3-credit/README.md)
* [只改動一項關鍵條件](extensions/README.md)
* [檢查分流核心與證明範圍](formal/README.md)
* [檢驗兩筆預付與雙方都不知道的事實](assurance/zh-Hant.md)
* [用另一種程式語言讀取決策紀錄](consumer/README.zh-Hant.md)
* [查閱初始盤點與原有界限](record/baseline.md)
* [檢查開發前的驗收約定](record/acceptance.md)
* [追溯架構決定](record/decisions.md)
* [查閱工作進度與待辦事項](record/work.md)
