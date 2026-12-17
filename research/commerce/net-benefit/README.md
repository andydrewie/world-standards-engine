# Would an established desk buy the earlier check?

[繁體中文](zh-Hant.md) · [Design](design.md) · [Exact results](results.json) · [Replay](study.py)

**Defer a blanket purchase on this evidence.** The same headline response rate can support a gain or a loss. Ask the buyer what the ordinary desk can still prevent, which charges would actually disappear and whose work must wait. All cases, fees, effects and probabilities here are fictional. No dollar estimate or operating authority follows for NVIDIA or any actual buyer.

## What the 80% reply rate hides

Keep the [selection example](../crit-synthesis/) from [§7](../NVIDIA.md). Of 100,000 requests, 1,000 are adverse, 80,000 receive timely authorized replies and 800 of those concern adverse files. Suppose 400 could yield an effective intervention if exercised in time. Each is worth $100,000 after remedy costs, before the cost of verification. Assume the existing desk keeps all its protections. Count each exposure once.

The $230 enhanced check D costs $23 million across the pool. A 1% false-alarm rate on 79,200 timely legitimate files means 792 expected mistakes. At two extra days of $2,000 per day, that adds $31.68 per request. Each **additional** effective intervention adds precisely $1 per request across this pool. With no existing protection, 400 give +$138.32. Moving 300 timely replies from adverse to legitimate files gives −$11.80 under the original 50% effectiveness assumption.

Now give the existing desk 250 successful interventions, an invented stress. Only D can still make an additional request in time. No incumbent lookup cost disappears. Keep all 792 false alarms incremental.

| Information available about the adverse cases | Additional interventions | Net USD per request |
| --- | ---: | ---: |
| Only the two success counts, 400 and 250 | 150–400 | −111.68 to +138.32 |
| Also assume neither route could help the 400 timely failures | 150–350 | −111.68 to +88.32 |
| Also assume exactly 500 cases could be helped in total | 150–250 | −111.68 to −11.68 |
| Keep 500 addressable but drop the 400 success count and allow selective replies | 50–250 | −211.68 to −11.68 |

These bounds are attainable. With E potential successes and K already protected in a population of M, the number new lies between max(0, E − K) and min(E, M − K). The first two rows use 1,000 and 600 as the largest possible pools. At M = 500, overlap can be 150 or 250. In the final row, 800 timely replies can hit as few as 50 or all 250 remaining opportunities because 200 adverse files lack timely replies. **50% effectiveness among timely replies does not establish the total addressable pool.** Fix M = 500 and K = 250. Vary timely adverse replies from 0 to 1,000 in steps of two, always setting E to half. Even the best result is −$11.60.

## What could reverse the purchase?

In the third row, with both the 400 successes and 500 addressable stipulated, the fee breaks even at $118.32–218.32 according to overlap. The buyer needs at least 262 additional effective interventions at $230. Vary the desk's existing count K. Up to 138, the purchase beats this desk for every overlap. At 139–238 the sign depends on overlap. From 239 onward no overlap can give a gain. These thresholds require this price, timing and mistake burden.

- **Fee credit and displacement.** The range **+$38.32 to +$138.32** requires eliminating a $150 bilateral purchase C and preserving every old protection outside D. If removing C sacrifices all those protections, only the lower endpoint remains. Let r be the surviving old interventions outside D and k the fee credit per request. Under the third row, 0 ≤ r ≤ 100 and the net change is r + k − $111.68 per request. With an $80 credit, at least 32 old interventions outside D must survive. [Separate check](../referee/README.md) A late optional C the desk would skip, or a nonrefundable C already paid, gives no credit.
- **Reopening.** The [clerical file](../record/counterfactual-reading.md) costs D two extra days against ordinary A under first referral, one if both can reopen, zero against the same hold in C. Applying one extra day to all 792 mistakes changes the third row to −$95.84 through +$4.16. Zero extra days gives −$80 through +$20.
- **Irreversibility.** With 250 new rescues and no fee credit, 500 new $4,000 mistakes exactly consume the margin. At most 499 allow a gain. If a mistaken stop instead loses a sale, use incremental lost margin after recovery in place of delay. Across 792 mistakes, $2,525.25 each still leaves $2 total, $2,525.26 loses $5.92. Unknown irreversible harm leaves the downside open.

## Compare the strongest timely alternative

In the [June 8 request window](../option/), C can use the same record June 7 and D June 4. Cross all 0–5 day response lags. Of 36 pairs, both make it in 10, only D in 20, only C in two and neither in four. These are counts of scenarios. Closing the window June 6 leaves 18 D-only pairs. Closing June 3 leaves none.

Apply that clock separately to the third row as a stress. For the 80,000 responsive files, suppose the channel's permission date applies uniformly and both channels have identical effects if timely. The other 20,000 stay unavailable. A late purchase incurs the fee and has no incremental effect, including on holds. Let R be average benefit after new mistakes, before lookup, between $118.32 and $218.32. If both are timely, D minus the better of skip or C equals R − 230 − max(0, R − 150), or **−$111.68 to −$80**. Expediting C to a one-day response ties D on fee at an added $80. If only C is timely, buying D loses $230 to $298.32 against that desk. The comparison selects an entire policy under each assumption, without knowing individual outcomes. If either channel has different coverage or remedy rights the comparison needs new inputs.

## One scarce reviewer

The [three-order example](../incumbents/) spends $610 for two D and one C. If the late C adds nothing and can be skipped, **$460** gets the same two requests by June 8. Now give the incumbent a separate task ready June 6. One reviewer needs two days per task. One D uses June 4–6, leaving June 6–8 for routine work. Two D displace that work unless the desk protects its slot. Set priorities before learning outcomes.

Even if two distinct remedies each secure $100,000, the second adds $99,770 less the value displaced. If the routine task preserves $100,000, one D adds $99,770 and two add only $99,540 over keeping the routine task. A shared single remedy also removes the second gain. A third purchase always wastes $230 here. These are conditional batch amounts, separate from the population averages.

**Buying rule.** Before routing, freeze the eligible cohort including nonresponders. Compare with the best feasible incumbent policy at the same staffing. Match by exposure, verify permission, last reversible date, actual take-up, earlier remedies, corrections, displaced work and cancelable fees. Keep mandatory duties unchanged. Buy only where the lower bound after all incremental costs is positive and exercise is lawful and feasible. Reject a nonpositive ceiling for that objective. Otherwise measure the disputed overlap or cost before deciding. Unseen failures, different case values, implementation cost and joint capacity can invalidate the example. There is no credit for correcting an existing mistaken hold and no allowance for destroying an existing rescue in the pooled calculation. Either effect needs evidence.

## Reproduce

From the directory containing this note run `python3 -B study.py --root /path/to/checkout --check`. Omitting `--check` prints exact JSON in USD cents with rational fractions where needed. The [lock](lock.sha256) binds the design and five original files under `research/commerce/`. The same investigator predeclared and ran the stresses. The script reconstructs the published schedules, checks count ranges against 37,448 small labelled-set assignments, and checks adjacent fee and mistake thresholds. It verifies arithmetic and feasibility within the assumptions. No independent commercial outcomes were available.
