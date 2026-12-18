# When an energy check backfires · 用電查核何時會誤判

**Verify the minimum load before paying for more measurements.** In these 16 fictional cases, overstating it by 1% challenges one true claim under bilateral review and two under the proposed network. That extra false challenge turns a thin illustrative gain into a loss. A spreadsheet with the same inputs reaches the same conclusions.

**先核實最低用電量，再決定是否購買更多資料。** 在這 16 個虛構案例中，若將最低用電量高估 1%，雙邊查核誤判一件，授權網路誤判兩件。多出的一件就足以讓本例由盈轉虧。同樣的資料交給試算表，也能得到相同結果。

This is a post hoc stress test of the [environmental study](../nv-environment/README.md). It reuses its [16 site cases](../nv-environment/sites.csv), eight true and eight false. C means authorized bilateral evidence. D adds hypothetical network records. Public information supplies no site packet here. The question is whether devices **ran** as claimed. It establishes no shipment, user, restriction, wrongdoing or avoided NVIDIA loss.

## Where the answer reverses · 臨界點

Raise a question when the largest available energy is strictly below the required energy. Use the same site, interval and complete set of feeds. In kWh,

> available = grid reading + upper error allowance + maximum other supply − minimum unrelated load
>
> required = claimed devices × hours × warranted minimum watts ÷ 1,000

Equality leaves the claim possible. Missing authority, coverage, independent measurement or minimum load prevents that exclusion. A device rating cannot supply a contractual operating minimum.

Hold the underlying claims, actual use and labels fixed. Change only the **reviewer's assumed minimum**. The rows above 100% deliberately violate the premise that the minimum is warranted. They test a failure of interpretation. All counts below include independent count checks.

| Assumed minimum relative to warranted | C flags on false claims / 8 | C false challenges / 8 | D flags on false claims / 8 | D false challenges / 8 |
|---:|---:|---:|---:|---:|
| 80% | 2 | 0 | 2 | 0 |
| 100% | 3 | 0 | 6 | 0 |
| 100.025% | 4 | 0 | 7 | 0 |
| 100.026% | 4 | 1 | 7 | 1 |
| 101% | 4 | 1 | 7 | 2 |
| 105% | 4 | 4 | 7 | 5 |

E04’s false claim touches the original bound. A higher assumption catches it by accident. It fails a recheck under the warranted minimum. E15’s true claim needs 40,000 kWh and has at most 40,010. The first spurious challenge occurs strictly above **100.025%**. In D, E03 has at most 40,300 including an additional feed, so it fails above **100.75%**.

Three records account for all additional challenges at the warranted floor.

| Case | Decisive condition |
|---|---|
| E05 | With 44,440 kWh available before deductions, the independently supported unrelated load must exceed 4,440 kWh. |
| E09 | The same 35,000 kWh figure changes from a copy to a stipulated independent replacement. Repeating the number cannot establish independence. |
| E16 | At 37,750 kWh including tolerance, extra supply must be bounded strictly below 2,250 kWh. |

If a quoted minimum might overstate the actual floor by at most *e* relative to that floor, divide the quote by **1 + e**. With the original quotes, all three survive only for *e* below **9/151**, about 5.96%. E16 reaches equality first at 37,750 / 40,000. A 5% allowance retains all three, 6% loses E16. These thresholds belong to these fixtures. No supported floor means no power test.

## A circular estimate · 循環推算

E05’s 44,000 kWh meter fits both 640 devices plus 12,000 kWh of other use and 800 devices plus 4,000 kWh, at 500 W for 100 hours. An independent 11,500 kWh minimum for other use can distinguish the worlds. Subtracting **650 assumed devices** from the same meter also generates 11,500 kWh. That deduction would wrongly reject the second world. Subtracting the claimant’s own 800 generates 4,000 kWh and guarantees compatibility. Verify how the deduction was measured.

## What each additional decision costs · 每項新增決策的成本

The [original labor assumptions](../nv-environment/parameters.json) charge $120/hour, 15 minutes per site in C or 25 in D, plus 45 minutes and one case-day per new exception beyond counts. E07 already fails the count. Charge it once. Use the **difference** between C and D costs. Attempting access still costs time when evidence fails to arrive.

For illustration only, charge $50 per extra case-day and value a distinct useful intervention at $250 before these costs. The maximum credits only new challenges that survive rechecking. Several reports changing one decision earn one benefit. If no lawful action remains, all incremental costs are lost.

| Compared with C | Added labor | Extra days | Added cost | Surviving new challenges | Best net at $250 each |
|---|---:|---:|---:|---:|---:|
| Full D, warranted | $590 | 3 | $740 | 3 | +$10 |
| Full D, 1% overstatement | $680 | 4 | $880 | 3 | −$130 |
| Focused requests, warranted | $240 | 2 | $340 | 2 | +$160 |

At the warranted floor, full D costs $1,250 labor against $660 for C. Three separate useful decisions need at least $246.67 each to gain. One shared remedy worth $250 against all three reviews yields **−$490**. Even if one joint investigation and delay sufficed, $320 of extra intake plus $90 review and $50 delay exceeds that remedy. Software, privacy, setup and opportunity costs beyond this illustration remain unknown.

The **focused** comparison requests added evidence only for a copied reading or an unbounded feed visible in C. This selects E03, E09 and E16 without consulting D or truth at execution. It misses E05. Seeking the full set would have to justify another **$400**. This rule was designed after seeing the examples. It requires a fresh evaluation before use. The 16 possible combinations of the four changed records at each of two assumptions are scenarios, with no probabilities attached.

**查核重點。** E15 的最低用電量只要高估超過 0.025% 就會誤判。若可證明申報的最低負載最多高估 5%，除以 1.05 後仍可保留三件新增疑點。若上限是 6%，就會少一件。其他負載應獨立量測，不能先假設設備台數，再從總表倒算。按本例假設，全面查核多花 740 美元。三件疑點若只能改變同一項決策，效益只能計一次。這些數字不能推算真實違規率或 NVIDIA 可避免的損失。

## Reproduce offline · 離線重現

From this directory with standard Python 3.12, run

~~~sh
python -B verify.py
python -B assess.py | cmp - results.json
~~~

The [calculation](assess.py) uses exact integer Wh and rational multipliers. The [verifier](verify.py) checks four pinned files, [saved results](results.json), 23 strict boundaries, 32 receipt scenarios and 96,032 comparisons against the original decimal rule across 80%–110% in one-basis-point steps. The comparisons reuse 16 examples. They check arithmetic and access handling under stipulated facts. They supply no field accuracy or technology advantage.
