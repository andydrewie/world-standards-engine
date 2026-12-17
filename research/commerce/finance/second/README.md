# Merchant arithmetic recheck

The second machine reviewer found three numerical problems in working versions on 17 December 2026. The replay below includes reduced examples of each. The corrected implementation agreed on **32,502 selected outputs across 2,074 synthetic cases** in the initial packaged run. A single request can still fail a documentary, timing, mandate or legal review after every numerical test passes.

## Reproduce

From the repository root with the project's Python dependencies available, run

```sh
python3 -B research/commerce/finance/second/oracle.py
python3 -B research/commerce/finance/second/verify.py
python3 -B -O research/commerce/finance/second/verify.py
```

[oracle.py](oracle.py) uses only the standard library. It emits counts and a SHA-256 over the ordered inputs **and** expected outputs. Each row uses sorted compact ASCII JSON followed by one LF. The reproducible generator uses CPython 3.12.14, a private instance of `Random(4178)` and inclusive integer draws in the field order given there. [controls.json](controls.json) pins that inventory. Inspect any individual case by running the following from this directory.

```sh
python3 -B -c 'import oracle; print(next(r for r in oracle.generate() if r["id"] == "probe-flat"))'
```

[verify.py](verify.py) regenerates all controls and checks the pin before loading the local target modules. It also tries six deliberately wrong results against the comparator. It exits on the first disagreement, identifying the row and field. Successful output includes the exact source hashes observed for the two target files and three control files. The commands operate offline with no state writes. The initial target hashes were `e48fc11f8823d27621794af761c2bf8b3edcc7b62d3591a601132d88d28d3fad` for [economics.py](../../../../wse/commerce/economics.py) and `ad330c3273384265f1c56e71f27c1978c8723932e394825f4a60a58f6c19c28f` for [facility.py](../../../../wse/commerce/facility.py). Run the verifier to identify the current target.

### What changed after review

| Reproducer | Earlier observation in the development checkout | Corrected result under the stated model |
|---|---|---|
| `probe-flat` | The display amounts 232,744 − 174,995 − 57,748 cents produced an apparent one-cent gain. | On USD 34,999.03, 665 bp less 500 bp equals 3% × 55%. Exact incremental value after illustrative loss is zero. |
| `probe-signed` | A negative carry rate turned the gross payment of USD 1,000 into −USD 10,000. | On USD 220,000 stock at −500 bp for a year, the signed benefit is USD 11,000. Gross performance cash stays USD 1,000. A separately assumed 25% exit fee would require USD 250 gross. |
| `probe-large` | A complete packet with an extreme but allowed interruption produced a wire-range error. | 10,000 days × 999,999,999,999 cents per day + 70,000 replacement cents gives the exact digit string `10000000000060000`. |

These were exploratory observations on uncommitted versions, with no preserved release identifier. The reduced probes check the corrected numbers directly. The earlier packet error was observed during a separate full evaluation. A passing numerical probe alone cannot verify report serialization. Three further probes cover signed half-cent ties, unavailable credit inputs with zero sales, and a 364-day valuation.

## Numerical contracts

### 1,006 USD cases × 27 outputs

All amounts use integer USD cents. A basis point means 0.0001. Decimal calculations use 60 significant digits, with nearest-cent ties away from zero applied once per requested result. The targets use rational arithmetic. Exposure, expected loss and four day ratios are compared by integer cross multiplication with a positive reduced denominator. Scalar equality is type-sensitive. Missing values must be explicit and a Boolean cannot pass for an integer. Integers past the safe JSON range appear as decimal strings in the interruption control.

The 1,000 seeded cases use amounts from 1 to 100,000,000 cents. Gross exposure includes this amount plus 0 to 100,000,000 prior cents. Other monetary inputs range independently from 0 to 1,000,000,000 cents. Signed rates range from −10,000 to 50,000 bp. Settlement, resale, draw, default and loss fractions range from 0 to 10,000 bp. The carry period spans 0 to 36,500 days and interruption spans 0 to 3,650 days. Large stresses test the arithmetic. No probabilities are calibrated to market or issuer data.

* At 365 operating days, average receivables, inventory and payables of USD 20,000, 30,000 and 10,000 imply working capital of USD 40,000. Sales, cost of sales and purchases of USD 365,000, 219,000 and 182,500 imply 20, 50 and 20 days respectively. The cash conversion cycle is 50 days. Zero sales leaves receivable days and the cycle unknown. The assumed yield less benchmark is 670 − 450 = 220 bp.
* Under the one-year illustration, exposure at default is gross plus undrawn principal times the draw fraction. Facility loss is that exposure times PD times LGD. The incremental loss uses the request alone at the same rates. For a different valuation period or unavailable credit basis, these outputs and the after-loss comparison stay unavailable.
* Benefit and opportunity cost apply their respective annual rates to the request for valuation days divided by 365. Compare the rate difference before rounding. Reprice a foreign purchase for FX first and apply the commodity change to the converted amount. Compare with original purchase cost. Floating interest changes use the annual valuation fraction. Energy change applies once. Interruption is daily effect times uncovered days plus a replacement increment.
* Recovery and impairment apply complementary shares of current stock cost. Financing uses simple signed carry for carry days divided by 365. Exit cost assumes a fee on the separate future purchase commitment. The net exit scenario combines impairment, fee and financing. Gross cash adds positive financing only to the fee or the full purchase obligation as applicable. These calculations cannot establish exit rights, realizable proceeds or liquidity.

### 1,068 allocation cases × 5 outputs

For each scenario the reference visits every pair of whole-cent draws from 0 through 10 on each line, including zero on both. The known gross limit never exceeds 10 cents, so no feasible pair lies outside the grid. A viable pair fits each line's bound and fits the common cash and gross bounds. A shared pool adds one constraint on the sum. The largest feasible sum and largest second draw holding the requested first draw fixed are read directly from the surviving pairs. The latter is absent when no such pair survives.

The first 1,000 scenarios vary both requests, both line limits, cash and gross limits and the shared or independent proceeds assumption. All draw amounts and limits in this group are integers from 0 to 10 cents. Next, 64 cases vary all 16 missingness patterns for cash, both lines and a shared pool across four requests. Optimistic bounds of 7, 4, 4 and 7 cents remain visible and gross is 8. Four further cases leave the proceeds relation unresolved. Missing exact ceilings or an unknown relationship suppress both exact answers. A proposal outside even the optimistic region remains blocked. Within it, insufficient facts leave the proposal open. A supported pair requires complete premises.

The five comparisons cover requested total, optimistic total ceiling, exact total ceiling, remaining second-line room and state. Across 129,228 candidate pairs, the 1,068 proposed draws yield 960 blocked, 47 open and 61 supported. These counts describe this chosen mix of tests and have no population interpretation. Negative ceilings, absent gross bounds and wholly unbounded inputs are outside this grid.

## Independence and limits

The reviewer inspected the implementation and exercised exploratory cases before packaging these controls. The seed and first 2,000 scenarios preserve a separate pilot. The fixed additions and all expected results were pinned before the packaged comparison. This is an informed second calculation within the project. There was no blinded trial, external audit or practitioner sign-off.

The direct comparison targets are `economics._metrics`, `economics.stranded`, `economics.exit_cash` and `facility.allocate`. They accept synthetic arguments directly here. The 32,502 comparisons do not run the complete packet evaluator, authenticated reviews, cash ladder, linked mandate, policy kernel or interface. It cannot detect omitted liabilities, overlapping claims, fabricated documentation, an incorrect choice of formula or a misapplied standard. The checks grant no authority to transact.

## Additional check of the USD 30,000 reserve

[calendar_check.py](calendar_check.py) has its own [control pin](calendar-controls.json) and a separate denominator. Regenerating controls requires only standard Python. Comparing with `economics._cash` requires the project's built local `wse-commerce` Lean executable. From the same repository root, run

```sh
python3 -B research/commerce/finance/second/calendar_check.py --controls
python3 -B research/commerce/finance/second/calendar_check.py
python3 -B -O research/commerce/finance/second/calendar_check.py
```

The first replay agreed in all **512 additional calendars** with 3,975 event days, including day zero in each calendar. The resulting reserve test was supported 171 times, open 198 times and blocked 143 times. The script checks the reserve state, both exact and optimistic limits and all reported cash-ladder rows against a fresh query of the entire file for each date. It also reports the economics source hash and kernel lock identifier. These checks use the local binary through the normal target call. They supply no separate proof that the binary corresponds to the locked sources.

* `Random(86321)` chooses a supply advance or acquisition as known on 15 December 2026. The action date ranges from three days earlier to eight days later. Up to 25 entries fall from nine days before to 36 days after action, known from ten days before to two days after the cutoff. Each has a kind (receipt or outflow) and basis (committed or forecast). Individual flows, stress, pre-existing commitments and acquisition integration can be missing, each with probability 1/11. Otherwise each is drawn uniformly from 0 to 200,000 cents.
* Each request ranges from 1 to 3,500,000 cents. Opening cash is absent with probability 1/8. Otherwise it equals known protected costs plus request plus reserve, offset by −1, 0 or +1 cent. This deliberate concentration on boundaries has no forecasting meaning.
* Admit entries known by the cutoff from the earlier of review or action through action day 29 inclusive. Protect base commitments and stress from the first day. From action day zero include the proposed payment and any acquisition integration cost. Include all dated outflows through each date. Gross outflows stay protected even if labeled forecasts. No receipt funds the floor. Show a separate conditional balance including only strictly earlier committed receipts. Unknown receipt amounts affect that conditional path alone.
* If even the best available balance falls below reserve on any included date, block. Otherwise missing cash or any mandatory cost leaves the floor open. A known balance at the floor passes. This exercise addresses the calculation at supplied terms. It cannot establish whether an older ledger has omitted a later obligation.

### 繁體中文摘要

以固定種子 4178 重算 1,006 組美元情境，另對 1,068 組融資申請逐一枚舉兩條額度的 121 種提用組合。初次封裝驗算共比較 32,502 項結果，全部一致。另有 512 組現金準備測試，按日期獨立重算 3,975 個有紀錄的日次，結果亦一致。利差及增額損失須先按完整精度計算，再就各項結果分別取整至美分。負利率的假設收益不可扣減應付總額。即使資料欠缺，若申請已超過最樂觀上限，仍須攔下。測試範圍限於明列的算式，無法證明文件真實、擔保權順位或付款權限，也沒有取得外部專業覆核。
