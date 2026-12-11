# 2454-modem-claim

[Decision file](../../../cases/tw20/issuers/2454.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | review-required | unresolved |
| 2026-12-19 | ready-within-assessed-scope | satisfied |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "2454-modem-claim", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Can the brief quote a 7 Gbps downlink ceiling?

**Review required** · MediaTek · TWSE 2454 · 84149961

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Quote the attributed modem maximum
- **Ready within scope** · Leave the throughput field blank pending review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

MediaTek Dimensity 9500s modem feature sheet for a hypothetical handset bid. No carrier or end-device measurement is asserted.

A simulated sales review permits an attributed maximum only if it exactly matches the published ceiling and the bid retains the limiting language.

The Release-17 feature list states an upper bound of 7 Gbps with 4CC-CA support. That bound cannot support a guaranteed rate or an 8500 claim.

**Assumptions** · The draft bid field is the exact advertised maximum, 7 Gbps. A separate wording review covers both languages.

## Public evidence and simulated comparisons

### Published maximum matches 7 Gbps

**Met** · Supported · matched

2026-01-15 · MediaTek Dimensity 9500s Release-17 modem, advertised ceiling · Advertised downlink upper bound

7 Gbps × 1 · `7 = 7`

Correct the cited maximum if it differs. Never treat the bound as a measurement.

[2454-mt-dim](https://www.mediatek.com/press-room/mediatek-unveils-dimensity-9500s-and-dimensity-8500-to-propel-performance-gaming-and-efficiency-in-flagship-and-premium-smartphones) · 2026-01-15 product announcement · Dimensity 9500s features, Release-17 modem bullet · 2026-01-15

SHA-256 `90596196e2155876167b00263374f917e5515662d3bf2c23db5bae21f5e0c29f`

## Simulated control evidence

**Unresolved** · Approved bilingual copy identifies 9500s and preserves the maximum qualifier

Product communications reviewer · Conflicting · matched · requirement-evidence-conflicting

Scenario change · none

If the record needs resolution · Reconcile the bid and specification, remove any minimum-rate wording and obtain a fresh translation review.

## Limits

Network availability, actual throughput and rights to use third-party marks are separate issues.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2454-modem-claim · tw-portfolio/1.0

`TW-5035f7e222564dd97feaf2e9c0d3cbfda883a5badb148c483977f30f7473ac4a`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `d3c84c5f0552a44193f6233435416bffb066d2136b74dd519e9f8d03bdcef2f1`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 簡報可引用 7 Gbps 下行速率上限嗎？

**待複核** · 聯發科技股份有限公司 · TWSE 2454 · 84149961

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 引述註明出處的數據機速率上限
- **評估範圍內可行** · 暫留速率欄位空白，等待覆核

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設手機標案所用的聯發科天璣 9500s 數據機規格，不宣稱電信網路或終端實測值。

假設銷售審核規則只允許引用與公布上限完全相符、且保留限制用語的規格。

Release-17 功能表列出支援 4CC-CA 與 7 Gbps 上限，不支持保證速率或套用至 8500。

**假設** · 假設投標欄位須填寫公告的確切最高值 7 Gbps，另需雙語文字審查。

## 公開資料與模擬比較

### 公開上限符合 7 Gbps

**符合** · 支持 · matched

2026-01-15 · 聯發科天璣 9500s Release-17 數據機標示上限 · Advertised downlink upper bound

7 Gbps × 1 · `7 = 7`

引用值不同時須更正，不可把上限當成實測值。

[2454-mt-dim](https://www.mediatek.com/press-room/mediatek-unveils-dimensity-9500s-and-dimensity-8500-to-propel-performance-gaming-and-efficiency-in-flagship-and-premium-smartphones) · 2026-01-15 product announcement · Dimensity 9500s features, Release-17 modem bullet · 2026-01-15

SHA-256 `90596196e2155876167b00263374f917e5515662d3bf2c23db5bae21f5e0c29f`

## 模擬控制證據

**未釐清** · 核准的雙語稿已指明 9500s 並保留最高速率限定語

產品資訊覆核人 · 矛盾 · matched · requirement-evidence-conflicting

情境調整 · none

若證據尚待釐清 · 核對投標稿及規格，移除最低保證速率字樣並重新審核譯文。

## 限制

網路可用性、實際吞吐量與第三方商標使用權須另議。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2454-modem-claim · tw-portfolio/1.0

`TW-5035f7e222564dd97feaf2e9c0d3cbfda883a5badb148c483977f30f7473ac4a`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `d3c84c5f0552a44193f6233435416bffb066d2136b74dd519e9f8d03bdcef2f1`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Can the brief quote a 7 Gbps downlink ceiling?

**Ready within scope** · MediaTek · TWSE 2454 · 84149961

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Quote the attributed modem maximum
- **Ready within scope** · Leave the throughput field blank pending review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

MediaTek Dimensity 9500s modem feature sheet for a hypothetical handset bid. No carrier or end-device measurement is asserted.

A simulated sales review permits an attributed maximum only if it exactly matches the published ceiling and the bid retains the limiting language.

The Release-17 feature list states an upper bound of 7 Gbps with 4CC-CA support. That bound cannot support a guaranteed rate or an 8500 claim.

**Assumptions** · The draft bid field is the exact advertised maximum, 7 Gbps. A separate wording review covers both languages.

## Public evidence and simulated comparisons

### Published maximum matches 7 Gbps

**Met** · Supported · matched

2026-01-15 · MediaTek Dimensity 9500s Release-17 modem, advertised ceiling · Advertised downlink upper bound

7 Gbps × 1 · `7 = 7`

Correct the cited maximum if it differs. Never treat the bound as a measurement.

[2454-mt-dim](https://www.mediatek.com/press-room/mediatek-unveils-dimensity-9500s-and-dimensity-8500-to-propel-performance-gaming-and-efficiency-in-flagship-and-premium-smartphones) · 2026-01-15 product announcement · Dimensity 9500s features, Release-17 modem bullet · 2026-01-15

SHA-256 `90596196e2155876167b00263374f917e5515662d3bf2c23db5bae21f5e0c29f`

## Simulated control evidence

**Met** · Approved bilingual copy identifies 9500s and preserves the maximum qualifier

Product communications reviewer · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Reconcile the bid and specification, remove any minimum-rate wording and obtain a fresh translation review.

## Limits

Network availability, actual throughput and rights to use third-party marks are separate issues.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2454-modem-claim · tw-portfolio/1.0

`TW-5790c5e165f8e8164a8438d16b474da3be16609f411a6ae1dc23758e55318f67`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `a28d046205107578cf9b12d9a9b475a84a5fdd8ce14c6926fdc3c22d613567a6`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 簡報可引用 7 Gbps 下行速率上限嗎？

**評估範圍內可行** · 聯發科技股份有限公司 · TWSE 2454 · 84149961

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 引述註明出處的數據機速率上限
- **評估範圍內可行** · 暫留速率欄位空白，等待覆核

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設手機標案所用的聯發科天璣 9500s 數據機規格，不宣稱電信網路或終端實測值。

假設銷售審核規則只允許引用與公布上限完全相符、且保留限制用語的規格。

Release-17 功能表列出支援 4CC-CA 與 7 Gbps 上限，不支持保證速率或套用至 8500。

**假設** · 假設投標欄位須填寫公告的確切最高值 7 Gbps，另需雙語文字審查。

## 公開資料與模擬比較

### 公開上限符合 7 Gbps

**符合** · 支持 · matched

2026-01-15 · 聯發科天璣 9500s Release-17 數據機標示上限 · Advertised downlink upper bound

7 Gbps × 1 · `7 = 7`

引用值不同時須更正，不可把上限當成實測值。

[2454-mt-dim](https://www.mediatek.com/press-room/mediatek-unveils-dimensity-9500s-and-dimensity-8500-to-propel-performance-gaming-and-efficiency-in-flagship-and-premium-smartphones) · 2026-01-15 product announcement · Dimensity 9500s features, Release-17 modem bullet · 2026-01-15

SHA-256 `90596196e2155876167b00263374f917e5515662d3bf2c23db5bae21f5e0c29f`

## 模擬控制證據

**符合** · 核准的雙語稿已指明 9500s 並保留最高速率限定語

產品資訊覆核人 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 核對投標稿及規格，移除最低保證速率字樣並重新審核譯文。

## 限制

網路可用性、實際吞吐量與第三方商標使用權須另議。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2454-modem-claim · tw-portfolio/1.0

`TW-5790c5e165f8e8164a8438d16b474da3be16609f411a6ae1dc23758e55318f67`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `a28d046205107578cf9b12d9a9b475a84a5fdd8ce14c6926fdc3c22d613567a6`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Can the brief quote a 7 Gbps downlink ceiling?

**Review required** · MediaTek · TWSE 2454 · 84149961

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Quote the attributed modem maximum
- **Ready within scope** · Leave the throughput field blank pending review

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

MediaTek Dimensity 9500s modem feature sheet for a hypothetical handset bid. No carrier or end-device measurement is asserted.

A simulated sales review permits an attributed maximum only if it exactly matches the published ceiling and the bid retains the limiting language.

The Release-17 feature list states an upper bound of 7 Gbps with 4CC-CA support. That bound cannot support a guaranteed rate or an 8500 claim.

**Assumptions** · The draft bid field is the exact advertised maximum, 7 Gbps. A separate wording review covers both languages.

## Public evidence and simulated comparisons

### Published maximum matches 7 Gbps

**Met** · Supported · matched

2026-01-15 · MediaTek Dimensity 9500s Release-17 modem, advertised ceiling · Advertised downlink upper bound

7 Gbps × 1 · `7 = 7`

Correct the cited maximum if it differs. Never treat the bound as a measurement.

[2454-mt-dim](https://www.mediatek.com/press-room/mediatek-unveils-dimensity-9500s-and-dimensity-8500-to-propel-performance-gaming-and-efficiency-in-flagship-and-premium-smartphones) · 2026-01-15 product announcement · Dimensity 9500s features, Release-17 modem bullet · 2026-01-15

SHA-256 `90596196e2155876167b00263374f917e5515662d3bf2c23db5bae21f5e0c29f`

## Simulated control evidence

**Unresolved** · Approved bilingual copy identifies 9500s and preserves the maximum qualifier

Product communications reviewer · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Reconcile the bid and specification, remove any minimum-rate wording and obtain a fresh translation review.

## Limits

Network availability, actual throughput and rights to use third-party marks are separate issues.

Unverified site, legal or professional requirements remain outside this review.

## Trace

2454-modem-claim · tw-portfolio/1.0

`TW-0933b24f9cebfb663fd96ba2f431151a229449c9f02ca44af16bac4bccb6ca8d`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `7eca8beb640d0fc5465bd9f58d15d961ea913d533790bedc2c2b0b11d4f9bdeb`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 簡報可引用 7 Gbps 下行速率上限嗎？

**待複核** · 聯發科技股份有限公司 · TWSE 2454 · 84149961

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 引述註明出處的數據機速率上限
- **評估範圍內可行** · 暫留速率欄位空白，等待覆核

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

假設手機標案所用的聯發科天璣 9500s 數據機規格，不宣稱電信網路或終端實測值。

假設銷售審核規則只允許引用與公布上限完全相符、且保留限制用語的規格。

Release-17 功能表列出支援 4CC-CA 與 7 Gbps 上限，不支持保證速率或套用至 8500。

**假設** · 假設投標欄位須填寫公告的確切最高值 7 Gbps，另需雙語文字審查。

## 公開資料與模擬比較

### 公開上限符合 7 Gbps

**符合** · 支持 · matched

2026-01-15 · 聯發科天璣 9500s Release-17 數據機標示上限 · Advertised downlink upper bound

7 Gbps × 1 · `7 = 7`

引用值不同時須更正，不可把上限當成實測值。

[2454-mt-dim](https://www.mediatek.com/press-room/mediatek-unveils-dimensity-9500s-and-dimensity-8500-to-propel-performance-gaming-and-efficiency-in-flagship-and-premium-smartphones) · 2026-01-15 product announcement · Dimensity 9500s features, Release-17 modem bullet · 2026-01-15

SHA-256 `90596196e2155876167b00263374f917e5515662d3bf2c23db5bae21f5e0c29f`

## 模擬控制證據

**未釐清** · 核准的雙語稿已指明 9500s 並保留最高速率限定語

產品資訊覆核人 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 核對投標稿及規格，移除最低保證速率字樣並重新審核譯文。

## 限制

網路可用性、實際吞吐量與第三方商標使用權須另議。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

2454-modem-claim · tw-portfolio/1.0

`TW-0933b24f9cebfb663fd96ba2f431151a229449c9f02ca44af16bac4bccb6ca8d`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `7eca8beb640d0fc5465bd9f58d15d961ea913d533790bedc2c2b0b11d4f9bdeb`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
