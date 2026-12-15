# Can the buyer spare the cash? · 買方的現金足夠嗎？

**The USD 50,000 request leaves an estimated USD 35,000 under stress.** That clears this buyer's USD 30,000 reserve and reaches the assigned checker's ceiling. The [separate gross exposure rule](standards/advance.md) still blocks the advance by USD 10,000. A claimed guarantee adds nothing to cash. No finding authorizes a payment.

**預付五萬美元後，壓力情境下估計剩三萬五千美元。** 餘額高於三萬美元的準備金下限，這筆預付也剛好達到覆核人的授權上限。但依[預付款總額規則](standards/advance.md)，仍超額一萬美元。所稱保證不能當成現金，任何查核結果均不授權付款。

## Fictional board policy · 模擬董事會政策

This section is the original source for **`buyer-capital/1`**, the Example Buyer board's internal conditions for the Line 7 supplier advance. Issued and known on 14 December 2026 for proposed payments from 14 through 31 December 2026 inclusive. Every actor, balance, mandate and drill is invented. No statute, external standard, practitioner endorsement or actual delegation is implied.

這是模擬買方董事會的七號線預付款內規，版本為 `buyer-capital/1`。2026 年 12 月 14 日公布並登錄，涵蓋當月 14 日至 31 日預定付款的提案。所有人員、授權、金額與演練均為虛構。

| Risk appetite · 風險偏好 | Minimum cash · 最低現金 | Supplier maximum · 供貨占比上限 | Uncovered outage · 停工缺口上限 |
|---|---:|---:|---:|
| Balanced · 均衡 | USD 30,000 | 60.00% | 2 days · 2 天 |
| Guarded · 審慎 | USD 60,000 | 45.00% | 1 day · 1 天 |

The board selects a profile in the mandate. Its limits bind together, including at equality. The reviewer cannot rank a discount above a restriction or select a more generous profile to cure a shortfall. Missing risk limits leave dependent comparisons open.

風險限額由董事會在授權文件中指定。各門檻須同時符合，剛好等於門檻亦符合。折扣無法抵銷限制，審查人不能自行放寬限額。缺少風險限額時，依賴該限額的項目待查。

| Clause · 條款 | Board condition | 董事會條件 |
|---|---|---|
| C1 | The operations director owns the proposal to secure Line 7 inputs. Match the seller, contract and risk profile. Seeking only a discount or naming the sales director falls outside this mandate. | 營運總監負責確保七號線供料，須核對賣方、合約及風險限額。僅為折扣或由業務總監主責，均超出授權。 |
| C2 | Unrestricted cash less this advance must meet the cash minimum. Exclude restricted funds, expected receipts and guarantee claims. | 可動用現金扣除本次預付後須達下限。受限資金、未收款項與所稱保證均不計入。 |
| C3 | Preserve the same minimum after 30 days with no receipts. Deduct obligations and a separate emergency spending estimate from C2's balance. | 假設 30 天無收款，從 C2 餘額再扣到期款與估計緊急支出，仍須達同一下限。 |
| C4 | Each advance must be within the assigned checker's ceiling. Both controller-1 and controller-2 have USD 50,000 each. Manager-3 has USD 20,000. | 單筆預付款須在覆核人的額度內。兩名財務主管各為五萬美元，經理 3 為兩萬美元。 |
| C5 | Assign two distinct staff IDs for preparation and checking. The register has one ID per person. | 製單人與覆核人須為不同員工，名冊每人一個代碼。 |
| C6 | Limit the supplier's share of Line 7's planned critical component units over the next 30 days. Count the same component and site network across the allocation. | 未來 30 天內，該供應商占七號線關鍵零件計畫用量的比例不得超限。分配表須採相同零件與廠區範圍。 |
| C7 | Require a qualified, tested backup using a different supplier and site. Its drill must restore full required supply within stock cover plus the permitted outage. | 備援必須由不同供應商及廠區提供，且通過資格審查並完成演練。恢復所需供貨量的天數不得超過庫存天數加上容許停工天數。 |

## Evidence and calculation · 佐證與計算

[Python implementation](../wse/treasury_capital.py) · [Boundary tests](../tests/atlas/test_treasury_capital.py) · [Initial terms](../research/atlas/advance.json) · [Changed terms](../research/atlas/advance-increase.json)

The input has a fixed `policy` and six records. Each carries a unique `ref`, a knowledge date `recordedOn`, inclusive effective dates `validFrom` and `validThrough`, and a `state`. The table lists the additional fields. The proposal supplies the advance amount and currency.

| Record | Evidence supplied by the simulated buyer | Findings |
|---|---|---|
| `intent` | Mandate for `supplierId`, `contractRef`, `purpose`, `owner` and `appetite` | C1–C3, C6–C7 |
| `cash` | Treasury's unrestricted `availableMinor` before payment | C2–C3 |
| `operating` | Treasury schedule `committedMinor` and additional scenario cost `stressMinor` | C3 |
| `delegation` | Standing register assignments `maker` and `checker` | C4–C5 |
| `supply` | Allocation and stock schedule for `supplierId`, `operationsRef`, `site`, `shareBps` and `stockDays` | C6–C7 |
| `recovery` | Alternate `supplierId` and `site`, the same `operationsRef`, `qualified`, `tested` and `restoreDays` | C7 |

Use whole USD cents, integer basis points from 0 to 10,000 and whole days from 0 to 365. Monetary inputs in these six records range from zero to 2⁵³−1 cents. `null` means an unknown fact. A missing field, malformed date, duplicate reference or unsupported edition is invalid. The treasury interface accepts USD only. The standalone capital checks leave monetary comparisons open for other currencies. Keep original evidence separately. Staff and site IDs cannot establish who actually prepared a transfer or whether two factories share a hidden dependency.

Only a `current` record known by the cutoff and effective on both review and payment dates can establish a fact. Mark a missing file, unresolved disagreement or withdrawal as `missing`, `conflict` or `withdrawn` with its dated reference. Obtain a reconciled record from the responsible owner and add a new dated dossier to the [treasury review](../wse/treasury.py). Keep the earlier file. A later record cannot repair its historical view. A new payee still requires the native transaction-specific checks.

只有審查截止日前已登錄、當日與付款日均有效的 `current` 紀錄可作依據。缺件、爭議與撤回分別標示為 `missing`、`conflict`、`withdrawn`。未知欄位填 `null`。請負責人釐清後建立有日期的新檔，保留舊檔。換收款人仍須重做原本的交易查核。

**Estimate boundary.** C3 is an uncalibrated 30-day scenario in December 2026 USD. For the increased request the arithmetic is USD 150,000 available less 50,000 advanced, 40,000 due and 25,000 extra. The resulting USD 35,000 is conditional on those assumptions. If an outflow is unknown, deduct known outflows only to obtain an upper bound. Below the floor this establishes a shortfall. Otherwise the comparison stays open. C7 uses the larger of zero and drill days less stock days. Ten days to recover against eight days of stock yields two uncovered days. Neither figure predicts an outcome.

**估計範圍。** C3 假設 30 天無收款，以 2026 年 12 月美元計價，尚未校準。可用十五萬美元扣除預付五萬、到期款四萬及額外支出估計兩萬五千，餘額估計為三萬五千。若支出不完整，先扣已知款項求餘額上限。若上限已低於下限，仍須暫緩，否則待查。C7 演練十天復原、庫存八天，缺口兩天。兩者均無法保證實際結果。

## Replay and correction

Run `python -m unittest tests.atlas.test_treasury_capital` from the project root with the [project environment](REPOSITORY_SETUP.md) active. The Python tests exercise these conditions. The Lean routing checks do not prove the source interpretation, arithmetic, independence or evidence authenticity.

During review of the initial draft, a disputed supply record could hide a separate negative drill record. With `supply.state = "conflict"` and `recovery.tested = false`, C6 remains open and C7 blocks under either risk profile. C7 now checks the dated backup's supplier and qualification and drill status before relying on the supply schedule. The regression test also excludes a later drill record at an earlier cutoff. This was a development correction before the independent challenge.
