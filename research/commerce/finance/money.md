# Monetary boundary review

The [calculation code](../../../wse/commerce/economics.py) and [regression tests](../../../tests/commerce/test_money.py) concern fictional USD proposals. Amounts below are cents. A ceiling is conditional on stated facts and policy. Even a complete numerical calculation cannot authorize a release. For the wider financial reasoning see [reserve and recovery](economics.md).

## Failures preserved from the working tree

On 17 December 2026 the first six probes were run before changing the calculation code, on a private working tree at HEAD `5d3f133c8b0068fc89bdd2b3d20300d249ae4736`. The tested economics.py had SHA-256 `327c7b9ca5a3f2a37b5d943c86f448770886ee3ba84d186d80d12e26a120ecd0`. Other files were being reviewed concurrently. The last probe came later during that review. The table preserves observed outputs rather than treating the HEAD as an exact archive of the entire workspace. The probes' SHA-256 values were `b3c1273fa656db3f93be097bd5d76e97af76eff9032492674d716f96bda98972` and `c0d5d55d24cceafece435789688ae2848233624ff808c5373cee65cecc71b7d7`. The repository tests reconstruct the cases without those original scripts.

| Probe | Before | Repaired result |
|---|---|---|
| Advance of 3,499,903 for one year. Project 665 basis points, alternative 500, default probability 300 and loss given default 5,500. | Rounded components 232,744 − 174,995 − 57,748 yielded a gain of 1. | Exact return difference and incremental loss are both 165 basis points. Net result 0. |
| Requested 3,500,000. Invoice face 2,000,000. Prior payments unknown. | Invoice check blocked, but reported upper bound was 3,500,000. | Invoice check still blocks. Face caps the upper bound at 2,000,000. The balance and exact maximum remain unknown. |
| Stock 22,000,000. Obligation 100,000. Carry −500 basis points over 365 days. | Gross payment −1,000,000. | Gross payment 100,000. Signed carry −1,100,000 remains visible in the net scenario. |
| Committed receipt with no amount on 15 December. Additional cost 100 on 16 December. | Receipt shown as zero, next conditional balance 2,999,900. | Both the receipt total and the next balance assuming settlement are unknown. The protected path still shows 2,999,900 and a shortfall of 100. |
| Review on 15 December, forecast receipt 100 that day, mandatory outflow 100 on the 16th, proposed action on the 17th. | Both entries fell outside the window. Human review at a 3,500,000 ceiling. | Both entries appear. The payment reduces the ceiling to 3,499,900 and the proposal is held. |
| 10,000 uncovered days at 999,999,999,999 a day, replacement premium 70,000. | A valid packet failed during serialization with an integer range error. | Exact decimal text `10000000000060000` and a hold for recovery time. |
| Request 5,000,001. Unknown checker. Face and mandate both 8,000,000. | Sought evidence with an 8,000,000 upper bound even though the highest roster limit was 5,000,000. | The roster caps the upper bound at 5,000,000. Commitment check blocks. Reviewer and exact maximum remain unknown. |

## Reading the results

**Ceilings.** Keep each exact constraint separate. If the amount already paid is missing, a nonnegative previous payment cannot make the unpaid amount larger than face. Preserve the missing balance and add the face limit. Where appropriate, also report the largest possible reserve, security, roster and gross amounts under the outstanding gaps. A known shortfall remains a shortfall. An optimistic bound that fits the request cannot by itself support it. The binding labels explain which figures set the bound. An exact maximum requires all applicable components and a nonnegative minimum. A change of factoring debtor, invoice or contract reopens the relevant exposure review.

**Timing.** The base committed amount and stress allowance are protected from inception. The ladder contains incremental flows only. Reconcile it against the base and against opening cash to avoid counting paid items twice. Use records known by the review date. For a future action include days from review through day 29 after the planned action. Negative offsets precede the action. Day zero includes the proposed amount and any acquisition integration cost. A retrospective analysis revisits the original action window with later knowledge. It does not establish that the action occurred or reconstruct changes to unsupplied opening balances.

Outflows reduce protected cash. Receipts never increase the hard ceiling. The row's `complete` flag concerns costs. `excludedReceiptsMinor` covers that day's committed and forecast receipts, with null for an unknown amount. Only committed receipts from strictly earlier days enter `ifPriorReceiptsSettleMinor`. An unknown committed receipt propagates uncertainty into that path. A forecast never enters it. Same-day receipts cannot cover an earlier trough. Unknown costs leave an upper bound based on known outflows. If costs are incomplete but that bound is already insufficient, the stress test still blocks. The model cannot detect an omitted obligation or certify actual settlement.

**Precision.** Multiply, subtract and aggregate exact rational values. Round each displayed cents result once, nearest cent with ties away from zero. Displayed components can differ from a displayed total. Eligibility comparisons use unrounded limits. The incremental loss comparison needs the illustrative 365-day basis. A different horizon or absent inputs leave unsupported figures unavailable. A negative carrying rate is allowed as a scenario sensitivity. It can reduce the net exit scenario. Gross performance cash includes purchase principal plus positive carry charges. Conditional gross exit cash includes the negotiated fee plus positive carry charges, subject to a separately reviewed exit right. Unsold stock and modeled financing credits cannot discharge payments.

**Wire format.** The maximum allowed interruption with replacement is 36,500 × 1,000,000,000,000 + 1,000,000,000,000 = 36,501,000,000,000,000. This nonnegative result can exceed the interoperable integer range. The field `interruptionWithReplacementMinor` keeps a JSON number through 9,007,199,254,740,991 inclusive, uses an exact decimal string above it and preserves null for missing inputs. Read the string as an integer in cents. A floating-point conversion may lose precision.

## Replay

From the project root with the project's Python dependencies and local commerce kernel available, run

~~~sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests/commerce -p test_money.py -v
~~~

The 15 tests include 270 combinations checked against an independent decimal calculation, the full 64-flow ladder plus day zero, late records, invoice limits across all five payment actions, a half-cent example in the linked facility and wire boundaries. The tests use generated example evidence to isolate arithmetic. They also test that changed terms cannot carry forward an old review. They establish no actual price, approval, receipt or readiness for deployment.

## 繁體中文摘要

金額以美分計。發票面額已知、已付金額不明時，面額可作為上限，未付餘額與確切可承擔金額仍然未知。審查日至預定付款日之間的新增支出必須列入。付款日是第零日，負數代表付款前的日期。預計收款不能提高現金底線測試的可用額。若已承諾收款的金額不明，假設先前款項全數到帳的後續餘額也應保留為未知。

先用精確分數完成加減，再將每個結果四捨五入至美分，恰好半美分時向遠離零的方向取整。負利率可影響淨成本情境，不能抵銷應付的總額。停工加替代成本超出可安全交換的整數範圍時，以十進位字串保留完整金額。所有數值只供覆核，沒有任何一項等同付款授權。
