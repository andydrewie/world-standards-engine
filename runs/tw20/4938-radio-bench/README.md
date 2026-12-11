# 4938-radio-bench

[Decision file](../../../cases/tw20/issuers/4938.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | ready-within-assessed-scope | satisfied |
| 2026-12-19 | blocked-under-assessed-rules | blocked |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "4938-radio-bench", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Reserve a shared test bench for PR2850 qualification?

**Ready within scope** · Pegatron · TWSE 4938 · 28689155

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Ready within scope** · Reserve one internal PR2850 qualification slot
- **Ready within scope** · Defer booking and keep only the channel inventory

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Pegatron 5G, one proposed internal test setup for the PR2850 macro radio. Excludes other radios, live transmission, certification and shipment.

A fictional lab scheduler requires one measurement channel per transmit path. Above the bench’s 20 W standard category the lab must document load compatibility.

The PR2850 listing specifies eight transmit and eight receive paths. Only transmit paths count for this slot. The 40 W designation gives no per-port distribution or input draw.

**Assumptions** · Assume eight simultaneous channels, no multiplexing and a standard 20 W booking category. Scheduling a different power class needs the exact test configuration.

## Public evidence and simulated comparisons

### Transmit paths fit the bench

**Met** · Supported · matched

2026-03-04 · Pegatron 5G PR2850 as advertised · 8T in 8T8R

8 transmit paths × 1 · `8 ≤ 8`

A larger count requires a different bench or a revised test plan.

[pegatron-5g-mwc26](https://5g.pegatroncorp.com/news/18) · Pegatron 5G MWC 2026 announcement, English, 4 March 2026 page · MWC 2026, 5G platforms section, PR2850 specification, 8T8R 40W · 2026-12-12

SHA-256 `0743d63837e891c41befbddb0485ba71039ef60722adfedc710a016f643b328e`

### Power category requires compatibility review

**Control trigger** · Supported · matched

2026-03-04 · Pegatron 5G PR2850 published power designation · 40W

40 W × 1 · `40 > 20`

Use the rating to request a load review. Never multiply it by the channel count without an engineering basis.

[pegatron-5g-mwc26](https://5g.pegatroncorp.com/news/18) · Pegatron 5G MWC 2026 announcement, English, 4 March 2026 page · MWC 2026, 5G platforms section, PR2850 specification, 8T8R 40W · 2026-12-12

SHA-256 `0743d63837e891c41befbddb0485ba71039ef60722adfedc710a016f643b328e`

## Simulated control evidence

**Met** · The lab approves a bench allocation identifying the PR2850 revision and a compatible load rating for every active port.

Radio test lab manager · Supported · matched · requirement-satisfied

Scenario change · none

If the record needs resolution · Obtain the revision-specific power allocation and an amended bench approval covering all active ports.

## Limits

The public announcement supplies no calibrated measurements, safety clearance or current test capacity.

Unverified site, legal or professional requirements remain outside this review.

## Trace

4938-radio-bench · tw-portfolio/1.0

`TW-b2bb59b32c93afb0b1e22ba1bd97d70872b3356d95a74cc2befccd1677be040e`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `cf7beeb65de6528bb5558a025b0c6c776ba07e539fc70687274b486c899c8df0`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 將共用測試台排入 PR2850 驗證計畫嗎？

**評估範圍內可行** · 和碩聯合科技股份有限公司 · TWSE 4938 · 28689155

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **評估範圍內可行** · 預留一個 PR2850 內部驗證時段
- **評估範圍內可行** · 暫不預約，僅保留通道清冊

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

和碩 5G，僅評估 PR2850 宏型基地台無線電單元的一套內部測試配置。排除其他型號、實際發射、認證與出貨。

假設實驗室排程人員要求每條發射路徑配有一個量測通道。超過測試台一般 20 瓦級距時，須記錄負載相容性。

PR2850 介紹列出八條發射與八條接收路徑。本時段僅計發射路徑。40 瓦的標示未說明各埠功率分配或輸入耗電量。

**假設** · 假設可同時量測八個通道，不採多工，標準預約級距為 20 瓦。其他功率級距須依確切測試配置審查。

## 公開資料與模擬比較

### 發射路徑數符合測試台容量

**符合** · 支持 · matched

2026-03-04 · 和碩 5G 公開介紹的 PR2850 型號 · 8T in 8T8R

8 transmit paths × 1 · `8 ≤ 8`

若路徑較多，須改用其他測試台或修訂測試計畫。

[pegatron-5g-mwc26](https://5g.pegatroncorp.com/news/18) · Pegatron 5G MWC 2026 announcement, English, 4 March 2026 page · MWC 2026, 5G platforms section, PR2850 specification, 8T8R 40W · 2026-12-12

SHA-256 `0743d63837e891c41befbddb0485ba71039ef60722adfedc710a016f643b328e`

### 功率級距須審查相容性

**控制啟動條件** · 支持 · matched

2026-03-04 · 和碩 5G PR2850 公布的功率標示 · 40W

40 W × 1 · `40 > 20`

依額定標示提出負載審查，未具工程依據不得逕乘通道數。

[pegatron-5g-mwc26](https://5g.pegatroncorp.com/news/18) · Pegatron 5G MWC 2026 announcement, English, 4 March 2026 page · MWC 2026, 5G platforms section, PR2850 specification, 8T8R 40W · 2026-12-12

SHA-256 `0743d63837e891c41befbddb0485ba71039ef60722adfedc710a016f643b328e`

## 模擬控制證據

**符合** · 實驗室核准測試台配置，標明 PR2850 版本及每個啟用埠的相容負載額定值。

無線電測試實驗室主管 · 支持 · matched · requirement-satisfied

情境調整 · none

若證據尚待釐清 · 取得該版本的功率分配與涵蓋所有啟用埠的修訂核准紀錄。

## 限制

公開消息未提供校正後的量測值、安全許可或目前可用的測試容量。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

4938-radio-bench · tw-portfolio/1.0

`TW-b2bb59b32c93afb0b1e22ba1bd97d70872b3356d95a74cc2befccd1677be040e`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `cf7beeb65de6528bb5558a025b0c6c776ba07e539fc70687274b486c899c8df0`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Reserve a shared test bench for PR2850 qualification?

**Blocked** · Pegatron · TWSE 4938 · 28689155

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Blocked** · Reserve one internal PR2850 qualification slot
- **Ready within scope** · Defer booking and keep only the channel inventory

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Pegatron 5G, one proposed internal test setup for the PR2850 macro radio. Excludes other radios, live transmission, certification and shipment.

A fictional lab scheduler requires one measurement channel per transmit path. Above the bench’s 20 W standard category the lab must document load compatibility.

The PR2850 listing specifies eight transmit and eight receive paths. Only transmit paths count for this slot. The 40 W designation gives no per-port distribution or input draw.

**Assumptions** · Assume eight simultaneous channels, no multiplexing and a standard 20 W booking category. Scheduling a different power class needs the exact test configuration.

## Public evidence and simulated comparisons

### Transmit paths fit the bench

**Met** · Supported · matched

2026-03-04 · Pegatron 5G PR2850 as advertised · 8T in 8T8R

8 transmit paths × 1 · `8 ≤ 8`

A larger count requires a different bench or a revised test plan.

[pegatron-5g-mwc26](https://5g.pegatroncorp.com/news/18) · Pegatron 5G MWC 2026 announcement, English, 4 March 2026 page · MWC 2026, 5G platforms section, PR2850 specification, 8T8R 40W · 2026-12-12

SHA-256 `0743d63837e891c41befbddb0485ba71039ef60722adfedc710a016f643b328e`

### Power category requires compatibility review

**Control trigger** · Supported · matched

2026-03-04 · Pegatron 5G PR2850 published power designation · 40W

40 W × 1 · `40 > 20`

Use the rating to request a load review. Never multiply it by the channel count without an engineering basis.

[pegatron-5g-mwc26](https://5g.pegatroncorp.com/news/18) · Pegatron 5G MWC 2026 announcement, English, 4 March 2026 page · MWC 2026, 5G platforms section, PR2850 specification, 8T8R 40W · 2026-12-12

SHA-256 `0743d63837e891c41befbddb0485ba71039ef60722adfedc710a016f643b328e`

## Simulated control evidence

**Blocked** · The lab approves a bench allocation identifying the PR2850 revision and a compatible load rating for every active port.

Radio test lab manager · Adverse · matched · mandatory-constraint-unmet

Scenario change · none

If the record needs resolution · Obtain the revision-specific power allocation and an amended bench approval covering all active ports.

## Limits

The public announcement supplies no calibrated measurements, safety clearance or current test capacity.

Unverified site, legal or professional requirements remain outside this review.

## Trace

4938-radio-bench · tw-portfolio/1.0

`TW-bb39a6dbe531a2ef1a3a04c301061c87a229a47524c11de7df12c100c90fb31c`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `4cb485c57109c82ea58a170f60ad76ab2681887f9ae6f775bdfceef03cc972c7`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 將共用測試台排入 PR2850 驗證計畫嗎？

**受阻** · 和碩聯合科技股份有限公司 · TWSE 4938 · 28689155

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **受阻** · 預留一個 PR2850 內部驗證時段
- **評估範圍內可行** · 暫不預約，僅保留通道清冊

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

和碩 5G，僅評估 PR2850 宏型基地台無線電單元的一套內部測試配置。排除其他型號、實際發射、認證與出貨。

假設實驗室排程人員要求每條發射路徑配有一個量測通道。超過測試台一般 20 瓦級距時，須記錄負載相容性。

PR2850 介紹列出八條發射與八條接收路徑。本時段僅計發射路徑。40 瓦的標示未說明各埠功率分配或輸入耗電量。

**假設** · 假設可同時量測八個通道，不採多工，標準預約級距為 20 瓦。其他功率級距須依確切測試配置審查。

## 公開資料與模擬比較

### 發射路徑數符合測試台容量

**符合** · 支持 · matched

2026-03-04 · 和碩 5G 公開介紹的 PR2850 型號 · 8T in 8T8R

8 transmit paths × 1 · `8 ≤ 8`

若路徑較多，須改用其他測試台或修訂測試計畫。

[pegatron-5g-mwc26](https://5g.pegatroncorp.com/news/18) · Pegatron 5G MWC 2026 announcement, English, 4 March 2026 page · MWC 2026, 5G platforms section, PR2850 specification, 8T8R 40W · 2026-12-12

SHA-256 `0743d63837e891c41befbddb0485ba71039ef60722adfedc710a016f643b328e`

### 功率級距須審查相容性

**控制啟動條件** · 支持 · matched

2026-03-04 · 和碩 5G PR2850 公布的功率標示 · 40W

40 W × 1 · `40 > 20`

依額定標示提出負載審查，未具工程依據不得逕乘通道數。

[pegatron-5g-mwc26](https://5g.pegatroncorp.com/news/18) · Pegatron 5G MWC 2026 announcement, English, 4 March 2026 page · MWC 2026, 5G platforms section, PR2850 specification, 8T8R 40W · 2026-12-12

SHA-256 `0743d63837e891c41befbddb0485ba71039ef60722adfedc710a016f643b328e`

## 模擬控制證據

**受阻** · 實驗室核准測試台配置，標明 PR2850 版本及每個啟用埠的相容負載額定值。

無線電測試實驗室主管 · 不支持 · matched · mandatory-constraint-unmet

情境調整 · none

若證據尚待釐清 · 取得該版本的功率分配與涵蓋所有啟用埠的修訂核准紀錄。

## 限制

公開消息未提供校正後的量測值、安全許可或目前可用的測試容量。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

4938-radio-bench · tw-portfolio/1.0

`TW-bb39a6dbe531a2ef1a3a04c301061c87a229a47524c11de7df12c100c90fb31c`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `4cb485c57109c82ea58a170f60ad76ab2681887f9ae6f775bdfceef03cc972c7`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Reserve a shared test bench for PR2850 qualification?

**Review required** · Pegatron · TWSE 4938 · 28689155

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Reserve one internal PR2850 qualification slot
- **Ready within scope** · Defer booking and keep only the channel inventory

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Pegatron 5G, one proposed internal test setup for the PR2850 macro radio. Excludes other radios, live transmission, certification and shipment.

A fictional lab scheduler requires one measurement channel per transmit path. Above the bench’s 20 W standard category the lab must document load compatibility.

The PR2850 listing specifies eight transmit and eight receive paths. Only transmit paths count for this slot. The 40 W designation gives no per-port distribution or input draw.

**Assumptions** · Assume eight simultaneous channels, no multiplexing and a standard 20 W booking category. Scheduling a different power class needs the exact test configuration.

## Public evidence and simulated comparisons

### Transmit paths fit the bench

**Met** · Supported · matched

2026-03-04 · Pegatron 5G PR2850 as advertised · 8T in 8T8R

8 transmit paths × 1 · `8 ≤ 8`

A larger count requires a different bench or a revised test plan.

[pegatron-5g-mwc26](https://5g.pegatroncorp.com/news/18) · Pegatron 5G MWC 2026 announcement, English, 4 March 2026 page · MWC 2026, 5G platforms section, PR2850 specification, 8T8R 40W · 2026-12-12

SHA-256 `0743d63837e891c41befbddb0485ba71039ef60722adfedc710a016f643b328e`

### Power category requires compatibility review

**Control trigger** · Supported · matched

2026-03-04 · Pegatron 5G PR2850 published power designation · 40W

40 W × 1 · `40 > 20`

Use the rating to request a load review. Never multiply it by the channel count without an engineering basis.

[pegatron-5g-mwc26](https://5g.pegatroncorp.com/news/18) · Pegatron 5G MWC 2026 announcement, English, 4 March 2026 page · MWC 2026, 5G platforms section, PR2850 specification, 8T8R 40W · 2026-12-12

SHA-256 `0743d63837e891c41befbddb0485ba71039ef60722adfedc710a016f643b328e`

## Simulated control evidence

**Unresolved** · The lab approves a bench allocation identifying the PR2850 revision and a compatible load rating for every active port.

Radio test lab manager · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Obtain the revision-specific power allocation and an amended bench approval covering all active ports.

## Limits

The public announcement supplies no calibrated measurements, safety clearance or current test capacity.

Unverified site, legal or professional requirements remain outside this review.

## Trace

4938-radio-bench · tw-portfolio/1.0

`TW-b7141eb452f44c5e48bca3d9250ccc477aac9257f2968675ccab48d88a9c239a`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `2fa31eaa56d0bbba781f811f16b733b42b1403d6f45b6ea91798e13d1a1a0a76`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 將共用測試台排入 PR2850 驗證計畫嗎？

**待複核** · 和碩聯合科技股份有限公司 · TWSE 4938 · 28689155

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 預留一個 PR2850 內部驗證時段
- **評估範圍內可行** · 暫不預約，僅保留通道清冊

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

和碩 5G，僅評估 PR2850 宏型基地台無線電單元的一套內部測試配置。排除其他型號、實際發射、認證與出貨。

假設實驗室排程人員要求每條發射路徑配有一個量測通道。超過測試台一般 20 瓦級距時，須記錄負載相容性。

PR2850 介紹列出八條發射與八條接收路徑。本時段僅計發射路徑。40 瓦的標示未說明各埠功率分配或輸入耗電量。

**假設** · 假設可同時量測八個通道，不採多工，標準預約級距為 20 瓦。其他功率級距須依確切測試配置審查。

## 公開資料與模擬比較

### 發射路徑數符合測試台容量

**符合** · 支持 · matched

2026-03-04 · 和碩 5G 公開介紹的 PR2850 型號 · 8T in 8T8R

8 transmit paths × 1 · `8 ≤ 8`

若路徑較多，須改用其他測試台或修訂測試計畫。

[pegatron-5g-mwc26](https://5g.pegatroncorp.com/news/18) · Pegatron 5G MWC 2026 announcement, English, 4 March 2026 page · MWC 2026, 5G platforms section, PR2850 specification, 8T8R 40W · 2026-12-12

SHA-256 `0743d63837e891c41befbddb0485ba71039ef60722adfedc710a016f643b328e`

### 功率級距須審查相容性

**控制啟動條件** · 支持 · matched

2026-03-04 · 和碩 5G PR2850 公布的功率標示 · 40W

40 W × 1 · `40 > 20`

依額定標示提出負載審查，未具工程依據不得逕乘通道數。

[pegatron-5g-mwc26](https://5g.pegatroncorp.com/news/18) · Pegatron 5G MWC 2026 announcement, English, 4 March 2026 page · MWC 2026, 5G platforms section, PR2850 specification, 8T8R 40W · 2026-12-12

SHA-256 `0743d63837e891c41befbddb0485ba71039ef60722adfedc710a016f643b328e`

## 模擬控制證據

**未釐清** · 實驗室核准測試台配置，標明 PR2850 版本及每個啟用埠的相容負載額定值。

無線電測試實驗室主管 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 取得該版本的功率分配與涵蓋所有啟用埠的修訂核准紀錄。

## 限制

公開消息未提供校正後的量測值、安全許可或目前可用的測試容量。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

4938-radio-bench · tw-portfolio/1.0

`TW-b7141eb452f44c5e48bca3d9250ccc477aac9257f2968675ccab48d88a9c239a`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `2fa31eaa56d0bbba781f811f16b733b42b1403d6f45b6ea91798e13d1a1a0a76`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
