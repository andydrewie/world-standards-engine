# 2454-scheduler

[Decision file](../../../cases/tw20/issuers/2454.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | ready-within-assessed-scope | satisfied |
| 2026-12-19 | blocked-under-assessed-rules | blocked |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2454-scheduler", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Can the eight-core scheduler image enter integration?

**Ready within scope** · MediaTek · TWSE 2454 · 84149961

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Accept B8 for integration testing
- **Ready within scope** · Hold B8 and review its CPU map offline

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

MediaTek Dimensity 8500 in a fictional smartphone reference board. Only the CPU topology and board image handover are assessed.

A simulated integration lab admits a pinned build only when the published CPU topology matches its fixed core map and the submitted image passes board checks.

The 8500 disclosure lists eight Cortex-A725 cores. The adjacent 9500s description uses a different mix. Device identity must match before comparing counts.

**Assumptions** · Build B8 has eight fixed A725 worker slots and no dynamic remapping. The board and build are hypothetical.

## Public evidence and simulated comparisons

### Exactly eight Cortex-A725 cores

**Met** · Supported · matched

2026-01-15 · MediaTek Dimensity 8500 CPU · Cortex-A725 core count

8 cores × 1 · `8 = 8`

A different count requires a new scheduler map before integration.

[2454-mt-dim](https://www.mediatek.com/press-room/mediatek-unveils-dimensity-9500s-and-dimensity-8500-to-propel-performance-gaming-and-efficiency-in-flagship-and-premium-smartphones) · 2026-01-15 product announcement · Dimensity 8500 section, first paragraph · 2026-01-15

SHA-256 `90596196e2155876167b00263374f917e5515662d3bf2c23db5bae21f5e0c29f`

## Simulated control evidence

**Met** · Board bring-up log and image digest agree with the signed B8 manifest

Platform release engineer · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Match the build digest and observed core enumeration to the signed manifest for this board revision.

## Limits

Thermal behavior, modem operation and field reliability remain untested.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2454-scheduler · tw-portfolio/1.0

`TW-95e9bf75e6d34f7b3d08fdbde9dc0b405445d039fe0833804fe992da47b7169b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `21bf79703238794f7a545bdf09c397299e0a96bbbec9d95fe27fcba5afb5f04c`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 八核心排程映像檔可送交整合嗎？

**評估範圍內可行** · 聯發科技股份有限公司 · TWSE 2454 · 84149961

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 接受 B8 進入整合測試
- **評估範圍內可行** · 暫停 B8 移交，離線審閱核心配置

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

聯發科天璣 8500 搭配假設的手機參考板。僅評估 CPU 拓撲與板端映像檔移交。

假設整合實驗室要求公開 CPU 拓撲符合固定核心配置，且指定映像檔通過板端檢查。

8500 資料列出八顆 Cortex-A725 核心。相鄰的 9500s 採不同組合，須先確認型號才能比對核心數。

**假設** · 假設 B8 版本固定配置八個 A725 工作槽且不支援動態重配。參考板與版本均為假設。

## 公開資料與模擬比較

### 恰有八顆 Cortex-A725 核心

**符合** · 支持 · matched

2026-01-15 · 聯發科天璣 8500 處理器 · Cortex-A725 core count

8 cores × 1 · `8 = 8`

核心數不同時須先重製排程配置。

[2454-mt-dim](https://www.mediatek.com/press-room/mediatek-unveils-dimensity-9500s-and-dimensity-8500-to-propel-performance-gaming-and-efficiency-in-flagship-and-premium-smartphones) · 2026-01-15 product announcement · Dimensity 8500 section, first paragraph · 2026-01-15

SHA-256 `90596196e2155876167b00263374f917e5515662d3bf2c23db5bae21f5e0c29f`

## 模擬控制證據

**符合** · 板端啟動紀錄與映像檔摘要均符合 B8 簽署清單

平台版本工程師 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 以本版參考板的簽署清單核對映像檔摘要及實測核心枚舉。

## 限制

尚未驗證溫升、數據機運作與現場可靠度。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2454-scheduler · tw-portfolio/1.0

`TW-95e9bf75e6d34f7b3d08fdbde9dc0b405445d039fe0833804fe992da47b7169b`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `21bf79703238794f7a545bdf09c397299e0a96bbbec9d95fe27fcba5afb5f04c`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Can the eight-core scheduler image enter integration?

**Blocked** · MediaTek · TWSE 2454 · 84149961

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Blocked** · Accept B8 for integration testing
- **Ready within scope** · Hold B8 and review its CPU map offline

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

MediaTek Dimensity 8500 in a fictional smartphone reference board. Only the CPU topology and board image handover are assessed.

A simulated integration lab admits a pinned build only when the published CPU topology matches its fixed core map and the submitted image passes board checks.

The 8500 disclosure lists eight Cortex-A725 cores. The adjacent 9500s description uses a different mix. Device identity must match before comparing counts.

**Assumptions** · Build B8 has eight fixed A725 worker slots and no dynamic remapping. The board and build are hypothetical.

## Public evidence and simulated comparisons

### Exactly eight Cortex-A725 cores

**Met** · Supported · matched

2026-01-15 · MediaTek Dimensity 8500 CPU · Cortex-A725 core count

8 cores × 1 · `8 = 8`

A different count requires a new scheduler map before integration.

[2454-mt-dim](https://www.mediatek.com/press-room/mediatek-unveils-dimensity-9500s-and-dimensity-8500-to-propel-performance-gaming-and-efficiency-in-flagship-and-premium-smartphones) · 2026-01-15 product announcement · Dimensity 8500 section, first paragraph · 2026-01-15

SHA-256 `90596196e2155876167b00263374f917e5515662d3bf2c23db5bae21f5e0c29f`

## Simulated control evidence

**Blocked** · Board bring-up log and image digest agree with the signed B8 manifest

Platform release engineer · Adverse · matched · mandatory-constraint-unmet

Scenario change · none

If the record needs resolution · Match the build digest and observed core enumeration to the signed manifest for this board revision.

## Limits

Thermal behavior, modem operation and field reliability remain untested.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2454-scheduler · tw-portfolio/1.0

`TW-1d2ef1a193d3b3cb012a31cc19aca49e7a394855159a07337bb99fcdf53d76cd`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `01e56938e9476b934d1a70fe0abbe94264ac984d52a9714fef8bab9fa6e38955`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 八核心排程映像檔可送交整合嗎？

**受阻** · 聯發科技股份有限公司 · TWSE 2454 · 84149961

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **受阻** · 接受 B8 進入整合測試
- **評估範圍內可行** · 暫停 B8 移交，離線審閱核心配置

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

聯發科天璣 8500 搭配假設的手機參考板。僅評估 CPU 拓撲與板端映像檔移交。

假設整合實驗室要求公開 CPU 拓撲符合固定核心配置，且指定映像檔通過板端檢查。

8500 資料列出八顆 Cortex-A725 核心。相鄰的 9500s 採不同組合，須先確認型號才能比對核心數。

**假設** · 假設 B8 版本固定配置八個 A725 工作槽且不支援動態重配。參考板與版本均為假設。

## 公開資料與模擬比較

### 恰有八顆 Cortex-A725 核心

**符合** · 支持 · matched

2026-01-15 · 聯發科天璣 8500 處理器 · Cortex-A725 core count

8 cores × 1 · `8 = 8`

核心數不同時須先重製排程配置。

[2454-mt-dim](https://www.mediatek.com/press-room/mediatek-unveils-dimensity-9500s-and-dimensity-8500-to-propel-performance-gaming-and-efficiency-in-flagship-and-premium-smartphones) · 2026-01-15 product announcement · Dimensity 8500 section, first paragraph · 2026-01-15

SHA-256 `90596196e2155876167b00263374f917e5515662d3bf2c23db5bae21f5e0c29f`

## 模擬控制證據

**受阻** · 板端啟動紀錄與映像檔摘要均符合 B8 簽署清單

平台版本工程師 · 不支持 · matched · mandatory-constraint-unmet

情境調整 · none

若證據尚待釐清 · 以本版參考板的簽署清單核對映像檔摘要及實測核心枚舉。

## 限制

尚未驗證溫升、數據機運作與現場可靠度。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2454-scheduler · tw-portfolio/1.0

`TW-1d2ef1a193d3b3cb012a31cc19aca49e7a394855159a07337bb99fcdf53d76cd`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `01e56938e9476b934d1a70fe0abbe94264ac984d52a9714fef8bab9fa6e38955`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Can the eight-core scheduler image enter integration?

**Review required** · MediaTek · TWSE 2454 · 84149961

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Accept B8 for integration testing
- **Ready within scope** · Hold B8 and review its CPU map offline

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

MediaTek Dimensity 8500 in a fictional smartphone reference board. Only the CPU topology and board image handover are assessed.

A simulated integration lab admits a pinned build only when the published CPU topology matches its fixed core map and the submitted image passes board checks.

The 8500 disclosure lists eight Cortex-A725 cores. The adjacent 9500s description uses a different mix. Device identity must match before comparing counts.

**Assumptions** · Build B8 has eight fixed A725 worker slots and no dynamic remapping. The board and build are hypothetical.

## Public evidence and simulated comparisons

### Exactly eight Cortex-A725 cores

**Met** · Supported · matched

2026-01-15 · MediaTek Dimensity 8500 CPU · Cortex-A725 core count

8 cores × 1 · `8 = 8`

A different count requires a new scheduler map before integration.

[2454-mt-dim](https://www.mediatek.com/press-room/mediatek-unveils-dimensity-9500s-and-dimensity-8500-to-propel-performance-gaming-and-efficiency-in-flagship-and-premium-smartphones) · 2026-01-15 product announcement · Dimensity 8500 section, first paragraph · 2026-01-15

SHA-256 `90596196e2155876167b00263374f917e5515662d3bf2c23db5bae21f5e0c29f`

## Simulated control evidence

**Unresolved** · Board bring-up log and image digest agree with the signed B8 manifest

Platform release engineer · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Match the build digest and observed core enumeration to the signed manifest for this board revision.

## Limits

Thermal behavior, modem operation and field reliability remain untested.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2454-scheduler · tw-portfolio/1.0

`TW-5c973e96aa7a67132a8909291b0f954e2e14e47ada77af0592c1529fefc73a57`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `3c2d543536c3c3cc893a4eaf06ab1931d43e10ba0ac7a210f92c9f51c9c564a5`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 八核心排程映像檔可送交整合嗎？

**待複核** · 聯發科技股份有限公司 · TWSE 2454 · 84149961

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 接受 B8 進入整合測試
- **評估範圍內可行** · 暫停 B8 移交，離線審閱核心配置

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

聯發科天璣 8500 搭配假設的手機參考板。僅評估 CPU 拓撲與板端映像檔移交。

假設整合實驗室要求公開 CPU 拓撲符合固定核心配置，且指定映像檔通過板端檢查。

8500 資料列出八顆 Cortex-A725 核心。相鄰的 9500s 採不同組合，須先確認型號才能比對核心數。

**假設** · 假設 B8 版本固定配置八個 A725 工作槽且不支援動態重配。參考板與版本均為假設。

## 公開資料與模擬比較

### 恰有八顆 Cortex-A725 核心

**符合** · 支持 · matched

2026-01-15 · 聯發科天璣 8500 處理器 · Cortex-A725 core count

8 cores × 1 · `8 = 8`

核心數不同時須先重製排程配置。

[2454-mt-dim](https://www.mediatek.com/press-room/mediatek-unveils-dimensity-9500s-and-dimensity-8500-to-propel-performance-gaming-and-efficiency-in-flagship-and-premium-smartphones) · 2026-01-15 product announcement · Dimensity 8500 section, first paragraph · 2026-01-15

SHA-256 `90596196e2155876167b00263374f917e5515662d3bf2c23db5bae21f5e0c29f`

## 模擬控制證據

**未釐清** · 板端啟動紀錄與映像檔摘要均符合 B8 簽署清單

平台版本工程師 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 以本版參考板的簽署清單核對映像檔摘要及實測核心枚舉。

## 限制

尚未驗證溫升、數據機運作與現場可靠度。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2454-scheduler · tw-portfolio/1.0

`TW-5c973e96aa7a67132a8909291b0f954e2e14e47ada77af0592c1529fefc73a57`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `3c2d543536c3c3cc893a4eaf06ab1931d43e10ba0ac7a210f92c9f51c9c564a5`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
