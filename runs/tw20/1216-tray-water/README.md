# 1216-tray-water

[Decision file](../../../cases/tw20/issuers/1216.json) · [Three full records](history.jsonl) · [All decisions](../README.md)

| Evidence through | Proposal | Control |
| --- | --- | --- |
| 2026-12-12 | review-required | unresolved |
| 2026-12-19 | blocked-under-assessed-rules | blocked |
| 2026-12-23 | review-required | unresolved |

The fallback, public comparisons and unrelated findings remain unchanged. The last event withdraws the simulated record.

備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。

~~~sh
python -m wse.portfolio --request '{"id": "1216-tray-water", "knowledge": "2026-12-19"}'
~~~

<details open>
<summary>Initial review · en</summary>

# Study the Madou tray washer change on a second line?

**Review required** · Uni-President · TWSE 1216 · 73251209

Planned action 2027-01-15 · Evidence through 2026-12-12

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Include a second washer in the water reuse design study
- **Ready within scope** · Hold the extension and retain line 4 as the only documented example

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Uni-President Taiwan, water reuse study for a hypothetical second bakery line at Madou. Excludes installation, changes to sanitation and food release.

A fictional water committee uses half the reference saving to screen projects. Large overflow changes require hygienic design review before a second line enters the study.

The report attributes an annual saving to a higher overflow pipe on Madou line 4, comparing actual use before and after. It provides no flow or clearance measurement for a second machine.

**Assumptions** · Set a study floor of four million litres per year, one million per quarter, after a 50% uncertainty discount. Assume a 25 mm clearance allowance on the proposed washer.

## Public evidence and simulated comparisons

### Discounted reference reaches four million litres a year

**Met** · Supported · matched

2025 · Madou bakery line 4 tray washer, reported annual savings · 年節水量

8.44 million L/year × 0.5 · `4.220 ≥ 4`

A smaller reference would fall short of the study floor. Collect comparable metering first.

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 119 (PDF 60), Madou line 4 project, annual benefit · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

### Overflow rise exceeds the assumed clearance

**Control trigger** · Supported · matched

2025 · Madou bakery line 4 tray washer overflow height increase · 溢流高度調升量

30 mm × 1 · `30 > 25`

Check water separation before adopting the line 4 geometry as a design starting point.

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 119 (PDF 60), Madou line 4 project, modification · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

## Simulated control evidence

**Unresolved** · Hygiene engineering accepts a revised layout showing separation of recirculated wash water from the final rinse under overflow conditions.

Bakery sanitation engineer · Conflicting · matched · requirement-evidence-conflicting

Scenario change · none

If the record needs resolution · Reconcile the two layout revisions and document clearance and separation for the proposed washer.

## Limits

The discounted number screens study size. Actual savings, water quality, capital cost and line downtime are unknown.

Unverified site, legal or professional requirements remain outside this review.

## Trace

1216-tray-water · tw-portfolio/1.0

`TW-5b6b68fa91fe09a2df45b82f30ec6d251676bd6380d8bb5d5ca00edd040441d5`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `2d1d5177f0892d9bb80ea96e53c033157df5e2b713a4eca8e49b9e010e6c596f`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>初審 · zh-Hant</summary>

# 評估將麻豆洗盤機改善方案用於另一條產線嗎？

**待複核** · 統一企業股份有限公司 · TWSE 1216 · 73251209

行動日 2027-01-15 · 資料截止 2026-12-12

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 將另一台洗盤機納入用水回收設計研究
- **評估範圍內可行** · 暫緩擴大，僅保留四線的改善紀錄

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

統一企業台灣，評估麻豆廠另一條假設麵包產線的用水回收。排除施工、衛生程序變更與食品放行。

假設節水委員會以參照節水量的一半篩選專案。溢流高度變更幅度較大時，須先完成衛生設計審查，才能納入另一條產線。

報告依麻豆麵包四線改善前後的實際用水量，將年節水效益歸於調高溢流管。另一台設備的流量與間距均無實測資料。

**假設** · 假設每季至少需具一百萬公升的節水研究價值，折半反映不確定性後全年門檻為四百萬公升。候選洗盤機的預留間距假設為 25 毫米。

## 公開資料與模擬比較

### 折減後的參照年節水量達四百萬公升

**符合** · 支持 · matched

2025 · 麻豆廠麵包四線洗盤機，報告列示年節水量 · 年節水量

8.44 million L/year × 0.5 · `4.220 ≥ 4`

參照量不足時無法達到研究門檻，須先補充可比較的計量資料。

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 119 (PDF 60), Madou line 4 project, annual benefit · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

### 溢流高度調升量超過假設的預留間距

**控制啟動條件** · 支持 · matched

2025 · 麻豆廠麵包四線洗盤機溢流高度調升量 · 溢流高度調升量

30 mm × 1 · `30 > 25`

以四線尺寸作為設計起點前，須先檢查水流隔離。

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 119 (PDF 60), Madou line 4 project, modification · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

## 模擬控制證據

**未釐清** · 衛生工程單位認可修訂圖面，確認在溢流狀態下循環洗滌水仍與末段沖洗水隔離。

烘焙廠衛生工程師 · 矛盾 · matched · requirement-evidence-conflicting

情境調整 · none

若證據尚待釐清 · 核對兩版圖面，記錄候選洗盤機的間距與水流隔離設計。

## 限制

折減數字僅供篩選研究規模。實際節水量、水質、資本支出與停機時間仍未知。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

1216-tray-water · tw-portfolio/1.0

`TW-5b6b68fa91fe09a2df45b82f30ec6d251676bd6380d8bb5d5ca00edd040441d5`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `2d1d5177f0892d9bb80ea96e53c033157df5e2b713a4eca8e49b9e010e6c596f`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Reassessment · en</summary>

# Study the Madou tray washer change on a second line?

**Blocked** · Uni-President · TWSE 1216 · 73251209

Planned action 2027-01-15 · Evidence through 2026-12-19

Research simulation. No private approval or permission to act is established.

## Choices

- **Blocked** · Include a second washer in the water reuse design study
- **Ready within scope** · Hold the extension and retain line 4 as the only documented example

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Uni-President Taiwan, water reuse study for a hypothetical second bakery line at Madou. Excludes installation, changes to sanitation and food release.

A fictional water committee uses half the reference saving to screen projects. Large overflow changes require hygienic design review before a second line enters the study.

The report attributes an annual saving to a higher overflow pipe on Madou line 4, comparing actual use before and after. It provides no flow or clearance measurement for a second machine.

**Assumptions** · Set a study floor of four million litres per year, one million per quarter, after a 50% uncertainty discount. Assume a 25 mm clearance allowance on the proposed washer.

## Public evidence and simulated comparisons

### Discounted reference reaches four million litres a year

**Met** · Supported · matched

2025 · Madou bakery line 4 tray washer, reported annual savings · 年節水量

8.44 million L/year × 0.5 · `4.220 ≥ 4`

A smaller reference would fall short of the study floor. Collect comparable metering first.

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 119 (PDF 60), Madou line 4 project, annual benefit · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

### Overflow rise exceeds the assumed clearance

**Control trigger** · Supported · matched

2025 · Madou bakery line 4 tray washer overflow height increase · 溢流高度調升量

30 mm × 1 · `30 > 25`

Check water separation before adopting the line 4 geometry as a design starting point.

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 119 (PDF 60), Madou line 4 project, modification · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

## Simulated control evidence

**Blocked** · Hygiene engineering accepts a revised layout showing separation of recirculated wash water from the final rinse under overflow conditions.

Bakery sanitation engineer · Adverse · matched · mandatory-constraint-unmet

Scenario change · none

If the record needs resolution · Reconcile the two layout revisions and document clearance and separation for the proposed washer.

## Limits

The discounted number screens study size. Actual savings, water quality, capital cost and line downtime are unknown.

Unverified site, legal or professional requirements remain outside this review.

## Trace

1216-tray-water · tw-portfolio/1.0

`TW-368fe3533c66151947b2d1dd829b97d02b1beb222decd3d6bac190ac348617a7`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `70c170c99ecbddf590974ad12770acf50642dad7407355ebf89ad7e207854e31`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>重新評估 · zh-Hant</summary>

# 評估將麻豆洗盤機改善方案用於另一條產線嗎？

**受阻** · 統一企業股份有限公司 · TWSE 1216 · 73251209

行動日 2027-01-15 · 資料截止 2026-12-19

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **受阻** · 將另一台洗盤機納入用水回收設計研究
- **評估範圍內可行** · 暫緩擴大，僅保留四線的改善紀錄

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

統一企業台灣，評估麻豆廠另一條假設麵包產線的用水回收。排除施工、衛生程序變更與食品放行。

假設節水委員會以參照節水量的一半篩選專案。溢流高度變更幅度較大時，須先完成衛生設計審查，才能納入另一條產線。

報告依麻豆麵包四線改善前後的實際用水量，將年節水效益歸於調高溢流管。另一台設備的流量與間距均無實測資料。

**假設** · 假設每季至少需具一百萬公升的節水研究價值，折半反映不確定性後全年門檻為四百萬公升。候選洗盤機的預留間距假設為 25 毫米。

## 公開資料與模擬比較

### 折減後的參照年節水量達四百萬公升

**符合** · 支持 · matched

2025 · 麻豆廠麵包四線洗盤機，報告列示年節水量 · 年節水量

8.44 million L/year × 0.5 · `4.220 ≥ 4`

參照量不足時無法達到研究門檻，須先補充可比較的計量資料。

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 119 (PDF 60), Madou line 4 project, annual benefit · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

### 溢流高度調升量超過假設的預留間距

**控制啟動條件** · 支持 · matched

2025 · 麻豆廠麵包四線洗盤機溢流高度調升量 · 溢流高度調升量

30 mm × 1 · `30 > 25`

以四線尺寸作為設計起點前，須先檢查水流隔離。

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 119 (PDF 60), Madou line 4 project, modification · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

## 模擬控制證據

**受阻** · 衛生工程單位認可修訂圖面，確認在溢流狀態下循環洗滌水仍與末段沖洗水隔離。

烘焙廠衛生工程師 · 不支持 · matched · mandatory-constraint-unmet

情境調整 · none

若證據尚待釐清 · 核對兩版圖面，記錄候選洗盤機的間距與水流隔離設計。

## 限制

折減數字僅供篩選研究規模。實際節水量、水質、資本支出與停機時間仍未知。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

1216-tray-water · tw-portfolio/1.0

`TW-368fe3533c66151947b2d1dd829b97d02b1beb222decd3d6bac190ac348617a7`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `70c170c99ecbddf590974ad12770acf50642dad7407355ebf89ad7e207854e31`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>Withdrawal · en</summary>

# Study the Madou tray washer change on a second line?

**Review required** · Uni-President · TWSE 1216 · 73251209

Planned action 2027-01-15 · Evidence through 2026-12-23

Research simulation. No private approval or permission to act is established.

## Choices

- **Review required** · Include a second washer in the water reuse design study
- **Ready within scope** · Hold the extension and retain line 4 as the only documented example

The fallback makes no commitment. No cost ranking or return forecast was supplied.

## Scope and decision basis

Uni-President Taiwan, water reuse study for a hypothetical second bakery line at Madou. Excludes installation, changes to sanitation and food release.

A fictional water committee uses half the reference saving to screen projects. Large overflow changes require hygienic design review before a second line enters the study.

The report attributes an annual saving to a higher overflow pipe on Madou line 4, comparing actual use before and after. It provides no flow or clearance measurement for a second machine.

**Assumptions** · Set a study floor of four million litres per year, one million per quarter, after a 50% uncertainty discount. Assume a 25 mm clearance allowance on the proposed washer.

## Public evidence and simulated comparisons

### Discounted reference reaches four million litres a year

**Met** · Supported · matched

2025 · Madou bakery line 4 tray washer, reported annual savings · 年節水量

8.44 million L/year × 0.5 · `4.220 ≥ 4`

A smaller reference would fall short of the study floor. Collect comparable metering first.

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 119 (PDF 60), Madou line 4 project, annual benefit · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

### Overflow rise exceeds the assumed clearance

**Control trigger** · Supported · matched

2025 · Madou bakery line 4 tray washer overflow height increase · 溢流高度調升量

30 mm × 1 · `30 > 25`

Check water separation before adopting the line 4 geometry as a design starting point.

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 119 (PDF 60), Madou line 4 project, modification · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

## Simulated control evidence

**Unresolved** · Hygiene engineering accepts a revised layout showing separation of recirculated wash water from the final rinse under overflow conditions.

Bakery sanitation engineer · Unknown · withdrawn · requirement-evidence-missing

Scenario change · none

If the record needs resolution · Reconcile the two layout revisions and document clearance and separation for the proposed washer.

## Limits

The discounted number screens study size. Actual savings, water quality, capital cost and line downtime are unknown.

Unverified site, legal or professional requirements remain outside this review.

## Trace

1216-tray-water · tw-portfolio/1.0

`TW-038a13cf7d903224b442d249261f6ee1db6f4eee1b56dcedf249a148453f12b5`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `7ea5170e3b100ff17abb8cf07d833dc7dc6efacdaa56bbced3814883f0448d1e`

Identity and selected public fields · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>

<details>
<summary>撤回 · zh-Hant</summary>

# 評估將麻豆洗盤機改善方案用於另一條產線嗎？

**待複核** · 統一企業股份有限公司 · TWSE 1216 · 73251209

行動日 2027-01-15 · 資料截止 2026-12-23

研究模擬。未證實任何非公開核准或營運許可。

## 方案

- **待複核** · 將另一台洗盤機納入用水回收設計研究
- **評估範圍內可行** · 暫緩擴大，僅保留四線的改善紀錄

備案不作承諾，未提供成本排序或投資報酬預測。

## 範圍與判斷依據

統一企業台灣，評估麻豆廠另一條假設麵包產線的用水回收。排除施工、衛生程序變更與食品放行。

假設節水委員會以參照節水量的一半篩選專案。溢流高度變更幅度較大時，須先完成衛生設計審查，才能納入另一條產線。

報告依麻豆麵包四線改善前後的實際用水量，將年節水效益歸於調高溢流管。另一台設備的流量與間距均無實測資料。

**假設** · 假設每季至少需具一百萬公升的節水研究價值，折半反映不確定性後全年門檻為四百萬公升。候選洗盤機的預留間距假設為 25 毫米。

## 公開資料與模擬比較

### 折減後的參照年節水量達四百萬公升

**符合** · 支持 · matched

2025 · 麻豆廠麵包四線洗盤機，報告列示年節水量 · 年節水量

8.44 million L/year × 0.5 · `4.220 ≥ 4`

參照量不足時無法達到研究門檻，須先補充可比較的計量資料。

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 119 (PDF 60), Madou line 4 project, annual benefit · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

### 溢流高度調升量超過假設的預留間距

**控制啟動條件** · 支持 · matched

2025 · 麻豆廠麵包四線洗盤機溢流高度調升量 · 溢流高度調升量

30 mm × 1 · `30 > 25`

以四線尺寸作為設計起點前，須先檢查水流隔離。

[pec-2025-sr-zh](https://esg.sp88.tw/upload/pj/202608061658268952.pdf) · 統一企業 2025 永續報告書, Traditional Chinese, August 2026 · p. 119 (PDF 60), Madou line 4 project, modification · 2026-12-12

SHA-256 `355f1498a1dbc2c8b331186a5e55c459087ecacaf3828ddbc4262d73d33731c7`

## 模擬控制證據

**未釐清** · 衛生工程單位認可修訂圖面，確認在溢流狀態下循環洗滌水仍與末段沖洗水隔離。

烘焙廠衛生工程師 · 未知 · withdrawn · requirement-evidence-missing

情境調整 · none

若證據尚待釐清 · 核對兩版圖面，記錄候選洗盤機的間距與水流隔離設計。

## 限制

折減數字僅供篩選研究規模。實際節水量、水質、資本支出與停機時間仍未知。

未確認的廠區、法規及專業要求不在本次評估範圍內。

## 追溯資料

1216-tray-water · tw-portfolio/1.0

`TW-038a13cf7d903224b442d249261f6ee1db6f4eee1b56dcedf249a148453f12b5`

Lean SHA-256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`

Input SHA-256 `7ea5170e3b100ff17abb8cf07d833dc7dc6efacdaa56bbced3814883f0448d1e`

公司身分及部分公開欄位 · FSC Securities and Futures Bureau via TWSE OpenAPI · [Open Government Data License Taiwan 1.0](https://data.gov.tw/license)

</details>
