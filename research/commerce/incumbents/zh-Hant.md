# 現有的貿易管理系統能否做到同樣的事？

[English](README.md) · [22 份一手資料與 31 段指紋](sources.json) · [試算結果](results.json) · [完整情境表](worlds.tsv) · [重跑方法](methods.md)

**先比較選擇性購買資料及增派人員的成本。** 在虛構的三筆訂單中，提早查兩筆共需 610 美元，三筆都提早查需 690 美元。兩個方案都只來得及提出相同的兩項請求，日期也相同。第三筆多花的 80 美元在這個排程下沒有換來額外機會。現有公開證據無法估算 NVIDIA 因採用 WSE 而可節省的金額，也無法證實該公司採用了下列產品。

## 當時已有的能力

| 本研究可採用的版本日期 | 既有工具與能力 | 還須追查 |
|---|---|---|
| 2021 年 4 月 | 美國財政部 OFAC 的制裁名單工具可比對近似名稱，演算法改版後建議重測。[LIST] [VERSION] | 記錄查詢設定、名單版本和人工覆核。相似姓名無法判定實際控制人或出口許可。 |
| 2022 年 4 月 | Descartes 申報資料列出 Visual Compliance 的分類、名單篩查及許可管理，Datamyne 的買賣關係分析，以及 ShipTrack 與行動裝置交付紀錄。[DES] | 同一來源經不同模組轉述仍屬同一觀察。須另查貨批、真正收貨人及後續使用者。 |
| 2023 年 3 月至 7 月 | SAP 披露 Taulia 可獨立及整合使用。新加坡 Trade Finance Registry 可向參與銀行提示疑似重複融資。[SAP] [TFR] | 未出現提示也無法證明所有權、擔保順位或付款責任。 |
| 2024 年 7 月至 8 月 | FedEx 披露包裹追蹤及 SenseAware 位置資訊。Oracle 運輸管理可掃描條碼，也可手動選貨件或省略數量。[FDX] [SCAN] | 要查資料如何取得、包裹與設備如何對應。設備位置仍無法證明誰在使用。 |
| 2024 年 11 月 | Oracle 供應規劃可追查共用零組件造成的限制，示例中 15 列需求關聯只涉及四筆不同的訂單。[PLAN] [PEG] | 先核對實際義務，避免重算。取消權與可回收金額須另查。 |
| 2025 年 1 月 10 日 | Oracle 文件列出名單資料缺漏時的權重設定，區別寄出與送達，並說明採購訂單及變更回覆。[WEIGHT] [MAIL] [POIN] [POOUT] | 核對交易對手設定、訊息格式、版本與收件人權限。回覆採購單本身無法解除限制。 |
| 2025 年 2 月 12 日 | Trade Finance Registry 與 SGTraDex 公布海運提單核對，初期參與者包括 Portcast 和 Ocean Network Express。[BILL] | 約七成參與銀行屬預計使用。既有重複融資查詢逾 18,000 次，不能換算成偵測件數或新服務的實際覆蓋率。 |

[2025 年 1 月 30 日的公開政策訊號](../nv-controls/zh-Hant.md)足以讓既有人員檢視 H20 的存貨、訂單與剩餘彈性。2 月的提單查核不能提前套用。公司事後披露的 4 月 9 日通知在 15 日才見於公開申報，不能把這六天算成軟體的優勢。現行 Microsoft、FedEx、Panjiva 等產品頁面也沒有倒推至當時。

**數位簽章不等於業務完成。** AS2 規範第 7.3.1 節指出，在指定的要求下，即使處理發生錯誤，仍須回傳簽署的收據。[AS2] 應檢查處理結果、訊息對應與完整性。[通知測試](../notice/zh-Hant.md)另須負責人確認正確版本、獨立查核、作成處置及覆核結案。現有的完整共用紀錄與新系統在 630 個人員日檢查中結果相同。只憑寄出紀錄的簡化做法會在 42 個截止日檢查中轉交人工 28 次，前兩者各為八次。

## 何時值得支付差額？

沿用[收貨人爭議](../option/zh-Hant.md)的假設。三筆獨立訂單各有一份 150 美元的雙邊查證，6 月 7 日可用。以 230 美元替代可提前至 4 日。一位審查人員每筆需兩天，最遲 8 日當天提出。另一部門看見第一筆訂單，並未增加一筆可挽回的交易。

| 提早查證筆數 | 查證總成本 | 截止前可提出的請求 | 若三筆都符合條件但買方只能接一筆，相對全用雙邊資料的差額 |
|---:|---:|---|---:|
| 0 | 450 美元 | 無 | 0 |
| 1 | 530 美元 | 第一筆於 6 日 | +99,920 美元 |
| 2 | 610 美元 | 第一筆於 6 日，第二筆於 8 日 | +99,840 美元 |
| 3 | 690 美元 | 同上 | +99,760 美元 |

表中假設一筆有效變更在扣除替代、修約及放棄回收等成本後改善 10 萬美元，尚未扣除審查費。若只有第二筆可行，只提早查第一筆會少 80 美元，查前兩筆則增加 99,840 美元。若全數不可行，提早查三筆就多付 240 美元。這些假設沒有機率權重，也未證明對方會同意。

若兩邊都拿到同樣的三份早期紀錄，假設新方法能把兩天縮成一天，一位人員就能在期限前辦完三筆。既有方法多派一位人員也能全部趕及。在只看期限內能否提出請求的條件下，新方法的額外成本必須低於或等於增派人員的費用才可回本。實際處理速度與價格皆未知。

[事前設計](plan.md)涵蓋八種可行訂單組合與三種替代容量。測試檢查了 40 種排程及 192 列成對比較。各列是互斥或重疊的假設，不可加總。試辦時應分開改變資料、人手與方法，保留拒絕、遲到、撤銷及誤報紀錄。將整合、人工、往來機構負擔、爭議與正常訂單延誤各計一次。若價值來自較容易還原決策，應先以獨立覆核量度工時和實質錯誤。所有測試均無交易執行權。

[AS2]: https://www.rfc-editor.org/rfc/rfc4130.txt
[LIST]: https://ofac.treasury.gov/faqs/246
[VERSION]: https://ofac.treasury.gov/faqs/892
[DES]: https://www.sec.gov/Archives/edgar/data/1050140/000110465922045933/dsgx-20220131xex99d1.htm
[SAP]: https://www.sec.gov/Archives/edgar/data/1000184/000110465923027626/sap-20221231x20f.htm
[TFR]: https://abs.org.sg/docs/library/abs-launches-trade-finance-registry-to-counter-trade-finance-fraud_v3.pdf
[FDX]: https://www.sec.gov/Archives/edgar/data/1048911/000095017024083577/fdx-20240531.htm
[SCAN]: https://docs.oracle.com/en/cloud/saas/readiness/logistics/24b/otm24b/24B-otm-wn-f32885.htm
[PEG]: https://docs.oracle.com/en/cloud/saas/readiness/scm/24b/scp24b/24B-sc-planning-wn-f31792.htm
[PLAN]: https://docs.oracle.com/en/cloud/saas/readiness/scm/24b/scp24b/24B-sc-planning-wn-f31794.htm
[WEIGHT]: https://docs.oracle.com/en/cloud/saas/readiness/logistics/24c/gtm24c/24C-gtm-wn-f33690.htm
[MAIL]: https://docs.oracle.com/en/cloud/saas/readiness/logistics/24c/gtm24c/24C-gtm-wn-f33244.htm
[POIN]: https://docs.oracle.com/en/cloud/saas/readiness/scm/24c/inv24c/24C-inventory-wn-f33000.htm
[POOUT]: https://docs.oracle.com/en/cloud/saas/readiness/scm/24c/inv24c/24C-inventory-wn-f32999.htm
[BILL]: https://abs.org.sg/docs/library/trade-finance-registry-and-sgtradex-further-strengthen-trade-finance-risk-mitigation-with-real-time-bill-of-lading-genuineness-check.pdf
